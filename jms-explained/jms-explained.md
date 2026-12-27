---
title: JMS Explained - Queues, Topics, Sessions, Acknowledgements, Transactions and Spring JMS
date: 2026-12-27
summary: An in-depth guide to JMS (Jakarta Messaging), covering queues, topics and subscription types, the classic and simplified APIs, message anatomy, acknowledgement modes, transactions, redelivery and dead-letter queues, ordering, request/reply, Spring JMS and Jakarta EE, with tested code against Apache Artemis and the pitfalls that lose or duplicate messages.
tag: java, jms, messaging, spring, jakarta-ee
draft: false
related: message-queues-a-field-guide-to-the-options-out-there,how-apache-kafka-works,spring-transactional-annotation-pitfalls,top-10-async-processing-questions-in-spring,cqrs-pattern-explained,microservices-vs-monolithic-architecture
---

## Introduction

A checkout service that places an order and then, in the same HTTP request, charges the card, reserves stock, emails a receipt and updates the analytics store has a problem: every one of those calls has to succeed, quickly, right now. When the email provider slows down, checkout slows down. When the analytics database is being upgraded, checkout fails.

The usual fix is to put a message broker in the middle. Checkout writes an "order placed" message and returns. Payment, inventory, email and analytics each read that message when they are ready, at their own pace, and retry on their own when something breaks. The sender and the receivers no longer need to be up at the same time, run at the same speed, or even know each other's addresses.

In Java, the standard API for talking to such a broker is **JMS**, the Java Message Service, now called **Jakarta Messaging**. It has been around since 1998, it sits under a large share of the world's banking, insurance, telecom and retail integration, and Spring's `@JmsListener` is how many teams meet it today.

This article covers:

- What JMS is and what it is not, and its history from JMS 1.0 to Jakarta Messaging 3.1.
- Queues, topics and the four kinds of topic subscription.
- The classic and the simplified APIs, and their threading rules.
- The anatomy of a message: headers, properties and body types.
- Receiving: synchronous, asynchronous, selectors and browsing.
- Delivery options: persistence, priority, time-to-live, delivery delay and asynchronous send.
- Acknowledgement modes, local transactions and XA.
- Redelivery, poison messages and dead-letter queues, and why consumers must be idempotent.
- Ordering, message groups and request/reply.
- Spring JMS: `JmsClient`, `JmsTemplate`, `@JmsListener`, listener containers, and a transactional outbox.
- Jakarta EE: message-driven beans and an injected `JMSContext`.
- Providers, performance tuning, testing, the pitfalls, and when to choose something else.

Every complete program below was compiled and run against Apache Artemis 2.58.0 with Java 22, using the `jakarta.jms` 3.1 API. The Spring examples ran on Spring Boot 4.2.1 (Spring Framework 7.1.1). Unless stated otherwise, the plain JMS programs need Java 17 or later; one uses pattern matching for `switch` and needs Java 21.

## What JMS Is, and What It Is Not

JMS is an **API specification**. It defines Java interfaces such as `ConnectionFactory`, `Session`, `MessageProducer` and `Message`, and the behaviour behind them: what "persistent" means, when a message counts as acknowledged, what a transacted session guarantees. It does not define:

- **A broker.** You need a *JMS provider*: a messaging product (Apache Artemis, ActiveMQ Classic, IBM MQ and others) plus its client library, which implements the interfaces.
- **A wire protocol.** The bytes between your application and the broker are whatever the provider uses: Artemis Core, OpenWire, AMQP 1.0, IBM MQ's own protocol. Two JMS clients from different vendors can't talk to each other just because both speak JMS.
- **Administration.** Creating queues, setting a dead-letter queue, limits, security and clustering are all vendor configuration.

The closest analogy is JDBC. Your code is written against standard interfaces and works with any compliant driver, while the database itself, its SQL dialect and its tuning stay vendor-specific. As with JDBC, the portable part is large but not total: creating a `ConnectionFactory` is vendor code, and features such as dead-letter queues, message groups and redelivery delays are configured per broker even though most brokers offer them.

### From JMS 1.0 to Jakarta Messaging 3.1

| Version | Year | Platform | What changed |
|---|---|---|---|
| JMS 1.0 | 1998 | | Separate APIs for queues (`QueueConnection`, `QueueSession` ...) and topics (`TopicConnection`, `TopicSession` ...) |
| JMS 1.1 | 2002 | J2EE 1.4 | One domain-independent API: `Connection`, `Session`, `MessageProducer`, `MessageConsumer` work with both queues and topics, and one transaction can cover both |
| JMS 2.0 (JSR 343) | 2013 | Java EE 7 | Simplified API (`JMSContext`, `JMSProducer`, `JMSConsumer`), unchecked `JMSRuntimeException`, shared subscriptions, delivery delay, asynchronous send, mandatory `JMSXDeliveryCount`, `AutoCloseable` resources, `getBody` and `receiveBody`, injectable `JMSContext` |
| JMS 2.1 (JSR 368) | 2014–2017 | | Planned for Java EE 8, withdrawn before release |
| Jakarta Messaging 2.0.3 | 2019 | Jakarta EE 8 | The JMS 2.0 API moved to the Eclipse Foundation, still in `javax.jms` |
| Jakarta Messaging 3.0 | 2020 | Jakarta EE 9 | Package renamed from `javax.jms` to `jakarta.jms` |
| Jakarta Messaging 3.1 | 2022 | Jakarta EE 10 and 11 | Maintenance release; the current version |

At the time of writing, 3.1 is still current. The Jakarta EE 12 plan lists a possible Messaging update, but no new release had shipped.

The rename in 3.0 is the change that matters day to day. Spring Framework 6 and later (and so Spring Boot 3 and later) only work with `jakarta.jms`. Most providers ship both flavours: Artemis has `artemis-jms-client` for `javax.jms` and `artemis-jakarta-client` for `jakarta.jms`. The API jar is `jakarta.jms:jakarta.jms-api:3.1.0`. If you see `ClassNotFoundException: javax.jms.ConnectionFactory` in a Spring Boot 3 or 4 application, the client library is the old one.

The rest of this article says "JMS" for the API, whatever the version, as most people still do.

## The Building Blocks

```
                 ┌────────────────────── JMS provider (broker) ──────────────────────┐
 Producer ──────►│  Destination: queue "orders"       [m3][m2][m1] ──────────────►   │──► one consumer per message
                 │                                                                   │
 Producer ──────►│  Destination: topic "prices"  ──┬─► subscription A [m2][m1] ──►   │──► subscriber A
                 │                                 └─► subscription B [m2][m1] ──►   │──► subscriber B
                 └───────────────────────────────────────────────────────────────────┘
```

- **JMS client**: any Java code that sends or receives messages. A *producer* sends, a *consumer* receives; one application is often both.
- **Message**: headers, optional properties and a body.
- **Destination**: where messages go. A `Queue` or a `Topic`.
- **ConnectionFactory**: creates connections to the provider and holds its settings (host, credentials, client options).
- **Administered objects**: the spec's name for connection factories and destinations configured by an administrator rather than created in code. In an application server you look them up in JNDI; in a standalone or Spring application you usually create them in code or configuration.

### Point-to-Point: Queues

A queue holds messages until a consumer takes them. **Each message goes to exactly one consumer**, even when many are connected: the consumers *compete* for messages. That makes a queue the natural shape for work distribution. Run more instances of the payment service and each takes a share of the payments.

A queue keeps messages while no consumer is connected, so the sender can run while the receiver is down, being deployed or just slow.

### Publish/Subscribe: Topics

A topic delivers **a copy of each message to every subscription**. It's the shape for events that several unrelated parts of the system care about: an "order placed" event that payment, email and analytics each react to.

What a topic does with a message depends on its subscriptions. A topic with no subscriptions drops the message. Each subscription, in effect, is a queue that the broker fills with copies of the topic's messages.

### The Four Kinds of Subscription

JMS 2.0 has two independent choices for a topic subscription:

- **Durable or non-durable.** A non-durable subscription exists only while its consumer is open, and messages published while it doesn't exist are never seen. A durable subscription survives its consumer: the broker keeps storing messages for it until the consumer comes back, or until the subscription is deleted with `unsubscribe`.
- **Unshared or shared.** An unshared subscription allows one consumer. A shared subscription (new in JMS 2.0) allows many consumers, and each message of the subscription goes to just one of them, like a queue. That is how you scale a subscriber horizontally.

| Subscription | Created with | Survives the consumer? | Consumers | Needs a client ID? |
|---|---|---|---|---|
| Non-durable, unshared | `createConsumer(topic)` | No | One | No |
| Non-durable, shared | `createSharedConsumer(topic, name)` | No: lives while any consumer exists | Many, load-balanced | No |
| Durable, unshared | `createDurableConsumer(topic, name)` | Yes | One | Yes |
| Durable, shared | `createSharedDurableConsumer(topic, name)` | Yes | Many, load-balanced | No |

Before JMS 2.0 the only way to scale a topic subscriber was to give up topics and have the broker forward to a queue, or to rely on vendor features such as ActiveMQ's virtual topics. A shared durable subscription is now the standard way to say "the analytics service, however many instances it runs, gets every order event once".

## The Two APIs

JMS has two APIs over the same model, and every provider that implements 2.0 or later supports both.

The **classic API** (JMS 1.1) has a separate object for each concept:

```
ConnectionFactory ──► Connection ──► Session ──┬──► MessageProducer
                                               ├──► MessageConsumer
                                               ├──► QueueBrowser
                                               └──► Message (factory methods)
```

The **simplified API** (JMS 2.0) folds `Connection` and `Session` into one `JMSContext`, uses unchecked `JMSRuntimeException` instead of the checked `JMSException`, and returns builder-style `JMSProducer` objects:

```
ConnectionFactory ──► JMSContext ──┬──► JMSProducer (cheap, configurable per send)
                                   ├──► JMSConsumer
                                   └──► QueueBrowser
```

| Classic API | Simplified API | Notes |
|---|---|---|
| `Connection` + `Session` | `JMSContext` | A context owns one connection and one session |
| `MessageProducer` | `JMSProducer` | A `JMSProducer` is lightweight; configure it with chained setters per send |
| `MessageConsumer` | `JMSConsumer` | Adds `receiveBody(Class, timeout)` |
| `JMSException` (checked) | `JMSRuntimeException` (unchecked) | Same failures, no `throws` clauses |
| `connection.start()` | automatic | A context starts its connection when the first consumer is created (`setAutoStart`) |
| `session.createTextMessage(...)` then `producer.send(message)` | `producer.send(destination, "text")` | Bodies of `String`, `byte[]`, `Map` and `Serializable` are wrapped for you |

Use the simplified API for new code. The classic API is still useful to know: older code uses it, Spring's `JmsTemplate` callbacks hand you a `Session`, and a few things, such as a session shared by several producers in one transaction, read more naturally with it.

### Threading Rules

This table matters more than any other in the spec, because breaking it gives bugs that appear only under load.

| Object | Safe to share between threads? | Cost to create | Typical lifetime |
|---|---|---|---|
| `ConnectionFactory` | Yes | Cheap | Application |
| `Destination` (`Queue`, `Topic`) | Yes | Cheap | Application |
| `Connection` | Yes | **Expensive**: a TCP connection, authentication, threads | Application |
| `Session` | **No** | Moderate | One thread, many messages |
| `MessageProducer`, `MessageConsumer` | **No** | Moderate | Belongs to its session |
| `JMSContext` | **No** (it contains a session) | Expensive the first time, cheap with `context.createContext(mode)` | One thread |
| `Message` | No | Cheap | One send or one receive |

A session is a single-threaded context: it orders the messages it sends and receives, and it is the unit of transactions and acknowledgements. To work on several threads, give each thread its own session over a shared connection. In the simplified API, `context.createContext(JMSContext.AUTO_ACKNOWLEDGE)` creates a new context that shares the first one's connection.

## Running a Broker

The examples use **Apache Artemis**, the higher-performance successor to ActiveMQ Classic, which became a top-level Apache project in December 2025. The quickest way to run it is the official image:

```bash
docker run --detach --name artemis -p 61616:61616 -p 8161:8161 --rm apache/artemis:2.58.0
```

Port 61616 accepts all of Artemis's protocols, including its Core protocol used by the JMS client; 8161 serves the web console at `http://localhost:8161`. The default user and password are both `artemis`. The image's default configuration auto-creates queues and topics on first use, and sets up `DLQ` and `ExpiryQueue`, which some examples rely on.

The client is one dependency:

```xml
<dependency>
    <groupId>org.apache.artemis</groupId>
    <artifactId>artemis-jakarta-client</artifactId>
    <version>2.58.0</version>
</dependency>
```

Since the move to a top-level project, Artemis publishes under the `org.apache.artemis` group ID. Older builds use `org.apache.activemq`; for current versions those coordinates are relocation POMs that point to the new group. The Java package names did not change: the classes are still in `org.apache.activemq.artemis...`.

## A First Program

The simplified API needs very little code to send and receive:

```java
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.Queue;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class OrderQueueDemo {
    public static void main(String[] args) {
        ConnectionFactory factory =
                new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

        try (JMSContext context = factory.createContext()) {
            Queue orders = context.createQueue("orders");

            // Producer side: three orders, sent one after another
            for (String orderId : new String[] {"ORD-1001", "ORD-1002", "ORD-1003"}) {
                context.createProducer().send(orders, "{\"orderId\":\"" + orderId + "\"}");
            }

            // Consumer side: read until the queue is empty for one second
            try (JMSConsumer consumer = context.createConsumer(orders)) {
                String body;
                while ((body = consumer.receiveBody(String.class, 1000)) != null) {
                    System.out.println("Processing " + body);
                }
            }
        }
    }
}
```

Output:

```
Processing {"orderId":"ORD-1001"}
Processing {"orderId":"ORD-1002"}
Processing {"orderId":"ORD-1003"}
```

A few things to notice:

- The only Artemis class is `ActiveMQConnectionFactory`. Everything else is `jakarta.jms`. To move to another provider, you change that line (or, better, the configuration that creates the factory).
- `createQueue("orders")` doesn't create anything on the broker. It builds a `Queue` object naming the destination. Artemis creates the queue on first use because the default configuration allows it; many production brokers turn that off.
- `receiveBody(String.class, 1000)` waits up to one second and returns `null` on timeout. Always pass a timeout: `receive()` with no argument blocks forever.
- The context is closed by try-with-resources, which also closes its connection. Closing matters: an unclosed connection keeps a socket and broker resources until the broker notices it is dead.

The same thing in the classic API shows the parts the simplified API hides:

```java
import jakarta.jms.Connection;
import jakarta.jms.ConnectionFactory;
import jakarta.jms.DeliveryMode;
import jakarta.jms.JMSException;
import jakarta.jms.Message;
import jakarta.jms.MessageConsumer;
import jakarta.jms.MessageProducer;
import jakarta.jms.Queue;
import jakarta.jms.Session;
import jakarta.jms.TextMessage;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class ClassicApiDemo {
    public static void main(String[] args) throws JMSException {
        ConnectionFactory factory =
                new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

        try (Connection connection = factory.createConnection()) {
            Session session = connection.createSession(false, Session.AUTO_ACKNOWLEDGE);
            Queue invoices = session.createQueue("invoices");

            MessageProducer producer = session.createProducer(invoices);
            producer.setDeliveryMode(DeliveryMode.PERSISTENT);

            TextMessage message = session.createTextMessage("{\"invoiceId\":\"INV-77\",\"amountCents\":12900}");
            message.setStringProperty("customerTier", "GOLD");
            producer.send(message);

            MessageConsumer consumer = session.createConsumer(invoices);

            // The connection was created in stopped mode: nothing is delivered yet
            System.out.println("Before start(): " + consumer.receive(500));

            connection.start();
            Message received = consumer.receive(1000);
            System.out.println("After start():  " + ((TextMessage) received).getText()
                    + " tier=" + received.getStringProperty("customerTier"));
        }
    }
}
```

Output:

```
Before start(): null
After start():  {"invoiceId":"INV-77","amountCents":12900} tier=GOLD
```

A `Connection` is created in **stopped** mode. Sending works, but no message is delivered to a consumer until `connection.start()`. Forgetting `start()` is a classic first bug: the consumer just never receives anything, with no error. The reason for the rule is that it lets you set up all consumers and listeners before messages start flowing.

## Anatomy of a Message

A JMS message has three parts:

1. **Headers**: a fixed set of fields defined by the spec, all named `JMS...`.
2. **Properties**: optional name-value pairs. Some are defined by the spec (`JMSX...`), some by the provider, and the rest by your application.
3. **Body**: one of five types, or none.

### Headers

| Header | Set by | Meaning |
|---|---|---|
| `JMSDestination` | `send` | Where the message was sent |
| `JMSDeliveryMode` | `send` | `PERSISTENT` (2, the default) or `NON_PERSISTENT` (1) |
| `JMSMessageID` | `send` | Unique ID assigned by the provider, starting with `ID:` |
| `JMSTimestamp` | `send` | When the message was handed to the provider, in epoch milliseconds |
| `JMSExpiration` | `send` | Timestamp plus time-to-live, or 0 if the message never expires (the default) |
| `JMSPriority` | `send` | 0 (lowest) to 9 (highest); 4 by default |
| `JMSDeliveryTime` | `send` | Earliest time the message may be delivered (JMS 2.0 delivery delay) |
| `JMSRedelivered` | provider | `true` if the message may have been delivered before |
| `JMSCorrelationID` | application | Links a message to another, typically a reply to its request |
| `JMSReplyTo` | application | Destination where the receiver should send a reply |
| `JMSType` | application | A message type name, with no fixed meaning; some providers use it for type registries |

Headers marked "set by `send`" are overwritten when the message is sent. Calling `message.setJMSPriority(9)` and then `producer.send(message)` sends with the producer's priority, not 9, which surprises many people. To control them, set them on the producer or pass them as `send` arguments.

### Properties

Application properties carry metadata that consumers and the broker can read without parsing the body. They are typed: `boolean`, `byte`, `short`, `int`, `long`, `float`, `double` and `String`. Their main uses are **message selectors** (filtering, covered below), routing and tracing (a correlation or trace ID).

The spec reserves the `JMSX` prefix. The most useful ones:

| Property | Meaning |
|---|---|
| `JMSXDeliveryCount` | How many times this message has been delivered, starting at 1. Mandatory since JMS 2.0 |
| `JMSXGroupID`, `JMSXGroupSeq` | Message group (for ordering, covered below) and sequence number within the group |
| `JMSXUserID` | The user that sent the message, if the provider records it |
| `JMSXAppID` | The application that sent it |

Providers add their own with their own prefix. Artemis uses `_AMQ_`, for example `_AMQ_ORIG_ADDRESS` on a dead-lettered message.

Here is a message with most headers set, and what the consumer sees:

```java
import jakarta.jms.ConnectionFactory;
import jakarta.jms.DeliveryMode;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.JMSException;
import jakarta.jms.Message;
import jakarta.jms.Queue;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class MessageHeadersDemo {
    public static void main(String[] args) throws JMSException {
        ConnectionFactory factory =
                new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

        try (JMSContext context = factory.createContext()) {
            Queue shipments = context.createQueue("shipments");
            Queue replies = context.createQueue("shipment-replies");

            context.createProducer()
                    .setDeliveryMode(DeliveryMode.PERSISTENT)
                    .setPriority(7)
                    .setTimeToLive(60_000)                 // expire after one minute
                    .setJMSCorrelationID("ORD-1001")
                    .setJMSType("ShipmentRequested")
                    .setJMSReplyTo(replies)
                    .setProperty("warehouse", "PUNE-02")   // application property
                    .setProperty("weightGrams", 1850)
                    .send(shipments, "{\"orderId\":\"ORD-1001\",\"items\":3}");

            try (JMSConsumer consumer = context.createConsumer(shipments)) {
                Message m = consumer.receive(1000);
                System.out.println("JMSDestination   = " + m.getJMSDestination());
                System.out.println("JMSMessageID     = " + m.getJMSMessageID());
                System.out.println("JMSDeliveryMode  = " + m.getJMSDeliveryMode());
                System.out.println("JMSPriority      = " + m.getJMSPriority());
                System.out.println("JMSTimestamp     = " + m.getJMSTimestamp());
                System.out.println("JMSExpiration    = " + m.getJMSExpiration()
                        + " (timestamp + " + (m.getJMSExpiration() - m.getJMSTimestamp()) + " ms)");
                System.out.println("JMSCorrelationID = " + m.getJMSCorrelationID());
                System.out.println("JMSType          = " + m.getJMSType());
                System.out.println("JMSReplyTo       = " + m.getJMSReplyTo());
                System.out.println("JMSRedelivered   = " + m.getJMSRedelivered());
                System.out.println("JMSXDeliveryCount= " + m.getIntProperty("JMSXDeliveryCount"));
                System.out.println("warehouse        = " + m.getStringProperty("warehouse"));
                System.out.println("weightGrams      = " + m.getIntProperty("weightGrams"));
                System.out.println("body             = " + m.getBody(String.class));
            }
        }
    }
}
```

Output (IDs and timestamps differ per run):

```
JMSDestination   = ActiveMQQueue[shipments]
JMSMessageID     = ID:32f02c07-0201-11f2-8383-d2acc28d281b
JMSDeliveryMode  = 2
JMSPriority      = 7
JMSTimestamp     = 1798381457461
JMSExpiration    = 1798381517461 (timestamp + 60000 ms)
JMSCorrelationID = ORD-1001
JMSType          = ShipmentRequested
JMSReplyTo       = ActiveMQQueue[shipment-replies]
JMSRedelivered   = false
JMSXDeliveryCount= 1
warehouse        = PUNE-02
weightGrams      = 1850
body             = {"orderId":"ORD-1001","items":3}
```

### Body Types

| Type | Body | Use it for |
|---|---|---|
| `TextMessage` | A `String` | JSON, XML, CSV. The default choice |
| `BytesMessage` | Raw bytes | Protobuf, Avro, images, compressed payloads, anything binary |
| `MapMessage` | Name-value pairs of primitive types and `String` | Small structured records without a schema, rare in new code |
| `StreamMessage` | A sequence of primitive values, read back in order | Rare |
| `ObjectMessage` | A Java-serialized `Serializable` object | Avoid (see the pitfalls) |
| `Message` | No body | Signals where the headers and properties are the whole message |

```java
import jakarta.jms.BytesMessage;
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.JMSException;
import jakarta.jms.MapMessage;
import jakarta.jms.Message;
import jakarta.jms.ObjectMessage;
import jakarta.jms.Queue;
import jakarta.jms.StreamMessage;
import java.io.Serializable;
import java.nio.charset.StandardCharsets;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class BodyTypesDemo {
    record PaymentEvent(String paymentId, long amountCents) implements Serializable {}

    public static void main(String[] args) throws JMSException {
        ConnectionFactory factory =
                new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

        try (JMSContext context = factory.createContext()) {
            Queue queue = context.createQueue("body-types");

            MapMessage map = context.createMapMessage();
            map.setString("sku", "BOOK-42");
            map.setInt("quantity", 2);

            BytesMessage bytes = context.createBytesMessage();
            bytes.writeBytes("%PDF-1.7 ...".getBytes(StandardCharsets.US_ASCII));

            StreamMessage stream = context.createStreamMessage();
            stream.writeString("SENSOR-9");
            stream.writeDouble(21.5);

            ObjectMessage object = context.createObjectMessage(new PaymentEvent("PAY-1", 4999));

            for (Message m : new Message[] {context.createTextMessage("{\"orderId\":\"ORD-1\"}"), map, bytes, stream, object}) {
                context.createProducer().send(queue, m);
            }

            try (JMSConsumer consumer = context.createConsumer(queue)) {
                Message m;
                while ((m = consumer.receive(1000)) != null) {
                    String type = m.getClass().getSimpleName();
                    switch (m) {
                        case MapMessage mm -> System.out.println(type + ": sku=" + mm.getString("sku")
                                + " quantity=" + mm.getInt("quantity"));
                        case BytesMessage bm -> System.out.println(type + ": " + bm.getBodyLength() + " bytes");
                        case StreamMessage sm -> System.out.println(type + ": " + sm.readString() + " " + sm.readDouble());
                        case ObjectMessage om -> {
                            try {
                                System.out.println(type + ": " + om.getObject());
                            } catch (JMSException e) {
                                System.out.println(type + ": refused - " + e.getMessage());
                            }
                        }
                        default -> System.out.println(type + ": " + m.getBody(String.class));
                    }
                }
            }
        }
    }
}
```

Output (this program needs Java 21 for the pattern-matching `switch`):

```
ActiveMQTextMessage: {"orderId":"ORD-1"}
ActiveMQMapMessage: sku=BOOK-42 quantity=2
ActiveMQBytesMessage: 12 bytes
ActiveMQStreamMessage: SENSOR-9 21.5
ActiveMQObjectMessage: PaymentEvent[paymentId=PAY-1, amountCents=4999]
```

In practice, send `TextMessage` with JSON when people need to read the messages and different languages consume them, and `BytesMessage` with a schema format (Protobuf, Avro) when size, speed or strict contracts matter. In both cases, version the format: put a schema or type version in a property or in the body, so a consumer can tell old messages from new ones during a rolling deployment.

## Topics in Practice

This program shows the three common subscription behaviours on a price feed:

```java
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.Topic;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class PriceTopicDemo {
    static final ConnectionFactory FACTORY =
            new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

    public static void main(String[] args) {
        try (JMSContext publisher = FACTORY.createContext()) {
            Topic prices = publisher.createTopic("prices.eur-usd");

            // 1. Non-durable: a subscriber only sees messages published while it exists
            publisher.createProducer().send(prices, "1.0841");      // nobody is listening: dropped
            try (JMSConsumer live = publisher.createConsumer(prices)) {
                publisher.createProducer().send(prices, "1.0843");
                System.out.println("non-durable got " + drain(live));
            }

            // 2. Durable: the subscription keeps messages while its consumer is offline
            try (JMSContext dashboard = FACTORY.createContext()) {
                dashboard.setClientID("risk-dashboard");
                dashboard.createDurableConsumer(prices, "eur-usd-feed").close(); // subscribe, then go offline
                publisher.createProducer().send(prices, "1.0850");
                publisher.createProducer().send(prices, "1.0852");
                try (JMSConsumer back = dashboard.createDurableConsumer(prices, "eur-usd-feed")) {
                    System.out.println("durable got     " + drain(back));
                }
                dashboard.unsubscribe("eur-usd-feed");                  // delete the subscription
            }

            // 3. Shared durable: several consumers share one subscription, each message goes to one
            try (JMSContext nodeA = FACTORY.createContext(); JMSContext nodeB = FACTORY.createContext()) {
                JMSConsumer a = nodeA.createSharedDurableConsumer(prices, "pricing-service");
                JMSConsumer b = nodeB.createSharedDurableConsumer(prices, "pricing-service");
                for (int i = 0; i < 6; i++) {
                    publisher.createProducer().send(prices, "tick-" + i);
                }
                String fromA = drain(a), fromB = drain(b);
                System.out.println("shared A got    " + fromA);
                System.out.println("shared B got    " + fromB);
                a.close();
                b.close();
                nodeA.unsubscribe("pricing-service");
            }
        }
    }

    static String drain(JMSConsumer consumer) {
        StringBuilder sb = new StringBuilder("[");
        String body;
        while ((body = consumer.receiveBody(String.class, 500)) != null) {
            sb.append(sb.length() > 1 ? ", " : "").append(body);
        }
        return sb.append("]").toString();
    }
}
```

Output:

```
non-durable got [1.0843]
durable got     [1.0850, 1.0852]
shared A got    [tick-0, tick-2, tick-4]
shared B got    [tick-1, tick-3, tick-5]
```

- The first price, `1.0841`, was published while the topic had no subscription, so it is gone. Only `1.0843`, published while the non-durable consumer was open, arrived.
- The durable subscription `eur-usd-feed` stored both prices published while its consumer was closed and delivered them when it came back. The durable, unshared subscription requires a **client ID** on the connection (`setClientID`): the subscription is identified by client ID plus subscription name. Only one connection with a given client ID may be connected at a time, which is one reason shared durable subscriptions are easier to run on several instances.
- The two consumers on the shared subscription `pricing-service` split the six messages between them. Artemis alternated here; the exact split is up to the provider and the consumers' buffers.
- `unsubscribe` deletes a durable subscription. Without it, the broker keeps storing messages for a subscriber that may never return. That is a real operational problem, covered in the pitfalls.

## Receiving Messages

### Synchronous Receive

`receive()`, `receive(timeoutMillis)` and `receiveNoWait()` pull the next message on the calling thread. This is simple and gives you full control over threading and batching, but you need a loop and a thread per consumer. Spring's `DefaultMessageListenerContainer` is built on exactly this: a loop calling `receive(timeout)` in each consumer thread.

### Asynchronous Receive: MessageListener

`consumer.setMessageListener(listener)` makes the provider push messages to your listener on a provider thread. One session delivers to one listener at a time, so a listener isn't called concurrently by its own session: for parallelism, create several sessions, each with its own consumer and listener. The request/reply and message-group examples below use listeners.

Two rules from the spec are easy to break:

- Don't use a session's synchronous `receive` and its listeners at the same time.
- If a listener throws a `RuntimeException` in `AUTO_ACKNOWLEDGE` or `DUPS_OK_ACKNOWLEDGE` mode, the message is treated as not delivered and is redelivered immediately. Catch your exceptions and decide deliberately what failure means.

### Message Selectors

A selector is a filter on headers and properties, written in a subset of SQL-92's conditional syntax: comparisons, `AND`, `OR`, `NOT`, `IN`, `LIKE`, `BETWEEN`, `IS NULL` and arithmetic. Selectors cannot look at the body.

```java
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.Queue;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class SelectorDemo {
    public static void main(String[] args) {
        ConnectionFactory factory =
                new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

        try (JMSContext context = factory.createContext()) {
            Queue refunds = context.createQueue("refunds");

            send(context, refunds, "RF-1", "EU", 2_500);
            send(context, refunds, "RF-2", "US", 90_000);
            send(context, refunds, "RF-3", "EU", 150_000);
            send(context, refunds, "RF-4", "APAC", 120_000);

            String selector = "region IN ('EU', 'APAC') AND amountCents >= 100000";
            try (JMSConsumer bigRefunds = context.createConsumer(refunds, selector)) {
                String body;
                while ((body = bigRefunds.receiveBody(String.class, 500)) != null) {
                    System.out.println("needs approval: " + body);
                }
            }

            // Messages that did not match are still on the queue
            try (JMSConsumer rest = context.createConsumer(refunds)) {
                String body;
                while ((body = rest.receiveBody(String.class, 500)) != null) {
                    System.out.println("auto-approved:  " + body);
                }
            }
        }
    }

    static void send(JMSContext context, Queue queue, String refundId, String region, long amountCents) {
        context.createProducer()
                .setProperty("region", region)
                .setProperty("amountCents", amountCents)
                .send(queue, refundId);
    }
}
```

Output:

```
needs approval: RF-3
needs approval: RF-4
auto-approved:  RF-1
auto-approved:  RF-2
```

A selector on a **topic subscription** is cheap and useful: the broker only copies matching messages into the subscription. A selector on a **queue** is more expensive, because messages that don't match stay in the queue and the broker has to skip over them for each selective consumer. With deep queues and several selective consumers this gets slow, and a message that no consumer's selector matches stays forever. If you find yourself selecting on a queue to split traffic, separate queues (or a topic with filtered subscriptions) are usually the better design.

### Browsing

A `QueueBrowser` (`context.createBrowser(queue)`) iterates over the messages in a queue without consuming them. Use it for tooling and diagnostics, such as counting or inspecting dead letters. The view is a snapshot that may change as you read it, so don't build business logic on it. The transaction example below uses a browser to count messages.

## Delivery Options

### Persistent and Non-Persistent

A `PERSISTENT` message (the default) is stored by the broker before `send` returns, so it survives a broker restart. A `NON_PERSISTENT` message may be lost if the broker fails, and is much cheaper. Use non-persistent delivery for data where the next message replaces the last one: live prices, positions on a map, metrics. Use persistent delivery for anything a person or a ledger would miss.

Persistence is not a property of the queue: each message is persistent or not. A durable subscription with non-persistent messages still loses those messages on a broker restart.

### Priority

`setPriority(0..9)`. The spec says 0 to 4 are "normal" and 5 to 9 "expedited", and asks providers to deliver higher-priority messages first on a *best-effort* basis. Artemis orders messages waiting in a queue by priority:

```java
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.Queue;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class PriorityDemo {
    public static void main(String[] args) {
        ConnectionFactory factory =
                new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

        try (JMSContext context = factory.createContext()) {
            Queue tickets = context.createQueue("support-tickets");

            // Queued up while no consumer is connected
            context.createProducer().setPriority(1).send(tickets, "T-1 newsletter typo");
            context.createProducer().setPriority(4).send(tickets, "T-2 password reset");
            context.createProducer().setPriority(9).send(tickets, "T-3 payments down");
            context.createProducer().setPriority(4).send(tickets, "T-4 invoice question");

            try (JMSConsumer consumer = context.createConsumer(tickets)) {
                String body;
                while ((body = consumer.receiveBody(String.class, 500)) != null) {
                    System.out.println(body);
                }
            }
        }
    }
}
```

Output:

```
T-3 payments down
T-2 password reset
T-4 invoice question
T-1 newsletter typo
```

Messages of equal priority keep their order (T-2 before T-4). Priority only reorders messages that are waiting at the same moment. Messages already buffered in a consumer's prefetch, or arriving at an empty queue, are delivered as they come. If one class of work must never wait behind another, a separate queue with its own consumers is more reliable than priority.

### Time-to-Live and Delivery Delay

`setTimeToLive(ms)` sets `JMSExpiration`. An expired message is not delivered: the broker drops it, or moves it to an expiry queue if one is configured (Artemis's default configuration uses `ExpiryQueue`). Use it for messages that are worthless after a while: one-time passwords, quotes, "your driver is arriving" notifications.

`setDeliveryDelay(ms)` (JMS 2.0) keeps a message invisible until the delay has passed. It is a simple way to schedule work, such as an abandoned-cart reminder or a retry in five minutes.

```java
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.Message;
import jakarta.jms.Queue;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class DelayAndExpiryDemo {
    public static void main(String[] args) throws Exception {
        ConnectionFactory factory =
                new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

        try (JMSContext context = factory.createContext()) {
            Queue reminders = context.createQueue("cart-reminders");
            Queue otp = context.createQueue("otp-codes");

            // Delivery delay (JMS 2.0): invisible to consumers for 2 seconds
            long sentAt = System.currentTimeMillis();
            context.createProducer().setDeliveryDelay(2_000).send(reminders, "cart CART-88 abandoned");
            try (JMSConsumer consumer = context.createConsumer(reminders)) {
                System.out.println("immediately: " + consumer.receiveBody(String.class, 500));
                String body = consumer.receiveBody(String.class, 5_000);
                System.out.println("later: " + body + " after ~"
                        + Math.round((System.currentTimeMillis() - sentAt) / 1000.0) + " s");
            }

            // Time-to-live: a one-time password is useless after 1 second
            context.createProducer().setTimeToLive(1_000).send(otp, "OTP 482913 for user U-7");
            Thread.sleep(1_500);
            try (JMSConsumer consumer = context.createConsumer(otp)) {
                System.out.println("otp consumer got: " + consumer.receiveBody(String.class, 500));
            }
            try (JMSConsumer expired = context.createConsumer(context.createQueue("ExpiryQueue"))) {
                Message m = expired.receive(1_000);
                System.out.println("ExpiryQueue has: " + (m == null ? null : m.getBody(String.class)));
            }
        }
    }
}
```

Output:

```
immediately: null
later: cart CART-88 abandoned after ~2 s
otp consumer got: null
ExpiryQueue has: OTP 482913 for user U-7
```

Producer and broker clocks matter for both: expiration is an absolute timestamp computed on the sending side. A producer whose clock runs a minute fast sends messages that expire a minute early. Keep clocks synchronized.

### Asynchronous Send

A synchronous `send` of a persistent message waits until the broker has stored it, which means waiting for a disk sync and a network round trip. JMS 2.0's **asynchronous send** returns at once and reports the outcome later to a `CompletionListener`:

```java
import jakarta.jms.CompletionListener;
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSContext;
import jakarta.jms.JMSProducer;
import jakarta.jms.Message;
import jakarta.jms.Queue;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class AsyncSendDemo {
    static final int COUNT = 2_000;

    public static void main(String[] args) throws Exception {
        ConnectionFactory factory =
                new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

        try (JMSContext context = factory.createContext()) {
            Queue clicks = context.createQueue("click-events");

            // Synchronous: each persistent send waits for the broker's confirmation
            JMSProducer syncProducer = context.createProducer();
            long start = System.nanoTime();
            for (int i = 0; i < COUNT; i++) {
                syncProducer.send(clicks, "{\"page\":\"/checkout\",\"seq\":" + i + "}");
            }
            System.out.println("sync:           " + elapsedMs(start) + " ms");

            // Asynchronous: send returns at once, the listener hears about each confirmation
            CountDownLatch confirmed = new CountDownLatch(COUNT);
            CompletionListener listener = new CompletionListener() {
                @Override
                public void onCompletion(Message message) {
                    confirmed.countDown();
                }

                @Override
                public void onException(Message message, Exception exception) {
                    System.err.println("not stored, retry or record it: " + exception);
                    confirmed.countDown();
                }
            };
            JMSProducer asyncProducer = context.createProducer().setAsync(listener);
            start = System.nanoTime();
            for (int i = 0; i < COUNT; i++) {
                asyncProducer.send(clicks, "{\"page\":\"/checkout\",\"seq\":" + i + "}");
            }
            boolean all = confirmed.await(30, TimeUnit.SECONDS);
            System.out.println("async:          " + elapsedMs(start) + " ms, all confirmed: " + all);
        }

        // Transacted: the broker syncs to disk once per commit, here once per 100 messages
        try (JMSContext tx = factory.createContext(JMSContext.SESSION_TRANSACTED)) {
            Queue clicks = tx.createQueue("click-events");
            JMSProducer producer = tx.createProducer();
            long start = System.nanoTime();
            for (int i = 0; i < COUNT; i++) {
                producer.send(clicks, "{\"page\":\"/checkout\",\"seq\":" + i + "}");
                if ((i + 1) % 100 == 0) {
                    tx.commit();
                }
            }
            tx.commit();
            System.out.println("batches of 100: " + elapsedMs(start) + " ms");
        }
    }

    static long elapsedMs(long startNanos) {
        return TimeUnit.NANOSECONDS.toMillis(System.nanoTime() - startNanos);
    }
}
```

Output on my laptop, with the broker on the same machine and syncing its journal to disk:

```
sync:           9138 ms
async:          59 ms, all confirmed: true
batches of 100: 169 ms
```

Two thousand synchronous sends took over nine seconds, about 4.5 ms each, almost all of it waiting for the disk. Asynchronous send, and sending in a transaction that commits every 100 messages, both let the broker sync many messages at once. Your numbers will differ, but the ratio is typical.

The catch with asynchronous send is that `send` returning no longer means the message is safe. Until `onCompletion` is called, a broker failure can lose it, so the application has to track outstanding messages and handle `onException` by retrying or recording the failure. The spec also says not to modify a message until its completion listener has been called, and forbids a listener from closing, committing or rolling back its own session or context.

## Acknowledgement Modes

When a consumer receives a message, the broker can't forget the message until the consumer **acknowledges** it. Acknowledgement is the core of reliability in JMS: a message that was delivered but not acknowledged is redelivered when the session recovers, the consumer closes, or the connection fails.

| Mode | Who acknowledges | When | Trade-off |
|---|---|---|---|
| `AUTO_ACKNOWLEDGE` (1) | The session | When `receive` returns, or when `onMessage` returns normally | Simple; a crash during processing in a listener loses nothing, but a crash after `receive` returns and before your code finishes does lose the message |
| `CLIENT_ACKNOWLEDGE` (2) | Your code, `message.acknowledge()` or `context.acknowledge()` | When you call it | Control over when; acknowledges **every** message consumed by the session so far |
| `DUPS_OK_ACKNOWLEDGE` (3) | The session, lazily | In batches, whenever it suits the provider | Fastest of the three; duplicates after a failure are expected |
| `SESSION_TRANSACTED` (0) | `commit()` | On commit, together with any messages sent in the session | The strongest guarantee within one broker |

Providers add their own modes. Artemis has `INDIVIDUAL_ACKNOWLEDGE` (`ActiveMQJMSConstants.INDIVIDUAL_ACKNOWLEDGE`, value 101), and ActiveMQ Classic has one of the same name, where `acknowledge()` acknowledges only that message.

The surprise in `CLIENT_ACKNOWLEDGE` is in its scope:

```java
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.JMSException;
import jakarta.jms.Message;
import jakarta.jms.Queue;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class ClientAcknowledgeDemo {
    static final ConnectionFactory FACTORY =
            new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

    public static void main(String[] args) throws JMSException {
        try (JMSContext context = FACTORY.createContext(JMSContext.CLIENT_ACKNOWLEDGE)) {
            Queue emails = context.createQueue("emails");
            for (String to : new String[] {"asha@example.com", "ben@example.com", "chen@example.com"}) {
                context.createProducer().send(emails, to);
            }

            try (JMSConsumer consumer = context.createConsumer(emails)) {
                Message first = consumer.receive(1000);
                System.out.println("received " + first.getBody(String.class));

                // Not acknowledged: recover() redelivers everything unacknowledged in this session
                context.recover();
                Message again = consumer.receive(1000);
                System.out.println("after recover: " + again.getBody(String.class)
                        + " redelivered=" + again.getJMSRedelivered()
                        + " JMSXDeliveryCount=" + again.getIntProperty("JMSXDeliveryCount"));

                Message second = consumer.receive(1000);
                Message third = consumer.receive(1000);
                System.out.println("received " + second.getBody(String.class) + ", " + third.getBody(String.class));

                // Acknowledging ONE message acknowledges EVERY message this session has consumed
                again.acknowledge();
            }
        }

        try (JMSContext fresh = FACTORY.createContext()) {
            try (JMSConsumer check = fresh.createConsumer(fresh.createQueue("emails"))) {
                System.out.println("left on queue: " + check.receiveBody(String.class, 500));
            }
        }
    }
}
```

Output:

```
received asha@example.com
after recover: asha@example.com redelivered=true JMSXDeliveryCount=2
received ben@example.com, chen@example.com
left on queue: null
```

`recover()` redelivered the unacknowledged message, with `JMSRedelivered` set and the delivery count raised to 2. Then `again.acknowledge()` was called on the message for Asha alone, but it acknowledged all three messages the session had consumed: when a fresh context looked, the queue was empty. If you want per-message acknowledgement, use a session per worker, a transacted session, or the provider's individual acknowledge mode.

## Transactions

### Local Transactions: A Transacted Session

A session created with `SESSION_TRANSACTED` groups everything it does into a transaction: the messages it receives and the messages it sends. `commit()` acknowledges the received messages and makes the sent ones visible, all at once. `rollback()` discards the sent messages and returns the received ones to the broker for redelivery.

That is enough for the common **consume-transform-produce** step: take a payment, write a ledger entry, and never end up with one without the other.

```java
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.JMSException;
import jakarta.jms.Message;
import jakarta.jms.Queue;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class TransactedSessionDemo {
    static final ConnectionFactory FACTORY =
            new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

    public static void main(String[] args) throws JMSException {
        try (JMSContext setup = FACTORY.createContext()) {
            setup.createProducer().send(setup.createQueue("payments"), "PAY-501:4999");
        }

        try (JMSContext tx = FACTORY.createContext(JMSContext.SESSION_TRANSACTED)) {
            Queue payments = tx.createQueue("payments");
            Queue ledger = tx.createQueue("ledger");

            try (JMSConsumer consumer = tx.createConsumer(payments)) {
                // Attempt 1: consume, produce, then fail -> both are undone
                Message m = consumer.receive(1000);
                tx.createProducer().send(ledger, "DEBIT " + m.getBody(String.class));
                tx.rollback();
                System.out.println("rolled back: ledger size = " + count(ledger));

                // Attempt 2: the same message comes back, marked as redelivered
                m = consumer.receive(1000);
                System.out.println("redelivered=" + m.getJMSRedelivered()
                        + " JMSXDeliveryCount=" + m.getIntProperty("JMSXDeliveryCount"));
                tx.createProducer().send(ledger, "DEBIT " + m.getBody(String.class));
                tx.commit();   // the receive and the send become visible together
            }
            System.out.println("committed:   ledger size = " + count(ledger) + ", payments size = "
                    + count(payments));
        }
    }

    /** Counts messages without consuming them, using a QueueBrowser. */
    static int count(Queue queue) {
        try (JMSContext browserContext = FACTORY.createContext()) {
            var browser = browserContext.createBrowser(queue);
            int n = 0;
            for (var e = browser.getEnumeration(); e.hasMoreElements(); e.nextElement()) {
                n++;
            }
            return n;
        } catch (JMSException e) {
            throw new IllegalStateException(e);
        }
    }
}
```

Output:

```
rolled back: ledger size = 0
redelivered=true JMSXDeliveryCount=2
committed:   ledger size = 1, payments size = 0
```

After the rollback, the ledger entry was never visible to anyone, and the payment came back with `JMSRedelivered=true`. After the commit, the ledger has one entry and the payment queue is empty.

A transaction starts implicitly after the previous `commit` or `rollback`; there is no `begin`. A transacted session always has a transaction open, so remember to commit after the last message, and keep transactions short: messages received in an open transaction are locked to that session.

### The Dual-Write Problem

A local JMS transaction covers only the broker. The most common real need, though, is "update the database **and** send a message", and two separate transactions can't do that atomically:

- Commit the database, then send: if the process dies between the two, the order exists but nobody hears about it.
- Send, then commit the database: if the commit fails, consumers react to an order that doesn't exist.

There are three ways out.

1. **XA (distributed) transactions.** JMS defines `XAConnectionFactory`, `XAConnection` and `XASession`, which let a JTA transaction manager (your application server's, or a standalone one such as Narayana or Atomikos) run a two-phase commit across the database and the broker. It works, and it is what application servers have done for decades, but it costs extra round trips and disk syncs on every transaction, makes the transaction manager's log critical state, and leaves you with "in-doubt" transactions to resolve when something fails at the wrong moment. Many teams decide it isn't worth it.
2. **Best-effort one-phase commit.** Commit the two resources one after the other, in the order that makes failures recoverable, and make the consumer tolerate the remaining duplicates. For a listener that reads a message and writes to the database, that means committing the database first and the JMS session second: a crash in between redelivers a message whose work is already done, which an idempotent consumer ignores. Spring does this for you, as shown later.
3. **The transactional outbox.** For a producer, write the message into an `outbox` table in the same database transaction as the business change, and have a separate relay send outbox rows to the broker. The database transaction is the only one that has to be atomic. The relay may send a row twice (if it dies after sending and before marking the row sent), so consumers must be idempotent. A Spring version is shown later.

Options 2 and 3 both end with the same requirement, which deserves its own section.

## Redelivery, Poison Messages and Dead Letters

### Why Duplicates Happen

JMS can promise that a persistent message is not lost. It can't promise that it is processed **exactly once**, because a consumer can do its work and then fail before the acknowledgement reaches the broker. The broker has no way to tell "processed but not acknowledged" from "not processed", so it redelivers. Duplicates also come from producers: a `send` that times out may or may not have been stored, and the safe reaction is to send again.

So the practical guarantee is **at least once**, and the consumer's job is to make the second delivery harmless. That is an **idempotent consumer**:

- Make the operation naturally idempotent where you can: "set status to SHIPPED" can run twice; "add 10 to the balance" can't.
- Otherwise, record a key for each processed message in the same database transaction as the work, with a unique constraint, and skip messages whose key is already recorded.
- Use a **business key** (order ID, payment ID, or an idempotency key the producer puts in a property), not `JMSMessageID`. A producer that resends after a timeout creates a new message with a new message ID.
- Check `JMSRedelivered` or `JMSXDeliveryCount` only as a hint: a message with `JMSRedelivered=false` can still be a duplicate sent twice by its producer.

### Poison Messages and Dead-Letter Queues

A message that fails every time, because its payload is invalid or it triggers a bug, is a **poison message**. Without a limit, a transacted consumer would roll it back and get it again forever, blocking or slowing everything behind it.

Brokers stop that by counting deliveries. When the count passes a limit, the message moves to a **dead-letter queue** (DLQ). JMS doesn't standardize any of this, so the details vary:

| Provider | Default attempts | Default DLQ | Redelivery delay |
|---|---|---|---|
| Apache Artemis | 10 (`max-delivery-attempts`) | Whatever `dead-letter-address` says; the default `broker.xml` uses `DLQ`. With no dead-letter address, the message is dropped after the last attempt | `redelivery-delay`, with an optional multiplier and maximum for back-off |
| ActiveMQ Classic | 6 redeliveries, counted by the client's `RedeliveryPolicy` | One shared `ActiveMQ.DLQ`, configurable per destination | Set in the client's `RedeliveryPolicy` |
| IBM MQ | The queue's backout threshold | The queue's backout requeue queue, if set | Application or MQ configuration |

Watching a poison message reach the DLQ in Artemis:

```java
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.JMSException;
import jakarta.jms.Message;
import jakarta.jms.Queue;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class PoisonMessageDemo {
    public static void main(String[] args) throws JMSException {
        ConnectionFactory factory =
                new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

        try (JMSContext context = factory.createContext(JMSContext.SESSION_TRANSACTED)) {
            Queue orders = context.createQueue("order-events");
            context.createProducer().send(orders, "{\"orderId\":\"ORD-9\",\"total\":\"twelve\"}");
            context.commit();

            try (JMSConsumer consumer = context.createConsumer(orders)) {
                Message m;
                while ((m = consumer.receive(1000)) != null) {
                    int attempt = m.getIntProperty("JMSXDeliveryCount");
                    try {
                        parseTotal(m.getBody(String.class));
                        context.commit();
                    } catch (NumberFormatException e) {
                        System.out.println("attempt " + attempt + " failed: " + e.getMessage());
                        context.rollback();          // put it back; the broker counts the delivery
                    }
                }
            }

            try (JMSConsumer dlq = context.createConsumer(context.createQueue("DLQ"))) {
                Message dead = dlq.receive(1000);
                System.out.println("in DLQ: " + dead.getBody(String.class)
                        + " (from " + dead.getStringProperty("_AMQ_ORIG_ADDRESS") + ")");
                context.commit();
            }
        }
    }

    static long parseTotal(String json) {
        String total = json.replaceAll(".*\"total\":\"([^\"]*)\".*", "$1");
        return Long.parseLong(total);
    }
}
```

Output:

```
attempt 1 failed: For input string: "twelve"
attempt 2 failed: For input string: "twelve"
attempt 3 failed: For input string: "twelve"
attempt 4 failed: For input string: "twelve"
attempt 5 failed: For input string: "twelve"
attempt 6 failed: For input string: "twelve"
attempt 7 failed: For input string: "twelve"
attempt 8 failed: For input string: "twelve"
attempt 9 failed: For input string: "twelve"
attempt 10 failed: For input string: "twelve"
in DLQ: {"orderId":"ORD-9","total":"twelve"} (from order-events)
```

Practical rules for dead letters:

- **Configure the DLQ explicitly** for each important address, and alert on its depth. A DLQ that fills quietly is data loss in slow motion.
- **Separate permanent from temporary failures.** Retrying a malformed message ten times wastes ten attempts and delays the messages behind it. When the failure is permanent (validation error, unknown type), send the message to a DLQ or "parking" queue yourself and commit; retry only temporary failures (timeouts, a database failover).
- **Add a redelivery delay with back-off** for temporary failures. Ten retries within a few milliseconds, as above, won't outlast a 30-second database failover.
- **Keep the original message intact**, plus the error and the source address, so someone can fix the cause and replay it. Artemis records the source in `_AMQ_ORIG_ADDRESS`.

## Ordering

The spec makes one ordering promise: messages **sent by one session to one destination** are received in the order they were sent, among messages of the same delivery mode and priority. It promises nothing about messages from different sessions, about messages of different priorities, or about the order in which different consumers finish their work.

The last point is the one that matters in practice. With one consumer, a queue is FIFO. With three consumers, message 1 may go to a slow consumer while message 2 finishes on a fast one, and a redelivered message arrives after the ones sent after it. If "account opened" must be processed before "deposit", you need more than a queue.

### Message Groups

A **message group** keeps per-key order while still spreading load. Every message with the same `JMSXGroupID` goes to the same consumer, while different groups spread across consumers. Artemis, ActiveMQ Classic and several other providers support it. It is defined by the provider, not required by the spec, though the property name is standard.

```java
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.JMSException;
import jakarta.jms.Queue;
import java.util.ArrayList;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class MessageGroupsDemo {
    public static void main(String[] args) throws Exception {
        ConnectionFactory factory =
                new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");
        Map<String, List<String>> seenByAccount = new ConcurrentHashMap<>();
        Map<String, String> workerByAccount = new ConcurrentHashMap<>();
        CountDownLatch done = new CountDownLatch(12);
        List<JMSContext> workers = new ArrayList<>();

        // Three competing consumers, each with its own context (one session = one thread)
        for (int w = 1; w <= 3; w++) {
            String worker = "worker-" + w;
            JMSContext context = factory.createContext();
            workers.add(context);
            JMSConsumer consumer = context.createConsumer(context.createQueue("account-events"));
            consumer.setMessageListener(message -> {
                try {
                    String account = message.getStringProperty("JMSXGroupID");
                    seenByAccount.computeIfAbsent(account, a -> new CopyOnWriteArrayList<>()).add(message.getBody(String.class));
                    workerByAccount.merge(account, worker, (a, b) -> a.equals(b) ? a : a + "+" + b);
                } catch (JMSException e) {
                    throw new RuntimeException(e);
                }
                done.countDown();
            });
        }

        try (JMSContext producer = factory.createContext()) {
            Queue events = producer.createQueue("account-events");
            String[] steps = {"opened", "deposit", "withdrawal", "closed"};
            for (String step : steps) {
                for (String account : new String[] {"ACC-1", "ACC-2", "ACC-3"}) {
                    producer.createProducer()
                            .setProperty("JMSXGroupID", account)   // all events of an account stay together
                            .send(events, step);
                }
            }
        }

        done.await(10, TimeUnit.SECONDS);
        new TreeMap<>(seenByAccount).forEach((account, steps) ->
                System.out.println(account + " handled by " + workerByAccount.get(account) + ": " + steps));
        workers.forEach(JMSContext::close);
    }
}
```

Output (which worker gets which account varies between runs):

```
ACC-1 handled by worker-1: [opened, deposit, withdrawal, closed]
ACC-2 handled by worker-2: [opened, deposit, withdrawal, closed]
ACC-3 handled by worker-3: [opened, deposit, withdrawal, closed]
```

If a group were ever split, the output would show two workers joined with `+`. It never was: the producer interleaved the accounts, the three workers ran in parallel, and each account's four events stayed together and in order.

Things to know about groups:

- The broker pins a group to a consumer until that consumer closes. Then the group moves, and a message that was in flight on the old consumer can be redelivered to the new one after later messages. Per-key ordering holds in normal operation but bends during failures, so make consumers tolerate an occasional out-of-order event (for example, by ignoring events with an older version number).
- A busy group can't be split: if one key gets most of the traffic, its consumer is the bottleneck.
- Artemis can also make a whole queue **exclusive**, delivering to one consumer at a time with the others on standby. That gives total order with failover, at the cost of all parallelism.

This is the same per-key ordering that Kafka provides with partitions. Kafka gets it from its log structure, as explained in *[How Apache Kafka Works](/blog/how-apache-kafka-works)*; JMS brokers get it from routing.

## Request/Reply

Messaging is asynchronous, but sometimes a caller needs an answer: a stock check, a price quote, a credit decision. JMS has headers for it: the requester puts a reply destination in `JMSReplyTo` and an ID in `JMSCorrelationID`, and the responder copies the correlation ID to its reply.

```java
import jakarta.jms.ConnectionFactory;
import jakarta.jms.JMSConsumer;
import jakarta.jms.JMSContext;
import jakarta.jms.JMSException;
import jakarta.jms.Message;
import jakarta.jms.Queue;
import jakarta.jms.TemporaryQueue;
import java.util.UUID;
import org.apache.activemq.artemis.jms.client.ActiveMQConnectionFactory;

public class RequestReplyDemo {
    static final ConnectionFactory FACTORY =
            new ActiveMQConnectionFactory("tcp://localhost:61616", "artemis", "artemis");

    public static void main(String[] args) throws Exception {
        // --- Service side: answers stock queries asynchronously with a MessageListener
        JMSContext service = FACTORY.createContext();
        Queue requests = service.createQueue("inventory.stock-requests");
        JMSConsumer requestConsumer = service.createConsumer(requests);
        requestConsumer.setMessageListener(request -> {
            try {
                String sku = request.getBody(String.class);
                int available = sku.startsWith("BOOK") ? 12 : 0;
                service.createProducer()
                        .setJMSCorrelationID(request.getJMSCorrelationID())
                        .send(request.getJMSReplyTo(), sku + "=" + available);
            } catch (JMSException e) {
                e.printStackTrace();
            }
        });

        // --- Client side: send a request and wait for the matching reply
        try (JMSContext client = FACTORY.createContext()) {
            TemporaryQueue replyQueue = client.createTemporaryQueue();   // lives as long as the connection
            try (JMSConsumer replies = client.createConsumer(replyQueue)) {
                for (String sku : new String[] {"BOOK-42", "LAMP-7"}) {
                    String correlationId = UUID.randomUUID().toString();
                    client.createProducer()
                            .setJMSReplyTo(replyQueue)
                            .setJMSCorrelationID(correlationId)
                            .send(requests, sku);

                    Message reply = replies.receive(2000);     // always use a timeout
                    if (reply == null) {
                        System.out.println(sku + ": no reply in time");
                    } else if (correlationId.equals(reply.getJMSCorrelationID())) {
                        System.out.println("reply: " + reply.getBody(String.class));
                    }
                }
            }
        }
        service.close();
    }
}
```

Output:

```
reply: BOOK-42=12
reply: LAMP-7=0
```

Notes on request/reply:

- A **temporary queue** exists only as long as the connection that created it, and only that connection can consume from it. It's a good reply destination for one requester. Create one per connection and reuse it, as above; creating a temporary queue per request costs a broker round trip each time.
- With many requesters sharing one reply queue, each requester consumes only its replies with a selector such as `JMSCorrelationID = '...'`, which brings back the cost of selectors on queues. One temporary queue per instance is usually simpler.
- **Always use a timeout**, and decide what a late reply means: the responder may still do the work after the requester has given up.
- If most calls are request/reply, ask whether an HTTP or gRPC call would be simpler. Messaging earns its place here when the responder can be down for a while, when requests must survive restarts, or when you want load spread across many responders without a load balancer.

Spring's `JmsTemplate.sendAndReceive` and `JmsClient.sendAndReceive` wrap this pattern.

## Spring JMS

Most JMS code written today runs in Spring applications. Spring adds:

- `JmsTemplate`, the long-standing synchronous helper for sending and receiving, which handles resources and exceptions.
- `JmsClient` (new in Spring Framework 7), a fluent API on the same infrastructure.
- `@JmsListener` and **listener containers**, which run consumers on threads, manage sessions, transactions and reconnection, and convert messages to method arguments.
- **Message converters** between Java objects and JMS messages.

### Setup

With Spring Boot, the Artemis starter brings the client, Spring JMS and auto-configuration:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-artemis</artifactId>
</dependency>
```

Boot configures a `ConnectionFactory`, a `JmsTemplate`, a `JmsClient` and a default listener container factory. With `org.apache.artemis:artemis-jakarta-server` on the classpath as well, Boot starts an embedded broker inside the application, which is handy for tests and demos. The examples here connect to the broker from earlier instead:

```yaml
spring:
  artemis:
    mode: native
    broker-url: tcp://localhost:61616
    user: artemis
    password: artemis
  jms:
    listener:
      min-concurrency: 2
      max-concurrency: 8
```

The example service below receives "order placed" events, charges each order once, and dead-letters invalid ones. The event is a record:

```java
package com.example.orders;

public record OrderPlaced(String orderId, String customerId, long totalCents) {}
```

### Message Conversion

By default, Spring's `SimpleMessageConverter` turns a `String` into a `TextMessage`, a `byte[]` into a `BytesMessage`, a `Map` into a `MapMessage`, and any other `Serializable` object into an `ObjectMessage`. That last rule is the one to avoid. Define a JSON converter and Boot uses it for the template, the client and the listeners:

```java
package com.example.orders;

import jakarta.jms.ConnectionFactory;
import org.springframework.boot.jms.autoconfigure.DefaultJmsListenerContainerFactoryConfigurer;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.jms.config.DefaultJmsListenerContainerFactory;
import org.springframework.jms.support.converter.JacksonJsonMessageConverter;
import org.springframework.jms.support.converter.MessageConverter;
import org.springframework.jms.support.converter.MessageType;

@Configuration
public class JmsConfig {

    /** Send and receive objects as JSON in TextMessages, never as Java serialization. */
    @Bean
    MessageConverter jacksonJmsMessageConverter() {
        JacksonJsonMessageConverter converter = new JacksonJsonMessageConverter();
        converter.setTargetType(MessageType.TEXT);
        converter.setTypeIdPropertyName("_type");
        return converter;
    }

    /** A second factory for topics: durable, shared subscriptions. */
    @Bean
    DefaultJmsListenerContainerFactory topicListenerFactory(
            ConnectionFactory connectionFactory, DefaultJmsListenerContainerFactoryConfigurer configurer) {
        DefaultJmsListenerContainerFactory factory = new DefaultJmsListenerContainerFactory();
        configurer.configure(factory, connectionFactory);   // keep Boot's defaults (converter, transactions...)
        factory.setPubSubDomain(true);
        factory.setSubscriptionDurable(true);
        factory.setSubscriptionShared(true);
        return factory;
    }
}
```

`JacksonJsonMessageConverter` is the Jackson 3 converter in Spring Framework 7; `MappingJackson2MessageConverter` is its Jackson 2 predecessor. `setTypeIdPropertyName("_type")` writes the Java class name into a `_type` property so a receiver knows what to deserialize into. That couples consumers to the producer's class names, so for messages crossing team boundaries, many teams map type IDs to logical names with `setTypeIdMappings`.

### Sending with JmsClient

```java
package com.example.orders;

import org.springframework.jms.core.JmsClient;
import org.springframework.stereotype.Service;

@Service
public class OrderPublisher {

    private final JmsClient jmsClient;

    public OrderPublisher(JmsClient jmsClient) {
        this.jmsClient = jmsClient;
    }

    public void publish(OrderPlaced event) {
        jmsClient.destination("orders.placed")
                .withDeliveryPersistent(true)
                .send(event);
    }
}
```

`withDeliveryPersistent`, `withPriority`, `withTimeToLive` and `withDeliveryDelay` set quality of service for one send. `JmsTemplate` remains available and is what `JmsClient` uses underneath. Its methods are `convertAndSend`, `send` with a `MessageCreator`, `receiveAndConvert` and `browse`.

`JmsClient.destination(String)` resolves names as queues, because Spring's default destination type is a queue. To publish to a topic, give the client a template with `pubSubDomain` set:

```java
package com.example.orders;

import jakarta.jms.ConnectionFactory;
import org.springframework.jms.core.JmsClient;
import org.springframework.jms.core.JmsTemplate;
import org.springframework.jms.support.converter.MessageConverter;
import org.springframework.stereotype.Service;

@Service
public class TopicPublisher {
    private final JmsClient topics;

    public TopicPublisher(ConnectionFactory connectionFactory, MessageConverter converter) {
        JmsTemplate template = new JmsTemplate(connectionFactory);
        template.setPubSubDomain(true);          // names now resolve to topics
        template.setMessageConverter(converter);
        this.topics = JmsClient.create(template);
    }

    public void publish(OrderPlaced event) {
        topics.destination("orders.events").send(event);
    }
}
```

### Receiving with @JmsListener

```java
package com.example.orders;

import org.springframework.dao.DuplicateKeyException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jms.annotation.JmsListener;
import org.springframework.messaging.handler.annotation.Header;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Component
public class PaymentListener {

    private final JdbcTemplate jdbc;
    private final PaymentGateway gateway;

    public PaymentListener(JdbcTemplate jdbc, PaymentGateway gateway) {
        this.jdbc = jdbc;
        this.gateway = gateway;
    }

    @JmsListener(destination = "orders.placed", id = "payments")
    @Transactional
    public void onOrderPlaced(OrderPlaced order, @Header("JMSXDeliveryCount") int deliveryCount) {
        if (order.totalCents() <= 0) {
            // Throwing rolls back the JMS session: the broker redelivers, then dead-letters
            throw new IllegalArgumentException("invalid total for " + order.orderId()
                    + " (attempt " + deliveryCount + ")");
        }
        try {
            // The business key, not JMSMessageID: a producer retry creates a new message ID
            jdbc.update("INSERT INTO processed_orders (order_id) VALUES (?)", order.orderId());
        } catch (DuplicateKeyException alreadyDone) {
            System.out.println("skipping duplicate " + order.orderId());
            return;
        }
        gateway.charge(order.customerId(), order.totalCents(), order.orderId());
    }
}
```

```java
package com.example.orders;

import org.springframework.stereotype.Component;

@Component
public class PaymentGateway {
    public void charge(String customerId, long cents, String idempotencyKey) {
        System.out.println("charging " + customerId + " " + cents + " cents for " + idempotencyKey);
    }
}
```

And a topic listener, using the shared durable factory defined in `JmsConfig`:

```java
package com.example.orders;

import org.springframework.jms.annotation.JmsListener;
import org.springframework.stereotype.Component;

@Component
public class AnalyticsListener {

    @JmsListener(destination = "orders.events", containerFactory = "topicListenerFactory",
                 subscription = "analytics")
    public void onOrderEvent(OrderPlaced order) {
        System.out.println("analytics saw " + order.orderId());
    }
}
```

The application, with a runner that publishes an order, a duplicate of it, a poison order, a topic event and an outbox event (the outbox is shown in the next section):

```java
package com.example.orders;

import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling
public class OrderServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(OrderServiceApplication.class, args);
    }

    @Bean
    CommandLineRunner demo(OrderPublisher publisher, TopicPublisher topicPublisher, CheckoutService checkout) {
        return args -> {
            publisher.publish(new OrderPlaced("ORD-1001", "CUST-7", 4_999));
            publisher.publish(new OrderPlaced("ORD-1001", "CUST-7", 4_999));   // a producer retry
            publisher.publish(new OrderPlaced("ORD-1002", "CUST-9", 0));       // poison message
            Thread.sleep(500);
            topicPublisher.publish(new OrderPlaced("ORD-1003", "CUST-2", 1_200));
            checkout.checkout(new OrderPlaced("ORD-2001", "CUST-4", 15_000));
        };
    }
}
```

Output (Spring's log lines and stack traces trimmed):

```
charging CUST-7 4999 cents for ORD-1001
skipping duplicate ORD-1001
WARN ... DefaultMessageListenerContainer : Execution of JMS message listener failed, and no ErrorHandler has been set.
Caused by: java.lang.IllegalArgumentException: invalid total for ORD-1002 (attempt 1)
...
Caused by: java.lang.IllegalArgumentException: invalid total for ORD-1002 (attempt 10)
analytics saw ORD-1003
charging CUST-4 15000 cents for ORD-2001
```

The poison order then sits in `DLQ` as a `TextMessage` with the JSON body and `_type=com.example.orders.OrderPlaced`, ready to inspect and replay.

How this works:

- **Arguments are resolved from the message.** The payload is converted to the parameter type, `@Header` injects headers and properties, and you can also take the raw `jakarta.jms.Message`, the `Session`, or a Spring `Message<T>`.
- **Boot's listener sessions are transacted by default.** When there is no JTA transaction manager, Spring Boot sets `sessionTransacted` on the listener container factory (`spring.jms.listener.session.transacted` defaults to true). An exception from the method rolls back the session, and the broker redelivers. That's why the poison order was tried ten times and then dead-lettered with no extra code.
- **The database commits before the JMS session.** `@Transactional` on the listener runs a database transaction inside the container's JMS transaction. It commits when the method returns; the container commits the JMS session after that. A crash between the two redelivers a message whose database work is already committed, and the `processed_orders` check turns that duplicate into a no-op. That's the best-effort one-phase commit described earlier, and it is why the idempotency check belongs in the same database transaction as the work.
- **Return values become replies.** A listener method that returns a value sends it to the request's `JMSReplyTo`, or to the destination named in `@SendTo`.
- **An `ErrorHandler`** on the container factory sees the exceptions (the warning above asks for one). Use it for logging and metrics, not for retry logic, which belongs to the broker's redelivery settings.

### Listener Containers

`@JmsListener` methods run in a **listener container** created by a `JmsListenerContainerFactory`. Spring has two:

| | `DefaultMessageListenerContainer` (DMLC) | `SimpleMessageListenerContainer` |
|---|---|---|
| How it consumes | Its own threads call `receive(timeout)` in a loop | Registers a `MessageListener`; the provider's threads call it |
| Concurrency | Dynamic, between a minimum and a maximum (`"2-8"`) | Fixed number of sessions |
| Transactions | Local transacted sessions, or an external transaction manager including JTA/XA | Local transacted sessions only |
| Reconnection | Recovers on its own after the broker goes away, retrying with back-off | Re-initializes when the connection's `ExceptionListener` reports a failure |
| Use it | By default; this is what Boot configures | When you want provider-driven threading and no external transactions |

Settings worth knowing on the DMLC (each has a `spring.jms.listener.*` property in Boot):

- **Concurrency**: `min-concurrency` and `max-concurrency`, or `concurrency = "2-8"` on the annotation. Extra consumers start when messages keep arriving and stop when they go idle. For a topic, concurrency above 1 needs a **shared** subscription: otherwise each extra consumer is a separate non-durable subscription that gets every message, and a durable unshared subscription allows only one consumer anyway.
- **`receive-timeout`** (1 s by default): how long each receive call blocks. It bounds how quickly the container shuts down.
- **`max-messages-per-task`**: how many messages a consumer thread handles before giving its thread back to the task executor.
- **Cache level**: the DMLC caches its own connection, session and consumer when no external transaction manager is involved. Boot's `ConnectionFactory` bean is a `CachingConnectionFactory` around the provider's factory, with session and producer caching on and consumer caching off (`spring.jms.cache.consumers=false`). Keep consumer caching off with the DMLC: a cached consumer stays open after its thread stops, holding prefetched messages that nobody processes.

### A Transactional Outbox with Spring

Producers face the dual-write problem directly. In an order service that saves the order and then calls `jmsClient.send(...)`, a crash between the two loses the event, and a failed commit after the send announces an order that doesn't exist. The outbox moves the send out of the business transaction.

The tables (in the example they live in `schema.sql`, alongside `processed_orders`):

```sql
CREATE TABLE processed_orders (
    order_id     VARCHAR(40) PRIMARY KEY,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
    order_id    VARCHAR(40) PRIMARY KEY,
    customer_id VARCHAR(40) NOT NULL,
    total_cents BIGINT      NOT NULL
);

CREATE TABLE outbox (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    destination VARCHAR(200) NOT NULL,
    type        VARCHAR(200) NOT NULL,
    payload     VARCHAR(4000) NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sent_at     TIMESTAMP
);
```

The business transaction writes the order and its event together, and never touches the broker:

```java
package com.example.orders;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.json.JsonMapper;

@Service
public class CheckoutService {

    private final JdbcTemplate jdbc;
    private final JsonMapper json;

    public CheckoutService(JdbcTemplate jdbc, JsonMapper json) {
        this.jdbc = jdbc;
        this.json = json;
    }

    /** The order row and the event row commit or roll back together. No broker call here. */
    @Transactional
    public void checkout(OrderPlaced order) {
        jdbc.update("INSERT INTO orders (order_id, customer_id, total_cents) VALUES (?, ?, ?)",
                order.orderId(), order.customerId(), order.totalCents());
        jdbc.update("INSERT INTO outbox (destination, type, payload) VALUES (?, ?, ?)",
                "orders.placed", OrderPlaced.class.getName(), json.writeValueAsString(order));
    }
}
```

A relay polls the outbox and sends the rows (scheduling is switched on by `@EnableScheduling` on the application class):

```java
package com.example.orders;

import jakarta.jms.TextMessage;
import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jms.core.JmsTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
public class OutboxRelay {

    private final JdbcTemplate jdbc;
    private final JmsTemplate jms;

    public OutboxRelay(JdbcTemplate jdbc, JmsTemplate jms) {
        this.jdbc = jdbc;
        this.jms = jms;
    }

    @Scheduled(fixedDelay = 500)
    public void relay() {
        List<Map<String, Object>> batch = jdbc.queryForList(
                "SELECT id, destination, type, payload FROM outbox WHERE sent_at IS NULL ORDER BY id LIMIT 100");
        for (Map<String, Object> row : batch) {
            jms.send((String) row.get("destination"), session -> {
                TextMessage message = session.createTextMessage((String) row.get("payload"));
                message.setStringProperty("_type", (String) row.get("type"));
                return message;
            });
            // A crash right here sends the row again on restart: consumers must be idempotent
            jdbc.update("UPDATE outbox SET sent_at = CURRENT_TIMESTAMP WHERE id = ?", row.get("id"));
        }
    }
}
```

In the run above, `checkout(ORD-2001)` saved the order, the relay sent the event half a second later, and the listener charged it. The relay is deliberately simple. In production:

- Run it on one instance, or let several instances share the work with `SELECT ... FOR UPDATE SKIP LOCKED` (PostgreSQL, MySQL 8, Oracle) inside a transaction.
- Delete or archive sent rows, or the table grows forever.
- Expect duplicates. The relay can send a row and die before marking it, and the consumer's idempotency check absorbs that.
- Instead of polling, change data capture (for example Debezium reading the database's write-ahead log) can publish outbox rows with lower latency.

### JmsTemplate Defaults That Surprise People

`JmsTemplate` has two defaults that catch out people who configure it by hand:

```java
JmsTemplate template = new JmsTemplate(connectionFactory);
template.setPriority(9);
template.setTimeToLive(60_000);
template.convertAndSend("qos-test", "without explicit QoS");   // sent with priority 4, no expiry

template.setExplicitQosEnabled(true);
template.convertAndSend("qos-test", "with explicit QoS");      // sent with priority 9, expires in 60 s
```

1. **Delivery mode, priority and time-to-live are ignored** unless `explicitQosEnabled` is true. In Boot, setting `spring.jms.template.priority`, `delivery-mode` or `time-to-live` turns it on for you.
2. **`pubSubDomain` is false**: destination names resolve to queues. Sending to `"orders.events"` without setting it creates or uses a *queue* of that name, and with auto-creation on, nothing reports an error while the topic's subscribers hear nothing.

Also, a `JmsTemplate` built on a plain provider `ConnectionFactory` opens and closes a connection, session and producer for every send. Outside Boot, wrap the factory in a `CachingConnectionFactory`, or use a pool such as `JmsPoolConnectionFactory` from `pooled-jms` (Boot's `spring.artemis.pool.enabled=true`).

## Jakarta EE: Message-Driven Beans and an Injected JMSContext

In a Jakarta EE application server (WildFly, Open Liberty, Payara, WebLogic and others), the container owns the connections, the threads and the transactions. A **message-driven bean** (MDB) is the consumer:

```java
package com.example.orders;

import jakarta.ejb.ActivationConfigProperty;
import jakarta.ejb.MessageDriven;
import jakarta.ejb.MessageDrivenContext;
import jakarta.annotation.Resource;
import jakarta.jms.JMSException;
import jakarta.jms.Message;
import jakarta.jms.MessageListener;

@MessageDriven(activationConfig = {
        @ActivationConfigProperty(propertyName = "destinationLookup", propertyValue = "java:app/jms/orders"),
        @ActivationConfigProperty(propertyName = "destinationType", propertyValue = "jakarta.jms.Queue"),
        @ActivationConfigProperty(propertyName = "messageSelector", propertyValue = "totalCents > 0")
})
public class OrderPlacedMdb implements MessageListener {

    @Resource
    private MessageDrivenContext mdc;

    @Override
    public void onMessage(Message message) {
        try {
            String json = message.getBody(String.class);
            // ... reserve stock, write to the database: same JTA transaction as the receive
            System.out.println("reserving stock for " + json);
        } catch (JMSException e) {
            mdc.setRollbackOnly();   // the message goes back to the queue
        }
    }
}
```

And a stateless bean sends with an injected `JMSContext`:

```java
package com.example.orders;

import jakarta.annotation.Resource;
import jakarta.ejb.Stateless;
import jakarta.inject.Inject;
import jakarta.jms.JMSConnectionFactory;
import jakarta.jms.JMSContext;
import jakarta.jms.JMSDestinationDefinition;
import jakarta.jms.Queue;

@JMSDestinationDefinition(
        name = "java:app/jms/orders",
        interfaceName = "jakarta.jms.Queue",
        destinationName = "orders")
@Stateless
public class OrderService {

    @Inject
    @JMSConnectionFactory("java:comp/DefaultJMSConnectionFactory")
    private JMSContext context;      // container-managed: don't close it, it joins the JTA transaction

    @Resource(lookup = "java:app/jms/orders")
    private Queue orders;

    public void placeOrder(String orderId, long totalCents) {
        // Runs in the EJB's JTA transaction: sent only if the transaction commits
        context.createProducer()
                .setProperty("totalCents", totalCents)
                .send(orders, "{\"orderId\":\"" + orderId + "\"}");
    }
}
```

Both compile against the Jakarta EE 11 API. Running them needs an application server with a configured messaging provider; `java:comp/DefaultJMSConnectionFactory` is the platform's default connection factory, which every compliant server provides.

What the container does for you:

- **Transactions**: by default an MDB's `onMessage` runs in a container-managed JTA transaction that includes the receive. Database work in the same method joins the same transaction, and the server's XA machinery commits both or neither. `setRollbackOnly()` returns the message to the queue.
- **Concurrency**: the server runs a pool of MDB instances; its size is vendor configuration.
- **Standard activation properties**: `destinationLookup`, `destinationType`, `connectionFactoryLookup`, `messageSelector`, `acknowledgeMode`, `subscriptionDurability`, `subscriptionName` and `clientId`. Anything else (pool size, redelivery) is vendor-specific.
- **The injected context** is container-managed. Don't close it. Within a JTA transaction its sends are part of the transaction, and any session mode you ask for (`@JMSSessionMode`) is ignored.

`@JMSDestinationDefinition` and `@JMSConnectionFactoryDefinition` let the application declare the resources it needs, so a deployment doesn't depend on an administrator creating them first.

## JMS Providers

| Provider | Kind | Notes |
|---|---|---|
| **Apache Artemis** | Open-source broker | High-performance successor to ActiveMQ Classic; JMS via its Core protocol, plus AMQP 1.0, MQTT, STOMP and OpenWire. Red Hat AMQ Broker is the commercial distribution |
| **Apache ActiveMQ Classic** | Open-source broker | The original ActiveMQ, still widely deployed; OpenWire protocol, KahaDB or JDBC storage. Added Jakarta Messaging support in its 6.x line, with JMS 2.0 features arriving later than in Artemis |
| **IBM MQ** | Commercial broker | Decades of use in banking and insurance; JMS and Jakarta Messaging clients; strong transactional and mainframe integration |
| **Solace PubSub+** | Commercial broker, appliance, cloud | Hierarchical topics, an "event mesh" across sites; JMS among several APIs |
| **TIBCO EMS** | Commercial broker | Common in finance and telecom; JMS-first design |
| **Oracle Transactional Event Queues / Advanced Queuing** | Queues inside Oracle Database | JMS API on top of database tables: the database and the queue share one local transaction, so no XA is needed |
| **RabbitMQ JMS Client** | Client library for RabbitMQ | JMS on top of AMQP 0-9-1; topic selectors need RabbitMQ's JMS topic exchange plugin |
| **Apache Qpid JMS** | Client library | JMS over AMQP 1.0; works with any AMQP 1.0 broker, including Artemis and Azure Service Bus |
| **Azure Service Bus** | Managed cloud service | The Premium tier supports the JMS 2.0 API over AMQP 1.0 |
| **Amazon SQS Java Messaging Library** | Client library for SQS | A subset of JMS 1.1 for queues only; no topics, no selectors |
| **Amazon MQ** | Managed ActiveMQ Classic or RabbitMQ | For moving existing JMS applications into AWS |

For a new self-hosted JMS broker, Artemis is the default open-source choice. For a wider look at messaging products, including Kafka, Pulsar, NATS and the cloud services, see *[Message Queues - A Field Guide to the Options Out There](/blog/message-queues-a-field-guide-to-the-options-out-there)*.

## JMS, Kafka and Native AMQP

JMS brokers and Kafka are often compared, but they are built around different ideas. A JMS broker is a **smart broker with queues**: it tracks each message's state, removes it once acknowledged, and supports per-message features like selectors, priorities, delays, TTL and redelivery counting. Kafka is a **distributed log**: messages are appended to partitions and kept for a retention period, consumers track their own offsets, and any consumer can re-read history.

| | JMS broker (Artemis, IBM MQ ...) | Apache Kafka |
|---|---|---|
| Model | Queues and topic subscriptions; a message is removed once acknowledged | Append-only partitioned log; messages kept for a retention period |
| Replay | No: once acknowledged, it's gone (unless you archive) | Yes: reset the offset and read again |
| Per-message features | Selectors, priority, TTL, delivery delay, per-message acknowledgement, DLQ | Mostly left to the application; Kafka 4's share groups add per-message acknowledgement |
| Ordering | Per session and destination; message groups for per-key order with parallelism | Per partition; key-based partitioning |
| Throughput | Tens to hundreds of thousands of messages per second per broker | Millions per second per cluster |
| Transactions | Local transacted sessions; XA with JTA | Transactions across partitions for read-process-write within Kafka |
| Typical uses | Integration, commands, work queues, legacy and enterprise systems | Event streaming, analytics pipelines, event sourcing, change data capture |
| Java API | Standard (JMS), many providers | Kafka's own client API |

Choose a JMS broker when you need task queues with per-message acknowledgement, redelivery limits and dead-lettering, flexible routing, request/reply, XA with a database, or integration with existing enterprise systems that already speak JMS. Choose Kafka when you need high-volume event streams, replay, many independent consumers reading the same history, or stream processing. Many organizations run both. The internals of the latter are covered in *[How Apache Kafka Works](/blog/how-apache-kafka-works)*.

A note on AMQP: many brokers speak AMQP 1.0, a standard wire protocol with clients for many languages. JMS over AMQP (Qpid JMS) lets a Java service and a Python or .NET service share a broker, with the Java side still writing JMS code.

## Performance and Tuning

JMS performance is mostly about not doing expensive things per message.

- **Reuse connections.** A connection is a TCP connection with authentication, created once per application. Sessions and producers are cheaper but still not free. Cache them per thread, or use a pool.
- **Pick the delivery mode per message type.** Non-persistent messages skip the disk entirely.
- **Batch disk syncs.** For persistent messages, the disk sync dominates. Asynchronous send, transactions committing every N messages, or `DUPS_OK_ACKNOWLEDGE` on the consumer side let the broker sync many messages at once, as the async-send example showed: 9 seconds for 2,000 synchronous sends against well under a second for the other two.
- **Tune prefetch.** Brokers push messages to consumers ahead of time to avoid a round trip per message. Artemis buffers up to `consumerWindowSize` bytes per consumer (1 MiB by default); ActiveMQ Classic prefetches 1,000 messages per queue consumer. Great for fast consumers, bad for slow ones: one slow consumer can hold hundreds of messages while other consumers are idle. For slow, expensive messages, set the window to 0 in Artemis (`?consumerWindowSize=0` on the URL) or the prefetch to 1 in Classic.
- **Keep messages small.** Artemis treats messages over 100 KiB as "large messages", streamed and stored as separate files. For big payloads, use the **claim check** pattern: store the payload in object storage or a database, and send a reference.
- **Avoid selectors on deep queues**, as covered above.
- **Scale consumers, not sessions per consumer.** Parallelism comes from more sessions with their own consumers, on more threads or more instances. Watch queue depth and consumer count together: a growing queue with idle consumers points at prefetch or message groups; a growing queue with busy consumers needs more consumers or faster processing.
- **Watch the broker's memory limits.** When a destination exceeds its limit, the broker blocks producers, pages to disk or drops messages, depending on configuration (Artemis's `address-full-policy`). Know which yours does before a traffic spike shows you.

## Testing

- **Unit-test the handler, not the plumbing.** Keep the logic in a plain method (`PaymentService.handle(OrderPlaced)`), test it without JMS, and keep the listener thin.
- **Integration-test against a real broker.** An embedded Artemis broker (`artemis-jakarta-server` on the test classpath; Spring Boot starts it in embedded mode), or a broker in a container with Testcontainers, runs your real configuration: converters, transactions, redelivery, DLQ.
- **Test the failure paths.** Send a poison message and assert it ends up in the DLQ. Send the same business event twice and assert it is processed once. Kill the consumer mid-message if you can. These are the paths that matter in production and that happy-path tests never reach.
- **Make asynchronous assertions wait.** Listener tests need to poll for the outcome with a timeout (Awaitility is the usual tool) rather than sleep for a fixed time.

## Pitfalls

### 1. The Consumer That Receives Nothing

With the classic API, a `Connection` is stopped until `start()` is called. The consumer gets `null` or its listener never runs, with no error. **Fix:** call `connection.start()` after setting up consumers, or use `JMSContext`, which starts automatically.

### 2. A Connection per Message

Creating a connection, session and producer for every send is slow and loads the broker. It happens by accident with a `JmsTemplate` on a raw provider factory, or with a hand-written `send` helper. **Fix:** one connection for the application, sessions per thread, and `CachingConnectionFactory` or a pool for templates.

### 3. Sharing a Session Between Threads

`Session`, `JMSContext`, producers and consumers are single-threaded. Sharing them gives lost acknowledgements, corrupted transactions or exceptions that appear only under load. **Fix:** one session per thread; share the connection, or use `context.createContext(mode)`.

### 4. CLIENT_ACKNOWLEDGE Acknowledges Everything

`message.acknowledge()` acknowledges every message the session has consumed, not just that one, as the example showed. **Fix:** a session per worker, a transacted session, or the provider's individual-acknowledge mode.

### 5. Assuming Exactly Once

Every reliable JMS setup delivers at least once. Duplicates come from consumer crashes before acknowledgement, producer retries and broker failover. **Fix:** idempotent consumers keyed on a business ID, with the check in the same database transaction as the work.

### 6. The Dual Write

Saving to the database and sending a message as two independent steps loses or invents events when a crash hits between them. **Fix:** a transactional outbox for producers; database-first, JMS-second commits plus idempotency for consumers; or XA if you accept its costs.

### 7. Retrying Messages That Can Never Succeed

A malformed message retried ten times wastes time and delays everything behind it, and with no dead-letter address configured, Artemis drops it after the last attempt. **Fix:** configure a DLQ per address and alert on it; dead-letter permanent failures immediately; add redelivery delays with back-off for temporary ones.

### 8. Swallowing Exceptions in a Listener

The opposite mistake: catching every exception, logging it and returning normally acknowledges the message, which is now gone. **Fix:** let temporary failures propagate (or roll back) so the broker redelivers, and handle permanent failures by moving the message somewhere it can be found.

### 9. ObjectMessage and Java Deserialization

`ObjectMessage` uses Java serialization, which ties producer and consumer to the same class versions and, worse, lets a message from an untrusted sender run code on deserialization. ActiveMQ Classic blocks this by default unless you list trusted packages. Artemis allows it by default and lets you restrict it per connection factory:

```java
ConnectionFactory factory = new ActiveMQConnectionFactory(
        "tcp://localhost:61616?deserializationAllowList=com.example.payments");
// objectMessage.getObject() now throws for any class outside com.example.payments:
// JMSException: Forbidden class ...PaymentEvent! This class is not trusted to be deserialized ...
```

**Fix:** send JSON, Avro or Protobuf instead. If you must accept `ObjectMessage`, set an allow list.

### 10. Topic and Queue Mix-Ups

With Spring's default `pubSubDomain=false`, a send meant for a topic goes to a queue of the same name. With auto-creation on, no error appears; the subscribers just never hear anything. **Fix:** separate templates or container factories for topics, `Destination` objects instead of names where it matters, and auto-creation off in production so typos fail loudly.

### 11. Forgotten Durable Subscriptions

A durable subscription whose consumer is gone for good keeps collecting every message published to the topic until the broker's disk or memory limit is reached. That happens after a service is retired or renamed, or a subscription name changes in a deployment. **Fix:** call `unsubscribe` when a subscriber is retired, monitor subscriptions with no consumers, and give topic messages a time-to-live where stale ones are worthless.

### 12. Explicit QoS Ignored by JmsTemplate

Priority, delivery mode and time-to-live set on a `JmsTemplate` do nothing until `explicitQosEnabled` is true. **Fix:** enable it, or use `JmsClient`'s `with...` methods, which apply per send.

### 13. Setting Headers the Provider Overwrites

`message.setJMSPriority(...)`, `setJMSExpiration(...)` and `setJMSDeliveryMode(...)` before `send` are overwritten by the send. **Fix:** set them on the producer or as `send` arguments.

### 14. Prefetch and Slow Consumers

A consumer that buffers hundreds of messages and processes each one for seconds leaves other consumers idle and makes scaling out ineffective. **Fix:** reduce the consumer window or prefetch for slow, expensive messages.

### 15. Expecting Global Order with Several Consumers

A queue with several consumers doesn't process messages in order, and redelivery reorders even a single consumer's stream. **Fix:** message groups for per-key order, an exclusive queue or a single consumer for total order, and consumers that tolerate occasional reordering through version checks.

### 16. Blocking Receives and Request/Reply Without Timeouts

`receive()` without a timeout blocks forever, which stops clean shutdown; a request without a reply timeout hangs its caller when the responder is down. **Fix:** always pass a timeout and handle the `null`.

### 17. javax.jms and jakarta.jms on the Same Classpath

An old client library with `javax.jms` in a Spring Boot 3 or 4 application fails at startup or, with both on the classpath, produces confusing `ClassCastException`s and missing auto-configuration. **Fix:** use the Jakarta client artifacts (`artemis-jakarta-client`, ActiveMQ Classic 6.x, the provider's Jakarta client) and check `mvn dependency:tree` for stray `javax.jms` jars.

### 18. Huge Messages

Multi-megabyte messages strain broker memory and slow every queue they pass through. **Fix:** the claim check pattern: store the payload elsewhere and send a reference.

## When Something Else Fits Better

- **High-volume event streams with replay**, many consumers reading the same history, or stream processing: Kafka or Pulsar.
- **Synchronous calls between services** where the caller always waits for an answer and both sides are always up: HTTP or gRPC.
- **Background jobs within one application**: a job library backed by your database or Redis may be simpler than running a broker.
- **Clients in many languages talking to one broker**: AMQP 1.0, MQTT or the broker's own protocols, with JMS only on the Java side.
- **Fully managed cloud queues with no JMS requirement**: SQS, Google Pub/Sub or Azure Service Bus with their native SDKs.

JMS fits best where its per-message guarantees matter: work queues that must not lose a task, integration with enterprise systems and partners, routing with selectors and subscriptions, and transactional work with databases.

## Cheat Sheet

| I need to... | Use |
|---|---|
| Give each task to one worker | A queue with competing consumers |
| Send every event to every interested service | A topic with one subscription per service |
| Scale a topic subscriber across instances | A shared durable subscription |
| Keep events while a subscriber is down | A durable subscription, and `unsubscribe` when it retires |
| Send and receive in one atomic step | A transacted session (`SESSION_TRANSACTED`) |
| Update a database and publish an event | A transactional outbox |
| Make redelivery harmless | An idempotent consumer keyed on a business ID |
| Stop a poison message from blocking a queue | Redelivery limit, delay and a dead-letter queue |
| Keep per-customer order with parallel consumers | Message groups (`JMSXGroupID`) |
| Schedule a message for later | `setDeliveryDelay` |
| Drop messages that go stale | `setTimeToLive` |
| Get an answer back | `JMSReplyTo` + `JMSCorrelationID`, with a timeout |
| Filter messages by metadata | A selector on a topic subscription |
| Inspect a queue without consuming | A `QueueBrowser` |
| Send fast without waiting for each confirmation | Asynchronous send with a `CompletionListener`, or batched transactions |
| Consume in Spring | `@JmsListener` with a JSON converter; transacted sessions are Boot's default |
| Consume in Jakarta EE | A message-driven bean |

Before shipping a JMS consumer, ask:

- What happens if this message is delivered twice?
- What happens if it can never be processed?
- Which DLQ does it end up in, and who is alerted?
- Does the database work commit before or after the acknowledgement, and is that the right order?
- Does anything depend on message order, and what keeps it?
- Are connections and sessions reused, and never shared between threads?

## Conclusion

JMS is a small API around one idea: a broker that keeps messages safe until a consumer says it's done with them. Queues give each message to one consumer, topics give it to every subscription, and shared durable subscriptions combine the two. Sessions are the unit of threading, ordering, acknowledgement and transactions, which is why so many rules hang on them.

What JMS can't do is make processing happen exactly once, or make a database and a broker commit together without XA. The patterns that fill that gap are the important part of real JMS systems: idempotent consumers keyed on business IDs, transacted sessions, the outbox, and dead-letter queues that someone actually watches. With those in place, Spring's `@JmsListener` or a message-driven bean reduces the code to a method that handles one order, and the checkout service can go back to placing orders.

## Sources

- Jakarta Messaging 3.1 [specification](https://jakarta.ee/specifications/messaging/3.1/jakarta-messaging-spec-3.1) and [API documentation](https://jakarta.ee/specifications/messaging/3.1/apidocs/)
- Jakarta EE Platform 12 [release plan](https://projects.eclipse.org/projects/ee4j.jakartaee-platform/releases/12/plan)
- JSR 343, [Java Message Service 2.0](https://jcp.org/en/jsr/detail?id=343)
- Apache Artemis [documentation](https://artemis.apache.org/components/artemis/documentation/latest/) and [Docker images](https://artemis.apache.org/components/artemis/documentation/latest/docker.html)
- Spring Framework reference, [JMS (Java Message Service)](https://docs.spring.io/spring-framework/reference/integration/jms.html)
- Spring Boot reference, [JMS](https://docs.spring.io/spring-boot/reference/messaging/jms.html)
- Apache ActiveMQ Classic, [documentation](https://activemq.apache.org/components/classic/documentation)
