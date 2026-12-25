---
title: Spring AOP Explained - Aspects, Pointcuts, Proxies and Real-World Use Cases
date: 2026-12-25
summary: An in-depth guide to Spring AOP, covering advice types, the pointcut language, how proxies work inside, and production use cases such as logging, metrics, auditing, retries, locking, idempotency and rate limiting, with tested code, aspect ordering, testing and the pitfalls that make advice silently disappear.
tag: spring, spring-aop, spring-boot, java, aspectj
draft: false
related: spring-transactional-annotation-pitfalls,spring-security-explained,software-design-patterns-real-world-examples,spring-bean-vs-component,top-10-async-processing-questions-in-spring,top-100-spring-boot-interview-questions
---

## Introduction

Here is a refund method that does one thing:

```java
void refund(String orderId, int amountInCents) {
    payments.reverse(orderId, amountInCents);
}
```

And here it is after a year in production:

```java
void refund(String orderId, int amountInCents) {
    long start = System.nanoTime();
    log.info("-> refund({}, {})", orderId, amountInCents);
    String outcome = "SUCCESS";
    try {
        for (int attempt = 1; ; attempt++) {
            try {
                payments.reverse(orderId, amountInCents);
                break;
            } catch (GatewayTimeoutException e) {
                if (attempt == 3) throw e;
            }
        }
    } catch (RuntimeException e) {
        outcome = "FAILED";
        throw e;
    } finally {
        auditLog.record(currentUser.name(), "REFUND_ORDER", orderId, outcome);
        metrics.record("refund", System.nanoTime() - start);
    }
}
```

One line is still about refunds. The rest is timing, logging, retrying and auditing, and the same code sits in forty other methods, each copy slightly different. These are **cross-cutting concerns**: behaviour that belongs to many methods and to none of them in particular. Extracting a helper class doesn't fully solve the problem, because every method still has to remember to call it.

**Aspect-oriented programming (AOP)** moves that behaviour into a class of its own, an *aspect*, together with a rule saying which methods it applies to. **Spring AOP** implements the idea with proxies around your beans. You already use the same mechanism whenever you write `@Transactional`, `@Cacheable`, `@Async` or `@PreAuthorize`.

This article covers:

- The vocabulary, and a first working aspect.
- The five kinds of advice and the order they run in.
- The pointcut language, with a program for testing expressions.
- What happens inside: JDK and CGLIB proxies and the interceptor chain.
- Ten use cases with code: logging, metrics, auditing, retries, idempotency, locking, rate limiting, feature flags, exception translation and correlation IDs.
- Ordering several aspects, including around transactions.
- Introductions, programmatic advisors, testing and performance.
- The pitfalls, each with its fix, and when *not* to use AOP.

**Versions.** The code was compiled for Java 21 and run on **Spring Boot 4.2.1** with **Spring Framework 7.1.1**, and the outputs shown come from those runs, with Spring's startup log lines left out. Apart from the features marked as new in 7.0, it all applies to Spring Boot 3.x too; the only setup change is the starter's name, shown below.

## The Vocabulary

AOP has more jargon than it needs. Each term answers a plain question:

| Term | Question it answers | In Spring AOP |
|---|---|---|
| **Aspect** | Where does the cross-cutting code live? | A bean annotated with `@Aspect` |
| **Join point** | Where *could* extra code run? | Always a method execution on a Spring bean |
| **Pointcut** | Where *should* it run? | An expression that selects methods |
| **Advice** | What runs, and when? | A method with `@Before`, `@Around`, ... |
| **Target object** | Whose method is being intercepted? | Your original bean instance |
| **Proxy** | What does the caller really hold? | A generated object wrapping the target |
| **Advisor** | How does Spring represent one rule? | One pointcut plus one advice |
| **Introduction** | Can an aspect add an interface? | `@DeclareParents` |
| **Weaving** | When is the aspect combined with the code? | At runtime, when the bean is created |

Full AspectJ can also intercept constructors, field access and static methods. Spring AOP intercepts **method executions on Spring beans and nothing else**. That covers most application needs, and it explains nearly every pitfall later in this article.

## A First Aspect

On Spring Boot 4, add:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-aspectj</artifactId>
</dependency>
```

The starter was called `spring-boot-starter-aop` up to Spring Boot 3.5 and was renamed in 4.0. It brings in `aspectjweaver`, which supplies the `@Aspect` annotations and the pointcut parser. The new name can mislead: **your aspects are still applied by Spring's proxies**, not by the AspectJ weaver. You need the starter only when you write (or a library requires) `@Aspect` classes; `@Transactional` alone doesn't need it.

```java
package com.shop.first;

import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.stereotype.Component;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;

@SpringBootApplication
public class OrdersApplication {
    public static void main(String[] args) {
        var context = SpringApplication.run(OrdersApplication.class, args);
        OrderService orders = context.getBean(OrderService.class);

        System.out.println(orders.placeOrder("cust-7", new BigDecimal("49.90")));
        System.out.println(orders.getClass().getSimpleName());
    }
}

@Service
class OrderService {
    String placeOrder(String customerId, BigDecimal amount) {
        System.out.println("placing order for " + customerId);
        return "ord-1001";
    }
}

@Aspect
@Component
class TimingAspect {

    @Around("execution(* com.shop.first.OrderService.*(..))")
    Object time(ProceedingJoinPoint joinPoint) throws Throwable {
        long start = System.nanoTime();
        try {
            return joinPoint.proceed();
        } finally {
            long micros = (System.nanoTime() - start) / 1_000;
            System.out.println(joinPoint.getSignature().toShortString() + " took " + micros + " us");
        }
    }
}
```

It prints (the time will vary):

```text
placing order for cust-7
OrderService.placeOrder(..) took 305 us
ord-1001
OrderService$$SpringCGLIB$$0
```

`OrderService` contains no timing code, and neither does the caller. The last line shows how it works: the bean you get from the context isn't an `OrderService` but an instance of a generated subclass, `OrderService$$SpringCGLIB$$0`.

Some details that matter:

- **`@Aspect` doesn't make a class a bean.** Component scanning ignores it, so add `@Component` or declare it with `@Bean`. An aspect that isn't a bean does nothing and reports nothing. (*[@Bean vs @Component in Spring Explained](/blog/spring-bean-vs-component)* covers the two ways to register it.)
- **Boot turns AOP on for you.** Outside Boot, add `@EnableAspectJAutoProxy` to a configuration class.
- **`proceed()` calls the real method.** Leave it out and `placeOrder` never runs.

From here on, code blocks leave out imports unless they are complete programs. Aspect annotations come from `org.aspectj.lang.annotation`, and `JoinPoint` and `ProceedingJoinPoint` from `org.aspectj.lang`.

## The Five Kinds of Advice

| Advice | Runs | Can do | Can't do |
|---|---|---|---|
| `@Before` | Before the method | Inspect arguments, throw to block the call | Skip the call quietly, see the result |
| `@AfterReturning` | After a normal return | Read the result | Return a different object |
| `@AfterThrowing` | After an exception | Observe it, or throw another in its place | Swallow it |
| `@After` | After either outcome, like `finally` | Clean up | See the result or exception |
| `@Around` | Wraps the call | Everything: skip, repeat, change arguments, result or exception | Nothing, but it must call `proceed()` itself |

This program puts all five on one method:

```java
package com.shop.advice;

import org.aspectj.lang.JoinPoint;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.*;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.stereotype.Component;
import org.springframework.stereotype.Service;

import java.util.Arrays;

@SpringBootApplication
public class AdviceOrderApplication {
    public static void main(String[] args) {
        var context = SpringApplication.run(AdviceOrderApplication.class, args);
        PaymentService payments = context.getBean(PaymentService.class);

        payments.charge("ord-1001", 50);
        System.out.println("----");
        try {
            payments.charge("ord-1002", -1);
        } catch (IllegalArgumentException e) {
            System.out.println("caller sees: " + e.getMessage());
        }
    }
}

@Service
class PaymentService {
    String charge(String orderId, int amount) {
        System.out.println("  charge() body");
        if (amount <= 0) {
            throw new IllegalArgumentException("amount must be positive");
        }
        return "pay-" + orderId;
    }
}

@Aspect
@Component
class LifecycleAspect {

    @Pointcut("execution(* com.shop.advice.PaymentService.charge(..))")
    void charging() {}

    @Around("charging()")
    Object around(ProceedingJoinPoint pjp) throws Throwable {
        System.out.println("@Around, before proceed()");
        try {
            return pjp.proceed();
        } finally {
            System.out.println("@Around, after proceed()");
        }
    }

    @Before("charging()")
    void before(JoinPoint jp) {
        System.out.println(" @Before " + Arrays.toString(jp.getArgs()));
    }

    @AfterReturning(pointcut = "charging()", returning = "paymentId")
    void afterReturning(String paymentId) {
        System.out.println(" @AfterReturning " + paymentId);
    }

    @AfterThrowing(pointcut = "charging()", throwing = "error")
    void afterThrowing(IllegalArgumentException error) {
        System.out.println(" @AfterThrowing " + error.getMessage());
    }

    @After("charging()")
    void after() {
        System.out.println(" @After (finally)");
    }
}
```

Output:

```text
@Around, before proceed()
 @Before [ord-1001, 50]
  charge() body
 @AfterReturning pay-ord-1001
 @After (finally)
@Around, after proceed()
----
@Around, before proceed()
 @Before [ord-1002, -1]
  charge() body
 @AfterThrowing amount must be positive
 @After (finally)
@Around, after proceed()
caller sees: amount must be positive
```

This order is guaranteed for **different** advice types in one aspect. Two advice methods of the *same* type in one aspect, matching the same method, have **no defined order**. Merge them, or split them into two aspects and use `@Order`.

**The types in the signature filter calls too.** `afterReturning(String paymentId)` runs only when the returned value is a `String`, and `afterThrowing(IllegalArgumentException error)` only for that exception type or a subclass. That is useful when intended. When it isn't, the advice just never runs. Declare `Object` or `Throwable` to see everything.

**Use the weakest advice that does the job.** `@Around` can do everything, so it can also break everything: forget `proceed()`, drop the result, or swallow an exception, and the target breaks. A permission check needs only `@Before`. Use `@Around` when you need something on both sides of the call (timing, locks, `try/finally` around context) or control over the call itself (retries, caching).

### JoinPoint: What Advice Can See

| Call | Gives you |
|---|---|
| `getArgs()` | The arguments |
| `getSignature().toShortString()` | `OrderService.placeOrder(..)`, handy for logs |
| `((MethodSignature) getSignature()).getMethod()` | The `java.lang.reflect.Method` |
| `getTarget()` | The original bean |
| `getThis()` | The proxy |
| `proceed()` | Runs the rest of the chain (`ProceedingJoinPoint` only) |
| `proceed(Object[] args)` | The same, with replaced arguments |

## The Pointcut Language

### Designators

| Designator | Matches | Example |
|---|---|---|
| `execution` | Methods by signature | `execution(* com.shop..*Service.*(..))` |
| `within` | Methods declared in certain types or packages | `within(com.shop.orders..*)` |
| `@annotation` | Methods carrying an annotation | `@annotation(com.shop.Audited)` |
| `@within` | Methods declared in a type carrying an annotation | `@within(org.springframework.stereotype.Service)` |
| `bean` | Spring beans by name (Spring only) | `bean(*Repository)` |
| `args` | Calls whose runtime arguments have given types | `args(java.lang.String, ..)` |
| `this` / `target` | The proxy / the target is of a given type | `target(com.shop.OrderRepository)` |
| `@target` | The target's runtime class carries an annotation | `@target(com.shop.Audited)` |
| `@args` | The runtime arguments' classes carry an annotation | `@args(com.shop.Validated)` |

You will write `execution`, `@annotation`, `@within` and `within` most of the time.

### Reading an execution Expression

```text
execution( public   *        com.shop.orders..*Service . find*   (String, ..)  )
           -------  -------  -------------------------   -----   ------------
           modifier return   declaring type              method  parameters
           optional type     optional                    name
```

- `*` matches any one thing: a return type, part of a name, one parameter.
- `..` in a package means "this package and all below it". In the parameter list it means "any number of parameters".
- `()` means no parameters, `(*)` exactly one, `(..)` any.
- `+` after a type includes its subtypes: `OrderRepository+`.

### Testing Expressions

Guessing whether an expression matches wastes a lot of time. `AspectJExpressionPointcut` lets you ask Spring directly, without starting a context:

```java
package com.shop.pointcuts;

import org.springframework.aop.aspectj.AspectJExpressionPointcut;
import org.springframework.stereotype.Repository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.List;
import java.util.stream.Collectors;

public class PointcutExplorer {

    interface OrderRepository {
        String findById(long id);
        void save(String order);
    }

    @Repository
    static class JdbcOrderRepository implements OrderRepository {
        public String findById(long id) { return "ord-" + id; }
        public void save(String order) { }
    }

    @Service
    static class CheckoutService {
        @Transactional
        public String checkout(String cartId, int items) { return "ord-1"; }
        public List<String> findOrders(String customerId) { return List.of(); }
        void recalculate() { }
    }

    public static void main(String[] args) {
        show("execution(public * *(..))");
        show("execution(* find*(..))");
        show("execution(* *(String, ..))");
        show("execution(* *(String))");
        show("execution(java.util.List *(..))");
        show("execution(* com.shop..*Repository.*(..))");
        show("execution(* com.shop.pointcuts.PointcutExplorer.OrderRepository.*(..))");
        show("within(com.shop.pointcuts.PointcutExplorer.OrderRepository)");
        show("within(com.shop.pointcuts.PointcutExplorer.OrderRepository+)");
        show("@within(org.springframework.stereotype.Service)");
        show("@annotation(org.springframework.transaction.annotation.Transactional)");
        show("@within(org.springframework.stereotype.Service) && !execution(* find*(..))");
    }

    static void show(String expression) {
        var pointcut = new AspectJExpressionPointcut();
        pointcut.setExpression(expression);

        String matches = List.of(JdbcOrderRepository.class, CheckoutService.class).stream()
                .flatMap(type -> Arrays.stream(type.getDeclaredMethods())
                        .filter(method -> pointcut.matches(method, type))
                        .map(Method::getName))
                .sorted()
                .collect(Collectors.joining(", "));
        System.out.println(expression + "\n    -> " + matches);
    }
}
```

Output:

```text
execution(public * *(..))
    -> checkout, findById, findOrders, save
execution(* find*(..))
    -> findById, findOrders
execution(* *(String, ..))
    -> checkout, findOrders, save
execution(* *(String))
    -> findOrders, save
execution(java.util.List *(..))
    -> findOrders
execution(* com.shop..*Repository.*(..))
    -> findById, save
execution(* com.shop.pointcuts.PointcutExplorer.OrderRepository.*(..))
    -> findById, save
within(com.shop.pointcuts.PointcutExplorer.OrderRepository)
    -> 
within(com.shop.pointcuts.PointcutExplorer.OrderRepository+)
    -> findById, save
@within(org.springframework.stereotype.Service)
    -> checkout, findOrders, recalculate
@annotation(org.springframework.transaction.annotation.Transactional)
    -> checkout
@within(org.springframework.stereotype.Service) && !execution(* find*(..))
    -> checkout, recalculate
```

Compare the two `OrderRepository` expressions. `execution` on an interface matches the methods of its **implementations**. `within` looks only at the type where the code is written, so naming the interface matches nothing until you add `+`.

### Naming and Combining Pointcuts

Combine expressions with `&&`, `||` and `!`. When one is used more than once, give it a name:

```java
public class ShopPointcuts {

    @Pointcut("within(com.shop..*)")
    public void inShop() {}

    @Pointcut("@within(org.springframework.stereotype.Service)")
    public void service() {}

    @Pointcut("inShop() && service()")
    public void shopService() {}
}
```

Another aspect refers to it by its full name: `@Before("com.shop.ShopPointcuts.shopService()")`. Package restructuring then means changing one file instead of every aspect.

### Binding: Getting Values into the Advice

`@annotation`, `@within`, `args`, `this` and `target` can **bind** as well as match. Use a parameter name where the type would go:

```java
@Around("@annotation(measured)")
Object measure(ProceedingJoinPoint joinPoint, Measured measured) throws Throwable { ... }
```

`measured` refers to the parameter, so Spring takes the annotation type from the signature and passes in the actual annotation, attributes included. `args(orderId, ..)` with a `String orderId` parameter does the same for arguments. Binding needs parameter names in the class files (the `-parameters` compiler flag), which Spring Boot's Maven parent and Gradle plugin set for you.

### Annotation or Package Pattern?

There are two styles of choosing targets:

- **By pattern**, such as `within(com.shop..*)`: nobody has to do anything, and new classes are covered automatically. But nothing in the target class shows it, and a rename can silently add or remove methods.
- **By custom annotation**, such as `@Audited`: visible in the code, easy to search for, survives refactoring, and can carry settings. But somebody must remember to add it.

**Prefer annotations** when the behaviour changes what a method does (retry, lock, audit). Use patterns for uniform, passive behaviour such as metrics on every repository. Most use cases below use annotations for that reason.

## How It Works Inside

### Where the Proxy Comes From

1. At startup, Spring registers a bean post-processor, `AnnotationAwareAspectJAutoProxyCreator`.
2. It turns every advice method of every `@Aspect` bean into an **advisor** (pointcut plus advice), and also collects plain `Advisor` beans, such as the one behind `@Transactional`.
3. After each bean is created and initialised, it checks the bean's methods against all the pointcuts.
4. If any method might match, the container keeps a **proxy** in place of the bean. Everyone who injects the bean gets the proxy. A bean nothing matches stays as it is.

```text
caller --> proxy --> [security] --> [retry] --> [transaction] --> target.placeOrder()
                        advice in order, each calling proceed()
```

All advisors for a bean share **one proxy** with a chain of interceptors. You don't get a proxy per annotation.

### The Interceptor Chain

You can build the same thing by hand with `ProxyFactory`, the class underneath it all:

```java
package com.shop.proxies;

import org.aopalliance.intercept.MethodInterceptor;
import org.springframework.aop.framework.ProxyFactory;
import org.springframework.aop.support.AopUtils;

public class ProxyFactoryDemo {

    public interface PriceCatalog {
        int priceOf(String sku);
    }

    public static class InMemoryPriceCatalog implements PriceCatalog {
        @Override
        public int priceOf(String sku) {
            System.out.println("    target: looking up " + sku);
            return 1999;
        }
    }

    public static void main(String[] args) {
        MethodInterceptor logging = invocation -> {
            System.out.println("  logging: before " + invocation.getMethod().getName());
            Object result = invocation.proceed();
            System.out.println("  logging: after, result = " + result);
            return result;
        };
        MethodInterceptor discount = invocation -> {
            int price = (int) invocation.proceed();
            System.out.println("   discount: 10% off " + price);
            return price * 90 / 100;
        };

        // 1. JDK dynamic proxy: implements the interface
        var jdkFactory = new ProxyFactory(new InMemoryPriceCatalog());
        jdkFactory.addAdvice(logging);
        jdkFactory.addAdvice(discount);
        PriceCatalog jdkProxy = (PriceCatalog) jdkFactory.getProxy();
        System.out.println("caller gets " + jdkProxy.priceOf("sku-42"));
        System.out.println("JDK proxy: " + AopUtils.isJdkDynamicProxy(jdkProxy)
                + ", is an InMemoryPriceCatalog: " + (jdkProxy instanceof InMemoryPriceCatalog));

        // 2. CGLIB proxy: extends the class
        var cglibFactory = new ProxyFactory(new InMemoryPriceCatalog());
        cglibFactory.setProxyTargetClass(true);
        cglibFactory.addAdvice(logging);
        Object cglibProxy = cglibFactory.getProxy();
        System.out.println("CGLIB proxy: " + AopUtils.isCglibProxy(cglibProxy)
                + ", is an InMemoryPriceCatalog: " + (cglibProxy instanceof InMemoryPriceCatalog));
        System.out.println("superclass: " + cglibProxy.getClass().getSuperclass().getSimpleName());
    }
}
```

Output:

```text
  logging: before priceOf
    target: looking up sku-42
   discount: 10% off 1999
  logging: after, result = 1799
caller gets 1799
JDK proxy: true, is an InMemoryPriceCatalog: false
CGLIB proxy: true, is an InMemoryPriceCatalog: true
superclass: InMemoryPriceCatalog
```

Each `proceed()` moves one step along the chain, and the last step calls the target. Interceptors nest: the first one added is the outermost and sees the result after all the others have finished with it. This is the Proxy pattern combined with Chain of Responsibility. *[Design Patterns in the Wild](/blog/software-design-patterns-real-world-examples)* shows where else Spring uses such patterns.

### JDK Proxies and CGLIB Proxies

| | JDK dynamic proxy | CGLIB proxy |
|---|---|---|
| How | Implements the target's interfaces | Generates a subclass of the target's class |
| Needs | At least one interface | A non-final class |
| Can be injected as | The interface only | The interface or the class |
| Can intercept | Interface methods | Non-final, non-private methods visible to the subclass |
| Default in | Spring Framework, when the target has an interface | Spring Boot, for everything |

Spring Boot uses CGLIB even when an interface exists. That avoids a common surprise: with a JDK proxy, injecting `InMemoryPriceCatalog` by its class fails, because the proxy is not an `InMemoryPriceCatalog`. Setting `spring.aop.proxy-target-class=false` restores the framework's interface-first behaviour.

Since **Spring Framework 7.0**, one bean can override the default with `@Proxyable`:

```java
@Component
@Proxyable(ProxyType.INTERFACES)
class JdbcOrderRepository implements OrderRepository { ... }
```

It belongs on the `@Component` class or on the `@Bean` method. When I put it on a class created by an unannotated `@Bean` method that returned the interface, it had no effect, and the bean still got a CGLIB proxy.

CGLIB proxies have one more property to remember. Spring creates the subclass instance **without running your constructor**, so the proxy's own fields stay `null`. Normally you never notice, because the proxy forwards calls to the real target. The pitfalls section shows when you do.

## What Spring Already Does with AOP

Before writing an aspect, check whether it exists:

| Annotation | Advice does | Turned on by |
|---|---|---|
| `@Transactional` | Begins, commits or rolls back a transaction | Boot, with a transaction manager |
| `@Cacheable`, `@CacheEvict`, `@CachePut` | Skips the method on a cache hit | `@EnableCaching` |
| `@Async` | Runs the call on another thread | `@EnableAsync` |
| `@PreAuthorize`, `@PostAuthorize` | Checks permissions | `@EnableMethodSecurity` |
| `@Retryable`, `@ConcurrencyLimit` | Retries, limits parallel calls (Framework 7.0) | `@EnableResilientMethods` |
| `@Validated` on a class | Validates method arguments and results | Boot, with the validation starter |
| `@Timed`, `@Observed`, `@Counted` (Micrometer) | Records metrics and traces | Boot, with Actuator and `management.observations.annotations.enabled=true` |

They all share the proxy's rules, so what you learn here applies to them. Several have articles of their own: *[@Transactional in Spring Boot Explained](/blog/spring-transactional-annotation-pitfalls)*, *[Spring Security Explained](/blog/spring-security-explained)* for method security, and *[Top 10 questions related to Async processing in Spring](/blog/top-10-async-processing-questions-in-spring)*.

## Use Cases

### 1. Logging Calls, Without Leaking Secrets

Entry and exit logging is the textbook aspect, and the textbook version is dangerous: it prints every argument, including card numbers and passwords. This one lets a parameter opt out:

```java
@Target(ElementType.PARAMETER)
@Retention(RetentionPolicy.RUNTIME)
@interface Sensitive {}

@Target({ElementType.TYPE, ElementType.METHOD})
@Retention(RetentionPolicy.RUNTIME)
@interface Logged {}

@Aspect
@Component
class LoggingAspect {

    @Around("@within(com.shop.usecases.Logged) || @annotation(com.shop.usecases.Logged)")
    Object log(ProceedingJoinPoint joinPoint) throws Throwable {
        // Log under the business class's name, so its log level controls the output
        Logger log = LoggerFactory.getLogger(joinPoint.getSignature().getDeclaringType());
        if (!log.isInfoEnabled()) {
            return joinPoint.proceed();
        }

        var signature = (MethodSignature) joinPoint.getSignature();
        log.info("-> {}({})", signature.getName(), describe(signature, joinPoint.getArgs()));
        long start = System.nanoTime();
        try {
            Object result = joinPoint.proceed();
            log.info("<- {} ok in {} ms", signature.getName(), millisSince(start));
            return result;
        } catch (Throwable error) {
            // One line only: whoever handles the exception logs the stack trace
            log.info("<- {} failed with {} in {} ms",
                    signature.getName(), error.getClass().getSimpleName(), millisSince(start));
            throw error;
        }
    }

    private static String describe(MethodSignature signature, Object[] args) {
        Parameter[] parameters = signature.getMethod().getParameters();
        var text = new StringJoiner(", ");
        for (int i = 0; i < args.length; i++) {
            boolean hidden = parameters[i].isAnnotationPresent(Sensitive.class);
            text.add(parameters[i].getName() + "=" + (hidden ? "***" : args[i]));
        }
        return text.toString();
    }

    private static long millisSince(long start) {
        return (System.nanoTime() - start) / 1_000_000;
    }
}

@Logged
@Service
class CardService {
    String tokenize(String customerId, @Sensitive String cardNumber) {
        if (cardNumber.length() != 16) {
            throw new IllegalArgumentException("invalid card number");
        }
        return "tok_81f2";
    }
}
```

A successful call and a failing one log:

```text
INFO  CardService : -> tokenize(customerId=cust-7, cardNumber=***)
INFO  CardService : <- tokenize ok in 0 ms
INFO  CardService : -> tokenize(customerId=cust-7, cardNumber=***)
INFO  CardService : <- tokenize failed with IllegalArgumentException in 0 ms
```

- **The pointcut covers both placements.** `@annotation` sees only annotations on methods. `@within` is what makes `@Logged` on a class work.
- **The log level is checked first**, so arguments aren't turned into strings when nobody will read them.
- **It rethrows, and logs no stack trace.** Otherwise the same exception shows up once per layer.
- **`@Sensitive` protects only direct parameters.** A request object containing a card number still prints it from its own `toString()`. Mask it there, or log only an allowlist of types.

### 2. Metrics and Slow-Call Warnings

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@interface Measured {
    String value();
    long slowMillis() default 500;
}

@Aspect
@Component
class MeasuredAspect {

    private static final Logger log = LoggerFactory.getLogger(MeasuredAspect.class);
    private final MeterRegistry registry;

    MeasuredAspect(MeterRegistry registry) {
        this.registry = registry;
    }

    @Around("@annotation(measured)")
    Object measure(ProceedingJoinPoint joinPoint, Measured measured) throws Throwable {
        Timer.Sample sample = Timer.start(registry);
        String outcome = "success";
        try {
            return joinPoint.proceed();
        } catch (Throwable error) {
            outcome = error.getClass().getSimpleName();
            throw error;
        } finally {
            long nanos = sample.stop(registry.timer(measured.value(), "outcome", outcome));
            long millis = Duration.ofNanos(nanos).toMillis();
            if (millis > measured.slowMillis()) {
                log.warn("Slow call: {} took {} ms (limit {} ms)",
                        joinPoint.getSignature().toShortString(), millis, measured.slowMillis());
            }
        }
    }
}

@Service
class ShippingQuoteService {
    @Measured(value = "shipping.quote", slowMillis = 100)
    int quote(String postcode) throws InterruptedException {
        Thread.sleep(150);   // a slow partner API
        return 499;
    }
}
```

```text
WARN  MeasuredAspect : Slow call: ShippingQuoteService.quote(..) took 157 ms (limit 100 ms)
```

The timer is tagged with the outcome, so a dashboard can separate failures from successes. If a timer is all you need, use Micrometer's own `@Timed` or `@Observed`; the reason to write this one is the per-method limit.

Never put IDs in tags. A tag such as `orderId` creates a new time series for every order, and the monitoring bill or the metrics server's memory will tell you about it.

### 3. Audit Trail with SpEL

"Who refunded order 1001, and did it work?" The aspect needs a piece of the arguments, and each method keeps it somewhere else. Spring solves this in `@Cacheable(key = "#id")` with its expression language, and you can do the same. This helper is used by the next few use cases too:

```java
package com.shop.support;

import org.aspectj.lang.JoinPoint;
import org.aspectj.lang.reflect.MethodSignature;
import org.springframework.context.expression.MethodBasedEvaluationContext;
import org.springframework.core.DefaultParameterNameDiscoverer;
import org.springframework.core.ParameterNameDiscoverer;
import org.springframework.expression.Expression;
import org.springframework.expression.ExpressionParser;
import org.springframework.expression.spel.standard.SpelExpressionParser;
import org.springframework.stereotype.Component;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class InvocationExpressions {

    private final ExpressionParser parser = new SpelExpressionParser();
    private final ParameterNameDiscoverer parameterNames = new DefaultParameterNameDiscoverer();
    private final Map<String, Expression> cache = new ConcurrentHashMap<>();

    /** Evaluates an expression such as "#orderId" or "#request.paymentId()" against the call's arguments. */
    public String evaluate(String expression, JoinPoint joinPoint) {
        var method = ((MethodSignature) joinPoint.getSignature()).getMethod();
        var context = new MethodBasedEvaluationContext(
                joinPoint.getTarget(), method, joinPoint.getArgs(), parameterNames);

        Object value = cache.computeIfAbsent(expression, parser::parseExpression).getValue(context);
        if (value == null) {
            throw new IllegalArgumentException(
                    "Expression '" + expression + "' is null for " + joinPoint.getSignature().toShortString());
        }
        return value.toString();
    }
}
```

And the audit aspect:

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@interface Audited {
    String action();
    String subject();   // SpEL, e.g. "#orderId"
}

record AuditEntry(Instant at, String actor, String action, String subject, String outcome) {}

interface AuditLog {
    void record(AuditEntry entry);
}

interface CurrentUser {
    String name();   // backed by SecurityContextHolder in a real application
}

@Aspect
@Component
class AuditAspect {

    private final AuditLog auditLog;
    private final CurrentUser currentUser;
    private final InvocationExpressions expressions;

    AuditAspect(AuditLog auditLog, CurrentUser currentUser, InvocationExpressions expressions) {
        this.auditLog = auditLog;
        this.currentUser = currentUser;
        this.expressions = expressions;
    }

    @Around("@annotation(audited)")
    Object audit(ProceedingJoinPoint joinPoint, Audited audited) throws Throwable {
        String subject = expressions.evaluate(audited.subject(), joinPoint);
        String outcome = "SUCCESS";
        try {
            return joinPoint.proceed();
        } catch (Throwable error) {
            outcome = "FAILED: " + error.getClass().getSimpleName();
            throw error;
        } finally {
            auditLog.record(new AuditEntry(
                    Instant.now(), currentUser.name(), audited.action(), subject, outcome));
        }
    }
}

@Service
class RefundService {
    @Audited(action = "REFUND_ORDER", subject = "#orderId")
    void refund(String orderId, int amountInCents) {
        if (amountInCents > 100_000) {
            throw new IllegalStateException("needs manager approval");
        }
    }
}
```

A normal refund and one over the limit record:

```text
AuditEntry[at=2026-12-25T06:17:15.821014646Z, actor=alice, action=REFUND_ORDER, subject=ord-1001, outcome=SUCCESS]
AuditEntry[at=2026-12-25T06:17:15.824725754Z, actor=alice, action=REFUND_ORDER, subject=ord-1002, outcome=FAILED: IllegalStateException]
```

Decide on purpose how auditing relates to the transaction. If the audit row is written **inside** the business transaction, a rollback erases the record of the failed attempt. Run the aspect outside the transaction, or write the entry with `Propagation.REQUIRES_NEW`. Decide as well what happens when the audit log itself is down: here, an exception from `record` in the `finally` block would replace the method's real result. Regulated systems may want that ("no audit, no refund"); others should catch and alert.

The expressions come from annotations in your source code, which is safe. Never evaluate SpEL that contains user input.

### 4. Retrying Temporary Failures

Retries show what `@Around` can do that nothing else can: call `proceed()` more than once.

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@interface RetryOnFailure {
    int maxAttempts() default 3;
    long delayMillis() default 200;
    Class<? extends Throwable>[] on();
}

@Aspect
@Component
@Order(200)
class RetryAspect {

    private static final Logger log = LoggerFactory.getLogger(RetryAspect.class);

    @Around("@annotation(retry)")
    Object retry(ProceedingJoinPoint joinPoint, RetryOnFailure retry) throws Throwable {
        long delay = retry.delayMillis();
        for (int attempt = 1; ; attempt++) {
            try {
                return joinPoint.proceed();
            } catch (Throwable error) {
                if (attempt >= retry.maxAttempts() || !isRetryable(error, retry.on())) {
                    throw error;
                }
                log.warn("{} failed on attempt {} ({}), retrying in {} ms",
                        joinPoint.getSignature().toShortString(), attempt, error.getMessage(), delay);
                Thread.sleep(delay);
                delay *= 2;
            }
        }
    }

    private static boolean isRetryable(Throwable error, Class<? extends Throwable>[] types) {
        for (var type : types) {
            if (type.isInstance(error)) {
                return true;
            }
        }
        return false;
    }
}
```

With two timeouts and then a success, at a 20 ms delay:

```text
WARN  RetryAspect : StockClient.available(..) failed on attempt 1 (gateway timeout), retrying in 20 ms
WARN  RetryAspect : StockClient.available(..) failed on attempt 2 (gateway timeout), retrying in 40 ms
```

That is worth understanding, but **on Spring Framework 7 you don't need to write it.** Retry support is part of the core:

```java
@Configuration
@EnableResilientMethods
class ResilienceConfig {}

@Service
class InventoryClient {

    final AtomicInteger calls = new AtomicInteger();

    // Up to 4 calls in total: the first one plus 3 retries
    @Retryable(includes = GatewayTimeoutException.class, maxRetries = 3, delay = 100, multiplier = 2, jitter = 20)
    @ConcurrencyLimit(10)
    public int available(String sku) {
        if (calls.incrementAndGet() < 4) {
            throw new GatewayTimeoutException("inventory gateway timeout");
        }
        return 12;
    }
}
```

Watch the counting: `maxRetries = 3` means three *more* attempts, four calls in total, while the custom `maxAttempts = 3` counts them all. `@ConcurrencyLimit(10)` keeps at most ten threads inside the method at once, which is especially useful with virtual threads, where no pool size limits you.

Two rules hold for both versions. Retry **only operations that are safe to repeat**, because a timeout doesn't tell you whether the payment went through. And list the exceptions explicitly, since retrying a validation error just fails more slowly.

### 5. Idempotency: Charge the Card Once

The client times out and sends the payment again. An idempotency key lets the server recognise the repeat and return the first answer:

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@interface Idempotent {
    String key();
}

interface IdempotencyStore {
    /** Atomically claims the key. Returns false if somebody already holds it. */
    boolean claim(String key);
    void complete(String key, Object result);
    Optional<Object> findResult(String key);
    void release(String key);
}

class DuplicateRequestException extends RuntimeException {
    DuplicateRequestException(String key) {
        super("Request " + key + " is already being processed");
    }
}

@Aspect
@Component
class IdempotencyAspect {

    private final IdempotencyStore store;
    private final InvocationExpressions expressions;

    IdempotencyAspect(IdempotencyStore store, InvocationExpressions expressions) {
        this.store = store;
        this.expressions = expressions;
    }

    @Around("@annotation(idempotent)")
    Object runOnce(ProceedingJoinPoint joinPoint, Idempotent idempotent) throws Throwable {
        String key = joinPoint.getSignature().toShortString()
                + ":" + expressions.evaluate(idempotent.key(), joinPoint);

        if (!store.claim(key)) {
            // Finished before: replay the result. Still running: refuse.
            return store.findResult(key).orElseThrow(() -> new DuplicateRequestException(key));
        }
        Object result;
        try {
            result = joinPoint.proceed();
        } catch (Throwable error) {
            store.release(key);   // let the client try again
            throw error;
        }
        store.complete(key, result);
        return result;
    }
}

record PaymentRequest(String requestId, String orderId, int amountInCents) {}
record PaymentReceipt(String paymentId) {}

@Service
class PaymentService {
    @Idempotent(key = "#request.requestId()")
    PaymentReceipt pay(PaymentRequest request) {
        System.out.println("charging the card for " + request.orderId());
        return new PaymentReceipt("pay-" + UUID.randomUUID());
    }
}
```

Calling `pay` twice with the same `requestId` charges once and returns the same receipt:

```text
charging the card for ord-1001
=> PaymentReceipt[paymentId=pay-30b93a2b-b238-43dd-a050-45c5df243e84]
=> PaymentReceipt[paymentId=pay-30b93a2b-b238-43dd-a050-45c5df243e84]
```

The key must be claimed **atomically**. "Look it up, then insert" lets two simultaneous requests both through. In tests a `ConcurrentHashMap.putIfAbsent` is enough. With several instances you need a shared store: a unique constraint in the database, or Redis `SET key value NX EX ttl`.

This version leaves some work for production. Claims need an expiry, or a crash halfway leaves the key locked for good. The key should include the customer, so nobody can replay another customer's receipt. And releasing the claim on *every* error is only right if the failure means nothing was charged; after a gateway timeout, look up the payment's state before trying again.

### 6. Distributed Locks

Two requests change the same seat map at the same time, on two servers, so `synchronized` can't help. The aspect does the acquiring and releasing, and the annotation names what is locked:

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@interface Locked {
    String key();
    long waitMillis() default 2_000;
}

interface LockProvider {
    Lock lockFor(String key);   // Redis, JDBC, ZooKeeper ... behind the java.util.concurrent API
}

class ResourceBusyException extends RuntimeException {
    ResourceBusyException(String key) {
        super(key + " is being changed by another request");
    }
}

@Aspect
@Component
@Order(100)   // outside retries and outside the transaction
class LockAspect {

    private final LockProvider locks;
    private final InvocationExpressions expressions;

    LockAspect(LockProvider locks, InvocationExpressions expressions) {
        this.locks = locks;
        this.expressions = expressions;
    }

    @Around("@annotation(locked)")
    Object withLock(ProceedingJoinPoint joinPoint, Locked locked) throws Throwable {
        String key = expressions.evaluate(locked.key(), joinPoint);
        Lock lock = locks.lockFor(key);
        if (!lock.tryLock(locked.waitMillis(), TimeUnit.MILLISECONDS)) {
            throw new ResourceBusyException(key);
        }
        try {
            return joinPoint.proceed();
        } finally {
            lock.unlock();
        }
    }
}

@Service
class SeatService {
    @Locked(key = "'show:' + #showId", waitMillis = 100)
    void reserve(String showId, int seats) throws InterruptedException {
        Thread.sleep(300);   // read the seat map, check it, write it back
    }
}
```

While one thread reserves seats for show `s1`, a second request for `s1` gets `ResourceBusyException` after 100 ms, and a request for `s2` goes straight through.

The order relative to the transaction is critical. The lock must be released **after** the commit. If it is released first, the next request can enter and read the old data. That is what `@Order(100)` is for, and the ordering section below proves it works. If the protected data is all in one database, consider `SELECT ... FOR UPDATE` or optimistic locking first; they need no extra infrastructure.

### 7. Rate Limiting per Caller

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@interface RateLimited {
    int permits();
    long windowSeconds() default 60;
    String key();
}

class RateLimitExceededException extends RuntimeException {
    RateLimitExceededException(String key) {
        super("Rate limit exceeded for " + key);
    }
}

@Aspect
@Component
class RateLimitAspect {

    private record Window(long number, int used) {}

    private final ConcurrentMap<String, Window> windows = new ConcurrentHashMap<>();
    private final InvocationExpressions expressions;

    RateLimitAspect(InvocationExpressions expressions) {
        this.expressions = expressions;
    }

    @Before("@annotation(limit)")
    void check(JoinPoint joinPoint, RateLimited limit) {
        String key = joinPoint.getSignature().toShortString()
                + ":" + expressions.evaluate(limit.key(), joinPoint);
        long current = System.nanoTime() / TimeUnit.SECONDS.toNanos(limit.windowSeconds());

        Window window = windows.compute(key, (k, old) ->
                old == null || old.number() != current
                        ? new Window(current, 1)
                        : new Window(current, old.used() + 1));
        if (window.used() > limit.permits()) {
            throw new RateLimitExceededException(key);
        }
    }
}

@Service
class PasswordResetService {
    @RateLimited(permits = 3, windowSeconds = 3600, key = "#email")
    void sendResetLink(String email) {
        System.out.println("reset link sent to " + email);
    }
}
```

The fourth request for the same address within the hour throws `RateLimitExceededException`, while another address is unaffected. `@Before` is enough here, because throwing from it stops the call.

This is a teaching version: a fixed window, one server, and a map that never forgets a key. For real traffic, keep the counters in Redis or use a library such as Bucket4j. *[Top 10 considerations while designing Rate-Limiter in a System Design Interview](/blog/top-10-considerations-for-rate-limiter-system-design)* goes through the design choices. If the limit applies to whole URLs, a gateway or servlet filter is a better place, since it rejects the request before any work is done.

### 8. Feature Flags

```java
@Target({ElementType.TYPE, ElementType.METHOD})
@Retention(RetentionPolicy.RUNTIME)
@interface FeatureGate {
    String value();
}

class FeatureDisabledException extends RuntimeException {
    FeatureDisabledException(String feature) {
        super("Feature '" + feature + "' is disabled");
    }
}

@Aspect
@Component
class FeatureGateAspect {

    private final Environment environment;   // or a feature-flag client

    FeatureGateAspect(Environment environment) {
        this.environment = environment;
    }

    @Before("@annotation(gate)")
    void checkMethod(FeatureGate gate) {
        check(gate);
    }

    // Class-level gate, unless the method has its own
    @Before("@within(gate) && !@annotation(com.shop.usecases.FeatureGate)")
    void checkClass(FeatureGate gate) {
        check(gate);
    }

    private void check(FeatureGate gate) {
        if (!environment.getProperty("features." + gate.value(), Boolean.class, false)) {
            throw new FeatureDisabledException(gate.value());
        }
    }
}

@Service
class GiftCardService {
    @FeatureGate("gift-cards")
    String issue(int amountInCents) {
        return "gift-5521";
    }
}
```

With `features.gift-cards` unset, `issue` throws `FeatureDisabledException`, and a `@RestControllerAdvice` can turn that into a 404. The second pointcut excludes methods with their own annotation, so a method-level gate **overrides** the class-level one instead of adding to it.

It fits an on/off switch for a whole operation. When the flag chooses between two algorithms, a plain `if` or a strategy is easier to follow.

### 9. Translating Exceptions at a Boundary

Your services shouldn't have to know that the courier's API is called over HTTP and fails with `IOException`:

```java
@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
@Component
@interface PartnerClient {
    String partner();
}

class PartnerUnavailableException extends RuntimeException {
    PartnerUnavailableException(String partner, Throwable cause) {
        super(partner + " is unavailable", cause);
    }
}

@Aspect
@Component
class PartnerExceptionAspect {

    @AfterThrowing(pointcut = "@within(client)", throwing = "error")
    void translate(PartnerClient client, IOException error) {
        throw new PartnerUnavailableException(client.partner(), error);
    }
}

@PartnerClient(partner = "CourierExpress")
class CourierClient {
    String track(String parcelId) throws IOException {
        throw new IOException("connection reset");
    }
}
```

The caller sees `PartnerUnavailableException: CourierExpress is unavailable`, with the original exception as its cause. Throwing from `@AfterThrowing` replaces the exception, and because the parameter is an `IOException`, other exceptions pass through untouched. `@PartnerClient` is itself annotated with `@Component`, so one annotation registers the bean and selects the advice.

Spring does this for you with `@Repository`, where database exceptions become the `DataAccessException` hierarchy. That is implemented with a proxy as well.

### 10. Correlation IDs for Background Work

HTTP requests usually get a correlation or trace ID from a filter. Scheduled jobs and message listeners have no filter, but they do have annotated methods:

```java
@Aspect
@Component
@Order(Ordered.HIGHEST_PRECEDENCE)
class JobCorrelationAspect {

    @Around("@annotation(org.springframework.scheduling.annotation.Scheduled)")
    Object withCorrelationId(ProceedingJoinPoint joinPoint) throws Throwable {
        String id = "job-" + UUID.randomUUID().toString().substring(0, 8);
        try (var ignored = MDC.putCloseable("correlationId", id)) {
            return joinPoint.proceed();
        }
    }
}

@Component
class AbandonedCartJob {

    private static final Logger log = LoggerFactory.getLogger(AbandonedCartJob.class);

    @Scheduled(cron = "0 0 * * * *")
    void remindCustomers() {
        log.info("sending reminders");
    }
}
```

With `%X{correlationId}` in the log pattern, every line of one run carries the same ID:

```text
INFO  [job-40bf99aa] AbandonedCartJob : sending reminders
```

It has the highest precedence so that log lines from other aspects carry the ID too. The same pattern works for a tenant ID or any other per-call context: **set, proceed, clear in `finally`** (here, try-with-resources). If you skip the clearing, the next task on that pooled thread inherits the value. MDC is stored per thread, so the ID doesn't follow work handed to another thread unless you copy it over. If you already use Micrometer Tracing, prefer its trace IDs.

## Ordering Aspects

Once two aspects match one method, their order is part of your program's behaviour. Without `@Order` it is **undefined** between aspects. The rule is: **the lowest number is outermost**. It runs first on the way in and last on the way out.

Spring's transaction advice has the lowest precedence by default (`Ordered.LOWEST_PRECEDENCE`), which makes it the innermost. An aspect of yours with any smaller number therefore wraps the transaction. This program checks that, with a first attempt that fails on an optimistic lock:

```java
package com.shop.ordering;

import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.core.annotation.Order;
import org.springframework.dao.OptimisticLockingFailureException;
import org.springframework.stereotype.Component;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionSynchronizationManager;

@SpringBootApplication
public class OrderingApplication {
    public static void main(String[] args) {
        var context = SpringApplication.run(OrderingApplication.class, args);
        context.getBean(StockService.class).reserve("sku-42");
    }

    static void trace(String text) {
        boolean inTransaction = TransactionSynchronizationManager.isActualTransactionActive();
        System.out.println(text + " (transaction active: " + inTransaction + ")");
    }
}

@Service
class StockService {
    private int calls;

    @Transactional
    public void reserve(String sku) {
        OrderingApplication.trace("    reserve() body, call " + ++calls);
        if (calls == 1) {
            throw new OptimisticLockingFailureException("stale version");
        }
    }
}

@Aspect
@Component
@Order(100)
class LockAspect {
    @Around("execution(* com.shop.ordering.StockService.*(..))")
    Object lock(ProceedingJoinPoint joinPoint) throws Throwable {
        OrderingApplication.trace("lock acquired");
        try {
            return joinPoint.proceed();
        } finally {
            OrderingApplication.trace("lock released");
        }
    }
}

@Aspect
@Component
@Order(200)
class ConflictRetryAspect {
    @Around("execution(* com.shop.ordering.StockService.*(..))")
    Object retryOnce(ProceedingJoinPoint joinPoint) throws Throwable {
        OrderingApplication.trace("  first attempt");
        try {
            return joinPoint.proceed();
        } catch (OptimisticLockingFailureException conflict) {
            OrderingApplication.trace("  second attempt");
            return joinPoint.proceed();
        }
    }
}
```

With an in-memory H2 database supplying the transaction manager, it prints:

```text
lock acquired (transaction active: false)
  first attempt (transaction active: false)
    reserve() body, call 1 (transaction active: true)
  second attempt (transaction active: false)
    reserve() body, call 2 (transaction active: true)
lock released (transaction active: false)
```

This is exactly what we want: the first transaction is rolled back before the second attempt starts a fresh one, and the lock outlives them both. A retry *inside* the transaction would repeat the work in a transaction that may already be marked for rollback. The built-in `@Retryable` gets this right without configuration: on a method that also had `@Transactional`, each attempt ran in its own transaction.

A sensible order, from the outside in:

| Order | Aspect | Why there |
|---|---|---|
| 1 | Correlation ID, tenant context | Everything inside can use it |
| 2 | Metrics, logging | Measure what the caller experiences, retries included |
| 3 | Security, feature flags, rate limits | Reject before doing expensive work |
| 4 | Audit | Records the final outcome, outside the rollback |
| 5 | Idempotency | Repeats never reach the lock |
| 6 | Lock | Held until after the commit |
| 7 | Retry | A fresh transaction per attempt |
| 8 | Transaction | As short as possible |

This is a starting point, not a law. If denied attempts must be audited, for example, move audit outside security. Keep the numbers in one class of constants, with gaps between them, so the whole order can be read in one place. `@Order` goes on the aspect **class**; on an advice method it has no effect.

## Introductions: Adding an Interface

An aspect can make beans implement an interface they never declared:

```java
interface CallCounter {
    void increment();
    long calls();
}

class DefaultCallCounter implements CallCounter {
    private final AtomicLong calls = new AtomicLong();
    public void increment() { calls.incrementAndGet(); }
    public long calls() { return calls.get(); }
}

@Aspect
@Component
class CallCounterAspect {

    @DeclareParents(value = "com.shop.mixin.*Service", defaultImpl = DefaultCallCounter.class)
    static CallCounter mixin;

    @Before("execution(* com.shop.mixin.*Service.*(..)) && this(counter)")
    void count(CallCounter counter) {
        counter.increment();
    }
}

@Service
class CatalogService {
    String find(String sku) { return "Keyboard"; }
}
```

```java
CatalogService catalog = context.getBean(CatalogService.class);
catalog.find("sku-42");
catalog.find("sku-43");

System.out.println(((CallCounter) catalog).calls());   // 2
```

`CatalogService` knows nothing about `CallCounter`, yet its proxy implements it, and each bean has its own counter. This is rarely needed in application code. Frameworks use it to add management or state-tracking interfaces to existing objects. If you control the class, an ordinary interface is clearer.

## Advisors Without @Aspect

The annotations are one front end. You can also register an `Advisor` directly:

```java
@Configuration(proxyBeanMethods = false)
class TracingConfiguration {

    @Bean
    @Role(BeanDefinition.ROLE_INFRASTRUCTURE)
    static Advisor tracedAdvisor() {
        MethodInterceptor interceptor = invocation -> {
            System.out.println("trace start " + invocation.getMethod().getName());
            try {
                return invocation.proceed();
            } finally {
                System.out.println("trace end");
            }
        };
        var pointcut = AnnotationMatchingPointcut.forMethodAnnotation(Traced.class);
        var advisor = new DefaultPointcutAdvisor(pointcut, interceptor);
        advisor.setOrder(50);
        return advisor;
    }
}
```

Every method annotated with `@Traced` now prints its trace lines. This style suits **shared libraries and Spring Boot starters**: there is no expression to mistype, the pointcut is type-safe Java, and it can be built from configuration properties. The `@Bean` method is `static` and has the infrastructure role so that creating the advisor doesn't force other beans to be created too early.

For application code, `@Aspect` is easier to read.

## Pitfalls

### 1. Self-Invocation: The Advice That Never Runs

This is the most common AOP bug, and it affects `@Transactional`, `@Cacheable` and `@Async` just as much:

```java
@Service
class InvoiceService {
    void sendAll() {
        send("inv-1");            // this.send(...): no proxy, no advice
    }

    @Audited(action = "SEND_INVOICE", subject = "#id")
    void send(String id) { ... }
}
```

The proxy hands `sendAll()` to the target. From then on `this` is the target, and the call to `send` never passes the proxy again.

```text
from outside:   caller --> proxy --> advice --> target.send()
from inside:    caller --> proxy --> target.sendAll() --> this.send()     no advice
```

**Fixes, best first:**

1. **Move the method to another bean.** It often belonged there anyway.
2. **Use the programmatic API** when there is one, such as `TransactionTemplate`.
3. **Call yourself through the proxy**, with a lazily resolved reference:

```java
@Service
class InvoiceService {
    private final ObjectProvider<InvoiceService> self;

    InvoiceService(ObjectProvider<InvoiceService> self) {
        this.self = self;
    }

    void sendAll() {
        self.getObject().send("inv-1");   // through the proxy: advised
    }
    // ...
}
```

`AopContext.currentProxy()` does the same but ties your code to Spring AOP and requires `exposeProxy = true`.

### 2. final and private Methods

CGLIB intercepts by overriding, and `final` and `private` methods can't be overridden. A **private** method is simply not advised. A **final** one is worse:

```java
@Service
class TaxService {
    private final String region = loadRegion();   // "AT"

    @Logged
    String region() { return region; }

    @Logged
    final String rate() { return "rate for " + region.toLowerCase(); }
}
```

`region()` works. Calling `rate()` from another bean throws:

```text
java.lang.NullPointerException: Cannot invoke "String.toLowerCase()" because "this.region" is null
```

The proxy couldn't override `rate()`, so the method ran **on the proxy object itself**, whose constructor never ran and whose fields are `null`. If you see an impossible `NullPointerException` on an injected field, look for `final`. A `final` *class* at least fails at startup, with `Cannot subclass final class`. In Kotlin, where classes and methods are final by default, use the `kotlin-spring` compiler plugin.

### 3. Objects Spring Doesn't Manage

`new OrderService()` gives you no proxy. Neither do JPA entities, DTOs or objects made by a library. Only beans obtained from the context are advised.

### 4. Losing the Result or the Exception

```java
// Broken: every advised method now returns null
@Around("@annotation(com.shop.Logged)")
void log(ProceedingJoinPoint joinPoint) throws Throwable {
    joinPoint.proceed();
}
```

When a method returns a primitive, this fails loudly with `AopInvocationException: Null return value from advice does not match primitive return type`. For objects, the caller just gets `null`. **Always declare `Object` and return what `proceed()` returned.** Likewise, a `catch` that logs without rethrowing turns failures into successes, and if a transaction advice sits outside it, that transaction commits.

### 5. Checked Exceptions the Method Doesn't Declare

If advice throws a checked exception that the intercepted method doesn't declare, the caller gets an `UndeclaredThrowableException`, which none of its `catch` blocks expect. Throw unchecked exceptions from aspects. The retry and lock aspects above have a small gap here: `Thread.sleep` and `tryLock` can throw `InterruptedException`. In production, catch it, call `Thread.currentThread().interrupt()` and throw an unchecked exception.

### 6. Asynchronous Return Types

A method that returns `CompletableFuture`, `Mono` or `Flux` returns **before** the work is done. A `finally` block then measures only how long it took to start. For a call taking 200 ms, the naive timer reported 1 ms. Attach to the future instead:

```java
@Around("execution(java.util.concurrent.CompletableFuture com.shop.pitfalls.AsyncService.load2())")
Object timeAsync(ProceedingJoinPoint joinPoint) throws Throwable {
    long start = System.nanoTime();
    var future = (CompletableFuture<?>) joinPoint.proceed();
    return future.whenComplete((result, error) ->
            System.out.println("finished in " + (System.nanoTime() - start) / 1_000_000 + " ms"));
}
```

That reported 201 ms. The same goes for retries, locks and MDC: around an asynchronous method, a plain `try/finally` releases the lock while the work is still running. For Reactor types, build on the returned publisher with operators such as `doFinally`.

### 7. Pointcuts That Match Too Much

`execution(* *(..))` or `within(com..*)` tries to proxy beans you never thought of, including library and framework beans. You get slower startup, failures on final classes, and noise. `@target`, `@args`, `args`, `this` and `target` need care for a related reason: part of the check can only be made at call time, so used **alone** they can cause proxies to be created around very many beans. Always combine them with a narrowing designator:

```java
@Before("within(com.shop..*) && @target(com.shop.Audited)")
```

### 8. Pointcuts That Match Nothing

The opposite mistake is silent. A renamed package or a typo in an `execution` pattern turns the aspect off, and nothing complains. **Write a test that proves the bean is advised**, as shown below. A mistyped annotation name in `@annotation(com.shop.Nope)` is just as silent: in my test Spring accepted the expression and matched nothing. Binding the annotation to a parameter (`@annotation(audited)`) is safer, because the compiler then checks the type and a rename updates it.

### 9. Annotations on Interfaces and Overridden Methods

`@annotation(...)` looks at the method of the target class. In my tests, an annotation on the **interface's** method was ignored when the implementation didn't repeat it, and so was an annotation on a superclass method that the subclass had overridden. Put annotations on the concrete methods. Spring's own annotations, like `@Transactional`, search more widely with their own pointcuts, so don't assume yours behaves the same.

### 10. Beans Created Too Early

If a `BeanPostProcessor` depends on your service, that service is created before auto-proxying is ready and may never be advised. Spring logs that the bean `is not eligible for getting processed by all BeanPostProcessors`. Take that line seriously. Declare such post-processors in `static @Bean` methods with as few dependencies as possible.

Also, **aspects are never advised themselves**. An `@Transactional` method inside an `@Aspect` class doesn't open a transaction; delegate to another bean.

### 11. Shared State in Aspects

An aspect is a singleton used by every thread. A `private long start` field that is set in `@Before` and read in `@After` mixes up concurrent calls. Keep per-call data in local variables of one `@Around` method.

### 12. Business Logic in Aspects

If removing an aspect changes the *result* of a use case (prices, discounts, stock), the logic is in the wrong place. Someone reading the service has no way to know it exists. A good test: would the method still make sense, and be correct for one well-behaved caller, without the aspect?

## Debugging: Why Isn't My Advice Running?

Check in this order:

1. **Is the aspect a bean?** `@Aspect` alone isn't enough.
2. **Is the target proxied?** `AopUtils.isAopProxy(bean)`, or look for `$$SpringCGLIB$$` in `bean.getClass().getName()`.
3. **Which advisors does it have?** `((Advised) bean).getAdvisors()` lists them in order.
4. **Is it a self-invocation?** Set a breakpoint in the method. If the frames directly below it are another method of the same class, not Spring's proxy classes, that's the cause.
5. **Is the method `final`, `private` or `static`?**
6. **Does the pointcut match?** Try it with `AspectJExpressionPointcut`, as in the explorer above.
7. **Do the parameter types filter it out?** Check the `returning` and `throwing` types.

## Testing Aspects

### The Advice Alone

`AspectJProxyFactory` applies an aspect to any object, with no Spring context, so the test takes milliseconds:

```java
package com.shop.usecases;

import org.junit.jupiter.api.Test;
import org.springframework.aop.aspectj.annotation.AspectJProxyFactory;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class RetryAspectTest {

    static class FlakyGateway {
        int calls;

        @RetryOnFailure(on = GatewayTimeoutException.class, maxAttempts = 3, delayMillis = 1)
        String charge(int failures) {
            if (++calls <= failures) {
                throw new GatewayTimeoutException("timeout");
            }
            return "ok";
        }
    }

    private final FlakyGateway target = new FlakyGateway();
    private final FlakyGateway gateway = proxy(target);

    private static FlakyGateway proxy(FlakyGateway target) {
        var factory = new AspectJProxyFactory(target);
        factory.setProxyTargetClass(true);
        factory.addAspect(new RetryAspect());
        return factory.getProxy();
    }

    @Test
    void retriesUntilTheCallSucceeds() {
        assertThat(gateway.charge(2)).isEqualTo("ok");
        assertThat(target.calls).isEqualTo(3);
    }

    @Test
    void givesUpAfterMaxAttempts() {
        assertThatThrownBy(() -> gateway.charge(5)).isInstanceOf(GatewayTimeoutException.class);
        assertThat(target.calls).isEqualTo(3);
    }
}
```

This tests the logic *and* the pointcut, since the proxy is a real one.

### The Wiring

One small context test proves that the real bean is advised:

```java
@SpringJUnitConfig({RefundService.class, AuditAspect.class, InvocationExpressions.class})
@ImportAutoConfiguration(AopAutoConfiguration.class)
class AuditWiringTest {

    @Autowired RefundService refunds;
    @MockitoBean AuditLog auditLog;
    @MockitoBean CurrentUser currentUser;

    @Test
    void refundsAreAudited() {
        when(currentUser.name()).thenReturn("alice");

        refunds.refund("ord-1001", 500);

        assertThat(AopUtils.isAopProxy(refunds)).isTrue();
        verify(auditLog).record(argThat(entry ->
                entry.actor().equals("alice")
                        && entry.action().equals("REFUND_ORDER")
                        && entry.subject().equals("ord-1001")
                        && entry.outcome().equals("SUCCESS")));
    }
}
```

`AopAutoConfiguration` switches on proxying as in the real application, while only three beans are loaded. This test fails the day somebody renames a package or deletes an annotation, which is what pitfall 8 needs.

In plain unit tests, `new RefundService()` runs without any aspects. That is a benefit: business logic is tested without the infrastructure.

## Performance

An advised call goes through the proxy and creates a few small objects. In a rough loop on my machine, a method with one pass-through `@Around` advice cost about 63 ns per call once warmed up. That isn't a rigorous benchmark, but the size is informative: a database query taking 1 ms is over ten thousand times slower. What your advice *does* (formatting arguments, evaluating SpEL, calling Redis) matters far more than the proxy.

So don't worry about it on services, repositories and clients. Do avoid advising tiny methods called millions of times in a loop, and check cheap conditions such as the log level before doing expensive work. Broad pointcuts also cost **startup time**, as each bean's methods must be checked against them.

## Spring AOP or Full AspectJ?

AspectJ weaves aspects into the bytecode, either at compile time or while classes are loaded. There is no proxy, so the proxy's limits disappear.

| | Spring AOP | AspectJ weaving |
|---|---|---|
| Mechanism | Proxies at runtime | Modified bytecode |
| Join points | Method executions | Methods, constructors, fields, static members and more |
| Works on | Spring beans | Any class, including entities |
| Self-invocation, private and final methods | Not advised | Advised |
| Setup | A starter | Compiler plugin or Java agent |
| Cost per call | Small | Close to a direct call |

Start with Spring AOP. Move to AspectJ only when you truly need to advise objects that aren't beans, or internal calls you can't restructure. `@Transactional`, `@Cacheable` and `@Async` can also run in AspectJ mode (`mode = AdviceMode.ASPECTJ`), so you can switch for one feature.

## When Something Else Fits Better

| You want to | Use | Because |
|---|---|---|
| Act on every HTTP request (headers, authentication, CORS) | Servlet filter | Sees requests that never reach a controller |
| Act around controllers, with access to the handler | `HandlerInterceptor` | Has the request, the response and the handler method |
| Turn exceptions into HTTP responses | `@RestControllerAdvice` | Built for that |
| Wrap one particular class | A decorator | Explicit, visible, no framework |
| React to something that happened | Application events | The publisher states the fact openly |
| Wrap one block of code within a method | A lambda-taking template (`TransactionTemplate`) | Aspects can't see inside methods |
| Add behaviour to many unrelated beans | **An aspect** | This is what AOP is for |

Filters are described in *[@ServletRegistration & @FilterRegistration in Spring Boot 3.5](/blog/servlet-and-filter-registration-in-spring-boot)*. Aspects and decorators both serve the idea behind *[The Open-Closed Principle in Java](/blog/open-closed-principle)*: adding behaviour without editing the class.

## Cheat Sheet

| Task | Write |
|---|---|
| All methods of all services in a package tree | `within(com.shop..*) && @within(org.springframework.stereotype.Service)` |
| Annotated methods, with the annotation's values | `@annotation(audited)` plus an `Audited audited` parameter |
| Annotated methods *or* classes | `@annotation(com.shop.Logged) \|\| @within(com.shop.Logged)` |
| All implementations of an interface | `execution(* com.shop.OrderRepository.*(..))` |
| Block a call | `@Before` that throws |
| Time, lock, set context | `@Around` with `try/finally` |
| Retry, cache, skip | `@Around` that decides about `proceed()` |
| Replace an exception | `@AfterThrowing` that throws another |
| Run outside the transaction | `@Order` with any number below `Ordered.LOWEST_PRECEDENCE` |
| Check that a bean is proxied | `AopUtils.isAopProxy(bean)` |

Before merging an aspect, ask:

- Does Spring or a library already provide this?
- Is the pointcut as narrow as it can be, and is there a test proving that it matches?
- Does `@Around` return the result and rethrow the exception?
- Is `@Order` set, and is it right relative to the transaction?
- Is the aspect free of per-call state in fields?
- Does it behave with asynchronous return types, if it can meet any?
- Can it log or store sensitive data?

## Conclusion

Spring AOP comes down to one mechanism: callers hold a **proxy**, and the proxy runs a chain of **advice** before and after the real method. The pointcut decides which methods get the chain, and `@Order` decides how it is nested.

The mechanism explains the good parts and the traps alike. Logging, metrics, auditing, retries, locks and idempotency can each live in one tested class, with a small annotation where they apply. And a call that doesn't pass through the proxy, whether through `this`, a `final` method or an object made with `new`, gets none of it.

Use it for concerns that really do cut across the application, prefer annotations that a reader can see, check first whether Spring already ships the aspect, and keep business rules in the business code. Then the refund method can go back to one line about refunds.

## Sources

- Spring Framework reference, [Aspect Oriented Programming with Spring](https://docs.spring.io/spring-framework/reference/core/aop.html)
- Spring Framework reference, [Declaring a Pointcut](https://docs.spring.io/spring-framework/reference/core/aop/ataspectj/pointcuts.html)
- Spring Framework reference, [Declaring Advice](https://docs.spring.io/spring-framework/reference/core/aop/ataspectj/advice.html)
- Spring Framework reference, [Proxying Mechanisms](https://docs.spring.io/spring-framework/reference/core/aop/proxying.html)
- Spring Framework reference, [Using AspectJ with Spring Applications](https://docs.spring.io/spring-framework/reference/core/aop/using-aspectj.html)
- Spring Framework reference, [Resilience Features](https://docs.spring.io/spring-framework/reference/core/resilience.html)
- Spring Boot wiki, [Spring Boot 4.0 Migration Guide](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide)
- Eclipse AspectJ, [documentation](https://eclipse.dev/aspectj/doc/latest/index.html)
