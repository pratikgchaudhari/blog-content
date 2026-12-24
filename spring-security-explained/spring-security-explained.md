---
title: Spring Security Explained - Filter Chains, Authentication, Authorization, OAuth2, MFA and Securing Real Applications
date: 2026-12-24
summary: An in-depth guide to securing Spring Boot applications with Spring Security 7, from the filter chain and the authentication model to password storage, URL and method authorization, sessions, CSRF, CORS, JWT resource servers, OAuth2 login, multi-factor authentication, custom authentication, testing and the pitfalls that cause real breaches.
tag: spring, spring-security, security, authentication, authorization
draft: false
related: jwt-explained,owasp-top-10-explained,servlet-and-filter-registration-in-spring-boot,spring-transactional-annotation-pitfalls,top-100-spring-boot-interview-questions,top-10-spring-boot-annotations
---

## Introduction

Add one dependency to a Spring Boot application and every endpoint stops answering. A request to `/orders` that returned JSON a minute ago now returns `401 Unauthorized`, a browser is sent to a login page you never wrote, and the console prints a random password. That is Spring Security making its first decision for you: **deny by default**.

Most of the frustration with Spring Security comes from what happens next. You copy a configuration from a blog post, something works, something else returns 403 for no visible reason, and the framework feels like a black box of annotations and lambdas. It isn't one. Underneath is a small set of ideas: a chain of servlet filters, an `Authentication` object stored in a `SecurityContext`, an `AuthenticationManager` that checks credentials, and an `AuthorizationManager` that answers "may this caller do this?". Once you can picture these, every configuration option becomes a choice about one of them.

This article builds that picture and then uses it to secure real applications:

- How a request travels through the security filter chain, with the real filter list Spring Security 7 builds.
- The authentication model: `Authentication`, `SecurityContextHolder`, `AuthenticationManager`, `AuthenticationProvider`, `UserDetailsService`.
- Storing passwords properly, upgrading old hashes on login, and rejecting breached passwords.
- Loading users from a database.
- URL authorization with `authorizeHttpRequests`, multiple filter chains, and custom `AuthorizationManager`s.
- Method security with `@PreAuthorize`, `@PostAuthorize`, `@PostFilter`, role hierarchies and meta-annotations.
- Form login, sessions, logout, remember-me, and a JSON login endpoint for single-page apps.
- CSRF, CORS and security headers, and when each matters.
- Stateless APIs with JWT bearer tokens, OAuth2/OpenID Connect login, and API keys through a custom filter.
- Multi-factor authentication, one-time tokens and passkeys, which are built into Spring Security 7.
- Error handling, testing, reactive applications, migration from older versions, pitfalls and a production checklist.

**Versions.** Everything here targets **Spring Security 7.2** with **Spring Boot 4.2** (the current releases in December 2026) and Java 21, though Spring Security 7 itself needs only Java 17. Every Java configuration in this article was compiled against Spring Boot 4.2.1 and Spring Security 7.2.1, and the behaviour described was checked with MockMvc tests; the outputs and headers shown come from those runs. Where a feature arrived in a specific version, the text says so. If you are on Spring Boot 3.x (Spring Security 6.x), almost everything applies; the section on migration lists the differences.

## What Spring Security Does, and What It Doesn't

Spring Security answers two questions for every request and method call:

1. **Authentication**: who is calling? A customer with a password, a partner system with an API key, a service holding a JWT, or nobody at all (anonymous).
2. **Authorization**: is this caller allowed to do this? Read this order, open the admin page, issue a refund.

Around those two questions it provides **protection against common attacks** that target authenticated users: cross-site request forgery (CSRF), session fixation, clickjacking, content sniffing, and downgrade to plain HTTP through security headers. It also supplies the integrations you would otherwise write yourself: form login, HTTP Basic, OAuth 2.0 and OpenID Connect login, JWT and opaque-token resource servers, SAML 2.0, LDAP, X.509 client certificates, remember-me, one-time-token login, passkeys (WebAuthn) and, since 7.0, multi-factor authentication. Spring Authorization Server, which lets you run your own OAuth 2.0 authorization server, became part of Spring Security in 7.0.

It does **not** protect you from mistakes it can't see. It won't stop SQL injection in a query you build by concatenating strings (use `PreparedStatement`, as covered in *[Prepared Statement in Java](/blog/prepared-statement-in-java)*), it won't notice that an endpoint returns another customer's invoice because you forgot an ownership check, and it won't fix a secret committed to Git. The *[OWASP Top 10 2025 Explained](/blog/owasp-top-10-explained)* post covers the wider list; Spring Security handles a large share of it, but only if it is configured with intent.

## Getting Started: What the Defaults Give You

Add the starter:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-security</artifactId>
</dependency>
```

and take the smallest possible application:

```java
package com.shop.basic;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@SpringBootApplication
public class OrdersApplication {
    public static void main(String[] args) {
        SpringApplication.run(OrdersApplication.class, args);
    }
}

@RestController
class OrderController {
    @GetMapping("/orders")
    List<String> orders() {
        return List.of("ord-1001", "ord-1002");
    }
}
```

With no security configuration of your own, Spring Boot gives you:

- **Every URL requires authentication.**
- **One in-memory user** called `user` with a random password, printed at startup as `Using generated security password: ...`. You can set them with `spring.security.user.name`, `spring.security.user.password` and `spring.security.user.roles`. Boot stops creating this user as soon as you define your own `UserDetailsService`, `AuthenticationProvider` or `AuthenticationManager` bean, or configure an OAuth2 resource server or client.
- **Form login and HTTP Basic**, both enabled. Spring Security picks the response by content negotiation. A browser asking for `text/html` is redirected to a generated login page, while an API client gets a `401` with a Basic challenge:

```text
GET /orders                          -> 401, WWW-Authenticate: Basic realm="Realm", charset="UTF-8"
GET /orders  (Accept: text/html)     -> 302, Location: /login
GET /orders  (Authorization: Basic)  -> 200, ["ord-1001","ord-1002"]
```

- **Logout** at `POST /logout`.
- **CSRF protection** for every state-changing request (`POST`, `PUT`, `PATCH`, `DELETE`).
- **Session fixation protection**: the session ID changes when a user logs in.
- **Security headers** on every response. These are the ones the tests above recorded:

```text
X-Content-Type-Options: nosniff
X-XSS-Protection: 0
Cache-Control: no-cache, no-store, max-age=0, must-revalidate
Pragma: no-cache
Expires: 0
X-Frame-Options: DENY
Strict-Transport-Security: max-age=31536000 ; includeSubDomains   (HTTPS requests only)
```

These defaults are a sound baseline, but they aren't a design. The generated user and login page exist so the application is safe while you build the real configuration. The rest of the article is about that configuration.

## The Architecture: How a Request Is Secured

### From the Servlet Container to the Security Filter Chain

Spring Security is built on servlet filters. A filter sees the request before your controller does and can pass it on, change it, or answer it directly. (Filters themselves, and how Spring Boot registers them, are covered in *[@ServletRegistration & @FilterRegistration in Spring Boot 3.5](/blog/servlet-and-filter-registration-in-spring-boot)*.) Spring Security adds exactly **one** filter to the servlet container, and routes everything through it:

```text
HTTP request
  |
  v
Servlet container filter chain
  |-- other filters (encoding, metrics, tracing, ...)
  |-- DelegatingFilterProxy  "springSecurityFilterChain"
  |       |
  |       v
  |   FilterChainProxy
  |       |-- picks the FIRST SecurityFilterChain whose matcher matches the request
  |       v
  |   SecurityFilterChain  (e.g. "/api/**")
  |       |-- SecurityContextHolderFilter
  |       |-- HeaderWriterFilter
  |       |-- CsrfFilter
  |       |-- ... authentication filters ...
  |       |-- ExceptionTranslationFilter
  |       |-- AuthorizationFilter
  |
  v
DispatcherServlet -> your @Controller
```

- **`DelegatingFilterProxy`** is a plain servlet filter that the container knows about. It looks up a Spring bean named `springSecurityFilterChain` and hands each request to it. This bridges the servlet container's lifecycle and the Spring application context. Spring Boot registers it for you.
- **`FilterChainProxy`** is that bean. It holds a list of `SecurityFilterChain`s, picks the first one whose request matcher matches, and runs that chain's filters. It is also where request-wide protections live, such as the `StrictHttpFirewall` that rejects malicious URLs (encoded slashes, path traversal, non-printable characters) before any of your rules are evaluated.
- **`SecurityFilterChain`** is a request matcher plus an ordered list of filters. Your configuration produces one or more of these beans.

Because only the first matching chain runs, **the order of chains matters**, and a request that matches no chain is not secured by Spring Security at all.

### The Filters, in Order

Spring Security decides which filters to include from your configuration and puts them in a fixed order. You can see the list at startup by setting `logging.level.org.springframework.security.web.DefaultSecurityFilterChain=DEBUG`. These lists were printed by the example applications in this article:

```text
# Spring Boot defaults (form login + HTTP Basic)
DisableEncodeUrlFilter, WebAsyncManagerIntegrationFilter, SecurityContextHolderFilter,
HeaderWriterFilter, CsrfFilter, LogoutFilter, UsernamePasswordAuthenticationFilter,
DefaultResourcesFilter, DefaultLoginPageGeneratingFilter, DefaultLogoutPageGeneratingFilter,
BasicAuthenticationFilter, RequestCacheAwareFilter, SecurityContextHolderAwareRequestFilter,
AnonymousAuthenticationFilter, ExceptionTranslationFilter, AuthorizationFilter

# A stateless JWT API chain (securityMatcher "/api/**")
DisableEncodeUrlFilter, WebAsyncManagerIntegrationFilter, SecurityContextHolderFilter,
HeaderWriterFilter, LogoutFilter, OAuth2ProtectedResourceMetadataFilter,
BearerTokenAuthenticationFilter, RequestCacheAwareFilter, SecurityContextHolderAwareRequestFilter,
AnonymousAuthenticationFilter, SessionManagementFilter, ExceptionTranslationFilter, AuthorizationFilter
```

What the important ones do:

| Filter | Job |
|---|---|
| `DisableEncodeUrlFilter` | Stops the session ID from being written into URLs (`;jsessionid=...`), where it would leak through logs and `Referer` headers. |
| `SecurityContextHolderFilter` | Loads the `SecurityContext` from the `SecurityContextRepository` (the HTTP session by default) at the start of the request, and clears the thread-local at the end. |
| `HeaderWriterFilter` | Adds the security headers. |
| `CorsFilter` | Handles CORS, including pre-flight `OPTIONS` requests, before authentication. Present when you enable `cors()`. |
| `CsrfFilter` | Rejects state-changing requests that don't carry a valid CSRF token. |
| `LogoutFilter` | Handles `POST /logout`: clears the context, invalidates the session, deletes cookies. |
| `UsernamePasswordAuthenticationFilter` | Processes the login form `POST /login`. |
| `BearerTokenAuthenticationFilter` | Reads `Authorization: Bearer ...` and authenticates the token. |
| `BasicAuthenticationFilter` | Reads `Authorization: Basic ...`. |
| `RememberMeAuthenticationFilter` | Logs users back in from a remember-me cookie when there is no session. |
| `AnonymousAuthenticationFilter` | If nobody has authenticated yet, puts an `AnonymousAuthenticationToken` in the context, so that later code never sees `null`. |
| `SessionManagementFilter` / `ConcurrentSessionFilter` | Enforce session policies such as the maximum number of sessions per user. |
| `ExceptionTranslationFilter` | Turns security exceptions thrown further down into HTTP responses (see below). |
| `AuthorizationFilter` | Runs your `authorizeHttpRequests` rules. It comes last, so it sees the final authentication result. |

### Authentication Failures and Access Denied: ExceptionTranslationFilter

`ExceptionTranslationFilter` wraps everything after it. When `AuthorizationFilter` (or a secured method) throws, it decides what the client sees:

- **`AuthenticationException`**, or **`AccessDeniedException` for an anonymous user**: the caller has not proven who they are. The filter clears the context, saves the original request in the `RequestCache` (so the user can be sent back to it after login), and calls the **`AuthenticationEntryPoint`**. The entry point starts authentication. For form login it redirects to `/login`, for HTTP Basic and bearer tokens it returns `401` with a `WWW-Authenticate` challenge.
- **`AccessDeniedException` for an authenticated user**: the caller is known but not allowed. The filter calls the **`AccessDeniedHandler`**, which by default returns `403 Forbidden`.

That is the whole difference between 401 and 403 in Spring Security: **401 means "authenticate first", 403 means "you are authenticated, and the answer is no"**. When a test or a client gets the wrong one, the cause is almost always in which of these two paths was taken.

## The Authentication Model

### Authentication, SecurityContext and SecurityContextHolder

Everything Spring Security knows about the current caller is in one object, the **`Authentication`**:

```java
public interface Authentication extends Principal, Serializable {
    Collection<? extends GrantedAuthority> getAuthorities(); // what the caller may do
    Object getCredentials();   // the password or token; usually erased after login
    Object getDetails();       // extra request data, e.g. remote address and session ID
    Object getPrincipal();     // who: a UserDetails, a Jwt, an OidcUser, a partner ID ...
    boolean isAuthenticated();
    void setAuthenticated(boolean isAuthenticated);
}
```

An `Authentication` plays two roles. **Before** authentication it is a request: "here is a username and password, please check them". **After** authentication it is the result: "this is customer 42, with these authorities". `UsernamePasswordAuthenticationToken.unauthenticated(...)` and `.authenticated(...)` are the two forms for passwords; `JwtAuthenticationToken`, `OAuth2AuthenticationToken` and `AnonymousAuthenticationToken` are others.

The `Authentication` lives in a **`SecurityContext`**, and the context lives in the **`SecurityContextHolder`**, which by default stores it in a `ThreadLocal`. That is why any code running on the request thread can ask who the caller is:

```java
Authentication current = SecurityContextHolder.getContext().getAuthentication();
String customerId = current.getName();
```

In controllers, prefer injection over the static call; it is easier to test:

```java
@GetMapping("/orders/mine")
List<OrderSummary> mine(@AuthenticationPrincipal UserDetails customer) { ... }

@GetMapping("/me")
String me(Authentication authentication) { return authentication.getName(); }
```

Two consequences of the thread-local design are worth remembering:

- **Work handed to another thread loses the context.** An `@Async` method, a `CompletableFuture.supplyAsync`, or a task submitted to your own executor runs with an empty context unless you propagate it (see "Security Context on Other Threads" below).
- **The context is per request.** `SecurityContextHolderFilter` loads it from the session at the start and clears the thread-local at the end. If you authenticate someone in your own code, you must also **save** the context to the `SecurityContextRepository`, or the next request won't know they logged in. This catches people who write their own login endpoint, and is shown later.

### GrantedAuthority, Roles and Authorities

A **`GrantedAuthority`** is a string that represents a permission: `orders:read`, `SCOPE_orders:write`, `ROLE_ADMIN`. Spring Security doesn't give the strings meaning; your rules do.

A **role** is just an authority whose name starts with `ROLE_`. The convention shows up in the API:

- `User.withUsername("asha").roles("ADMIN")` stores the authority `ROLE_ADMIN`.
- `hasRole("ADMIN")` checks for the authority `ROLE_ADMIN`.
- `hasAuthority("ROLE_ADMIN")` checks for the same thing, spelled out.

Mixing them up is a classic cause of mysterious 403s. Spring Security catches the most common slip at startup:

```text
hasRole("ROLE_ADMIN")
  -> IllegalArgumentException: ROLE_ADMIN should not start with ROLE_ since ROLE_ is
     automatically prepended when using hasRole. Consider using hasAuthority instead.

User.withUsername("x").roles("ROLE_ADMIN")
  -> IllegalArgumentException: ROLE_ADMIN cannot start with ROLE_ (it is automatically added)
```

A useful convention: **roles** for coarse groups of people (`CUSTOMER`, `SUPPORT`, `ADMIN`) and **authorities** for fine-grained permissions (`refunds:issue`, `catalog:read`). OAuth2 scopes arrive as authorities prefixed with `SCOPE_`. Since 7.0, factors used during login appear as authorities too (`FACTOR_PASSWORD`, `FACTOR_OTT`), which is how multi-factor authentication is enforced.

### AuthenticationManager, ProviderManager and AuthenticationProvider

Authentication filters don't check credentials themselves. They build an unauthenticated `Authentication` from the request and hand it to an **`AuthenticationManager`**:

```java
public interface AuthenticationManager {
    Authentication authenticate(Authentication authentication) throws AuthenticationException;
}
```

The standard implementation, **`ProviderManager`**, holds a list of **`AuthenticationProvider`**s and asks each one whether it `supports` the token type. The first provider that supports it does the work and either returns an authenticated `Authentication` or throws an `AuthenticationException` (`BadCredentialsException`, `LockedException`, `DisabledException` ...). A `ProviderManager` can also have a parent to fall back to.

```text
UsernamePasswordAuthenticationFilter
   builds UsernamePasswordAuthenticationToken(unauthenticated: "asha@shop.example", "correct-horse-battery")
      |
      v
ProviderManager
   |-- JwtAuthenticationProvider          supports(UsernamePasswordAuthenticationToken)? no
   |-- DaoAuthenticationProvider          supports? yes
          |-- UserDetailsService.loadUserByUsername("asha@shop.example")
          |-- check account: locked? disabled? expired?
          |-- PasswordEncoder.matches(raw, storedHash)
          |-- returns UsernamePasswordAuthenticationToken(authenticated, authorities)
      |
      v
filter stores the result in the SecurityContext, saves it, publishes an AuthenticationSuccessEvent
```

After a successful authentication, `ProviderManager` erases the credentials from the result by default, so the raw password doesn't linger in the session.

For username and password logins the provider is **`DaoAuthenticationProvider`**, which relies on two things you supply: a `UserDetailsService` and a `PasswordEncoder`.

### UserDetails and UserDetailsService

`UserDetailsService` has one method:

```java
UserDetails loadUserByUsername(String username) throws UsernameNotFoundException;
```

and `UserDetails` describes the account: username, password hash, authorities, and four flags (`isEnabled`, `isAccountNonLocked`, `isAccountNonExpired`, `isCredentialsNonExpired`). Spring Security checks the flags before and after the password check, so a locked account fails even with the right password.

Implementations that ship with Spring Security: `InMemoryUserDetailsManager` (tests and demos), `JdbcUserDetailsManager` (a fixed `users`/`authorities` schema) and LDAP-backed ones. Most applications write their own, over their own user table. That comes after the passwords.

## Storing Passwords

### PasswordEncoder and DelegatingPasswordEncoder

Never store passwords; store a slow, salted, one-way hash. Spring Security's `PasswordEncoder` interface does exactly this:

```java
String encode(CharSequence rawPassword);
boolean matches(CharSequence rawPassword, String encodedPassword);
default boolean upgradeEncoding(String encodedPassword) { return false; }
```

The encoder to use is almost always the **`DelegatingPasswordEncoder`** from `PasswordEncoderFactories.createDelegatingPasswordEncoder()`. It writes hashes with an `{id}` prefix that names the algorithm, `{bcrypt}` by default, and when checking a password it reads the prefix and delegates to the right encoder. That means you can change the default algorithm later without breaking existing users.

This program shows the behaviour. It needs `spring-security-crypto` on the classpath, and the output below is from a real run:

```java
package com.shop.crypto;

import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.factory.PasswordEncoderFactories;
import org.springframework.security.crypto.password.PasswordEncoder;

public class PasswordHashingDemo {
    public static void main(String[] args) {
        PasswordEncoder encoder = PasswordEncoderFactories.createDelegatingPasswordEncoder();

        String first = encoder.encode("correct-horse-battery");
        String second = encoder.encode("correct-horse-battery");

        System.out.println(first.substring(0, 15) + "...");               // {bcrypt}$2a$10$...
        System.out.println(first.equals(second));                         // false: a new random salt each time
        System.out.println(encoder.matches("correct-horse-battery", first)); // true
        System.out.println(encoder.matches("Correct-horse-battery", first)); // false
        System.out.println(encoder.upgradeEncoding(first));               // false: already the default

        // A hash written by an older scheme still verifies, and is flagged for upgrade.
        String legacy = "{noop}correct-horse-battery";
        System.out.println(encoder.matches("correct-horse-battery", legacy)); // true
        System.out.println(encoder.upgradeEncoding(legacy));                  // true

        // A stronger work factor: each +1 doubles the time to compute a hash.
        PasswordEncoder strong = new BCryptPasswordEncoder(12);
        long start = System.nanoTime();
        strong.encode("correct-horse-battery");
        System.out.println("cost 12 took about " + (System.nanoTime() - start) / 1_000_000 + " ms");
    }
}
```

```text
{bcrypt}$2a$10$...
false
true
false
false
true
true
cost 12 took about 294 ms
```

The last number depends on the hardware. The `$2a$10$` in the hash records the bcrypt variant and the cost factor 10, the default; the salt and hash follow it. Because the salt is random, two hashes of the same password differ, so you can't look a password up by hashing it. That is why you call `matches`, never compare hashes yourself.

### Choosing an Algorithm

| Encoder | Notes |
|---|---|
| `BCryptPasswordEncoder` | The default. Well understood. Only the first 72 bytes of the password count, which matters only for very long passphrases. Tune the cost so a hash takes a few hundred milliseconds on your servers. |
| `Argon2PasswordEncoder` | Memory-hard, the winner of the Password Hashing Competition and OWASP's first recommendation. Needs Bouncy Castle on the classpath. |
| `SCryptPasswordEncoder` | Memory-hard. Needs Bouncy Castle. |
| `Pbkdf2PasswordEncoder` | Choose this when a FIPS-140 validated algorithm is required. |
| `*Password4jPasswordEncoder` (since 7.0) | Argon2, bcrypt, scrypt, PBKDF2 and balloon hashing implemented with the Password4j library, an alternative to Bouncy Castle. |
| `NoOpPasswordEncoder`, `MessageDigestPasswordEncoder`, `StandardPasswordEncoder` | Deprecated, kept only so you can read and migrate legacy data. Never use them for new hashes. |

Whichever you choose, keep it behind the `DelegatingPasswordEncoder` so the `{id}` prefix travels with every hash.

### Upgrading Old Hashes on Login

Suppose you inherit a table of unsalted SHA-256 hashes. You can't rehash them offline, because you don't know the passwords. You can rehash each one at the moment the user types it. Prefix the old values with their `{id}` (`{SHA-256}...` here, or `{MD5}`, `{sha256}` and so on, matching the IDs `DelegatingPasswordEncoder` knows), and have your `UserDetailsService` also implement **`UserDetailsPasswordService`**. After a successful login, `DaoAuthenticationProvider` asks the encoder whether the stored hash `upgradeEncoding`s, and if so, re-encodes the raw password with the current default and calls `updatePassword`. The test for the example below printed:

```text
BEFORE {SHA-256}{6QWRcjq7KlQVje4H1/D3xQVcu95QJ9vTSds2G5tm4T4=}d809c09ee404be258d2e45737e1a5daa6be876ce32cca05776f528b5e3894e3e
AFTER  {bcrypt}$2a$10$HYKxn3oJdQsSjhPdoDAKxOgtI.ASSJzzHy3aTtS2ousu4MK8Mt/aa
```

Users who never log in again keep the weak hash, so after a deadline, force a password reset for whoever is left.

### Rejecting Breached Passwords

Since 6.3, Spring Security can check passwords against known breaches through the `CompromisedPasswordChecker` interface. `HaveIBeenPwnedRestApiPasswordChecker` calls the Have I Been Pwned range API and sends only the first five characters of the password's SHA-1 hash, never the password. Declare it as a bean, and form login will refuse a compromised password with a `CompromisedPasswordException`. Call it yourself in sign-up and password-change flows:

```java
@Bean
CompromisedPasswordChecker compromisedPasswordChecker() {
    return new HaveIBeenPwnedRestApiPasswordChecker();
}

// in a registration service
if (checker.check(form.password()).isCompromised()) {
    throw new WeakPasswordException("This password appears in known data breaches. Please choose another.");
}
```

## Loading Users from a Database

Here is a `UserDetailsService` over a `customer_account` table, written with Spring's `JdbcClient`. It also implements `UserDetailsPasswordService` so that outdated hashes are upgraded as just described:

```sql
CREATE TABLE customer_account (
    email         VARCHAR(255) PRIMARY KEY,
    password_hash VARCHAR(500) NOT NULL,
    role          VARCHAR(50)  NOT NULL,
    enabled       BOOLEAN      NOT NULL,
    locked        BOOLEAN      NOT NULL
);
```

```java
package com.shop.web;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsPasswordService;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;

@Service
class CustomerAccountUserDetailsService implements UserDetailsService, UserDetailsPasswordService {

    private final JdbcClient jdbc;

    CustomerAccountUserDetailsService(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    record CustomerAccount(String email, String passwordHash, String role, boolean enabled, boolean locked) {}

    @Override
    public UserDetails loadUserByUsername(String email) {
        CustomerAccount account = jdbc.sql("""
                SELECT email, password_hash, role, enabled, locked
                FROM customer_account WHERE email = :email""")
            .param("email", email.toLowerCase())
            .query(CustomerAccount.class)
            .optional()
            .orElseThrow(() -> new UsernameNotFoundException("No account for " + email));

        return User.withUsername(account.email())
            .password(account.passwordHash())   // already hashed, e.g. {bcrypt}$2a$10$...
            .roles(account.role())              // CUSTOMER becomes ROLE_CUSTOMER
            .disabled(!account.enabled())
            .accountLocked(account.locked())
            .build();
    }

    /** Called after a successful login when the stored hash uses an outdated encoding. */
    @Override
    public UserDetails updatePassword(UserDetails user, String newEncodedPassword) {
        jdbc.sql("UPDATE customer_account SET password_hash = :hash WHERE email = :email")
            .param("hash", newEncodedPassword)
            .param("email", user.getUsername())
            .update();
        return User.withUserDetails(user).password(newEncodedPassword).build();
    }
}
```

Being a bean is all it takes: Spring Boot finds the single `UserDetailsService` and `PasswordEncoder` beans and builds a `DaoAuthenticationProvider` from them.

Details that matter:

- **Normalise the username** (here, lower-case the email) the same way at sign-up and at login, or `Asha@Shop.example` becomes a second account.
- **Don't reveal which part was wrong.** `DaoAuthenticationProvider` turns `UsernameNotFoundException` into the same `BadCredentialsException` as a wrong password (`hideUserNotFoundExceptions` is `true` by default), and it runs a dummy password check for unknown users so the response time doesn't reveal which emails exist. Keep your login error message generic too: "Invalid email or password".
- **Return a fresh object.** Spring Security may erase credentials on the object you return, so don't hand out a cached, shared instance.
- If you would rather use a full domain entity as the principal, make your entity class (or a wrapper) implement `UserDetails`; `@AuthenticationPrincipal` then injects it directly.

## Configuring HttpSecurity: SecurityFilterChain Beans

### The Shape of a Configuration

Configuration in Spring Security 6 and 7 is a `@Bean` method that receives an `HttpSecurity` builder and returns a `SecurityFilterChain`. Each top-level method (`authorizeHttpRequests`, `formLogin`, `csrf` ...) takes a lambda that configures one feature. This is the full configuration of a server-rendered shop, which the rest of this section and the next walk through:

```java
package com.shop.web;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.crypto.factory.PasswordEncoderFactories;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.session.HttpSessionEventPublisher;

@Configuration
public class WebSecurityConfig {

    @Bean
    SecurityFilterChain webSecurity(HttpSecurity http) {
        http
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/", "/login", "/register", "/css/**", "/error").permitAll()
                .requestMatchers(HttpMethod.GET, "/products/**").permitAll()
                .requestMatchers("/admin/**").hasRole("ADMIN")
                .requestMatchers("/reports/**").access(new InternalStaffAuthorizationManager())
                .requestMatchers("/orders/**").hasAnyRole("CUSTOMER", "ADMIN")
                .anyRequest().authenticated())
            .formLogin(form -> form
                .loginPage("/login")
                .defaultSuccessUrl("/orders")
                .failureUrl("/login?error")
                .permitAll())
            .logout(logout -> logout
                .logoutSuccessUrl("/login?logout")
                .deleteCookies("JSESSIONID", "remember-me"))
            .rememberMe(remember -> remember
                .key("change-me-to-a-long-random-secret")
                .tokenValiditySeconds(14 * 24 * 60 * 60))
            .sessionManagement(session -> session
                .sessionFixation(fixation -> fixation.changeSessionId())
                .maximumSessions(3));
        return http.build();
    }

    @Bean
    PasswordEncoder passwordEncoder() {
        return PasswordEncoderFactories.createDelegatingPasswordEncoder();
    }

    @Bean
    HttpSessionEventPublisher httpSessionEventPublisher() {
        return new HttpSessionEventPublisher(); // lets maximumSessions see sessions that expire
    }
}
```

Some notes on the shape:

- **No `@EnableWebSecurity` is needed** in a Spring Boot application; Boot applies it. Add it only in a plain Spring application.
- **Your `SecurityFilterChain` bean replaces Boot's default chain entirely.** Nothing is merged. If you declare a chain without `formLogin`, there is no form login.
- **Since 7.0 the lambda style is the only style.** The old chained style, with `.and()` between sections, was removed, and so were `authorizeRequests` (replaced by `authorizeHttpRequests`) and `WebSecurityConfigurerAdapter` (removed in 6.0).
- The bean method doesn't need `throws Exception`. In 7.x, `HttpSecurity.build()` and the DSL methods no longer declare checked exceptions; on 6.x you still need it.

### authorizeHttpRequests: Rules Are Checked in Order

`AuthorizationFilter` walks the rules **top to bottom and uses the first one whose matcher matches**. Put specific rules first and the catch-all last:

```java
.authorizeHttpRequests(auth -> auth
    .requestMatchers("/admin/**").hasRole("ADMIN")   // specific first
    .requestMatchers("/**").permitAll()              // would swallow everything below it
    .anyRequest().authenticated())                   // must be last, or startup fails
```

The available checks:

| Rule | Meaning |
|---|---|
| `permitAll()` | Anyone, including anonymous users. The security filters still run (headers, CSRF, context). |
| `denyAll()` | Nobody. A good default for "everything not listed" in a locked-down API. |
| `authenticated()` | Any non-anonymous user. |
| `fullyAuthenticated()` | Authenticated in this session, not through remember-me. Use it for changing a password or email. |
| `rememberMe()` / `anonymous()` | Only users logged in through remember-me / only anonymous users. |
| `hasRole("X")`, `hasAnyRole(...)` | Has `ROLE_X`. |
| `hasAuthority("x")`, `hasAnyAuthority(...)`, `hasAllAuthorities(...)` | Has the authority; `hasAllAuthorities` requires every listed one. |
| `access(AuthorizationManager)` | Any custom logic. |

**Always end with `anyRequest()`**, and prefer `.anyRequest().authenticated()` or `.anyRequest().denyAll()` to `.anyRequest().permitAll()`. With a deny-by-default ending, a new endpoint that someone forgets to list is protected rather than public.

### Request Matchers

`requestMatchers(String...)` uses Spring's `PathPattern` syntax through **`PathPatternRequestMatcher`**, the same parser Spring MVC uses for `@GetMapping` paths. `AntPathRequestMatcher` and `MvcRequestMatcher` were removed in 7.0. Patterns:

```java
.requestMatchers("/orders/*")                     // one segment: /orders/42, not /orders/42/items
.requestMatchers("/orders/**")                    // any depth, including /orders itself
.requestMatchers(HttpMethod.DELETE, "/orders/**") // method plus path
.requestMatchers("/files/{name}.pdf")             // URI variables
```

Because security and MVC now parse paths the same way, a whole class of old bypasses (a rule on `/admin` while MVC also served `/admin/` or `/admin.json`) is gone. Still, write rules against the paths your controllers really expose, and test them.

To restrict by something other than path, give `requestMatchers` any `RequestMatcher`, for example `request -> request.getHeader("X-Internal") != null`, combined with `AndRequestMatcher`, `OrRequestMatcher` or `NegatedRequestMatcher` when needed.

### permitAll Versus Ignoring Requests

There are two ways to make a URL public, and they aren't equivalent:

```java
// 1. Public, but still passes through the security filter chain
.requestMatchers("/css/**").permitAll()

// 2. Bypasses Spring Security completely: no headers, no CSRF, no SecurityContext
@Bean
WebSecurityCustomizer ignoreStaticAssets() {
    return web -> web.ignoring().requestMatchers("/css/**");
}
```

Prefer `permitAll()`. Ignored requests get no security headers, and code they reach sees no `SecurityContext`, not even an anonymous one. Spring Security logs a warning when you use `ignoring()` for this reason. Reserve it for static resources where the cost of running the chain is measurable.

### Custom AuthorizationManager

When a rule doesn't fit `hasRole`, implement `AuthorizationManager`. Here, sales reports are open only to staff and only from the office network:

```java
package com.shop.web;

import org.springframework.security.authorization.AuthorizationDecision;
import org.springframework.security.authorization.AuthorizationManager;
import org.springframework.security.authorization.AuthorizationResult;
import org.springframework.security.core.Authentication;
import org.springframework.security.web.access.intercept.RequestAuthorizationContext;
import org.springframework.security.web.util.matcher.IpAddressMatcher;

import java.util.function.Supplier;

/** Reports are for staff, and only from the office network. */
final class InternalStaffAuthorizationManager implements AuthorizationManager<RequestAuthorizationContext> {

    private final IpAddressMatcher officeNetwork = new IpAddressMatcher("10.20.0.0/16");

    @Override
    public AuthorizationResult authorize(Supplier<? extends Authentication> authentication,
                                         RequestAuthorizationContext context) {
        Authentication user = authentication.get();
        boolean isStaff = user != null && user.isAuthenticated() && user.getAuthorities().stream()
                .anyMatch(a -> "ROLE_STAFF".equals(a.getAuthority()));
        boolean fromOffice = officeNetwork.matches(context.getRequest());
        return new AuthorizationDecision(isStaff && fromOffice);
    }
}
```

The tests confirmed that a `STAFF` user from `10.20.4.17` gets `200`, the same user from `203.0.113.9` gets `403`, and a `CUSTOMER` from the office network gets `403`.

Notes:

- The `Authentication` comes as a `Supplier`, so a rule that doesn't need it never triggers loading it.
- `authorize` replaced `check` in 7.0 and returns an `AuthorizationResult`; `AuthorizationDecision` is the usual implementation.
- `RequestAuthorizationContext` also exposes the path variables matched by the pattern (`context.getVariables()`), so a rule on `/stores/{storeId}/**` can check that the user works at that store.
- Behind a load balancer, `getRemoteAddr()` is the proxy's address unless you configure forwarded-header handling (`server.forward-headers-strategy=framework` or the container's equivalent), and then only trust headers set by your own proxy. Otherwise a client can claim any address with `X-Forwarded-For`.
- You can compose managers: `AuthorizationManagers.allOf(...)`, `AuthorizationManagers.anyOf(...)` and `AuthorizationManagers.not(...)`.

## Multiple Filter Chains: An API and a Website in One Application

Many applications serve two audiences: browsers that log in with a form and hold a session cookie, and API clients that send bearer tokens. They need different security: the API is stateless and needs no CSRF protection, while the website needs both sessions and CSRF protection. Declare one `SecurityFilterChain` per audience, give each a `securityMatcher`, and order them:

```java
package com.shop.multi;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.annotation.Order;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationConverter;
import org.springframework.security.oauth2.server.resource.authentication.JwtGrantedAuthoritiesConverter;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
public class SecurityConfig {

    /** Chain 1: the JSON API. Stateless, bearer tokens only. */
    @Bean
    @Order(1)
    SecurityFilterChain apiChain(HttpSecurity http) {
        http
            .securityMatcher("/api/**")
            .authorizeHttpRequests(auth -> auth
                .requestMatchers(HttpMethod.GET, "/api/orders/**").hasAuthority("SCOPE_orders:read")
                .requestMatchers(HttpMethod.POST, "/api/orders/**").hasAuthority("SCOPE_orders:write")
                .requestMatchers("/api/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated())
            .oauth2ResourceServer(oauth -> oauth
                .jwt(jwt -> jwt.jwtAuthenticationConverter(rolesAndScopes())))
            .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .csrf(csrf -> csrf.disable()); // no cookies are used to authenticate on this chain
        return http.build();
    }

    /** Chain 2: everything else, the server-rendered site. */
    @Bean
    @Order(2)
    SecurityFilterChain webChain(HttpSecurity http) {
        http
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/", "/login", "/error").permitAll()
                .anyRequest().authenticated())
            .formLogin(Customizer.withDefaults());
        return http.build();
    }

    /** Maps "scope" to SCOPE_x authorities as usual, and adds ROLE_x for each entry of a "roles" claim. */
    private JwtAuthenticationConverter rolesAndScopes() {
        JwtGrantedAuthoritiesConverter scopes = new JwtGrantedAuthoritiesConverter();
        JwtGrantedAuthoritiesConverter roles = new JwtGrantedAuthoritiesConverter();
        roles.setAuthoritiesClaimName("roles");
        roles.setAuthorityPrefix("ROLE_");

        JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
        converter.setJwtGrantedAuthoritiesConverter(jwt -> {
            var authorities = new java.util.ArrayList<>(scopes.convert(jwt));
            authorities.addAll(roles.convert(jwt));
            return authorities;
        });
        return converter;
    }
}
```

With `spring.security.oauth2.resourceserver.jwt.issuer-uri` (or `jwk-set-uri`) set, the tests showed:

```text
GET  /api/orders   (no token)                    -> 401, WWW-Authenticate: Bearer resource_metadata="http://localhost/.well-known/oauth-protected-resource"
GET  /api/orders   (token, scope orders:read)    -> 200
POST /api/orders   (token, scope orders:read)    -> 403
GET  /account      (no session)                  -> 302 to /login
```

The rules for multiple chains:

- **`securityMatcher` decides which chain handles a request; `requestMatchers` inside `authorizeHttpRequests` decides the rules within that chain.** Confusing the two is a common mistake: a chain without a `securityMatcher` matches everything.
- **Lower `@Order` values are tried first.** Put the most specific chains first and the catch-all chain (no `securityMatcher`) last. Two catch-all chains is a configuration error.
- A request matching no chain gets no Spring Security at all, so always keep a catch-all chain.
- Each chain is configured independently: the API chain above has no form login, and the web chain has no bearer token support.

The `resource_metadata` parameter in the 401 points to the OAuth 2.0 Protected Resource Metadata document (RFC 9728) that the resource server now publishes, which lets clients discover which authorization server to get a token from.

## Form Login, Sessions, Logout and Remember-Me

### A Custom Login Page

`formLogin().loginPage("/login")` tells Spring Security that you serve the page; Spring Security still **processes** the `POST /login`. The form must send `username` and `password` (change them with `usernameParameter` and `passwordParameter`) and the CSRF token. A Thymeleaf template, which adds the CSRF field automatically to forms that use `th:action`:

```html
<form th:action="@{/login}" method="post">
    <div th:if="${param.error}">Invalid email or password.</div>
    <div th:if="${param.logout}">You have been signed out.</div>

    <label>Email <input type="email" name="username" autocomplete="username" required></label>
    <label>Password <input type="password" name="password" autocomplete="current-password" required></label>
    <label><input type="checkbox" name="remember-me"> Keep me signed in</label>
    <button type="submit">Sign in</button>
</form>
```

With the shop configuration above, the tests showed:

```text
POST /login  asha@shop.example / correct-horse-battery  -> 302 /orders, authenticated with ROLE_CUSTOMER
POST /login  asha@shop.example / nope                   -> 302 /login?error
POST /login  locked@shop.example / (correct password)   -> 302 /login?error
GET  /orders (anonymous)                                -> 302 /login
```

`defaultSuccessUrl("/orders")` is used only when there was no saved request; if an anonymous user first tried `/orders/1001`, they are sent back there after logging in. Pass `defaultSuccessUrl("/orders", true)` to always go to `/orders`. To react to logins in code (audit logs, "last login" timestamps, lockout counters), listen for `AuthenticationSuccessEvent` and `AbstractAuthenticationFailureEvent` with an `@EventListener` rather than writing custom handlers.

### Session Management

The defaults are good: the session is created when needed, the session cookie should be `HttpOnly` and `Secure` (configure `server.servlet.session.cookie.secure=true` and `same-site=lax` in Spring Boot when serving HTTPS), and the session ID changes at login.

**Session fixation protection** is the reason for that last point. If an attacker can plant a known session ID in a victim's browser before login, and the ID stays the same after login, the attacker shares the authenticated session. `sessionFixation().changeSessionId()` (the default on Servlet 3.1+ containers) keeps the session attributes but issues a new ID. `newSession()` starts a clean session instead.

**Session creation policy** controls whether Spring Security uses the session at all:

| Policy | Meaning |
|---|---|
| `IF_REQUIRED` (default) | Create a session when needed, e.g. to store the login or a saved request. |
| `ALWAYS` | Always create one. |
| `NEVER` | Don't create one, but use one if it exists. |
| `STATELESS` | Never create or use a session for security. Each request must authenticate. Right for bearer-token APIs. |

**Concurrent session control**, `maximumSessions(3)` above, limits how many sessions a user can hold. By default the oldest session is expired when a fourth login happens; `maxSessionsPreventsLogin(true)` refuses the new login instead. It needs the `HttpSessionEventPublisher` bean so Spring Security learns when sessions time out, and when you run several instances, a shared session store such as Spring Session with Redis or JDBC, because the session registry is otherwise per instance. The same Spring Session store is what lets sessions survive a restart and work behind a load balancer without sticky sessions.

### Logout

`POST /logout` invalidates the session, clears the `SecurityContext`, removes remember-me tokens and clears the CSRF token, then redirects to `/login?logout`. Logout must be a `POST` when CSRF protection is on, so that a malicious page can't log users out with an image tag. In a template:

```html
<form th:action="@{/logout}" method="post"><button>Sign out</button></form>
```

`deleteCookies(...)` removes extra cookies. To also clear the browser's cache and storage for your site, add a `HeaderWriterLogoutHandler` with `ClearSiteDataHeaderWriter`. For OpenID Connect login, use `OidcClientInitiatedLogoutSuccessHandler` so the user is also logged out at the identity provider.

### Remember-Me

`rememberMe()` sets a long-lived cookie when the user ticks the `remember-me` checkbox. The default, `TokenBasedRememberMeServices`, signs the username, expiry and password hash with your `key`, so changing the password invalidates the cookie. `PersistentTokenBasedRememberMeServices` stores a random series and token in a database table instead, which can be revoked per device and detects stolen cookies. Either way:

- Use a long random `key` from configuration, not the placeholder in the example.
- Protect sensitive actions with `fullyAuthenticated()` (or a second factor) so a remember-me login can browse but not change the email address or payout account.

## Method Security

URL rules protect the entry points. **Method security** protects the business operations themselves, wherever they are called from: controllers, message listeners, scheduled jobs. It is also the natural place for checks that need method arguments or return values, such as "only the owner may read this invoice". Turn it on with `@EnableMethodSecurity`:

```java
package com.shop.method;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.access.hierarchicalroles.RoleHierarchy;
import org.springframework.security.access.hierarchicalroles.RoleHierarchyImpl;
import org.springframework.security.config.annotation.method.configuration.EnableMethodSecurity;
import org.springframework.security.core.annotation.AnnotationTemplateExpressionDefaults;

@Configuration
@EnableMethodSecurity
public class MethodSecurityConfig {

    /** ADMIN can do everything SUPPORT can, and SUPPORT everything CUSTOMER can. */
    @Bean
    static RoleHierarchy roleHierarchy() {
        return RoleHierarchyImpl.withDefaultRolePrefix()
                .role("ADMIN").implies("SUPPORT")
                .role("SUPPORT").implies("CUSTOMER")
                .build();
    }

    /** Enables {placeholders} in meta-annotations such as @HasRole. */
    @Bean
    static AnnotationTemplateExpressionDefaults templateDefaults() {
        return new AnnotationTemplateExpressionDefaults();
    }
}
```

`@EnableMethodSecurity` (which replaced `@EnableGlobalMethodSecurity`) enables `@PreAuthorize`, `@PostAuthorize`, `@PreFilter` and `@PostFilter`. Add `securedEnabled = true` for `@Secured`, or `jsr250Enabled = true` for `@RolesAllowed`. A `RoleHierarchy` bean is picked up by both method security and `authorizeHttpRequests`. The beans are `static` so they are created early, before the method security infrastructure that uses them.

The annotations in use, on an invoice service:

```java
package com.shop.method;

import org.springframework.security.access.prepost.PostAuthorize;
import org.springframework.security.access.prepost.PostFilter;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.NoSuchElementException;

@Service
public class InvoiceService {

    private final Map<String, Invoice> invoices = Map.of(
            "inv-1", new Invoice("inv-1", "cust-42", new BigDecimal("120.00"), "OPEN"),
            "inv-2", new Invoice("inv-2", "cust-42", new BigDecimal("75.50"), "PAID"),
            "inv-3", new Invoice("inv-3", "cust-7", new BigDecimal("990.00"), "OPEN"));

    /** Customers see their own invoices; support staff see anyone's. */
    @PreAuthorize("#customerId == authentication.name or hasRole('SUPPORT')")
    public List<Invoice> invoicesFor(String customerId) {
        return invoices.values().stream()
                .filter(invoice -> invoice.customerId().equals(customerId))
                .toList();
    }

    /** The check needs the loaded object, so it runs after the method. */
    @PostAuthorize("returnObject.customerId() == authentication.name or hasRole('SUPPORT')")
    public Invoice findById(String invoiceId) {
        Invoice invoice = invoices.get(invoiceId);
        if (invoice == null) throw new NoSuchElementException(invoiceId);
        return invoice;
    }

    /** Delegates the decision to a bean: easier to test and to reuse than a long expression. */
    @PreAuthorize("@invoiceAccess.canPay(#invoiceId, authentication)")
    public String pay(String invoiceId) {
        return "paid " + invoiceId;
    }

    /** Removes elements the caller may not see. Needs a mutable collection. */
    @PostFilter("filterObject.customerId() == authentication.name or hasRole('SUPPORT')")
    public List<Invoice> openInvoices() {
        return new ArrayList<>(invoices.values().stream()
                .filter(invoice -> invoice.status().equals("OPEN"))
                .toList());
    }

    @IsAdmin
    public String writeOff(String invoiceId) {
        return "written off " + invoiceId;
    }

    @HasRole("SUPPORT")
    public String resendInvoiceEmail(String invoiceId) {
        return "resent " + invoiceId;
    }
}
```

```java
public record Invoice(String id, String customerId, BigDecimal amount, String status) {}

@Component("invoiceAccess")
public class InvoiceAccess {

    private final Map<String, String> owners = Map.of("inv-1", "cust-42", "inv-3", "cust-7");

    public boolean canPay(String invoiceId, Authentication authentication) {
        return authentication.getName().equals(owners.get(invoiceId));
    }
}
```

The two meta-annotations, which keep expressions out of business code and in one place:

```java
@Target({ElementType.METHOD, ElementType.TYPE})
@Retention(RetentionPolicy.RUNTIME)
@PreAuthorize("hasRole('ADMIN')")
@interface IsAdmin {}

@Target({ElementType.METHOD, ElementType.TYPE})
@Retention(RetentionPolicy.RUNTIME)
@PreAuthorize("hasRole('{value}')")   // {value} is filled in from the annotation's attribute
@interface HasRole {
    String value();
}
```

What the tests established, for customer `cust-42` (role `CUSTOMER`) and admin `dana` (role `ADMIN`):

| Call | `cust-42` | `dana` |
|---|---|---|
| `invoicesFor("cust-42")` | 2 invoices | allowed |
| `invoicesFor("cust-7")` | `AuthorizationDeniedException` | 1 invoice, through `ADMIN > SUPPORT` |
| `findById("inv-3")` | `AuthorizationDeniedException` (the method ran, the result was refused) | allowed |
| `openInvoices()` | `[inv-1]` only | `inv-1` and `inv-3` |
| `pay("inv-3")` | denied by the `invoiceAccess` bean | denied as well: `dana` doesn't own it |
| `writeOff(...)` / `resendInvoiceEmail(...)` | denied | allowed |

How it works and what to watch:

- **Method security is proxy-based.** Spring wraps the bean in a proxy that runs the checks. A call from one method to another **inside the same class** skips the proxy and therefore the check, exactly like `@Transactional` (see *[Spring @Transactional Pitfalls](/blog/spring-transactional-annotation-pitfalls)*). Put secured methods on the bean that callers use, and don't rely on annotations on `private` methods.
- **Parameter names** (`#customerId`) come from the compiled class. Spring Boot's Maven and Gradle plugins compile with `-parameters`; if you build differently, enable it or use `@P("customerId")`.
- **`@PostAuthorize` runs after the method.** Side effects have already happened, so use it for reads, not for updates.
- **`@PostFilter` and `@PreFilter` filter in memory.** Filtering 10,000 rows down to 10 is a performance bug and a data-exposure risk if someone later removes the annotation. Prefer filtering in the query (`WHERE customer_id = :currentCustomer`) and keep `@PostFilter` for small collections.
- **Denials throw `AuthorizationDeniedException`** (since 6.3, a subclass of `AccessDeniedException`). In a web request, `ExceptionTranslationFilter` turns it into a 403; elsewhere you handle it yourself. `@HandleAuthorizationDenied` lets a method return a fallback value, such as a masked field, instead of throwing.
- **No caller means no answer.** When `invoicesFor` was called with no `Authentication` in the context, the test got `IllegalArgumentException: Failed to evaluate expression '#customerId == authentication.name or hasRole('SUPPORT')'`, not a clean denial. Background jobs that call secured services must run with an explicit identity, for example a `SecurityContext` holding a dedicated "system" authentication, set in a `try`/`finally`.
- **Return objects can be secured too.** `@AuthorizeReturnObject` (since 6.3) wraps the returned object in a proxy so annotations on its own getters are enforced, which is useful for hiding individual fields such as a customer's tax ID.

### URL Security or Method Security?

Use both. URL rules are coarse and cheap: "everything under `/admin` needs `ADMIN`", "the API needs a token". Method security is where the rules that depend on data live: ownership, tenant membership, amount limits. A useful split is **URL rules for who may reach a feature, method rules for which records they may touch**. Most broken access control bugs (OWASP's A01) are missing record-level checks, and no URL pattern can express those.

## Single-Page Applications: JSON Login, CSRF, CORS and Headers

A React or Vue front end that calls its own Spring back end can still use a session cookie, which is often the simplest and safest choice: the cookie is `HttpOnly`, so JavaScript, and therefore an XSS payload, can't read it. What changes is the login flow, CSRF handling and, if front end and API are on different origins, CORS. This configuration covers all of them:

```java
package com.shop.spa;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpStatus;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.ProviderManager;
import org.springframework.security.authentication.dao.DaoAuthenticationProvider;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.HttpStatusEntryPoint;
import org.springframework.security.web.authentication.logout.HttpStatusReturningLogoutSuccessHandler;
import org.springframework.security.web.context.HttpSessionSecurityContextRepository;
import org.springframework.security.web.context.SecurityContextRepository;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.CorsConfigurationSource;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;

import java.time.Duration;
import java.util.List;

@Configuration
public class SpaSecurityConfig {

    @Bean
    SecurityFilterChain storefront(HttpSecurity http) {
        http
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/api/auth/csrf", "/api/auth/login", "/api/products/**").permitAll()
                .anyRequest().authenticated())
            .cors(Customizer.withDefaults())             // uses the CorsConfigurationSource bean below
            .csrf(csrf -> csrf.spa())                    // XSRF-TOKEN cookie, X-XSRF-TOKEN header
            .exceptionHandling(errors -> errors
                .authenticationEntryPoint(new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED))) // 401, no redirect
            .logout(logout -> logout
                .logoutUrl("/api/auth/logout")
                .logoutSuccessHandler(new HttpStatusReturningLogoutSuccessHandler()))
            .headers(headers -> headers
                .contentSecurityPolicy(csp -> csp.policyDirectives(
                    "default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'"))
                .httpStrictTransportSecurity(hsts -> hsts.maxAgeInSeconds(Duration.ofDays(365).toSeconds())));
        return http.build();
    }

    @Bean
    CorsConfigurationSource corsConfigurationSource() {
        CorsConfiguration config = new CorsConfiguration();
        config.setAllowedOrigins(List.of("https://shop.example"));
        config.setAllowedMethods(List.of("GET", "POST", "PUT", "DELETE"));
        config.setAllowedHeaders(List.of("Content-Type", "X-XSRF-TOKEN"));
        config.setAllowCredentials(true);                 // the session cookie must travel cross-origin
        config.setMaxAge(Duration.ofHours(1));

        UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
        source.registerCorsConfiguration("/api/**", config);
        return source;
    }

    @Bean
    SecurityContextRepository securityContextRepository() {
        return new HttpSessionSecurityContextRepository();
    }

    @Bean
    AuthenticationManager authenticationManager(UserDetailsService users, PasswordEncoder encoder) {
        DaoAuthenticationProvider provider = new DaoAuthenticationProvider(users);
        provider.setPasswordEncoder(encoder);
        return new ProviderManager(provider);
    }

    // UserDetailsService and PasswordEncoder beans as in the earlier sections
}
```

### A JSON Login Endpoint, and the Step Everybody Forgets

A single-page app wants to post JSON and get JSON back, not follow redirects. Writing your own login endpoint is fine, provided you do the three things `formLogin()` does for you: authenticate through the `AuthenticationManager`, change the session ID, and **save the `SecurityContext`**:

```java
package com.shop.spa;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.ResponseEntity;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.context.SecurityContext;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.context.SecurityContextHolderStrategy;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.web.context.SecurityContextRepository;
import org.springframework.security.web.csrf.CsrfToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
class AuthController {

    record LoginRequest(String email, String password) {}

    private final AuthenticationManager authenticationManager;
    private final SecurityContextRepository contextRepository;
    private final SecurityContextHolderStrategy contextHolder = SecurityContextHolder.getContextHolderStrategy();

    AuthController(AuthenticationManager authenticationManager, SecurityContextRepository contextRepository) {
        this.authenticationManager = authenticationManager;
        this.contextRepository = contextRepository;
    }

    @PostMapping("/api/auth/login")
    ResponseEntity<Map<String, String>> login(@RequestBody LoginRequest login,
                                              HttpServletRequest request, HttpServletResponse response) {
        try {
            Authentication result = authenticationManager.authenticate(
                    UsernamePasswordAuthenticationToken.unauthenticated(login.email(), login.password()));

            if (request.getSession(false) != null) {
                request.changeSessionId(); // session fixation protection; formLogin() does this for you
            }
            SecurityContext context = contextHolder.createEmptyContext();
            context.setAuthentication(result);
            contextHolder.setContext(context);
            contextRepository.saveContext(context, request, response); // without this, the login is forgotten

            return ResponseEntity.ok(Map.of("email", result.getName()));
        } catch (AuthenticationException e) {
            return ResponseEntity.status(401).body(Map.of("error", "Invalid email or password"));
        }
    }

    /** Resolving the token makes Spring Security write the XSRF-TOKEN cookie. */
    @GetMapping("/api/auth/csrf")
    void csrf(CsrfToken token) {
        token.getToken();
    }

    @GetMapping("/api/me")
    Map<String, String> me(@AuthenticationPrincipal UserDetails user) {
        return Map.of("email", user.getUsername());
    }
}
```

Before Spring Security 6, `SecurityContextPersistenceFilter` saved the context automatically at the end of every request, so `SecurityContextHolder.getContext().setAuthentication(...)` was enough. Its replacement, `SecurityContextHolderFilter`, only **loads** the context; saving is explicit. Code written for 5.x that sets the context and returns "logs in" for exactly one request. With `saveContext`, the test logged in, reused the session, and `GET /api/me` returned `{"email":"asha@shop.example"}`.

Two other details: use `SecurityContextHolderStrategy` rather than static `SecurityContextHolder` calls, so that a custom strategy (in tests or with a different storage mode) is respected, and **create a new empty context** rather than modifying the current one, which may be shared.

### CSRF: What It Is and When You Need It

**Cross-site request forgery** abuses the fact that browsers attach cookies to requests automatically. If a customer is logged in to `shop.example` and visits a malicious page, that page can submit a hidden form to `https://shop.example/api/account/email`, and the browser sends the session cookie along. Without a defence, the server sees an authenticated request and changes the email.

Spring Security's defence is the **synchronizer token pattern**: every state-changing request (anything except `GET`, `HEAD`, `TRACE` and `OPTIONS`) must carry a secret token that a page from another origin can't read. `CsrfFilter` compares the token in the request (a `_csrf` form field or an `X-CSRF-TOKEN`/`X-XSRF-TOKEN` header) with the one stored on the server side (the session by default, or a cookie) and rejects mismatches with 403.

Details that explain the behaviour you will see:

- **Tokens are deferred** (since 6.0). The token isn't loaded or generated until something asks for it, which avoids touching the session on every request. That's why the example has a `GET /api/auth/csrf` endpoint: resolving the `CsrfToken` is what makes Spring Security write the `XSRF-TOKEN` cookie. Without it, the SPA's first `POST` would have no token to send.
- **Tokens are masked** against BREACH attacks. With the default `XorCsrfTokenRequestAttributeHandler`, the value rendered into a page changes on every request, while the stored token stays the same.
- **`csrf.spa()`** (since 7.0) configures the common SPA setup in one call: a `CookieCsrfTokenRepository` with a cookie that JavaScript can read (`XSRF-TOKEN`, not `HttpOnly`), and a request handler that accepts the raw cookie value in the `X-XSRF-TOKEN` header while keeping BREACH protection for rendered forms. Angular's `HttpClient` and Axios send that header automatically, and with `fetch` you copy the cookie value yourself.

Tested end to end, like a browser would:

```text
GET  /api/auth/csrf                                         -> 200, Set-Cookie: XSRF-TOKEN=03073c4d-...; Path=/
POST /api/auth/login  cookie + X-XSRF-TOKEN: <cookie value> -> 200
POST /api/auth/login  cookie + X-XSRF-TOKEN: forged         -> 403
POST /api/auth/login  no token                              -> 403
```

**When may you disable CSRF protection?** When **no credential is sent automatically by the browser**. An API that authenticates only through an `Authorization: Bearer` header, or an API key header, is not exposed to CSRF, because a malicious page can't make the browser add those headers. That's why the API chain and the partner chain in this article disable it. The moment you authenticate with cookies, including putting a JWT in a cookie, CSRF protection must stay on. `SameSite=Lax` cookies reduce the risk but don't replace the token: they don't protect against requests from sibling subdomains, which count as same-site, and older browsers ignore them.

### CORS

Browsers block JavaScript on `https://shop.example` from reading responses from `https://api.shop.example` unless the API allows it through **CORS** headers. For non-simple requests (JSON bodies, custom headers, `PUT`/`DELETE`), the browser first sends a **pre-flight** `OPTIONS` request with no cookies or credentials. If Spring Security handled that request like any other, it would answer 401 and the real request would never be sent. `http.cors(...)` adds a `CorsFilter` early in the chain that answers pre-flights from your `CorsConfigurationSource` before authentication runs:

```text
OPTIONS /api/cart/items  Origin: https://shop.example  -> 200, Access-Control-Allow-Origin: https://shop.example,
                                                              Access-Control-Allow-Credentials: true
OPTIONS /api/cart/items  Origin: https://evil.example  -> 403
```

Rules for a safe CORS configuration:

- **List exact origins.** `allowedOrigins("*")` together with `allowCredentials(true)` is rejected by Spring as invalid. Don't get around it by reflecting whatever `Origin` arrives; that is the same as allowing every site to make authenticated calls. If you need a pattern, `setAllowedOriginPatterns(List.of("https://*.shop.example"))` is explicit about what it accepts.
- **CORS is not access control.** It tells browsers which origins may read responses. `curl` and server-side clients ignore it entirely. Every endpoint still needs authentication and authorization.
- If the front end and API share an origin (the SPA served by the same Spring Boot app, or both behind one reverse proxy), you don't need CORS at all, which is simpler.

### Security Headers

The defaults listed at the start are on for every chain. The two that you usually configure yourself:

- **Content-Security-Policy** limits where scripts, styles, images and frames may come from. A strict policy is the strongest defence against XSS turning into account takeover. Start with `default-src 'self'` and loosen deliberately; use `contentSecurityPolicy(csp -> csp.policyDirectives(...).reportOnly())` to try a policy without enforcing it.
- **Strict-Transport-Security** tells browsers to use only HTTPS for your domain. Spring Security writes it only on HTTPS requests; the test request over HTTPS received `Strict-Transport-Security: max-age=31536000 ; includeSubDomains`. Behind a TLS-terminating proxy, configure forwarded headers so the application knows the original request was HTTPS.

`X-Frame-Options: DENY` stops clickjacking by refusing to render your pages in frames. If you need to frame your own pages, use `frameOptions(frame -> frame.sameOrigin())` and the CSP `frame-ancestors` directive. `X-XSS-Protection: 0` is deliberate: the old browser XSS filter caused more vulnerabilities than it prevented, so current advice is to switch it off and rely on CSP.

## Stateless APIs with JWT Bearer Tokens

For APIs called by other services, mobile apps or SPAs that get tokens from an identity provider, the API is an **OAuth 2.0 resource server**: it doesn't log anyone in, it validates the access token on each request. With the `spring-boot-starter-oauth2-resource-server` dependency, the configuration is a property and one DSL call:

```yaml
spring:
  security:
    oauth2:
      resourceserver:
        jwt:
          issuer-uri: https://auth.shop.example
          audiences: orders-api
```

```java
.oauth2ResourceServer(oauth -> oauth.jwt(Customizer.withDefaults()))
```

With `issuer-uri`, Spring Boot discovers the JSON Web Key Set (JWKS) URL through OpenID Connect discovery, then `BearerTokenAuthenticationFilter` and `JwtAuthenticationProvider` check, for every request, the signature against the issuer's public keys, `exp` and `nbf` (with 60 seconds of clock skew), `iss`, and the audience when you configure one. Scopes in the `scope` or `scp` claim become `SCOPE_` authorities, and the `Jwt` is available as the principal:

```java
@GetMapping("/api/orders/mine")
List<OrderSummary> myOrders(@AuthenticationPrincipal Jwt jwt) {
    return orders.findByCustomer(jwt.getSubject()); // identity from the verified token, never from a parameter
}
```

The `JwtAuthenticationConverter` in the multi-chain example shows how to map a custom `roles` claim to `ROLE_` authorities. The structure of JWTs, the validation order, algorithm allowlists, `typ` checks, key rotation, revocation and the attacks to defend against are covered in depth in *[JWT Explained](/blog/jwt-explained)*, including a hardened `NimbusJwtDecoder` configuration for Spring Boot.

Points specific to Spring Security:

- **Don't invent your own token scheme** with a filter that parses JWTs by hand. The resource server support is well tested, handles key rotation and gives correct `401` challenges.
- **Opaque tokens** work the same way with `.opaqueToken(...)`: the resource server asks the authorization server's introspection endpoint about each token, which costs a network call but allows instant revocation.
- **If you issue your own tokens**, Spring Authorization Server (part of Spring Security since 7.0) gives you a standards-compliant authorization server with PKCE on by default, instead of a hand-made `/token` endpoint.
- **Multi-tenant APIs** that accept tokens from several issuers can use `JwtIssuerAuthenticationManagerResolver` with an explicit list of trusted issuers.

## OAuth2 and OpenID Connect Login

"Sign in with Google", "Sign in with Okta" or a corporate Keycloak are all **OAuth 2.0 / OpenID Connect login**. Your application is the client: it redirects the user to the identity provider, receives an authorization code, exchanges it for tokens, validates the ID token and creates a session. Add `spring-boot-starter-oauth2-client`, register the provider:

```yaml
spring:
  security:
    oauth2:
      client:
        registration:
          google:
            client-id: ${GOOGLE_CLIENT_ID}
            client-secret: ${GOOGLE_CLIENT_SECRET}
            scope: openid, profile, email
          # a non-built-in provider needs an issuer-uri:
          # corporate:
          #   provider: corporate
          #   client-id: portal
          #   client-secret: ${CORP_SECRET}
          #   scope: openid, profile, email
        # provider:
        #   corporate:
        #     issuer-uri: https://login.corp.example/realms/staff
```

and turn it on:

```java
package com.shop.sso;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.authority.mapping.GrantedAuthoritiesMapper;
import org.springframework.security.oauth2.core.oidc.user.OidcUserAuthority;
import org.springframework.security.web.SecurityFilterChain;

import java.util.HashSet;
import java.util.Set;

@Configuration
public class SsoSecurityConfig {

    @Bean
    SecurityFilterChain portal(HttpSecurity http) {
        http
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/", "/error").permitAll()
                .requestMatchers("/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated())
            .oauth2Login(oauth -> oauth
                .userInfoEndpoint(userInfo -> userInfo.userAuthoritiesMapper(staffRoles())));
        return http.build();
    }

    /** Grants ROLE_ADMIN to verified addresses on the company domain. */
    private GrantedAuthoritiesMapper staffRoles() {
        return authorities -> {
            Set<GrantedAuthority> mapped = new HashSet<>(authorities);
            for (GrantedAuthority authority : authorities) {
                if (authority instanceof OidcUserAuthority oidc
                        && Boolean.TRUE.equals(oidc.getIdToken().getEmailVerified())
                        && oidc.getIdToken().getEmail().endsWith("@shop.example")) {
                    mapped.add(new SimpleGrantedAuthority("ROLE_ADMIN"));
                }
            }
            return mapped;
        };
    }
}
```

The flow, as the tests confirmed: an anonymous `GET /dashboard` redirects to `/oauth2/authorization/google`, which redirects to `https://accounts.google.com/o/oauth2/v2/auth?...` with `state` and `nonce` values that Spring Security later verifies. After login the principal is an `OidcUser`:

```java
@GetMapping("/dashboard")
String dashboard(@AuthenticationPrincipal OidcUser user) {
    return "Welcome, " + user.getEmail();
}
```

Things to get right:

- **Map identities to your own authorities** in a `GrantedAuthoritiesMapper` (as above) or a custom `OidcUserService`. By default users get only `OIDC_USER` and `SCOPE_` authorities, and the provider knows nothing about your roles. Check `email_verified` before trusting an email address, and when linking accounts, key them by issuer plus `sub`, not by email.
- **Keep the client secret out of the code**: environment variables or a secret manager.
- **Calling APIs on the user's behalf** uses the `OAuth2AuthorizedClientManager`, which stores, uses and refreshes access tokens; since 7.0 it also plugs into Spring's HTTP service clients.
- **Backend-for-frontend.** For SPAs, letting the Spring back end do the OAuth2 login and keep tokens server-side, with only a session cookie in the browser, is safer than handling tokens in JavaScript.

## Custom Authentication: API Keys for Partner Systems

Sometimes the caller is a machine with a long-lived key, such as a logistics partner pushing stock updates. Spring Security has no built-in API-key support, but its pieces fit together cleanly: a **token** type, an **`AuthenticationProvider`** that checks it, and a **filter** that extracts it from the request.

The token, which carries the raw key before authentication and the partner after it:

```java
package com.shop.apikey;

import org.springframework.security.authentication.AbstractAuthenticationToken;
import org.springframework.security.core.GrantedAuthority;

import java.util.Collection;
import java.util.List;

/** Before authentication it carries the raw key; afterwards, the partner and its authorities. */
public final class ApiKeyAuthenticationToken extends AbstractAuthenticationToken {

    private final String partnerId;
    private String apiKey;

    private ApiKeyAuthenticationToken(String partnerId, String apiKey,
                                      Collection<? extends GrantedAuthority> authorities, boolean authenticated) {
        super(authorities);
        this.partnerId = partnerId;
        this.apiKey = apiKey;
        setAuthenticated(authenticated);
    }

    public static ApiKeyAuthenticationToken unauthenticated(String apiKey) {
        return new ApiKeyAuthenticationToken(null, apiKey, List.of(), false);
    }

    public static ApiKeyAuthenticationToken authenticated(String partnerId,
                                                          Collection<? extends GrantedAuthority> authorities) {
        return new ApiKeyAuthenticationToken(partnerId, null, authorities, true);
    }

    @Override public Object getCredentials() { return apiKey; }
    @Override public Object getPrincipal() { return partnerId; }

    @Override
    public void eraseCredentials() {
        super.eraseCredentials();
        apiKey = null;
    }
}
```

The provider. Keys are stored as SHA-256 hashes, so a leaked database doesn't leak usable keys; a fast hash is acceptable here, unlike for passwords, because API keys are long random strings that can't be guessed from a dictionary:

```java
package com.shop.apikey;

import org.springframework.security.authentication.AuthenticationProvider;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.authority.AuthorityUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;

/** Looks keys up by their SHA-256 hash, so the database never holds a usable key. */
public final class ApiKeyAuthenticationProvider implements AuthenticationProvider {

    record Partner(String id, List<String> authorities) {}

    private final Map<String, Partner> partnersByKeyHash;

    public ApiKeyAuthenticationProvider(Map<String, Partner> partnersByKeyHash) {
        this.partnersByKeyHash = partnersByKeyHash;
    }

    @Override
    public Authentication authenticate(Authentication authentication) {
        String rawKey = (String) authentication.getCredentials();
        Partner partner = partnersByKeyHash.get(sha256(rawKey));
        if (partner == null) {
            throw new BadCredentialsException("Unknown API key");
        }
        return ApiKeyAuthenticationToken.authenticated(
                partner.id(), AuthorityUtils.createAuthorityList(partner.authorities()));
    }

    @Override
    public boolean supports(Class<?> authentication) {
        return ApiKeyAuthenticationToken.class.isAssignableFrom(authentication);
    }

    static String sha256(String value) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(digest);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }
}
```

The filter. It ignores requests without the header, which lets authorization decide (an anonymous request to a protected URL still gets a 401 through the entry point), and answers bad keys immediately:

```java
package com.shop.apikey;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.core.context.SecurityContext;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.context.SecurityContextHolderStrategy;
import org.springframework.security.web.AuthenticationEntryPoint;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;

public final class ApiKeyAuthenticationFilter extends OncePerRequestFilter {

    static final String HEADER = "X-Api-Key";

    private final AuthenticationManager authenticationManager;
    private final AuthenticationEntryPoint entryPoint;
    private final SecurityContextHolderStrategy contextHolder = SecurityContextHolder.getContextHolderStrategy();

    public ApiKeyAuthenticationFilter(AuthenticationManager authenticationManager, AuthenticationEntryPoint entryPoint) {
        this.authenticationManager = authenticationManager;
        this.entryPoint = entryPoint;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain)
            throws ServletException, IOException {
        String apiKey = request.getHeader(HEADER);
        if (apiKey == null || apiKey.isBlank()) {
            chain.doFilter(request, response); // not our kind of request; authorization decides later
            return;
        }
        try {
            Authentication result = authenticationManager.authenticate(ApiKeyAuthenticationToken.unauthenticated(apiKey));
            SecurityContext context = contextHolder.createEmptyContext();
            context.setAuthentication(result);
            contextHolder.setContext(context);
        } catch (AuthenticationException failed) {
            contextHolder.clearContext();
            entryPoint.commence(request, response, failed);
            return;
        }
        chain.doFilter(request, response);
    }
}
```

And the chain that wires them together, with JSON error responses in the RFC 9457 problem-details format:

```java
package com.shop.apikey;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.authentication.ProviderManager;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.AuthenticationEntryPoint;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.access.AccessDeniedHandler;
import org.springframework.security.web.authentication.AnonymousAuthenticationFilter;

import java.util.List;
import java.util.Map;

@Configuration
public class PartnerSecurityConfig {

    @Bean
    SecurityFilterChain partnerApi(HttpSecurity http) {
        var provider = new ApiKeyAuthenticationProvider(Map.of(
                // sha256("pk_live_7f3a9c"), stored instead of the key itself
                ApiKeyAuthenticationProvider.sha256("pk_live_7f3a9c"),
                new ApiKeyAuthenticationProvider.Partner("acme-logistics", List.of("catalog:read"))));
        var apiKeyFilter = new ApiKeyAuthenticationFilter(new ProviderManager(provider), jsonEntryPoint());

        http
            .securityMatcher("/partner/**")
            .authorizeHttpRequests(auth -> auth
                .requestMatchers(HttpMethod.GET, "/partner/catalog/**").hasAuthority("catalog:read")
                .requestMatchers(HttpMethod.POST, "/partner/stock-updates/**").hasAuthority("stock:write")
                .anyRequest().denyAll())
            .addFilterBefore(apiKeyFilter, AnonymousAuthenticationFilter.class)
            .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .csrf(csrf -> csrf.disable())
            .exceptionHandling(errors -> errors
                .authenticationEntryPoint(jsonEntryPoint())
                .accessDeniedHandler(jsonAccessDeniedHandler()));
        return http.build();
    }

    private static AuthenticationEntryPoint jsonEntryPoint() {
        return (request, response, exception) -> {
            response.setStatus(401);
            response.setHeader("WWW-Authenticate", "ApiKey");
            response.setContentType("application/problem+json");
            response.getWriter().write("""
                    {"type":"about:blank","title":"Unauthorized","status":401,"detail":"A valid X-Api-Key header is required"}""");
        };
    }

    private static AccessDeniedHandler jsonAccessDeniedHandler() {
        return (request, response, exception) -> {
            response.setStatus(403);
            response.setContentType("application/problem+json");
            response.getWriter().write("""
                    {"type":"about:blank","title":"Forbidden","status":403,"detail":"This key may not call this endpoint"}""");
        };
    }
}
```

The tests' results:

```text
GET  /partner/catalog          no key          -> 401 {"title":"Unauthorized","status":401,...}
GET  /partner/catalog          pk_live_guess   -> 401
GET  /partner/catalog          pk_live_7f3a9c  -> 200 "catalog for acme-logistics"
POST /partner/stock-updates    pk_live_7f3a9c  -> 403 {"title":"Forbidden","status":403,...}
```

and no session was created, because the chain is stateless.

Design choices worth copying:

- **Don't register the filter as a `@Component`.** Spring Boot automatically registers every `Filter` bean with the servlet container, so a filter bean would run for **every** request, outside Spring Security, as well as in the chain. Create it inside the configuration as here, or, if it must be a bean, disable the container registration with a `FilterRegistrationBean` whose `setEnabled(false)`.
- **The filter only extracts; the provider decides.** Keeping credential checks in an `AuthenticationProvider` means they get Spring Security's events, exception handling and credential erasure, and can be tested alone.
- **`denyAll()` as the final rule** means a new partner endpoint is closed until someone grants an authority for it.
- **Give keys a recognisable prefix** (`pk_live_`) so secret scanners can find leaked ones, store only hashes, and support several active keys per partner so keys can be rotated without downtime.

The same three-part shape works for any custom scheme: HMAC-signed webhooks, mutual TLS identities mapped to tenants (where `x509()` gives you the certificate subject), or signed requests from an internal gateway.

## Multi-Factor Authentication, One-Time Tokens and Passkeys

### Passwordless Login with One-Time Tokens

Since 6.4, `oneTimeTokenLogin()` provides "magic link" login: the user enters a username at `POST /ott/generate`, Spring Security creates a short-lived token (5 minutes by default), and **you** deliver it through a `OneTimeTokenGenerationSuccessHandler`, usually by email. The user follows the link to `/login/ott?token=...` and is logged in. The default token store is in memory; use `JdbcOneTimeTokenService` when you run more than one instance.

### Passkeys

Also since 6.4, `webAuthn()` adds passkey registration and login (WebAuthn), backed by the `spring-security-webauthn` module:

```java
http
    .formLogin(Customizer.withDefaults())
    .webAuthn(webAuthn -> webAuthn
        .rpId("shop.example")
        .allowedOrigins("https://shop.example"));
```

Passkeys are phishing-resistant: the browser only uses the credential on the origin it was registered for, so a look-alike domain gets nothing. They are the strongest login method Spring Security offers. Store credentials with `JdbcPublicKeyCredentialUserEntityRepository` and `JdbcUserCredentialRepository` in production; the defaults are in memory.

### Multi-Factor Authentication in Spring Security 7

Spring Security 7.0 made MFA a built-in concept. Every successful login adds a **factor authority** to the `Authentication`: `FACTOR_PASSWORD` for a password, `FACTOR_OTT` for a one-time token, `FACTOR_WEBAUTHN` for a passkey, each with the time it was issued. When the user authenticates with a second method, the factors are **merged** into one `Authentication`. Requiring MFA is then an authorization rule: "this URL needs both factor authorities".

Here only the back office's refund pages require a password **and** a one-time token, while the rest of the application accepts a password alone:

```java
package com.shop.mfa;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.authorization.AuthorizationManagerFactories;
import org.springframework.security.authorization.AuthorizationManagerFactory;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.authorization.EnableMultiFactorAuthentication;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.core.authority.FactorGrantedAuthority;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.ott.OneTimeTokenGenerationSuccessHandler;
import org.springframework.security.web.authentication.ott.RedirectOneTimeTokenGenerationSuccessHandler;

@Configuration
@EnableMultiFactorAuthentication(authorities = {}) // no global requirement: we choose per URL
public class MfaSecurityConfig {

    private static final Logger log = LoggerFactory.getLogger(MfaSecurityConfig.class);

    @Bean
    SecurityFilterChain backOffice(HttpSecurity http) {
        AuthorizationManagerFactory<Object> mfa = AuthorizationManagerFactories.multiFactor()
                .requireFactors(FactorGrantedAuthority.PASSWORD_AUTHORITY, FactorGrantedAuthority.OTT_AUTHORITY)
                .build();

        http
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/admin/**").access(mfa.hasRole("ADMIN")) // password + one-time token + ROLE_ADMIN
                .anyRequest().authenticated())                           // a password is enough elsewhere
            .formLogin(Customizer.withDefaults())
            .oneTimeTokenLogin(Customizer.withDefaults());
        return http.build();
    }

    /** Delivers the one-time token. In production, email or text a link instead of logging it. */
    @Bean
    OneTimeTokenGenerationSuccessHandler oneTimeTokenSender() {
        var redirect = new RedirectOneTimeTokenGenerationSuccessHandler("/login/ott");
        return (request, response, token) -> {
            log.info("Sign-in link for {}: /login/ott?token={}", token.getUsername(), token.getTokenValue());
            redirect.handle(request, response, token);
        };
    }
}
```

After a real password login in the test, the user's authorities were:

```text
[ROLE_ADMIN, FactorGrantedAuthority [authority=FACTOR_PASSWORD, issuedAt=2026-12-24T06:46:26.506816Z]]
```

and the requests behaved like this:

```text
GET /dashboard       (password only)            -> 200
GET /admin/refunds   (password only)            -> 302 /login?factor.type=ott&factor.reason=missing
GET /admin/refunds   (password + one-time token) -> 200
```

The redirect is the important part: a missing factor isn't a dead-end 403. Spring Security sends the user to the login page and asks for the missing factor; the default login page reads `factor.type` and `factor.reason` and shows the right form.

Other ways to express MFA:

- **Everywhere**: `@EnableMultiFactorAuthentication(authorities = { FactorGrantedAuthority.PASSWORD_AUTHORITY, FactorGrantedAuthority.OTT_AUTHORITY })` requires both factors on every rule.
- **Conditionally**: since 7.1, `AuthorizationManagerFactories.multiFactor().requireFactors(...).when(auth -> ...)` applies the requirement only to some users, and `@EnableMultiFactorAuthentication(..., when = MultiFactorCondition.WEBAUTHN_REGISTERED)` requires a passkey only from users who have registered one.
- **Recent authentication**: a factor can be given a lifetime, e.g. `requireFactor(factor -> factor.passwordAuthority().validDuration(Duration.ofMinutes(30)))`, so that issuing refunds requires a password entered in the last 30 minutes. This is the modern replacement for ad-hoc "re-enter your password" checks.

## Error Handling: 401, 403 and Your Own Responses

Errors raised **inside the security filter chain** (no credentials, bad credentials, access denied by URL rules) never reach Spring MVC, so `@ControllerAdvice` can't handle them. They are handled by the chain's `AuthenticationEntryPoint` and `AccessDeniedHandler`, as the partner API example showed. Choose them per chain:

| Need | Use |
|---|---|
| Browser app: send to login | The default `LoginUrlAuthenticationEntryPoint` from `formLogin()`. |
| JSON API: plain 401 | `new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)`. |
| Bearer tokens | The resource server's `BearerTokenAuthenticationEntryPoint` (default), which sets a proper `WWW-Authenticate: Bearer error="invalid_token"` challenge. |
| Different responses for different requests | `DelegatingAuthenticationEntryPoint`, or `defaultAuthenticationEntryPointFor(entryPoint, matcher)` in `exceptionHandling`. |
| A 403 page | `accessDeniedPage("/errors/403")` or a custom `AccessDeniedHandler`. |

`AuthorizationDeniedException` from **method security**, in contrast, is thrown inside your controller call, so a `@ControllerAdvice` *can* see it. If you add a catch-all `@ExceptionHandler(Exception.class)`, make sure it rethrows `AccessDeniedException` and `AuthenticationException` (or maps them to 403 and 401 itself); otherwise denials turn into 500s.

Whatever you return, **don't explain too much**. "Invalid email or password" is right; "No account for asha@shop.example" tells an attacker which accounts exist. And log the details server-side, where you can see them.

## Testing Security

Security rules are code, and they break the same way other code does: someone reorders matchers, a refactoring moves an endpoint, a new endpoint is added without a rule. Spring Security's test support (`spring-security-test`, pulled in by `spring-boot-starter-security-test` in Spring Boot 4) makes the rules cheap to test. The examples in this article were verified with tests like these:

```java
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.test.context.support.WithMockUser;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.formLogin;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.jwt;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.security.test.web.servlet.response.SecurityMockMvcResultMatchers.authenticated;
import static org.springframework.security.test.web.servlet.response.SecurityMockMvcResultMatchers.unauthenticated;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class ShopSecurityTest {

    @Autowired MockMvc mvc;

    @Test
    void loginWithCorrectPassword() throws Exception {
        mvc.perform(formLogin("/login").user("asha@shop.example").password("correct-horse-battery"))
           .andExpect(authenticated().withUsername("asha@shop.example").withRoles("CUSTOMER"))
           .andExpect(redirectedUrl("/orders"));
    }

    @Test
    void loginWithWrongPassword() throws Exception {
        mvc.perform(formLogin("/login").user("asha@shop.example").password("nope"))
           .andExpect(unauthenticated())
           .andExpect(redirectedUrl("/login?error"));
    }

    @Test
    @WithMockUser(roles = "CUSTOMER")
    void customerCannotOpenAdminPages() throws Exception {
        mvc.perform(get("/admin/users")).andExpect(status().isForbidden());
    }

    @Test
    void reportsOnlyFromTheOffice() throws Exception {
        mvc.perform(get("/reports/sales").with(user("mei").roles("STAFF"))
                .with(request -> { request.setRemoteAddr("203.0.113.9"); return request; }))
           .andExpect(status().isForbidden());
    }

    @Test
    void apiNeedsTheRightScope() throws Exception {
        mvc.perform(post("/api/orders").with(jwt().authorities(new SimpleGrantedAuthority("SCOPE_orders:read"))))
           .andExpect(status().isForbidden());
    }

    @Test
    @WithMockUser("asha@shop.example")
    void statefulPostsNeedACsrfToken() throws Exception {
        mvc.perform(post("/api/cart/items")).andExpect(status().isForbidden());
        mvc.perform(post("/api/cart/items").with(csrf())).andExpect(status().isOk());
    }
}
```

The tools:

- **`@WithMockUser`** puts a user with the given name, roles or authorities in the context for the test. **`@WithUserDetails("asha@shop.example")`** loads a real user through your `UserDetailsService`, and **`@WithSecurityContext`** lets you build a custom annotation for your own principal type.
- **Request post-processors** set the caller per request: `user(...)`, `httpBasic(...)`, `jwt()` (with claims and authorities), `opaqueToken()`, `oauth2Login()`, `oidcLogin()`, and `csrf()` to add a valid token.
- **`formLogin()`** and **`logout()`** run the real login and logout processing, and `authenticated()` / `unauthenticated()` assert the outcome.
- **Method security** is tested by calling the service in a `@SpringBootTest` with `@WithMockUser`, and asserting `AuthorizationDeniedException`.
- Note that `@WithMockUser` and `user(...)` **bypass authentication**: they test authorization rules, not your `UserDetailsService` or password checks. Keep at least one test per login mechanism that goes through the real flow, like `loginWithCorrectPassword` above.

A test per rule, including the negative cases (wrong role, wrong owner, no token, wrong scope, missing CSRF token), is cheap insurance against the most common real vulnerability: an endpoint someone thought was protected.

## Security Context on Other Threads

Because the `SecurityContext` is a thread-local, work moved to another thread runs as nobody, and a secured method called there fails. Spring Security provides wrappers that copy the context:

```java
package com.shop.async;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.task.SimpleAsyncTaskExecutor;
import org.springframework.scheduling.annotation.EnableAsync;
import org.springframework.security.task.DelegatingSecurityContextAsyncTaskExecutor;

@Configuration
@EnableAsync
public class AsyncSecurityConfig {

    /** @Async methods run with the caller's SecurityContext copied onto the worker thread. */
    @Bean(name = "taskExecutor")
    DelegatingSecurityContextAsyncTaskExecutor taskExecutor() {
        SimpleAsyncTaskExecutor delegate = new SimpleAsyncTaskExecutor("report-");
        delegate.setVirtualThreads(true);
        return new DelegatingSecurityContextAsyncTaskExecutor(delegate);
    }
}
```

`DelegatingSecurityContextExecutorService`, `DelegatingSecurityContextRunnable` and `DelegatingSecurityContextCallable` do the same for plain `java.util.concurrent` code. Avoid `SecurityContextHolder.MODE_INHERITABLETHREADLOCAL`: it copies the context only when a thread is **created**, so pooled threads keep whichever user's context they inherited first, which can leak one user's identity into another user's work.

Context propagation also matters for scheduled jobs, which have no user at all. Decide explicitly who the job runs as, and set that identity for the duration of the job.

## Reactive Applications (WebFlux)

Spring Security supports WebFlux with the same concepts under reactive names. Instead of servlet filters there is a `WebFilter` chain, `ServerHttpSecurity` builds a `SecurityWebFilterChain`, and the context lives in the Reactor `Context` rather than a thread-local, read with `ReactiveSecurityContextHolder.getContext()`:

```java
@Configuration
@EnableWebFluxSecurity
@EnableReactiveMethodSecurity
public class ReactiveSecurityConfig {

    @Bean
    SecurityWebFilterChain catalogApi(ServerHttpSecurity http) {
        return http
            .authorizeExchange(exchanges -> exchanges
                .pathMatchers(HttpMethod.GET, "/catalog/**").permitAll()
                .pathMatchers("/admin/**").hasRole("ADMIN")
                .anyExchange().authenticated())
            .oauth2ResourceServer(oauth -> oauth.jwt(Customizer.withDefaults()))
            .csrf(ServerHttpSecurity.CsrfSpec::disable)
            .build();
    }
}
```

`ReactiveUserDetailsService`, `ReactiveAuthenticationManager` and `ReactiveJwtDecoder` mirror their servlet counterparts, and method security works on methods returning `Mono` or `Flux`. Don't mix the two models: a servlet application uses `HttpSecurity`, a WebFlux application uses `ServerHttpSecurity`.

## Migrating from Older Versions

If you are moving an application forward, these are the changes that cause most of the work:

| Old (5.x and earlier) | Now (6.x / 7.x) | Since |
|---|---|---|
| `extends WebSecurityConfigurerAdapter` with `configure(HttpSecurity)` | A `SecurityFilterChain` `@Bean` | Deprecated 5.7, removed 6.0 |
| `configure(AuthenticationManagerBuilder)` | `UserDetailsService`, `PasswordEncoder` or `AuthenticationProvider` beans | 6.0 |
| `authorizeRequests()` with `antMatchers`/`mvcMatchers` | `authorizeHttpRequests()` with `requestMatchers` | `authorizeRequests` removed 7.0 |
| `AntPathRequestMatcher`, `MvcRequestMatcher` | `PathPatternRequestMatcher` | Removed 7.0 |
| `.and()` chaining | Lambda DSL | Removed 7.0 |
| `@EnableGlobalMethodSecurity(prePostEnabled = true)` | `@EnableMethodSecurity` | 5.6 |
| `AccessDecisionManager`, `AccessDecisionVoter` | `AuthorizationManager` | Moved to `spring-security-access` in 7.0 |
| `AuthorizationManager#check` | `AuthorizationManager#authorize` | Removed 7.0 |
| `SecurityContextPersistenceFilter` (implicit save) | `SecurityContextHolderFilter` (explicit `saveContext`) | 6.0 |
| OAuth2 password grant | Authorization code with PKCE, or client credentials | Removed 7.0 |
| `javax.servlet` | `jakarta.servlet` | 6.0 |

A sensible path is one major version at a time: get to the latest 5.8 and fix its deprecation warnings (5.8 was released to prepare for 6.0), then 6.5 and its deprecations, then 7.x. The official migration guides for each step list the remaining edge cases, and the OpenRewrite recipes for Spring can do much of the mechanical work.

## Common Pitfalls and Their Fixes

**1. Disabling CSRF protection because "it's a REST API".** If the API authenticates with a session cookie, it is exposed to CSRF. **Fix:** disable CSRF protection only on chains that authenticate exclusively with headers (`Authorization`, API keys). Use `csrf.spa()` for cookie-based SPAs.

**2. `permitAll()` on everything, with "TODO: secure this".** `.anyRequest().permitAll()` makes every new endpoint public by default. **Fix:** end every chain with `.anyRequest().authenticated()` or `.denyAll()`, and list public paths explicitly.

**3. Rules in the wrong order.** `.requestMatchers("/**").permitAll()` above `.requestMatchers("/admin/**").hasRole("ADMIN")` makes the admin rule unreachable. **Fix:** specific rules first, and tests that prove the admin URL returns 403 for a customer.

**4. `hasRole("ROLE_ADMIN")` or authorities without the prefix.** Users stored with authority `ADMIN` don't pass `hasRole("ADMIN")`, which checks `ROLE_ADMIN`. **Fix:** use `roles("ADMIN")` with `hasRole("ADMIN")`, or `authorities("ADMIN")` with `hasAuthority("ADMIN")`, consistently.

**5. Trusting identity from the request.** `GET /orders?customerId=42` returning customer 42's orders to whoever asks is broken access control. **Fix:** take the identity from the `Authentication` (`authentication.getName()`, `jwt.getSubject()`), and check ownership with method security or in the query.

**6. Self-invocation skipping method security.** `this.refund(...)` from another method of the same bean doesn't go through the proxy. **Fix:** call secured methods through another bean, and keep the annotations on public methods of the class callers use.

**7. Manual login that doesn't stick.** Setting the context without `SecurityContextRepository.saveContext` logs the user in for one request. **Fix:** save the context explicitly, and change the session ID.

**8. A custom filter registered twice.** A `@Component` filter runs in the servlet container *and* in the security chain, and the container copy runs for every URL, even the ones you meant to exclude. **Fix:** create security filters inside the configuration, or disable their container registration.

**9. Storing passwords with a fast hash, or with no hash.** `MessageDigest` SHA-256, MD5 and `{noop}` are cracked at billions of guesses per second on a GPU. **Fix:** `DelegatingPasswordEncoder`, `UserDetailsPasswordService` for upgrade-on-login, and a forced reset for stragglers.

**10. Overly generous CORS.** Reflecting any `Origin` with credentials allowed lets any website make authenticated calls as your users. **Fix:** an explicit list of origins, and no CORS at all if you can serve front end and API from one origin.

**11. Leaking information in errors.** Different messages for unknown users and wrong passwords, or stack traces in 500 responses, help attackers. **Fix:** generic messages, `server.error.include-stacktrace=never` (the default), and detailed logs server-side.

**12. Opening Actuator endpoints.** `/actuator/env`, `/actuator/heapdump` and `/actuator/loggers` expose secrets and control. **Fix:** expose only `health` and `info` publicly; put the rest on a separate management port or behind a chain that requires an operations role. Spring Boot's `EndpointRequest.toAnyEndpoint()` matcher makes a dedicated chain easy.

**13. Losing the context in async code.** A secured service called from `@Async` or a `CompletableFuture` fails, or worse, someone "fixes" it by removing the annotation. **Fix:** `DelegatingSecurityContextAsyncTaskExecutor` and friends, or an explicit system identity for background work.

**14. `web.ignoring()` for real endpoints.** Ignored paths get no headers and no `SecurityContext`. **Fix:** `permitAll()` for public endpoints; `ignoring()` only for static files, if at all.

**15. Not testing negative cases.** Tests that only check "admin can do X" never notice that a customer can too. **Fix:** for every protected rule, a test with the wrong role, no credentials and, where relevant, the wrong owner.

## Production Checklist

**Transport and cookies**
- HTTPS everywhere, HSTS on, forwarded headers configured correctly behind the proxy.
- Session cookies `Secure`, `HttpOnly`, `SameSite=Lax` (or `Strict`); a short idle timeout for sensitive applications.

**Authentication**
- `DelegatingPasswordEncoder` with bcrypt (cost tuned for your hardware) or Argon2; legacy hashes upgraded on login.
- Breached-password checks on registration and password change.
- Login throttling and account lockout or step-up after repeated failures. Spring Security doesn't rate-limit logins by itself; do it at the gateway or with an `AuthenticationFailureBadCredentialsEvent` listener.
- MFA or passkeys for administrators at the very least; `fullyAuthenticated()` or a recent-factor requirement for sensitive changes.
- Generic login errors; credentials never logged.

**Authorization**
- Every chain ends with `.anyRequest().authenticated()` or `.denyAll()`.
- Ownership and tenant checks in method security or queries, never only in the UI.
- Tests for allowed *and* denied cases, run in CI.

**Browser protections**
- CSRF protection on for every cookie-authenticated chain.
- A Content-Security-Policy, rolled out with `reportOnly()` first.
- CORS limited to known origins, or not needed at all.

**APIs and tokens**
- Resource server validation with issuer, audience and an algorithm allowlist; short-lived access tokens.
- API keys stored hashed, rotatable, scoped with authorities.

**Operations**
- Actuator locked down; `health` only, publicly.
- Authentication success and failure events logged with user, IP and time, so incidents can be investigated.
- Spring Security and Spring Boot kept up to date. Security fixes ship in patch releases, such as the CVE fixes in the 2026 releases, and they only protect you once deployed.

## Decision Guide

| Situation | Use |
|---|---|
| Server-rendered web app with its own users | `formLogin()`, `UserDetailsService` over your table, sessions, CSRF on, remember-me optional. |
| SPA served by your own back end | Session cookie with a JSON login endpoint (or `formLogin` with JSON handlers), `csrf.spa()`, CORS only if cross-origin. |
| SPA or mobile app with an external identity provider | Backend-for-frontend with `oauth2Login()`, or a public client with PKCE calling a resource server. |
| "Sign in with Google / company SSO" | `oauth2Login()` with a `GrantedAuthoritiesMapper` for your roles. |
| API called with tokens from an identity provider | `oauth2ResourceServer().jwt()`, stateless, CSRF off, scopes as authorities. |
| You need to issue the tokens yourself | Spring Authorization Server, not a hand-made token endpoint. |
| Machine partners with static credentials | A custom API-key filter and provider, keys stored hashed; or OAuth2 client credentials if partners can support it. |
| Internal service-to-service calls | Client-credentials JWTs or mutual TLS with `x509()`. |
| Admin areas and high-value actions | MFA with `AuthorizationManagerFactories.multiFactor()`, passkeys, recent-factor durations. |
| Passwordless sign-in | `oneTimeTokenLogin()` magic links, or `webAuthn()` passkeys. |
| Record-level rules (owner, tenant, limits) | `@PreAuthorize`/`@PostAuthorize` with a bean method, plus filtering in queries. |
| Website and API in one application | Two `SecurityFilterChain`s with `securityMatcher` and `@Order`. |

## Conclusion

Spring Security looks large because it supports many ways to authenticate and many places to authorize, but every feature is built from the same few parts. A **`FilterChainProxy`** picks a **`SecurityFilterChain`** for the request. Authentication filters turn credentials into an **`Authentication`** with the help of an **`AuthenticationManager`** and its providers, and the result is stored in the **`SecurityContext`**. **`AuthorizationManager`s**, at the URL and at the method, decide what that authentication may do, and **`ExceptionTranslationFilter`** turns refusals into 401 or 403. CSRF tokens, CORS, security headers and session handling protect the users who are logged in.

With that picture, the configurations in this article read as a series of decisions. Which chain handles this request? How does this caller prove who they are? Where is that proof kept between requests? Which rule decides, and what does the caller see when the answer is no? Spring Security 7 adds better answers to some of these: multi-factor authentication as ordinary authorization rules, passkeys and one-time tokens out of the box, `csrf.spa()`, path matching shared with Spring MVC, and an authorization server in the same project. The habits that keep applications safe haven't changed: deny by default, take identity only from the verified `Authentication`, check ownership on every record, hash passwords slowly, keep CSRF protection wherever cookies authenticate, and test the rules, especially the ones that should say no.

## Sources

- Spring Security reference documentation: [docs.spring.io/spring-security/reference](https://docs.spring.io/spring-security/reference/)
- Spring Security reference, [Architecture](https://docs.spring.io/spring-security/reference/servlet/architecture.html)
- Spring Security reference, [What's New in Spring Security 7.0](https://docs.spring.io/spring-security/reference/7.0/whats-new.html), [7.1](https://docs.spring.io/spring-security/reference/7.1/whats-new.html) and [7.2](https://docs.spring.io/spring-security/reference/whats-new.html)
- Spring Security reference, [Multi-Factor Authentication](https://docs.spring.io/spring-security/reference/servlet/authentication/mfa.html)
- Spring Security reference, [One-Time Token Login](https://docs.spring.io/spring-security/reference/servlet/authentication/onetimetoken.html)
- Spring Security reference, [Passkeys](https://docs.spring.io/spring-security/reference/servlet/authentication/passkeys.html)
- Spring Security reference, [Cross Site Request Forgery](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html)
- Spring Security reference, [OAuth 2.0 Resource Server JWT](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html)
- Spring blog, [Spring Security 2026.06 Releases - Contains CVE Fixes](https://spring.io/blog/2026/06/09/spring-security-releases-2026-06/)
- OWASP, [Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- OWASP, [Cross-Site Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- RFC 9728, [OAuth 2.0 Protected Resource Metadata](https://www.rfc-editor.org/rfc/rfc9728)
- RFC 9457, [Problem Details for HTTP APIs](https://www.rfc-editor.org/rfc/rfc9457)
