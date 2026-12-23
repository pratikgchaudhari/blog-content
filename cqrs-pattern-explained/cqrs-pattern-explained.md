---
title: CQRS Pattern Explained - Commands, Queries, Projections, Read Models and Event Sourcing
date: 2026-12-20
summary: An in-depth guide to Command Query Responsibility Segregation, covering how commands, events, projections and read models fit together, reliable event delivery, eventual consistency, event sourcing, Spring Boot code and when CQRS is worth the cost.
tag: software-architecture, cqrs, event-sourcing, distributed-systems, java
draft: false
related: domain-driven-design,message-queues-a-field-guide-to-the-options-out-there,how-apache-kafka-works,microservices-vs-monolithic-architecture,caching-types-and-techniques,spring-transactional-annotation-pitfalls
---

## Introduction

Most applications start with a single model. An `Order` entity maps to an `orders` table, a repository loads and saves it, the "place order" endpoint changes it, and the "my orders" page, the admin dashboard and the monthly sales report all read it. For a while this works well, because one model is the simplest thing that could possibly work.

Then the pressure starts to show. The order page needs the customer's name, the product images and the shipment status, so the query joins six tables. The admin dashboard needs revenue per region per day, so someone adds a reporting query that locks the same tables the checkout writes to. The `Order` entity grows getters, lazy collections and `@JsonIgnore` annotations that exist only to serve screens. Reads outnumber writes a hundred to one, yet they share the same database, the same indexes and the same object model as the writes that carry all the business rules.

**CQRS (Command Query Responsibility Segregation)** is the pattern that pulls those two jobs apart. Changes go through a **write model** designed to enforce business rules. Reads come from one or more **read models** designed to answer specific questions fast. Something keeps the read models up to date when the write model changes.

That sounds simple, and the core idea is. The hard parts are in the details: how events get from the write side to the read side without being lost, what the user sees while the read side is catching up, how to rebuild a read model, and when the whole thing is not worth it. This article covers:

- Where CQRS comes from and what problem it solves.
- The building blocks: commands, command handlers, the write model, events, projections, read models and queries.
- The different levels of CQRS, from "two sets of classes" to separate databases with event sourcing.
- A complete, runnable Java implementation that you can grow from.
- Reliable event delivery with the transactional outbox and change data capture.
- Writing projections that cope with duplicates, reordering and replays.
- Living with eventual consistency, including read-your-own-writes.
- CQRS with event sourcing, snapshots and event versioning.
- A Spring Boot implementation with PostgreSQL and Kafka.
- Testing, operations, common mistakes and a decision guide.

All Java code targets **Java 21** (records, sealed interfaces and pattern matching for `switch`). The complete programs compile and run as they are.

## From CQS to CQRS

### Command-Query Separation

CQRS grew out of an older principle. In *Object-Oriented Software Construction* (1988), Bertrand Meyer described **Command-Query Separation (CQS)**: every method should either be a **command** that changes state and returns nothing, or a **query** that returns a result and changes nothing. In Meyer's words, asking a question should not change the answer.

```java
// CQS-friendly
cart.addItem(sku, quantity);        // command: changes state, returns void
Money total = cart.total();         // query: returns a value, no side effects

// CQS violation: a "getter" with a side effect
Money total = cart.calculateTotalAndApplyCoupons(); // changes state AND returns
```

CQS operates at the level of **methods**. It makes code easier to reason about, because you can call any query any number of times, in any order, without worrying.

There are well-known, deliberate exceptions. `Stack.pop()` both removes and returns an element, and `Iterator.next()` both advances and returns. CQS is a guideline, not a law.

### Command Query Responsibility Segregation

Around 2008 to 2010, Greg Young took the same split up a level, from methods to **models**. Instead of one object with command methods and query methods, you have one model that handles commands and a separate model (or several) that handles queries. Young introduced the name CQRS in talks and in his "CQRS Documents", and Udi Dahan's 2009 post "Clarified CQRS" and Martin Fowler's 2011 bliki entry spread it widely.

The key insight is that reads and writes have different needs:

| Concern | Write side | Read side |
|---|---|---|
| Purpose | Enforce business rules, keep data consistent | Answer questions quickly |
| Shape of data | Normalised, aggregate-shaped | Denormalised, screen-shaped |
| Volume | Usually low | Usually 10x to 1000x higher |
| Scaling | Hard (consistency, locking) | Easy (copies, caches, replicas) |
| Consistency | Strong, inside an aggregate | Eventual is usually fine |
| Logic | Rich domain model, validation, invariants | Almost none: fetch and map |
| Typical storage | Relational DB, event store | Relational views, document DB, search index, cache |

When one model has to serve both columns of this table, it does neither job well. CQRS lets each side be good at one thing.

### What CQRS Is Not

A lot of confusion comes from things that often appear alongside CQRS but are not part of it:

- **CQRS does not require event sourcing.** You can keep the write side as ordinary tables updated with JPA. Event sourcing is a separate pattern that combines well with CQRS.
- **CQRS does not require two databases.** Separate read tables in the same database, or even plain SQL views, are a valid form of CQRS.
- **CQRS does not require a message broker.** Projections can run in the same transaction or in the same process.
- **CQRS is not an architecture for a whole system.** It is a pattern you apply to one part of a system, usually one bounded context, where it pays off.
- **CQRS does not mean eventual consistency.** That only appears once the read model is updated asynchronously.

## The Problem in Concrete Terms

Consider an online store's ordering service with a classic single model:

```java
@Entity
@Table(name = "orders")
public class Order {
    @Id private UUID id;
    @ManyToOne(fetch = FetchType.LAZY) private Customer customer;
    @OneToMany(mappedBy = "order", cascade = CascadeType.ALL) private List<OrderLine> lines;
    @OneToOne(mappedBy = "order") private Shipment shipment;
    @OneToMany(mappedBy = "order") private List<Payment> payments;
    @Enumerated(EnumType.STRING) private OrderStatus status;
    private Instant placedAt;
    // getters and setters for everything, because the UI needs them
}
```

Here are the screens and processes that touch it:

1. **Checkout** creates an order. It must check stock, apply pricing rules and reject an empty cart.
2. **Order history** shows a customer's last 50 orders, each with item thumbnails, total and delivery status.
3. **Customer service search** finds orders by email, postcode, tracking number or partial order ID.
4. **Operations dashboard** shows orders per hour, average basket value and late shipments per carrier.
5. **Warehouse pick list** shows open orders grouped by warehouse zone.

With one model, each of these either loads full `Order` graphs (with N+1 queries, see *[The N+1 Problem in JPA and Hibernate](/blog/n-plus-one-problem-jpa-hibernate)*) or adds a custom query that joins five tables. Search needs `LIKE '%...%'` on several columns, which the relational indexes cannot serve. The dashboard's aggregates run on the same primary database as checkout, and a slow report can hold locks or saturate I/O exactly when Black Friday traffic arrives.

Meanwhile, the `Order` class collects public setters for the screens, which means any code can set `status = SHIPPED` without passing through the rules that say an order must be paid before it ships.

CQRS solves this by giving each of those reads its own model, shaped exactly like the answer it needs, and leaving the `Order` aggregate free to protect its invariants and nothing else.

## The Building Blocks

```
                      WRITE SIDE                                   READ SIDE
  ┌────────┐  command  ┌─────────────────┐  load/save  ┌────────────┐
  │ Client │ ────────► │ Command handler │ ──────────► │ Write store│
  └────────┘           └────────┬────────┘             └─────┬──────┘
      │                         │ invokes                    │ events (outbox / CDC / event store)
      │                  ┌──────▼──────┐                     ▼
      │                  │  Aggregate  │              ┌────────────┐  upsert  ┌────────────┐
      │                  │ (rules live │              │ Projector  │ ───────► │ Read store │
      │                  │    here)    │              └────────────┘          └─────┬──────┘
      │                  └─────────────┘                                           │
      │   query          ┌───────────────┐            select                        │
      └────────────────► │ Query handler │ ◄────────────────────────────────────────┘
                         └───────────────┘
```

### Commands

A **command** is a request to change the system, named in the imperative: `PlaceOrder`, `CancelOrder`, `ChangeShippingAddress`, `CapturePayment`. It carries exactly the data needed to perform one business action.

```java
public record PlaceOrder(
        UUID commandId,        // for idempotency
        UUID orderId,          // generated by the client or the API layer
        UUID customerId,
        List<OrderLineRequest> lines,
        String shippingAddressId) {}
```

Commands have three important properties:

- **They express intent.** `ChangeShippingAddress` says more than `UpdateOrder` with a JSON patch. A task-based command maps to one business operation and one set of rules. This is why CQRS pairs naturally with task-based UIs ("Cancel order" button) rather than generic edit forms ("Save" on a form with twenty fields).
- **They can be rejected.** A command is a request, not a fact. The handler may refuse it because the order was already shipped, the customer is blocked or the stock is gone.
- **They are handled exactly once, by exactly one handler.** A command has one owner. Contrast that with events, which can have any number of subscribers.

### Command Handlers

A **command handler** (often called an application service) is the entry point for one command. It loads the aggregate, calls a method on it, saves the result and makes sure the resulting events are published. It contains no business rules itself.

```java
public final class CancelOrderHandler {

    private final OrderRepository orders;

    public CancelOrderHandler(OrderRepository orders) {
        this.orders = orders;
    }

    public void handle(CancelOrder command) {
        Order order = orders.findById(command.orderId())
                .orElseThrow(() -> new OrderNotFoundException(command.orderId()));
        order.cancel(command.reason());   // the rules live in the aggregate
        orders.save(order);               // state + events saved together
    }
}
```

### The Write Model

The **write model** is the part of the system that decides whether a change is allowed. In a domain-driven design it is made of **aggregates**: clusters of objects with one root that enforces invariants. For a deeper look at aggregates, entities and value objects, see the article *[Domain-Driven Design Explained with Real-World Java Examples](/blog/domain-driven-design)*.

Because the write model no longer has to serve screens, it can shed most of its getters. An `Order` aggregate in a CQRS system typically exposes behaviour (`place`, `confirm`, `ship`, `cancel`) and the identifiers the handler needs, and very little else. It is only ever loaded by ID, so its repository needs `findById` and `save`, and nothing like `findByCustomerEmailContainingOrderByPlacedAtDesc`.

### Events

An **event** records that something happened, named in the past tense: `OrderPlaced`, `OrderCancelled`, `PaymentCaptured`. Unlike a command it cannot be rejected: it is a fact. Events are how the read side learns about changes on the write side.

```java
public record OrderPlaced(
        UUID eventId,
        UUID orderId,
        long orderVersion,      // position within this order's history
        UUID customerId,
        BigDecimal total,
        String currency,
        int itemCount,
        Instant occurredAt) {}
```

Two design points matter a great deal for projections, and we will come back to both:

- Include a **unique event ID** so consumers can detect duplicates.
- Include the **aggregate version** (or a sequence number) so consumers can detect reordering and gaps.

### Projections and Projectors

A **projection** turns a stream of events into a read model. The component that runs it is a **projector** (also called an event handler, denormaliser or read-model updater). Each projector subscribes to the events it cares about and updates its own tables.

```java
void on(OrderPlaced e) {
    jdbc.update("""
        INSERT INTO order_summary (order_id, customer_id, status, total, item_count, placed_at, version)
        VALUES (?, ?, 'PLACED', ?, ?, ?, ?)
        """, e.orderId(), e.customerId(), e.total(), e.itemCount(), e.occurredAt(), e.orderVersion());
}
```

The read model is **derived data**. If you delete it, you can rebuild it by replaying events. That one property is behind most of CQRS's power: you can add a new read model next year, change its schema, or move it to a different database without touching the write side.

### Read Models

A **read model** is data shaped for one consumer. A good rule of thumb is **one read model per screen or per query family**. The order history page gets an `order_summary` table with exactly the columns it shows. Customer service search gets an Elasticsearch index with the fields it searches. The dashboard gets a table of hourly counters.

Read models are deliberately denormalised. If the order history page shows the customer's name, the name is copied into the read model, and a projector updates it when a `CustomerRenamed` event arrives. Duplication that would be a smell in the write model is the whole point on the read side.

### Queries and Query Handlers

A **query** asks a question and changes nothing: `GetOrderSummary`, `SearchOrders`, `GetHourlyRevenue`. A **query handler** answers it, usually with a single `SELECT` straight into a DTO. No aggregates, no domain logic, no ORM graph.

```java
public List<OrderSummaryView> recentOrders(UUID customerId, int limit) {
    return jdbc.query("""
        SELECT order_id, status, total, item_count, placed_at, tracking_number
        FROM order_summary
        WHERE customer_id = ?
        ORDER BY placed_at DESC
        LIMIT ?
        """, ORDER_SUMMARY_MAPPER, customerId, limit);
}
```

### Building Blocks at a Glance

| Building block | Purpose | Named as | Cardinality | Can fail? |
|---|---|---|---|---|
| Command | Request a change | Imperative: `PlaceOrder` | One handler | Yes, can be rejected |
| Command handler | Orchestrate one use case | `PlaceOrderHandler` | One per command | Yes |
| Aggregate | Enforce invariants | Noun: `Order` | Loaded by ID | Throws on rule violations |
| Event | Record a fact | Past tense: `OrderPlaced` | Any number of subscribers | No, it already happened |
| Projector | Update a read model from events | `OrderSummaryProjector` | One per read model | Must retry, never reject |
| Read model | Data shaped for a consumer | `order_summary` | Many | Can be rebuilt |
| Query | Ask a question | `GetOrderSummary` | One handler | Only "not found" |

## The Levels of CQRS

CQRS is not all or nothing. It is a spectrum, and the right point on it depends on how much the read and write needs differ. Moving right adds power and cost.

### Level 1: Separate Code Paths, Same Tables

Commands go through aggregates and repositories. Queries skip the domain model entirely and use plain SQL (or JPA projections) against the same tables.

```java
// Write side: rich aggregate via JPA
orderRepository.save(order);

// Read side: straight SQL into a DTO, same tables
jdbc.query("SELECT o.id, o.status, c.name FROM orders o JOIN customers c ON ...", mapper);
```

- **Consistency:** immediate, because there is only one copy of the data.
- **Cost:** almost nothing. Many teams already do this without calling it CQRS.
- **Gives you:** a clean write model with no getters for screens, fast read queries with no ORM overhead.
- **Does not give you:** independent scaling or read-optimised storage.

### Level 2: Separate Read Tables, Updated in the Same Transaction

The write side updates its tables and the read tables (or a materialised view) in one database transaction. This can be done in the command handler, in a synchronous in-process event handler, or with database features such as materialised views or triggers.

- **Consistency:** immediate. The read model is never stale.
- **Cost:** each write does more work, and all projections must succeed for the command to succeed. A bug in the dashboard projection now breaks checkout.
- **Gives you:** denormalised, screen-shaped tables with simple, fast queries.

### Level 3: Separate Read Store, Updated Asynchronously

The write side commits its state plus events. Projectors consume those events (via an outbox relay, CDC or a broker) and update read stores that may be different databases entirely: PostgreSQL for the write side, Elasticsearch for search, Redis for a hot leaderboard, ClickHouse for analytics.

- **Consistency:** eventual. A read immediately after a write may not see it yet.
- **Cost:** a messaging pipeline to run and monitor, idempotent projectors, replay tooling and UI strategies for staleness.
- **Gives you:** independent scaling, the best storage for each query, failure isolation (a broken projector does not block writes) and the ability to add read models later.

### Level 4: CQRS with Event Sourcing

The write side does not store current state at all. It stores the sequence of events for each aggregate, and rebuilds the aggregate by replaying them. The event store is both the write model and the source of the event stream for projections.

- **Consistency:** eventual for reads.
- **Cost:** the highest. Event schema evolution, snapshots, a different mental model and tooling.
- **Gives you:** a complete, trustworthy history, temporal queries ("what did this order look like last Tuesday?"), and the ability to build any read model from the full history.

### Comparing the Levels

| | Level 1 | Level 2 | Level 3 | Level 4 |
|---|---|---|---|---|
| Separate read model | Code only | Tables | Store | Store |
| Read consistency | Immediate | Immediate | Eventual | Eventual |
| Polyglot read stores | No | No | Yes | Yes |
| Write and read scale independently | No | No | Yes | Yes |
| Rebuild read models from history | No | Only if events kept | Only if events kept | Yes, always |
| Full audit history | No | No | Partial | Yes |
| Operational complexity | Very low | Low | Medium to high | High |

Most systems that benefit from CQRS are well served by level 1 or 2 in most places, with level 3 for the handful of read models that need a different store or have heavy load. Level 4 is for domains where history is itself valuable.

## A Complete CQRS Example in Plain Java

Frameworks hide the moving parts. The program below has none: commands, an aggregate, events, a queue standing in for the outbox, a projector, two read models and a query handler, all in one file. The projector is drained by hand so you can see the read model lag behind the write model, which is exactly what happens with an asynchronous projection.

```java
import java.math.BigDecimal;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.NoSuchElementException;
import java.util.Optional;
import java.util.Queue;

public class OrderCqrsDemo {

    // ----- Commands: requests to change state, named in the imperative -----
    sealed interface Command permits PlaceOrder, ShipOrder {}
    record PlaceOrder(String orderId, String customerId, List<OrderLine> lines) implements Command {}
    record ShipOrder(String orderId, String trackingNumber) implements Command {}
    record OrderLine(String sku, int quantity, BigDecimal unitPrice) {}

    // ----- Events: facts that already happened, named in the past tense -----
    sealed interface OrderEvent permits OrderPlaced, OrderShipped {
        String orderId();
    }
    record OrderPlaced(String orderId, String customerId, BigDecimal total, int itemCount)
            implements OrderEvent {}
    record OrderShipped(String orderId, String trackingNumber) implements OrderEvent {}

    // ----- Write model: the aggregate enforces the business rules -----
    static final class Order {
        enum Status { PLACED, SHIPPED }

        private final String id;
        private Status status = Status.PLACED;
        private final List<OrderEvent> pendingEvents = new ArrayList<>();

        private Order(String id) {
            this.id = id;
        }

        static Order place(PlaceOrder cmd) {
            if (cmd.lines().isEmpty()) {
                throw new IllegalArgumentException("An order needs at least one line");
            }
            BigDecimal total = cmd.lines().stream()
                    .map(line -> line.unitPrice().multiply(BigDecimal.valueOf(line.quantity())))
                    .reduce(BigDecimal.ZERO, BigDecimal::add);
            int itemCount = cmd.lines().stream().mapToInt(OrderLine::quantity).sum();

            Order order = new Order(cmd.orderId());
            order.pendingEvents.add(new OrderPlaced(cmd.orderId(), cmd.customerId(), total, itemCount));
            return order;
        }

        void ship(String trackingNumber) {
            if (status != Status.PLACED) {
                throw new IllegalStateException("Order " + id + " is already " + status);
            }
            status = Status.SHIPPED;
            pendingEvents.add(new OrderShipped(id, trackingNumber));
        }

        List<OrderEvent> pullEvents() {
            List<OrderEvent> events = List.copyOf(pendingEvents);
            pendingEvents.clear();
            return events;
        }
    }

    // ----- Command handler: load, call the aggregate, save, publish -----
    static final class OrderCommandHandler {
        private final Map<String, Order> writeStore = new HashMap<>();
        private final Queue<OrderEvent> outbox;

        OrderCommandHandler(Queue<OrderEvent> outbox) {
            this.outbox = outbox;
        }

        void handle(Command command) {
            switch (command) {
                case PlaceOrder cmd -> {
                    if (writeStore.containsKey(cmd.orderId())) {
                        throw new IllegalStateException("Order " + cmd.orderId() + " already exists");
                    }
                    Order order = Order.place(cmd);
                    writeStore.put(cmd.orderId(), order);
                    outbox.addAll(order.pullEvents());   // in real life: same DB transaction
                }
                case ShipOrder cmd -> {
                    Order order = writeStore.get(cmd.orderId());
                    if (order == null) {
                        throw new NoSuchElementException("No order " + cmd.orderId());
                    }
                    order.ship(cmd.trackingNumber());
                    outbox.addAll(order.pullEvents());
                }
            }
        }
    }

    // ----- Read models: denormalised, shaped for the screens that use them -----
    record OrderSummaryView(String orderId, String customerId, String status,
                            BigDecimal total, int itemCount, String trackingNumber) {}
    record CustomerStatsView(String customerId, int orderCount, BigDecimal lifetimeSpend) {}

    static final class ReadStore {
        final Map<String, OrderSummaryView> orderSummaries = new HashMap<>();
        final Map<String, CustomerStatsView> customerStats = new HashMap<>();
    }

    // ----- Projector: turns events into read-model updates -----
    static final class OrderProjector {
        private final Queue<OrderEvent> outbox;
        private final ReadStore readStore;

        OrderProjector(Queue<OrderEvent> outbox, ReadStore readStore) {
            this.outbox = outbox;
            this.readStore = readStore;
        }

        int drain() {
            int applied = 0;
            OrderEvent event;
            while ((event = outbox.poll()) != null) {
                apply(event);
                applied++;
            }
            return applied;
        }

        private void apply(OrderEvent event) {
            switch (event) {
                case OrderPlaced e -> {
                    readStore.orderSummaries.put(e.orderId(), new OrderSummaryView(
                            e.orderId(), e.customerId(), "PLACED", e.total(), e.itemCount(), null));
                    readStore.customerStats.merge(e.customerId(),
                            new CustomerStatsView(e.customerId(), 1, e.total()),
                            (old, added) -> new CustomerStatsView(old.customerId(),
                                    old.orderCount() + 1,
                                    old.lifetimeSpend().add(added.lifetimeSpend())));
                }
                case OrderShipped e -> readStore.orderSummaries.computeIfPresent(e.orderId(),
                        (id, v) -> new OrderSummaryView(v.orderId(), v.customerId(), "SHIPPED",
                                v.total(), v.itemCount(), e.trackingNumber()));
            }
        }
    }

    // ----- Query handler: reads only from the read store, no domain logic -----
    static final class OrderQueries {
        private final ReadStore readStore;

        OrderQueries(ReadStore readStore) {
            this.readStore = readStore;
        }

        Optional<OrderSummaryView> findOrder(String orderId) {
            return Optional.ofNullable(readStore.orderSummaries.get(orderId));
        }

        CustomerStatsView customerStats(String customerId) {
            return readStore.customerStats.getOrDefault(customerId,
                    new CustomerStatsView(customerId, 0, BigDecimal.ZERO));
        }
    }

    public static void main(String[] args) {
        Queue<OrderEvent> outbox = new ArrayDeque<>();
        ReadStore readStore = new ReadStore();
        OrderCommandHandler commands = new OrderCommandHandler(outbox);
        OrderProjector projector = new OrderProjector(outbox, readStore);
        OrderQueries queries = new OrderQueries(readStore);

        commands.handle(new PlaceOrder("ord-1", "cust-42", List.of(
                new OrderLine("BOOK-DDD", 2, new BigDecimal("15.00")),
                new OrderLine("PEN-BLUE", 1, new BigDecimal("4.50")))));

        // The write succeeded, but the projector has not run yet
        System.out.println("Before projection: " + queries.findOrder("ord-1"));

        System.out.println("Events projected: " + projector.drain());
        System.out.println("After projection:  " + queries.findOrder("ord-1").orElseThrow());

        commands.handle(new ShipOrder("ord-1", "TRK-9001"));
        commands.handle(new PlaceOrder("ord-2", "cust-42", List.of(
                new OrderLine("MUG-CQRS", 3, new BigDecimal("8.00")))));
        projector.drain();

        System.out.println("Shipped:           " + queries.findOrder("ord-1").orElseThrow());
        System.out.println("Customer stats:    " + queries.customerStats("cust-42"));

        try {
            commands.handle(new ShipOrder("ord-1", "TRK-9002"));
        } catch (IllegalStateException e) {
            System.out.println("Command rejected:  " + e.getMessage());
        }
    }
}
```

Output:

```
Before projection: Optional.empty
Events projected: 1
After projection:  OrderSummaryView[orderId=ord-1, customerId=cust-42, status=PLACED, total=34.50, itemCount=3, trackingNumber=null]
Shipped:           OrderSummaryView[orderId=ord-1, customerId=cust-42, status=SHIPPED, total=34.50, itemCount=3, trackingNumber=TRK-9001]
Customer stats:    CustomerStatsView[customerId=cust-42, orderCount=2, lifetimeSpend=58.50]
Command rejected:  Order ord-1 is already SHIPPED
```

A few things to notice:

- The `Order` aggregate has **no getters**. Nothing on the read side needs it to.
- The first query returns `Optional.empty` even though the order exists. That is eventual consistency in its simplest form, and any UI built on an asynchronous read model must deal with it.
- `CustomerStatsView` is a second read model built from the **same events**. Adding a third (say, best-selling SKUs) would mean a new projector, with no change to the aggregate or the command handler.
- The rejected command throws on the write side. Projectors never reject events: by the time an event exists, the decision has been made.

The rest of this article turns each of these in-memory pieces into something that survives crashes, retries and production traffic.

## Commands in Depth

### Validation: Where Does Each Check Go?

Not every check belongs in the aggregate. A useful split:

| Kind of check | Example | Where it goes |
|---|---|---|
| Shape and format | Quantity is a positive integer, email is well-formed | API layer or the command's constructor |
| Authorisation | Only the order's customer or an agent may cancel it | Command handler (or a decorator around it) |
| Business invariant | An order can't ship before it's paid | Aggregate |
| Cross-aggregate rule using a read model | "Coupon not already used" checked against a lookup table | Command handler, with care (see below) |
| Uniqueness across aggregates | Unique username | Database constraint or a dedicated aggregate |

Validating a command against a **read model** is tempting and sometimes acceptable, but remember that the read model may be stale. Checking "is this coupon already used?" against an asynchronously updated table lets two simultaneous orders both pass. If the rule must hold strictly, enforce it on the write side: a unique constraint, or an aggregate (such as `Coupon`) that owns the rule.

### Should a Command Return Anything?

Strict CQS says commands return nothing. In practice, a command handler commonly returns:

- **Nothing**, with success signalled by the absence of an exception or an HTTP `204 No Content`.
- **The ID of the created aggregate**, if the server generates it. Better still, let the client generate a UUID and put it in the command, so the command is idempotent and the client already knows the ID.
- **A version or position**, so the client can wait for the read model to catch up (see "Read Your Own Writes" below).
- **An acknowledgement** with `202 Accepted` and a `Location` header, when the command is queued and processed asynchronously.

What a command should **not** return is the read model. If `POST /orders` returns the full order summary built from the write model, you have recreated the coupling CQRS was meant to remove, and you now have two code paths that produce "the order summary".

### Idempotent Commands

Networks fail after the server has done the work but before the client gets the response, so clients retry. A retried `PlaceOrder` must not create two orders. Common approaches:

1. **Client-generated aggregate IDs.** `PlaceOrder` carries `orderId`. A second attempt finds the order already exists and returns success (or a "duplicate" signal) without creating another.
2. **Idempotency keys.** The client sends an `Idempotency-Key` header. The server stores the key with the result in the same transaction as the command and returns the stored result for any repeat.
3. **Natural idempotency.** Some commands are idempotent by design: `ChangeShippingAddress(orderId, addressId)` applied twice gives the same result.

```sql
CREATE TABLE processed_commands (
    command_id   UUID PRIMARY KEY,
    processed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    result       JSONB
);
-- Inserted in the same transaction as the aggregate change.
-- A duplicate command hits the primary key and the handler returns the stored result.
```

### Synchronous and Asynchronous Command Handling

Most commands are handled **synchronously**: the HTTP request blocks until the aggregate is saved, and the client gets a definite success or failure. This is simpler and usually right.

Commands can also be put on a queue and handled **asynchronously**, returning `202 Accepted` immediately. That helps when work is slow or bursts are large (bulk imports, ticket sales at the moment a concert goes on sale), but it means failures happen after the client has moved on. The client must poll a status endpoint or receive a notification, and the UI must be designed for "your order is being processed". Do not make commands asynchronous by default just because the read side is.

## The Write Model in Depth

### Keep Aggregates Small and Behavioural

Once screens stop reading from aggregates, you can design them purely around consistency. An aggregate should contain exactly the data needed to enforce its invariants, and no more. The `Order` aggregate needs line items, status and totals to enforce "can't cancel after shipping" and "can't exceed the credit limit". It does not need product images, the customer's display name or the carrier's tracking URL. Those are read-model concerns.

This often shrinks aggregates dramatically, and smaller aggregates mean fewer lock conflicts and faster loads.

### Optimistic Concurrency

Two requests can load the same aggregate, both make a change, and both save. Without protection the second save silently overwrites the first. The standard defence is a **version number**: every save checks that the version in the database is still the one that was loaded, and increments it.

```sql
UPDATE orders
SET status = 'CANCELLED', version = version + 1
WHERE id = ? AND version = ?;
-- 0 rows updated means someone else changed the order first: reload and retry, or report a conflict.
```

JPA does this for you with a `@Version` field, throwing `OptimisticLockException` (or Spring's `ObjectOptimisticLockingFailureException`) on conflict. The same version number is useful to the read side: put it in every event, and projectors can use it to detect duplicates and reordering.

### One Aggregate per Transaction

A command should change **one aggregate** per transaction. If placing an order must also reserve stock, the `Order` aggregate emits `OrderPlaced`, and the inventory side reacts to it in its own transaction, possibly emitting `StockReserved` or `StockReservationFailed`. Multi-step business processes that span aggregates or services are coordinated by **sagas** or process managers. This is the same rule DDD gives, and it is what makes it possible to split the write side into services later.

## Getting Events Out Reliably

The step that most often goes wrong in a CQRS implementation is the gap between "the write model committed" and "the event was published". Get it wrong, and read models drift away from the truth with no error anywhere.

### The Dual-Write Problem

The naive version writes to the database and then publishes to a broker:

```java
@Transactional
public void handle(PlaceOrder cmd) {
    Order order = Order.place(cmd);
    orderRepository.save(order);
    kafkaTemplate.send("orders.events", order.id().toString(), new OrderPlaced(/* ... */)); // DON'T
}
```

Every ordering of these two writes is broken:

| What happens | Result |
|---|---|
| DB commits, app crashes before `send` | Order exists, event lost forever. Read model never shows it. |
| `send` succeeds, DB transaction rolls back | Read model shows an order that does not exist. |
| `send` inside the transaction, broker slow | Transaction holds locks while waiting on the network. |
| `send` times out but actually succeeded | Retry publishes a duplicate. |

There is no distributed transaction between PostgreSQL and Kafka in normal use, and two-phase commit (XA) across a database and a broker is rarely available or worth its cost. The fix is to make **one** write.

### The Transactional Outbox

Write the event into an `outbox` table **in the same database transaction** as the aggregate. Either both commit or neither does. A separate relay process then reads the outbox and publishes to the broker.

```sql
CREATE TABLE outbox (
    id              BIGSERIAL PRIMARY KEY,           -- publish order
    event_id        UUID        NOT NULL UNIQUE,
    aggregate_type  TEXT        NOT NULL,            -- 'Order'
    aggregate_id    TEXT        NOT NULL,            -- used as the Kafka message key
    aggregate_version BIGINT    NOT NULL,
    event_type      TEXT        NOT NULL,            -- 'OrderPlaced'
    payload         JSONB       NOT NULL,
    occurred_at     TIMESTAMPTZ NOT NULL,
    published_at    TIMESTAMPTZ                      -- NULL until relayed
);

CREATE INDEX outbox_unpublished ON outbox (id) WHERE published_at IS NULL;
```

A polling relay is easy to write. `FOR UPDATE SKIP LOCKED` lets several relay instances share the work without picking up the same rows:

```sql
SELECT id, event_id, aggregate_id, event_type, payload
FROM outbox
WHERE published_at IS NULL
ORDER BY id
LIMIT 100
FOR UPDATE SKIP LOCKED;
```

The relay publishes each row, waits for the broker's acknowledgement, then sets `published_at`. If it crashes after publishing but before marking the row, it publishes the row again on restart. **The outbox gives at-least-once delivery, never exactly-once**, which is why projectors must be idempotent.

One caveat with `SKIP LOCKED` and multiple relays: two instances can publish events for the same aggregate in parallel and out of order. If per-aggregate order matters (it usually does), either run a single relay, or partition the work by aggregate ID so all events for one order go through one relay instance. Old published rows should be deleted on a schedule so the table stays small.

### Change Data Capture

Instead of polling, a **change data capture** (CDC) tool reads the database's own replication log (the PostgreSQL WAL, the MySQL binlog) and streams changes to the broker. Debezium is the common choice, and it ships an **outbox event router** that turns inserts into the outbox table into properly keyed Kafka messages.

| | Polling relay | CDC (e.g. Debezium) |
|---|---|---|
| Latency | Poll interval (often 100 ms to 1 s) | Low, close to commit time |
| Load on DB | Repeated queries | Reads the replication log |
| Ordering | Up to you | Follows commit order |
| Infrastructure | None beyond the app | Kafka Connect, connector config, replication slots |
| Failure modes | Simple to reason about | Replication slot growth if the connector stops |

Start with polling. Move to CDC when latency or database load becomes a real problem. Either way, the outbox table is the contract.

### Event Sourcing Avoids the Problem

With event sourcing (level 4), the events **are** the write. Projectors read from the event store directly, or from a subscription it provides, so there is no second write to lose. This is one of the strongest practical arguments for combining the two patterns.

### Ordering and Partitioning

Projectors usually need events **for the same aggregate** in order: `OrderShipped` before `OrderPlaced` makes no sense. They rarely need a global order across aggregates. Brokers support this directly: in Kafka, use the aggregate ID as the message key, so all events for one order land on one partition and are consumed in order. The article *[Apache Kafka Explained](/blog/how-apache-kafka-works)* covers partitions and keys in detail.

Do not rely on ordering alone, though. Retries, relay restarts and rebalances can still deliver duplicates and, in some setups, reorder events. Build projectors that check versions.

## Projections in Depth

A projector has an unusual job description. It cannot reject anything, it will see duplicates, it may see events out of order, and it must be possible to run it again from the beginning. Four properties follow.

### 1. Idempotency

Applying the same event twice must leave the read model as if it had been applied once. Ways to get there:

- **Version check.** Store the last applied aggregate version in the read model row, and ignore any event whose version is not newer. This is cheap and also catches reordering.
- **Processed-event table.** Record each `event_id` in the same transaction as the read-model update, and skip events already recorded.
- **Naturally idempotent updates.** `SET status = 'SHIPPED'` is idempotent. `SET order_count = order_count + 1` is not, so counters need one of the two techniques above.

In PostgreSQL, the version check fits into a single upsert:

```sql
INSERT INTO order_summary (order_id, customer_id, status, total, item_count, placed_at, version)
VALUES (:orderId, :customerId, 'PLACED', :total, :itemCount, :placedAt, :version)
ON CONFLICT (order_id) DO UPDATE
SET status     = EXCLUDED.status,
    total      = EXCLUDED.total,
    item_count = EXCLUDED.item_count,
    version    = EXCLUDED.version
WHERE order_summary.version < EXCLUDED.version;
```

The `WHERE` clause on `DO UPDATE` turns a stale or duplicate event into a no-op.

### 2. Ordering and Gaps

If version 4 arrives before version 3, the projector has three options:

1. **Ignore old events** (the version check above). Fine when each event carries the full new state of what it changes, since version 4 supersedes 3.
2. **Park and wait.** Hold version 4 until version 3 arrives, then apply both. Needed when events are deltas ("item added") that must all be applied.
3. **Fail and retry.** Throw, let the broker redeliver later, and hope version 3 has arrived by then. Simple, but can stall a partition.

The program below shows options 1 and 2 together: duplicates are skipped, an early event is parked, and the parked event is applied as soon as the gap is filled. It then rebuilds the read model from scratch to show the result is the same.

```java
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

public class IdempotentProjectionDemo {

    record OrderEvent(String eventId, String orderId, long version, String type, String newStatus) {}

    record OrderStatusView(String orderId, String status, long version) {}

    static final class OrderStatusProjector {
        private final Map<String, OrderStatusView> views = new HashMap<>();
        private final Map<String, TreeMap<Long, OrderEvent>> parked = new HashMap<>();
        private final boolean verbose;

        OrderStatusProjector(boolean verbose) {
            this.verbose = verbose;
        }

        void on(OrderEvent event) {
            long current = currentVersion(event.orderId());

            if (event.version() <= current) {
                log("skip   %s v%d %s (already at v%d)",
                        event.orderId(), event.version(), event.type(), current);
                return;
            }
            if (event.version() > current + 1) {
                parked.computeIfAbsent(event.orderId(), id -> new TreeMap<>())
                        .put(event.version(), event);
                log("park   %s v%d %s (waiting for v%d)",
                        event.orderId(), event.version(), event.type(), current + 1);
                return;
            }

            apply(event);

            // The gap may now be filled: apply parked events that are next in line
            TreeMap<Long, OrderEvent> waiting = parked.get(event.orderId());
            while (waiting != null && waiting.containsKey(currentVersion(event.orderId()) + 1)) {
                apply(waiting.remove(currentVersion(event.orderId()) + 1));
            }
        }

        private void apply(OrderEvent event) {
            views.put(event.orderId(),
                    new OrderStatusView(event.orderId(), event.newStatus(), event.version()));
            log("apply  %s v%d %s -> %s",
                    event.orderId(), event.version(), event.type(), event.newStatus());
        }

        private long currentVersion(String orderId) {
            OrderStatusView view = views.get(orderId);
            return view == null ? 0 : view.version();
        }

        Map<String, OrderStatusView> views() {
            return views;
        }

        private void log(String format, Object... args) {
            if (verbose) {
                System.out.println(String.format(format, args));
            }
        }
    }

    public static void main(String[] args) {
        OrderEvent placed    = new OrderEvent("e-1", "ord-7", 1, "OrderPlaced", "PLACED");
        OrderEvent confirmed = new OrderEvent("e-2", "ord-7", 2, "OrderConfirmed", "CONFIRMED");
        OrderEvent shipped   = new OrderEvent("e-3", "ord-7", 3, "OrderShipped", "SHIPPED");
        OrderEvent delivered = new OrderEvent("e-4", "ord-7", 4, "OrderDelivered", "DELIVERED");

        // What the broker actually delivered: a reordering and a duplicate
        List<OrderEvent> deliveredByBroker = List.of(placed, confirmed, delivered, confirmed, shipped);

        OrderStatusProjector live = new OrderStatusProjector(true);
        deliveredByBroker.forEach(live::on);
        System.out.println("Live view:    " + live.views().get("ord-7"));

        // Rebuild from the event log, in order, into an empty read model
        List<OrderEvent> eventLog = new ArrayList<>(List.of(placed, confirmed, shipped, delivered));
        OrderStatusProjector rebuilt = new OrderStatusProjector(false);
        eventLog.forEach(rebuilt::on);
        System.out.println("Rebuilt view: " + rebuilt.views().get("ord-7"));
        System.out.println("Same result:  " + live.views().equals(rebuilt.views()));
    }
}
```

Output:

```
apply  ord-7 v1 OrderPlaced -> PLACED
apply  ord-7 v2 OrderConfirmed -> CONFIRMED
park   ord-7 v4 OrderDelivered (waiting for v3)
skip   ord-7 v2 OrderConfirmed (already at v2)
apply  ord-7 v3 OrderShipped -> SHIPPED
apply  ord-7 v4 OrderDelivered -> DELIVERED
Live view:    OrderStatusView[orderId=ord-7, status=DELIVERED, version=4]
Rebuilt view: OrderStatusView[orderId=ord-7, status=DELIVERED, version=4]
Same result:  true
```

In production, the parked events and the read-model update must be stored durably (in the read database), and a parked event that waits too long should raise an alert: a missing version usually means a bug in the publisher.

### 3. Store the Checkpoint with the Data

A projector that reads a stream (an event store, or a Kafka partition) must remember how far it got. Store that **checkpoint in the same transaction as the read-model update**. If you update the read model and then commit the Kafka offset separately, a crash between them replays some events, which is fine only if the projector is idempotent. If you commit the offset first and then crash before the update, events are skipped, which is never fine.

```sql
CREATE TABLE projection_checkpoint (
    projection_name TEXT PRIMARY KEY,     -- 'order_summary_v3'
    position        BIGINT NOT NULL,      -- global position or offset
    updated_at      TIMESTAMPTZ NOT NULL
);
```

When the read store is a different system from the one holding the checkpoint (for example Elasticsearch), you cannot share a transaction. Then idempotency is your only protection, and the version-check approach is the practical choice.

### 4. Rebuildability

Read models are disposable. You will rebuild them when you fix a projector bug, change the schema, add a new read model or move to a new database. A good rebuild process:

1. Create the new read model under a **new name**: `order_summary_v4` alongside `order_summary_v3`.
2. Run the new projector from position zero, writing into `v4`, while the old one keeps serving traffic.
3. When `v4` has caught up to the live position, switch queries to it (a feature flag, a view swap or a config change).
4. Keep `v3` for a while in case you need to switch back, then drop it.

This **blue-green projection** approach means rebuilds never cause downtime. It requires that you **keep the events**: either an event store, or a Kafka topic with long or infinite retention, or a compacted copy of the outbox in an archive table. If the events are gone after seven days, your read models cannot be rebuilt beyond that, which is a decision to make deliberately.

Rebuild time grows with history. Replaying a hundred million events at a few thousand per second takes hours. Batch the writes during replay, disable non-essential indexes and re-create them at the end, and measure rebuild time before you need it in an incident.

### Projection Failure Handling

A projector that throws on one bad event can block every event behind it on the same partition. Options:

- **Retry with backoff** for transient errors (database unavailable).
- **Dead-letter** events that fail repeatedly, alert on them, and continue. This keeps the projection moving but leaves that one aggregate stale until someone fixes and replays it.
- **Stop the projection** when correctness matters more than freshness, for example a ledger read model where skipping one event makes every balance after it wrong.

Choose per projection. A search index can tolerate a dead-lettered event. An account balance cannot.

## Designing Read Models

### One Read Model per Use Case

Design each read model backwards from the screen or API that uses it. Write down the query you want to run, then design the table so the query is a single indexed lookup with no joins.

| Consumer | Query | Read model | Store |
|---|---|---|---|
| Order history page | Last 50 orders for a customer | `order_summary` keyed by `(customer_id, placed_at)` | PostgreSQL |
| Order detail page | Everything about one order | `order_detail` document with lines, shipments, payments embedded | PostgreSQL JSONB or MongoDB |
| Customer service search | Free text on email, name, postcode, tracking number | `orders` index | Elasticsearch / OpenSearch |
| Ops dashboard | Orders and revenue per hour per region | `hourly_sales` counters | PostgreSQL, ClickHouse |
| "Bestsellers" widget | Top 10 SKUs this week | Sorted set per week | Redis |
| Warehouse pick list | Open orders by zone | `pick_list` rows per zone | PostgreSQL |

Each read model is owned by its consumer and can change when that consumer changes, without negotiation with anyone else.

### Copy Data from Other Contexts

Read models often need data the ordering service does not own, such as product names and images from the catalogue. Rather than calling the catalogue service at query time (which couples availability and adds latency), the projector subscribes to `ProductRenamed` and `ProductImageChanged` events and keeps a local copy. Queries then run against one local table.

In a microservice system, this is how CQRS replaces **API composition**: instead of the order history endpoint calling four services and joining in memory, a read model is pre-joined by projectors listening to all four services' events.

### Read Models Are Not Caches

Read models and caches look similar, since both are fast, derived copies of data, but they behave differently:

| | Cache | Read model |
|---|---|---|
| How it is filled | On demand, on a miss | Ahead of time, from events |
| Completeness | Partial | Complete for its purpose |
| Miss behaviour | Fall back to the source | No fallback: the read model is the source for reads |
| Invalidation | TTL or explicit eviction | Updated by events |
| Shape | Usually same as the source | Designed for the query |

You can still put a cache in front of a read model. See *[Caching Explained - Types of Cache, Caching Strategies, and When to Use Each](/blog/caching-types-and-techniques)* for those patterns.

### Query Handlers Stay Thin

A query handler should read and map, nothing else. If you find business logic creeping into queries ("show the order as late if the promised date passed and it isn't shipped"), compute it in the projector and store it as a column, or compute it at query time with a pure function that has no access to the write model. Do not load aggregates to answer queries: that reintroduces exactly the coupling CQRS removes.

## Living with Eventual Consistency

Once projections are asynchronous, a user can place an order, get redirected to their order list and not see it. This is the most visible cost of CQRS, and it needs a deliberate answer for each screen.

### How Stale Is Stale?

In a healthy system with an outbox relay polling every 100 ms and a projector keeping up, lag is typically well under a second. Lag only becomes visible when the user immediately reads what they just wrote. For other users' changes, a second of delay is almost never noticed. So the problem is narrower than it first appears: it is mostly about **read-your-own-writes**.

### Strategies

| Strategy | How it works | Good for |
|---|---|---|
| Optimistic UI | The client shows the change immediately from what it sent, then reconciles | Lists, toggles, comments |
| Return what you know | The command response includes the data the client already has (ID, status) and the UI uses it | "Order placed" confirmation page |
| Wait for the position | The command returns a version or position; the query waits until the read model reaches it, with a timeout | Redirect-after-post to a detail page |
| Read from the write side for the author | For a short time after a write, serve that user's queries from the write model | Small systems, few such screens |
| Synchronous projection for this read model | Update one critical read model in the command's transaction (level 2), others async | One or two screens that must never be stale |
| Tell the user | "Your order is being processed" with polling or a push notification | Slow, asynchronous commands |

### Read Your Own Writes, Demonstrated

The program below uses the "wait for the position" strategy. Commands return the global position of the event they produced. The read model records the last position it has applied, and `awaitPosition` blocks until it reaches a given position or a timeout expires. A semaphore controls the projector thread so that the output is deterministic.

```java
import java.time.Duration;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;

public class ReadYourWritesDemo {

    record OrderPlaced(long position, String orderId, String customerId) {}

    static final class OrderReadModel {
        private final Map<String, String> statusByOrder = new ConcurrentHashMap<>();
        private long appliedPosition;   // guarded by this

        synchronized void apply(OrderPlaced event) {
            statusByOrder.put(event.orderId(), "PLACED");
            appliedPosition = event.position();
            notifyAll();
        }

        Optional<String> status(String orderId) {
            return Optional.ofNullable(statusByOrder.get(orderId));
        }

        synchronized boolean awaitPosition(long target, Duration timeout) throws InterruptedException {
            long deadline = System.nanoTime() + timeout.toNanos();
            while (appliedPosition < target) {
                long remaining = deadline - System.nanoTime();
                if (remaining <= 0) {
                    return false;
                }
                TimeUnit.NANOSECONDS.timedWait(this, remaining);
            }
            return true;
        }
    }

    public static void main(String[] args) throws InterruptedException {
        BlockingQueue<OrderPlaced> eventStream = new LinkedBlockingQueue<>();
        OrderReadModel readModel = new OrderReadModel();
        AtomicLong nextPosition = new AtomicLong();
        Semaphore projectorPermits = new Semaphore(0);   // lets main() control projection lag

        ExecutorService projector = Executors.newSingleThreadExecutor();
        projector.submit(() -> {
            try {
                while (true) {
                    OrderPlaced event = eventStream.take();
                    projectorPermits.acquire();          // simulate a lagging projector
                    readModel.apply(event);
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        });

        // Command side: commit the write, return the event's position to the caller
        long position = nextPosition.incrementAndGet();
        eventStream.add(new OrderPlaced(position, "ord-100", "cust-42"));
        System.out.println("Command accepted at position " + position);

        // Naive read straight after the write
        System.out.println("Immediate read: " + readModel.status("ord-100"));

        // Read-your-writes: let the projector catch up, wait for the position, then read
        projectorPermits.release();
        boolean caughtUp = readModel.awaitPosition(position, Duration.ofSeconds(2));
        System.out.println("Caught up: " + caughtUp + ", read: " + readModel.status("ord-100"));

        // A projector that stays behind: give up after a short timeout
        long secondPosition = nextPosition.incrementAndGet();
        eventStream.add(new OrderPlaced(secondPosition, "ord-101", "cust-42"));
        boolean caughtUpAgain = readModel.awaitPosition(secondPosition, Duration.ofMillis(200));
        System.out.println("Caught up within 200 ms: " + caughtUpAgain
                + " -> respond 202 Accepted and let the client poll");

        projectorPermits.release();
        readModel.awaitPosition(secondPosition, Duration.ofSeconds(2));
        System.out.println("Eventually: " + readModel.status("ord-101"));
        projector.shutdownNow();
    }
}
```

Output:

```
Command accepted at position 1
Immediate read: Optional.empty
Caught up: true, read: Optional[PLACED]
Caught up within 200 ms: false -> respond 202 Accepted and let the client poll
Eventually: Optional[PLACED]
```

Over HTTP the same idea looks like this: `POST /orders` returns `201 Created` with a header such as `X-Read-Position: 1`. The client sends it back on `GET /orders/ord-100`, and the query endpoint waits briefly for that position before answering. With several projector instances or partitions, "position" becomes a per-partition offset or the aggregate version, and the wait checks the specific read model row instead of a global counter.

### Eventual Consistency Is a Business Question

Ask domain experts what staleness is acceptable for each screen. The answer is often more relaxed than developers expect: warehouses ran on overnight batch updates for decades. Where the business really needs a value to be exact at the moment of a decision (available credit when approving a loan), that decision belongs on the write side, inside an aggregate, not on a read model.

## CQRS with Event Sourcing

### How Event Sourcing Works

In a state-based system, the database holds the current state and events are a by-product. In an event-sourced system, the **events are the state**. Each aggregate is a stream of events in an event store, and loading the aggregate means replaying them.

```
Stream "order-ord-55"
  v1  OrderCreated   { customerId: "cust-42" }
  v2  ItemAdded      { sku: "BOOK-DDD", quantity: 1 }
  v3  ItemAdded      { sku: "MUG-CQRS", quantity: 2 }
  v4  ItemAdded      { sku: "PEN-BLUE", quantity: 1 }
  v5  OrderSubmitted { }
```

Appending to a stream takes an **expected version**. If another writer appended first, the append fails with a concurrency conflict, and the handler reloads and retries. This is optimistic concurrency built into the storage model.

### Why They Fit Together

Event sourcing almost forces CQRS: you cannot efficiently run "orders over €100 placed this week" against millions of event streams, so you need projections. And CQRS benefits from event sourcing because:

- The event store is a perfect, gap-free source for projections, with no dual-write problem.
- Every read model can be rebuilt from the complete history, including read models nobody thought of when the events were written.
- The write side is an audit log by construction.

### A Complete Event-Sourced Example

The program below has an in-memory event store with expected-version checks, an aggregate that is rebuilt by replaying its events, a conflict between two concurrent "browser tabs", and a brand-new read model built from history after the fact.

```java
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

public class EventSourcedOrderDemo {

    // ----- Events -----
    sealed interface OrderEvent permits OrderCreated, ItemAdded, OrderSubmitted {}
    record OrderCreated(String orderId, String customerId) implements OrderEvent {}
    record ItemAdded(String sku, int quantity) implements OrderEvent {}
    record OrderSubmitted(String orderId) implements OrderEvent {}

    record StoredEvent(long globalPosition, String streamId, long streamVersion, OrderEvent event) {}

    static final class ConcurrencyException extends RuntimeException {
        ConcurrencyException(String message) {
            super(message);
        }
    }

    // ----- Event store: append-only, with optimistic concurrency per stream -----
    static final class InMemoryEventStore {
        private final List<StoredEvent> log = new ArrayList<>();

        synchronized List<StoredEvent> readStream(String streamId) {
            return log.stream().filter(e -> e.streamId().equals(streamId)).toList();
        }

        synchronized List<StoredEvent> readAll() {
            return List.copyOf(log);
        }

        synchronized void append(String streamId, long expectedVersion, List<OrderEvent> events) {
            long currentVersion = readStream(streamId).size();
            if (currentVersion != expectedVersion) {
                throw new ConcurrencyException("Stream " + streamId + " is at v" + currentVersion
                        + ", expected v" + expectedVersion);
            }
            for (OrderEvent event : events) {
                log.add(new StoredEvent(log.size() + 1, streamId, ++currentVersion, event));
            }
        }
    }

    // ----- Aggregate: state is derived from events only -----
    static final class Order {
        private String id;
        private boolean submitted;
        private final Map<String, Integer> quantities = new LinkedHashMap<>();
        private long version;                                  // last persisted version
        private final List<OrderEvent> uncommitted = new ArrayList<>();

        static Order create(String orderId, String customerId) {
            Order order = new Order();
            order.raise(new OrderCreated(orderId, customerId));
            return order;
        }

        static Order rehydrate(List<StoredEvent> history) {
            Order order = new Order();
            for (StoredEvent stored : history) {
                order.apply(stored.event());
                order.version = stored.streamVersion();
            }
            return order;
        }

        void addItem(String sku, int quantity) {
            if (submitted) {
                throw new IllegalStateException("Order " + id + " is already submitted");
            }
            if (quantity <= 0) {
                throw new IllegalArgumentException("Quantity must be positive");
            }
            raise(new ItemAdded(sku, quantity));
        }

        void submit() {
            if (submitted) {
                throw new IllegalStateException("Order " + id + " is already submitted");
            }
            if (quantities.isEmpty()) {
                throw new IllegalStateException("Cannot submit an empty order");
            }
            raise(new OrderSubmitted(id));
        }

        private void raise(OrderEvent event) {
            apply(event);
            uncommitted.add(event);
        }

        // apply() only changes state; it never validates. Past events are facts.
        private void apply(OrderEvent event) {
            switch (event) {
                case OrderCreated e -> id = e.orderId();
                case ItemAdded e -> quantities.merge(e.sku(), e.quantity(), Integer::sum);
                case OrderSubmitted e -> submitted = true;
            }
        }
    }

    // ----- Repository: load by replaying, save by appending -----
    static final class OrderRepository {
        private final InMemoryEventStore store;

        OrderRepository(InMemoryEventStore store) {
            this.store = store;
        }

        Order load(String orderId) {
            return Order.rehydrate(store.readStream("order-" + orderId));
        }

        void save(Order order) {
            store.append("order-" + order.id, order.version, order.uncommitted);
            order.version += order.uncommitted.size();
            order.uncommitted.clear();
        }
    }

    public static void main(String[] args) {
        InMemoryEventStore store = new InMemoryEventStore();
        OrderRepository orders = new OrderRepository(store);

        Order created = Order.create("ord-55", "cust-42");
        created.addItem("BOOK-DDD", 1);
        created.addItem("MUG-CQRS", 2);
        orders.save(created);

        // Two browser tabs load the same order at v3
        Order tabA = orders.load("ord-55");
        Order tabB = orders.load("ord-55");
        tabA.addItem("PEN-BLUE", 1);
        orders.save(tabA);
        System.out.println("Tab A saved");

        tabB.addItem("BOOK-DDD", 1);
        try {
            orders.save(tabB);
        } catch (ConcurrencyException e) {
            System.out.println("Tab B conflict: " + e.getMessage());
            Order retried = orders.load("ord-55");        // reload the latest state and retry
            retried.addItem("BOOK-DDD", 1);
            orders.save(retried);
            System.out.println("Tab B retried and saved");
        }

        Order toSubmit = orders.load("ord-55");
        toSubmit.submit();
        orders.save(toSubmit);

        try {
            Order late = orders.load("ord-55");
            late.addItem("STICKER", 5);
        } catch (IllegalStateException e) {
            System.out.println("Rejected: " + e.getMessage());
        }

        System.out.println("Event log:");
        store.readAll().forEach(e -> System.out.println("  #" + e.globalPosition() + " "
                + e.streamId() + " v" + e.streamVersion() + " " + e.event()));

        System.out.println("Rebuilt quantities: " + orders.load("ord-55").quantities);

        // A new read model, invented today, built from the full history
        Map<String, Integer> unitsPerSku = new TreeMap<>();
        for (StoredEvent stored : store.readAll()) {
            if (stored.event() instanceof ItemAdded added) {
                unitsPerSku.merge(added.sku(), added.quantity(), Integer::sum);
            }
        }
        System.out.println("Units per SKU projection: " + unitsPerSku);
    }
}
```

Output:

```
Tab A saved
Tab B conflict: Stream order-ord-55 is at v4, expected v3
Tab B retried and saved
Rejected: Order ord-55 is already submitted
Event log:
  #1 order-ord-55 v1 OrderCreated[orderId=ord-55, customerId=cust-42]
  #2 order-ord-55 v2 ItemAdded[sku=BOOK-DDD, quantity=1]
  #3 order-ord-55 v3 ItemAdded[sku=MUG-CQRS, quantity=2]
  #4 order-ord-55 v4 ItemAdded[sku=PEN-BLUE, quantity=1]
  #5 order-ord-55 v5 ItemAdded[sku=BOOK-DDD, quantity=1]
  #6 order-ord-55 v6 OrderSubmitted[orderId=ord-55]
Rebuilt quantities: {BOOK-DDD=2, MUG-CQRS=2, PEN-BLUE=1}
Units per SKU projection: {BOOK-DDD=2, MUG-CQRS=2, PEN-BLUE=1}
```

Two design rules are visible in the code:

- **`apply` never validates.** Rules are checked in the command methods (`addItem`, `submit`) before an event is raised. When replaying history, every event is a fact that was already accepted, even if today's rules would reject it.
- **The global position** in the log is what projectors use as their checkpoint. The **stream version** is what the aggregate uses for concurrency.

### Snapshots

An aggregate with thousands of events (a long-lived bank account, a busy inventory item) is slow to load. A **snapshot** stores the aggregate's state at some version, so loading means "read the latest snapshot, then replay the events after it".

- Take snapshots every N events, or when load time crosses a threshold.
- Snapshots are a cache. They can be deleted and recreated from events at any time.
- Version the snapshot format. When the aggregate's fields change, old snapshots are discarded rather than migrated.
- Before reaching for snapshots, ask whether the aggregate is too big. A stream with millions of events often means the aggregate boundary is wrong ("one stream per account per month" rather than "one stream per account forever").

### Evolving Events

Events are stored forever, but the code that reads them changes. Strategies, from least to most invasive:

| Change | Strategy |
|---|---|
| Add an optional field | Add it with a default; old events read with the default |
| Rename a field | Accept both names when deserialising |
| Change meaning or structure | **Upcasting**: a function that turns `OrderPlacedV1` into `OrderPlacedV2` at read time |
| Split or merge event types | Upcaster that emits several events, or a new event type going forward |
| Fix data that was wrong | Append a **compensating event** (`OrderTotalCorrected`), never edit history |
| Large-scale restructure | Copy-and-transform into a new event store (rare, and a project in itself) |

Include an event type name and a schema version in every stored event, and keep events small and focused on business facts. Events like `OrderUpdated` that contain the whole order are hard to evolve and nearly useless to projectors, because they do not say what happened.

### Personal Data and the Right to Be Forgotten

Immutable events and data-protection laws such as the GDPR can conflict: a customer can ask for their personal data to be erased. Common approaches are to keep personal data out of events (store a reference and keep the data in a separate, deletable store), or **crypto-shredding**: encrypt personal fields with a per-customer key and delete the key on request, which makes the data in old events unreadable. Decide this before the first event is written, not after.

### When Event Sourcing Is Worth It

Event sourcing fits where history is part of the domain: ledgers and payments, inventory movements, booking systems, insurance claims, regulated workflows that need an audit trail, and collaborative domains where "who changed what, when" matters. It is a poor fit for simple CRUD data, for data that is mostly overwritten without meaning (user preferences), and for teams new to both CQRS and messaging. You can use CQRS at level 3 without it, and add event sourcing to one aggregate type later.

## CQRS in Spring Boot

Here is how the pieces look in a typical Spring Boot service: PostgreSQL for the write model, the outbox and the read model; Kafka between the relay and the projector. These are fragments from a larger application, with imports and configuration left out.

### Separate the API

Split the controllers so the two sides can evolve, scale and be secured independently. Some teams go further and deploy the query side as its own service.

```java
@RestController
@RequestMapping("/orders")
class OrderCommandController {

    private final PlaceOrderHandler placeOrder;
    private final CancelOrderHandler cancelOrder;

    OrderCommandController(PlaceOrderHandler placeOrder, CancelOrderHandler cancelOrder) {
        this.placeOrder = placeOrder;
        this.cancelOrder = cancelOrder;
    }

    @PostMapping
    ResponseEntity<Void> place(@Valid @RequestBody PlaceOrderRequest request) {
        PlaceOrder command = request.toCommand();             // client supplies orderId
        long version = placeOrder.handle(command);
        return ResponseEntity.created(URI.create("/orders/" + command.orderId()))
                .header("X-Order-Version", Long.toString(version))
                .build();
    }

    @PostMapping("/{orderId}/cancellation")
    ResponseEntity<Void> cancel(@PathVariable UUID orderId, @Valid @RequestBody CancelOrderRequest request) {
        cancelOrder.handle(new CancelOrder(orderId, request.reason()));
        return ResponseEntity.noContent().build();
    }
}

@RestController
@RequestMapping("/orders")
class OrderQueryController {

    private final OrderSummaryQueries queries;

    OrderQueryController(OrderSummaryQueries queries) {
        this.queries = queries;
    }

    @GetMapping("/{orderId}")
    ResponseEntity<OrderSummaryView> get(@PathVariable UUID orderId,
                                         @RequestHeader(value = "X-Order-Version", required = false) Long minVersion) {
        return queries.findOrder(orderId, minVersion)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @GetMapping
    List<OrderSummaryView> mine(@AuthenticationPrincipal CustomerPrincipal customer) {
        return queries.recentOrders(customer.id(), 50);
    }
}
```

Notice the cancel endpoint is `POST /orders/{id}/cancellation`, a task, not `PATCH /orders/{id}` with `{"status": "CANCELLED"}`. Task-based endpoints map one-to-one to commands.

### The Command Handler with an Outbox

```java
@Service
class PlaceOrderHandler {

    private final OrderRepository orders;          // Spring Data JPA, @Version on Order
    private final OutboxWriter outbox;
    private final PricingService pricing;

    PlaceOrderHandler(OrderRepository orders, OutboxWriter outbox, PricingService pricing) {
        this.orders = orders;
        this.outbox = outbox;
        this.pricing = pricing;
    }

    @Transactional
    public long handle(PlaceOrder command) {
        if (orders.existsById(command.orderId())) {
            return orders.getReferenceById(command.orderId()).version();   // idempotent retry
        }
        Order order = Order.place(command, pricing);
        orders.saveAndFlush(order);                     // flush to get the incremented @Version
        outbox.write(order.pullEvents());               // same transaction as the order
        return order.version();
    }
}

@Component
class OutboxWriter {

    private final JdbcTemplate jdbc;
    private final ObjectMapper json;

    OutboxWriter(JdbcTemplate jdbc, ObjectMapper json) {
        this.jdbc = jdbc;
        this.json = json;
    }

    @Transactional(propagation = Propagation.MANDATORY)   // fail fast if called outside a transaction
    public void write(List<OrderEvent> events) {
        for (OrderEvent event : events) {
            jdbc.update("""
                INSERT INTO outbox (event_id, aggregate_type, aggregate_id, aggregate_version,
                                    event_type, payload, occurred_at)
                VALUES (?, 'Order', ?, ?, ?, ?::jsonb, ?)
                """,
                event.eventId(), event.orderId().toString(), event.orderVersion(),
                event.getClass().getSimpleName(), toJson(event), Timestamp.from(event.occurredAt()));
        }
    }

    private String toJson(OrderEvent event) {
        try {
            return json.writeValueAsString(event);
        } catch (JsonProcessingException e) {
            throw new IllegalStateException("Cannot serialise " + event, e);
        }
    }
}
```

`Propagation.MANDATORY` makes it impossible to write to the outbox outside the command's transaction by accident. Spring's transaction proxies have their own traps (self-invocation, checked exceptions not rolling back); the article *[@Transactional in Spring Boot Explained](/blog/spring-transactional-annotation-pitfalls)* covers them.

### The Outbox Relay

```java
@Component
class OutboxRelay {

    private final JdbcTemplate jdbc;
    private final KafkaTemplate<String, String> kafka;

    OutboxRelay(JdbcTemplate jdbc, KafkaTemplate<String, String> kafka) {
        this.jdbc = jdbc;
        this.kafka = kafka;
    }

    @Scheduled(fixedDelay = 200)
    @Transactional
    public void relay() {
        List<OutboxRow> batch = jdbc.query("""
            SELECT id, aggregate_id, event_type, payload::text AS payload
            FROM outbox
            WHERE published_at IS NULL
            ORDER BY id
            LIMIT 100
            FOR UPDATE SKIP LOCKED
            """, (rs, i) -> new OutboxRow(rs.getLong("id"), rs.getString("aggregate_id"),
                                          rs.getString("event_type"), rs.getString("payload")));

        for (OutboxRow row : batch) {
            ProducerRecord<String, String> record =
                    new ProducerRecord<>("orders.events", row.aggregateId(), row.payload());
            record.headers().add("event-type", row.eventType().getBytes(StandardCharsets.UTF_8));
            kafka.send(record).join();                 // wait for the broker's ack before marking
            jdbc.update("UPDATE outbox SET published_at = now() WHERE id = ?", row.id());
        }
    }
}
```

Using the aggregate ID as the Kafka key keeps each order's events on one partition, in order. Configure the producer with `acks=all` and idempotence enabled so that acknowledged events survive a broker failure. If the relay crashes after `send` but before the transaction commits, the rows are published again on the next run: at-least-once, as expected. With several instances of the service running, remember the ordering caveat about `SKIP LOCKED` from earlier.

### The Projector

```java
@Component
class OrderSummaryProjector {

    private final JdbcTemplate jdbc;
    private final ObjectMapper json;

    OrderSummaryProjector(JdbcTemplate jdbc, ObjectMapper json) {
        this.jdbc = jdbc;
        this.json = json;
    }

    @KafkaListener(topics = "orders.events", groupId = "order-summary-projector")
    @Transactional
    public void on(ConsumerRecord<String, String> record) throws JsonProcessingException {
        String type = new String(record.headers().lastHeader("event-type").value(), StandardCharsets.UTF_8);
        switch (type) {
            case "OrderPlaced" -> onPlaced(json.readValue(record.value(), OrderPlaced.class));
            case "OrderShipped" -> onShipped(json.readValue(record.value(), OrderShipped.class));
            case "OrderCancelled" -> onCancelled(json.readValue(record.value(), OrderCancelled.class));
            default -> { /* not relevant to this read model: ignore */ }
        }
    }

    private void onPlaced(OrderPlaced e) {
        jdbc.update("""
            INSERT INTO order_summary (order_id, customer_id, status, total, item_count, placed_at, version)
            VALUES (?, ?, 'PLACED', ?, ?, ?, ?)
            ON CONFLICT (order_id) DO NOTHING
            """, e.orderId(), e.customerId(), e.total(), e.itemCount(),
            Timestamp.from(e.occurredAt()), e.orderVersion());
    }

    private void onShipped(OrderShipped e) {
        jdbc.update("""
            UPDATE order_summary
            SET status = 'SHIPPED', tracking_number = ?, version = ?
            WHERE order_id = ? AND version < ?
            """, e.trackingNumber(), e.orderVersion(), e.orderId(), e.orderVersion());
    }

    private void onCancelled(OrderCancelled e) {
        jdbc.update("""
            UPDATE order_summary
            SET status = 'CANCELLED', version = ?
            WHERE order_id = ? AND version < ?
            """, e.orderVersion(), e.orderId(), e.orderVersion());
    }
}
```

Each handler is idempotent: `DO NOTHING` for the insert, `version < ?` for updates. Unknown event types are ignored, so the producer can add new events without breaking this projector. With Spring Kafka's default settings, the offset is committed after the listener returns, which gives at-least-once processing; the version checks make replays harmless. Configure a `DefaultErrorHandler` with a `DeadLetterPublishingRecoverer` to stop a poison message from blocking its partition forever.

### Frameworks

You do not need a framework for CQRS; the code above is plain Spring. Frameworks help most at level 4. In the Java world, **Axon Framework** provides command and query buses, event-sourced aggregates, sagas and projections, and pairs with Axon Server as an event store. **EventStoreDB** (now part of Kurrent) is a database purpose-built for event streams with subscriptions. In .NET, **MediatR** is popular for in-process command and query dispatch, and **Marten** turns PostgreSQL into an event store and document database. Evaluate them like any dependency: they save code, but also shape your design.

## CQRS in Microservices

CQRS turns up naturally in microservice architectures, for a few reasons:

- **Queries that span services.** With a database per service, "show orders with product names and shipment status" cannot be one SQL join. A CQRS read model, fed by events from the order, catalogue and shipping services, is the standard answer. The alternative, API composition at query time, is simpler but couples the query's latency and availability to every service it calls.
- **Dedicated query services.** A "customer view" service may own no business data at all, only read models built from other services' events.
- **Sagas.** Long-running processes across services (place order, reserve stock, capture payment, book courier) are driven by events and commands, and their progress is itself a natural read model: "where is my order?".

Be careful about what you publish. Events used **inside** a bounded context to update its own read models can be fine-grained and change freely. Events published to **other** teams are a public contract and should be versioned and stable, often as separate, coarser "integration events". See *[Microservices vs Monolithic Architecture](/blog/microservices-vs-monolithic-architecture)* and *[Message Queues - A Field Guide to the Options Out There](/blog/message-queues-a-field-guide-to-the-options-out-there)* for the surrounding architecture and broker choices.

## Testing a CQRS System

CQRS makes testing easier in some ways, because each piece has one job.

### Aggregates: Given, When, Then

Express write-side tests in events and commands: given these past events, when this command arrives, then expect these new events (or this error). This style is especially natural with event sourcing.

```java
@Test
void cannotAddItemsAfterSubmission() {
    Order order = Order.rehydrate(history(
            new OrderCreated("ord-1", "cust-42"),
            new ItemAdded("BOOK-DDD", 1),
            new OrderSubmitted("ord-1")));

    assertThatThrownBy(() -> order.addItem("PEN-BLUE", 1))
            .isInstanceOf(IllegalStateException.class)
            .hasMessageContaining("already submitted");
}
```

### Projectors: Events In, Rows Out

Feed a projector a sequence of events and assert the resulting read model. Always include the awkward cases: the same event twice, events out of order, an event for an unknown aggregate, and an event type the projector does not handle.

### Rebuild Equivalence

A powerful check: run a projector live over a test scenario, then rebuild the same read model from the event log into an empty table, and compare. If the two differ, the projector depends on something other than the events (the clock, another table, a call to another service), and future rebuilds will produce different data.

### End to End

A few end-to-end tests should cover the full path through outbox, broker and projector, using Testcontainers for PostgreSQL and Kafka. Because the read side is asynchronous, assert with polling (for example Awaitility's `await().atMost(...)`) instead of `Thread.sleep`.

## Operating CQRS in Production

### Monitor Projection Lag

The single most important metric. Track, per projection:

- **Lag in events**: the difference between the latest published position or offset and the projection's checkpoint (Kafka consumer group lag gives you this for free).
- **Lag in time**: now minus the `occurred_at` of the last applied event. This is what users feel.
- **Outbox backlog**: the count and age of unpublished rows.
- **Dead-lettered events**: count, with alerts on any increase.

Alert on lag in time against a threshold the business agreed to, for example "order history must be no more than 5 seconds behind".

### Plan Rebuilds Before You Need Them

Have a documented, tested procedure for rebuilding each read model, know how long it takes at current volumes, and make sure the events it needs are retained. The first full rebuild should not happen during an incident.

### Trace Across the Async Boundary

A single user action now crosses an HTTP request, a database transaction, an outbox relay, a broker and a projector. Propagate a trace ID (W3C `traceparent`) in event headers so that the whole chain appears as one trace, with the outbox relay and the projector as spans.

### Cost

Every read model is more storage, another process to run and more code to maintain. Review read models periodically and delete the ones nothing queries anymore.

## When to Use CQRS, and When Not To

Martin Fowler's advice on CQRS is blunt: for most systems it adds risky complexity, and it should be applied to specific parts of a system rather than the whole thing. Udi Dahan makes a similar point: use it where collaboration and contention make it valuable, not everywhere. Treat CQRS as a tool for particular bounded contexts.

### Good Signs

- **Reads and writes are very different in shape.** Writes touch one aggregate; reads need data from many aggregates, contexts or services.
- **Read and write load differ hugely**, and you need to scale reads independently.
- **Several different read needs** (search, analytics, lists, mobile API) that one schema serves badly.
- **A rich domain model** whose invariants are being compromised to serve screens.
- **Events already matter** to the business, or you are already using event-driven integration.
- **Audit or history requirements**, which make event sourcing attractive too.
- **Collaborative domains** where many users act on the same data and you want task-based commands with clear conflict handling.

### Warning Signs

- **CRUD with little logic.** If commands are `UpdateCustomer(all fields)`, CQRS adds ceremony with no benefit.
- **Users must always see their writes immediately**, everywhere, and the team cannot invest in UI strategies.
- **A small team or an early-stage product** where speed of change matters more than read scalability.
- **No operational maturity** for messaging, monitoring lag and replaying events.
- **"Because it's best practice"** or "because it will look good on the architecture diagram".

Start at level 1 (separate read code paths) almost for free. Move a specific read model to level 2 or 3 when you have a measured problem. Reach for event sourcing only for aggregates where history is part of the business.

## Common Mistakes and Their Fixes

| Mistake | What goes wrong | Fix |
|---|---|---|
| Applying CQRS to the whole system | Every simple CRUD screen gets commands, events and projectors | Apply it per bounded context, or per read model, where it pays off |
| Publishing events outside the transaction | Lost or phantom events; read models silently drift | Transactional outbox, CDC, or event sourcing |
| Non-idempotent projectors | Counters double on redelivery | Version checks or processed-event IDs in the same transaction |
| Committing the offset before the update | Events skipped after a crash | Store the checkpoint with the read-model update, or commit the offset after it |
| Querying the write model from the read side | Coupling returns; aggregates sprout getters | Only read models answer queries |
| Validating commands against stale read models | Two concurrent commands both pass the check | Enforce strict rules in an aggregate or a database constraint |
| Commands that return read models | Two code paths build the same view | Return ID, version or nothing; read from the read model |
| Generic `OrderUpdated` events | Projectors can't tell what happened; hard to evolve | Specific, past-tense business events |
| Projectors that call other services or the clock | Rebuilds give different results | Put everything the projector needs in the events |
| No plan for staleness in the UI | Users don't see what they just did and retry | Optimistic UI, position waiting or synchronous projection for that screen |
| Discarding events after a short retention | Read models can never be rebuilt | Keep events (event store, archive, long retention) |
| One shared read model for everything | It becomes the old single model again | One read model per screen or query family |
| Editing events in the event store | History becomes untrustworthy | Append corrective events; upcast at read time |
| Async commands by default | Users lose immediate feedback and failures go unseen | Handle commands synchronously unless there is a reason not to |
| Not monitoring projection lag | Stale data noticed by customers first | Lag in time per projection, with alerts |

## Decision Guide and Cheat Sheet

### Which Level Do I Need?

```
Is the domain mostly CRUD with simple rules?
├── Yes → No CQRS. A single model is fine. (Maybe Level 1 for heavy list screens.)
└── No
    Do read queries hurt the write model (getters, giant joins, N+1)?
    ├── No → Keep one model, revisit later.
    └── Yes → Level 1: separate query code (SQL/DTO) on the same tables.
        Are the queries still slow or awkward on the normalised tables?
        ├── No → Stay at Level 1.
        └── Yes → Level 2: denormalised read tables updated in the same transaction.
            Do you need a different store (search, analytics, cache), independent
            scaling, or isolation of read failures from writes?
            ├── No → Stay at Level 2.
            └── Yes → Level 3: async projections via outbox/CDC and a broker.
                Is the history of changes itself valuable (audit, ledger,
                temporal queries, rebuilding any view from the full past)?
                ├── No → Stay at Level 3.
                └── Yes → Level 4: event sourcing for those aggregates.
```

### Cheat Sheet

| Topic | Rule of thumb |
|---|---|
| Commands | Imperative, task-based, one handler, can be rejected, idempotent via client IDs or keys |
| Events | Past tense, specific, carry event ID and aggregate version, never rejected |
| Aggregates | Small, behaviour only, no getters for screens, one per transaction, optimistic locking |
| Publishing | Outbox in the same transaction, or CDC, or an event store. Never dual-write |
| Delivery | Assume at-least-once and per-key ordering at best |
| Projectors | Idempotent, version-aware, checkpoint with the data, deterministic, rebuildable |
| Read models | One per screen or query family, denormalised, any store, disposable |
| Queries | One `SELECT`, no domain logic, no aggregates |
| Consistency | Decide per screen; handle read-your-own-writes explicitly |
| Event sourcing | Only where history matters; plan for versioning, snapshots and personal data |
| Operations | Monitor lag in time, dead letters and outbox backlog; rehearse rebuilds |

## Conclusion

CQRS starts from a simple observation: changing data and reading data are different jobs with different needs, and one model that does both tends to do both badly. Splitting them lets the write model concentrate on business rules and consistency, and lets each read model be exactly the shape, in exactly the store, that its consumer needs.

The pattern itself is small. The engineering is in the seams: publishing events reliably with an outbox or an event store, writing projectors that survive duplicates, reordering and replays, giving users a sensible experience while read models catch up, and operating the pipeline with lag monitoring and rehearsed rebuilds. Get those right and CQRS gives you independent scaling, read models you can add or redesign at any time, and, with event sourcing, a complete history of the business.

Get them wrong, or apply CQRS where a single model would have done, and you pay for a distributed system without getting its benefits. Start with separate query code on the same tables, move individual read models further along the spectrum when you have a measured reason, and keep event sourcing for the parts of the domain where history is the point.

## Sources

- Martin Fowler, [CQRS](https://martinfowler.com/bliki/CQRS.html)
- Martin Fowler, [CommandQuerySeparation](https://martinfowler.com/bliki/CommandQuerySeparation.html)
- Martin Fowler, [Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html)
- Greg Young, [CQRS Documents](https://cqrs.files.wordpress.com/2010/11/cqrs_documents.pdf)
- Udi Dahan, [Clarified CQRS](https://udidahan.com/2009/12/09/clarified-cqrs/)
- Microsoft Azure Architecture Center, [CQRS pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs)
- Microsoft Azure Architecture Center, [Event Sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)
- Chris Richardson, microservices.io, [Pattern: CQRS](https://microservices.io/patterns/data/cqrs.html)
- Chris Richardson, microservices.io, [Pattern: Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html)
- Debezium documentation, [Outbox Event Router](https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html)
- PostgreSQL documentation, [INSERT ... ON CONFLICT](https://www.postgresql.org/docs/current/sql-insert.html)
