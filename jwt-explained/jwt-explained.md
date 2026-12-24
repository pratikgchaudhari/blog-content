---
title: JWT Explained - Structure, Signing, Validation, Security Pitfalls and Real-World Use Cases
date: 2026-12-24
summary: An in-depth guide to JSON Web Tokens, covering how they are built, signed, encrypted and validated, the use cases where they shine and where they do not, revocation, storage, attacks and their fixes, with runnable Java, Spring Boot and Node.js code.
tag: security, jwt, authentication, oauth, openid-connect
draft: false
related: owasp-top-10-explained,microservices-vs-monolithic-architecture,load-balancing-explained,caching-types-and-techniques,aws-services-explained,kubernetes-basics
---

## Introduction

Open the network tab of almost any modern web application, look at the `Authorization` header of an API call, and there is a good chance you will see something like this:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyLTQyIiwibmFtZSI6IkFzaGEgUmFvIiwicm9sZXMiOlsib3JkZXJzOnJlYWQiXSwiaWF0IjoxNzk4MTA2NDAwLCJleHAiOjE3OTgxMDczMDB9.4ad6c24xBNrZ6ta5dj8M2T72blCh65l7YLlYHlDlYvE
```

That is a **JSON Web Token (JWT)**, usually pronounced "jot". It is three chunks of base64url text separated by dots. Together they carry a set of statements, such as "this is user 42, who may read orders, until 10:15 UTC", and a cryptographic signature that lets anyone holding the right key check that the statements came from a trusted issuer and have not been changed.

That one property, **claims you can verify without asking anyone**, is why JWTs turn up everywhere. OAuth 2.0 access tokens, OpenID Connect ID tokens, Kubernetes service account tokens, GitHub Actions identity tokens, Apple push notification credentials, Google service account assertions, Supabase row-level security and digital identity wallets all use them.

It is also why JWTs are misused so often. A token that cannot be checked against a server is hard to revoke. A token that anyone can decode is a poor place for secrets. A token whose header names its own algorithm has caused a decade of vulnerabilities. Many arguments about JWTs are really arguments about using them for the wrong job.

This article covers both sides:

- What a JWT is, byte by byte, and how the JOSE family of specifications (JWS, JWE, JWK, JWA) fits together.
- The registered claims and header parameters, and what each one is for.
- Signing algorithms (HMAC, RSA, ECDSA, EdDSA), key sets and key rotation.
- How to validate a token properly, in the right order, with a complete validator in plain Java.
- Encrypted JWTs and when you need them.
- **Sixteen real-world use cases**, each with how it works, why a JWT fits, and what to watch out for.
- When *not* to use a JWT.
- Lifetimes, refresh token rotation, revocation and logout.
- Where to store tokens in a browser.
- Production setups in Spring Boot and Node.js.
- The classic attacks, each with its fix, and a comparison with alternatives such as opaque tokens and PASETO.

The Java programs need **Java 21** or newer (records, text blocks and pattern matching) and use only the JDK, so you can see every step. They compile and run as shown, and their printed output is listed after each one. In production you would use a well-maintained library; the hand-written versions are here to show what those libraries do for you.

## Why JWT Exists

Before JWTs, there were two common ways to tell an API who was calling.

**Server-side sessions.** The server stores the session in memory, a database or Redis, and gives the client a random session ID in a cookie. Every request looks the session up. This is simple and easy to revoke (delete the row), but every service that needs to know who the user is must reach that session store. Behind a load balancer you either share the store or pin users to one instance with sticky sessions, which I covered in *[Load Balancing Explained](/blog/load-balancing-explained)*.

**Opaque tokens with introspection.** An authorization server issues a random token. A resource server that receives it calls the authorization server ("is this token valid, and whose is it?"), which OAuth later standardised as token introspection (RFC 7662). Again, revocation is easy, but every request costs a network call to a central service.

Around 2010 to 2015, three trends made both approaches feel heavy: APIs consumed by single-page applications and mobile apps, systems split into many services, and identity federation between organisations. People wanted a token that **carries its own proof**: a service that receives it can check it with a key it already has, without a lookup.

SAML assertions already did this for enterprise single sign-on, but they are XML documents with XML Signature, which is verbose and notoriously hard to implement safely. The IETF JOSE (JSON Object Signing and Encryption) working group produced a JSON-based equivalent, published in May 2015 as a set of RFCs:

| RFC | Name | What it defines |
|---|---|---|
| RFC 7515 | JSON Web Signature (JWS) | How to sign (or MAC) content and serialise the result |
| RFC 7516 | JSON Web Encryption (JWE) | How to encrypt content and serialise the result |
| RFC 7517 | JSON Web Key (JWK) | How to represent keys and key sets as JSON |
| RFC 7518 | JSON Web Algorithms (JWA) | The algorithm names (`HS256`, `RS256`, `ES256`, `A256GCM` ...) |
| RFC 7519 | JSON Web Token (JWT) | A set of claims in JSON, carried in a JWS or a JWE |

So a JWT is not a cryptographic format of its own. It is a **claims set** (a JSON object) packaged as a JWS (signed) or a JWE (encrypted). When people say "JWT" they almost always mean a signed one, a JWS in compact serialisation. The rest of this article follows that habit and says "JWE" explicitly when it means the encrypted kind.

## Anatomy of a JWT

A signed JWT has three parts, separated by dots:

```text
BASE64URL(header) . BASE64URL(payload) . BASE64URL(signature)
```

**Base64url** (RFC 4648, section 5) is base64 with `-` and `_` instead of `+` and `/`, and JWTs drop the `=` padding. The result is safe to put in URLs, HTTP headers and cookies without escaping.

Decoding the token from the introduction gives:

```text
Header:    {"alg":"HS256","typ":"JWT"}
Payload:   {"sub":"user-42","name":"Asha Rao","roles":["orders:read"],"iat":1798106400,"exp":1798107300}
Signature: 32 raw bytes (an HMAC-SHA256 output)
```

### The Header

The header (formally the **JOSE header**) describes how the token is protected. `alg` names the algorithm, here HMAC with SHA-256. `typ` declares the media type of the whole token. Other common parameters are `kid` (which key signed it) and `cty` (the content type, used when one JWT is nested inside another).

### The Payload

The payload is the **claims set**: a JSON object whose members are statements about a subject. `sub` says who the token is about, `iat` when it was issued, `exp` when it expires. `name` and `roles` are application-specific claims. The specification places no limit on what you put here, which is both convenient and dangerous, as we will see.

### The Signature

The signature covers the **signing input**: the encoded header, a dot, and the encoded payload, as ASCII bytes. Exactly those bytes, not a re-serialised version of the JSON. This is an important design choice. JSON has no single canonical form (key order, whitespace and number formats vary), so signing the encoded text avoids the canonicalisation problems that plagued XML Signature.

Because the header is part of the signing input, an attacker cannot change `alg` or `kid` without breaking the signature. Unless, of course, the verifier lets the header decide how to verify, which is the root of the most famous JWT attacks.

### Encoded Is Not Encrypted

Anyone who has the token can read the header and payload. Paste one into any JWT debugger, or decode a part with any base64url decoder. A signature protects **integrity** (nobody can change the claims) and **authenticity** (the claims come from someone who holds the key). It does not provide **confidentiality**. Never put passwords, card numbers, national ID numbers or anything else you would not print in a log into a signed JWT. If the claims themselves must be secret, use a JWE.

### Building and Verifying a JWT by Hand

The following program creates the token from the introduction with nothing but the JDK, decodes it, verifies it, and shows that editing the payload breaks the signature.

```java
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Base64;

public class HmacJwtExample {

    private static final Base64.Encoder B64URL = Base64.getUrlEncoder().withoutPadding();
    private static final Base64.Decoder B64URL_DECODER = Base64.getUrlDecoder();

    // Demo secret only. In production use at least 256 random bits from a secrets manager.
    private static final byte[] SECRET =
            "orders-demo-secret-0123456789-abcdef".getBytes(StandardCharsets.UTF_8);

    public static void main(String[] args) throws Exception {
        String header = """
                {"alg":"HS256","typ":"JWT"}""";
        String payload = """
                {"sub":"user-42","name":"Asha Rao","roles":["orders:read"],"iat":1798106400,"exp":1798107300}""";

        String token = sign(header, payload);
        System.out.println("Token:\n" + token);

        String[] parts = token.split("\\.");
        System.out.println("\nHeader:  " + decode(parts[0]));
        System.out.println("Payload: " + decode(parts[1]));
        System.out.println("Signature bytes: " + B64URL_DECODER.decode(parts[2]).length);

        System.out.println("\nOriginal token valid? " + verify(token));

        // An attacker edits the payload but cannot recompute the signature without the secret.
        String forgedPayload = payload.replace("orders:read", "orders:admin");
        String forged = parts[0] + "." + encode(forgedPayload) + "." + parts[2];
        System.out.println("Forged token valid?   " + verify(forged));
    }

    static String sign(String headerJson, String payloadJson) throws Exception {
        String signingInput = encode(headerJson) + "." + encode(payloadJson);
        return signingInput + "." + B64URL.encodeToString(hmacSha256(signingInput));
    }

    static boolean verify(String token) throws Exception {
        String[] parts = token.split("\\.");
        if (parts.length != 3) return false;
        byte[] expected = hmacSha256(parts[0] + "." + parts[1]);
        byte[] actual = B64URL_DECODER.decode(parts[2]);
        return MessageDigest.isEqual(expected, actual); // constant-time comparison
    }

    static byte[] hmacSha256(String signingInput) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(SECRET, "HmacSHA256"));
        return mac.doFinal(signingInput.getBytes(StandardCharsets.US_ASCII));
    }

    static String encode(String json) {
        return B64URL.encodeToString(json.getBytes(StandardCharsets.UTF_8));
    }

    static String decode(String part) {
        return new String(B64URL_DECODER.decode(part), StandardCharsets.UTF_8);
    }
}
```

Output:

```text
Token:
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyLTQyIiwibmFtZSI6IkFzaGEgUmFvIiwicm9sZXMiOlsib3JkZXJzOnJlYWQiXSwiaWF0IjoxNzk4MTA2NDAwLCJleHAiOjE3OTgxMDczMDB9.4ad6c24xBNrZ6ta5dj8M2T72blCh65l7YLlYHlDlYvE

Header:  {"alg":"HS256","typ":"JWT"}
Payload: {"sub":"user-42","name":"Asha Rao","roles":["orders:read"],"iat":1798106400,"exp":1798107300}
Signature bytes: 32

Original token valid? true
Forged token valid?   false
```

Two details matter even in this tiny example. The signature is compared with `MessageDigest.isEqual`, which runs in constant time, so an attacker cannot learn how many leading bytes of a forged signature were correct by timing responses. And the secret is long. A short or guessable HMAC secret can be brute-forced offline from a single captured token (more on that in the pitfalls section).

## Claims in Depth

### Registered Claims

RFC 7519 registers seven claim names. None is mandatory in the base spec, but profiles such as OpenID Connect and RFC 9068 make most of them required, and a validator should insist on the ones its use case needs.

| Claim | Name | Meaning | What the verifier does |
|---|---|---|---|
| `iss` | Issuer | Who created and signed the token, usually an HTTPS URL | Compares it exactly with the expected issuer; uses it to pick the trusted key set |
| `sub` | Subject | Whom the token is about: a user ID, client ID or workload ID | Uses it as the principal; must be unique within the issuer |
| `aud` | Audience | Who the token is meant for: one string or an array | Rejects the token unless its own identifier is in it |
| `exp` | Expiration time | After this instant the token must be rejected | Checks `now < exp`, with a small leeway |
| `nbf` | Not before | Before this instant the token must be rejected | Checks `now >= nbf`, with a small leeway |
| `iat` | Issued at | When the token was issued | Optional sanity check: not in the future, not too old |
| `jti` | JWT ID | A unique identifier for this token | Used for replay detection and revocation lists |

**`sub` is unique only within `iss`.** Two identity providers can both have a user `12345`. If your application accepts tokens from several issuers, key users by the pair (`iss`, `sub`), not by `sub` alone.

**`aud` is the claim most often skipped**, and skipping it is dangerous. If your orders API and your billing API trust the same issuer and neither checks `aud`, a token minted for one works on the other.

### Header Parameters

| Parameter | Meaning | Notes |
|---|---|---|
| `alg` | Signing or key-management algorithm | The verifier must enforce an allowlist, never just obey it |
| `typ` | Media type of the whole token | `JWT`, or a specific type like `at+jwt`, `dpop+jwt`, `secevent+jwt` |
| `kid` | Key ID | A hint for choosing the key from a key set; treat it as untrusted input |
| `cty` | Content type | `JWT` when the payload is itself a JWT (nested tokens) |
| `crit` | Critical extensions | Lists header parameters the recipient must understand, or reject the token |
| `jku` | JWK Set URL | URL of the signer's key set. Dangerous if the verifier fetches it blindly |
| `jwk` | Embedded public key | Dangerous if the verifier trusts it |
| `x5u`, `x5c`, `x5t#S256` | X.509 certificate URL, chain, thumbprint | Used in PKI-based deployments |

### Public and Private Claims

Beyond the registered seven, RFC 7519 distinguishes:

- **Public claims**: names registered in the IANA "JSON Web Token Claims" registry or made collision-resistant (for example a URL such as `https://shop.example/claims/tier`). The registry contains many claims defined by other specs: `scope`, `client_id`, `nonce`, `auth_time`, `acr`, `amr`, `azp`, `cnf`, `email`, `email_verified`, `roles`, `groups` and more.
- **Private claims**: names agreed between a producer and a consumer, such as `tenant_id` or `plan`. They work fine inside one system but can collide with someone else's meaning later, so namespacing them is a good habit when tokens cross organisational boundaries.

### NumericDate and Clock Skew

Time claims are **NumericDate** values: seconds since the Unix epoch, UTC, as a JSON number. Not milliseconds. A token issued with `Date.now()` in JavaScript (milliseconds) has an `exp` tens of thousands of years in the future, and a lenient library will happily accept it.

Servers' clocks drift, so validators allow a small **leeway**, typically 30 to 60 seconds (Spring Security's default is 60 seconds). Keep it small. Leeway is for clock drift, not a way to extend lifetimes.

## The JOSE Family: JWS, JWE, JWK and JWA

It helps to see how the pieces relate:

```text
                 ┌──────────── JWT (RFC 7519): a JSON claims set ────────────┐
                 │                                                           │
        carried in a JWS (RFC 7515)                          carried in a JWE (RFC 7516)
        header.payload.signature                  header.encryptedKey.iv.ciphertext.tag
                 │                                                           │
     algorithms named in JWA (RFC 7518): HS256, RS256, ES256 ...   RSA-OAEP-256, ECDH-ES, A256GCM ...
                 │                                                           │
                 └────────── keys described as JWK / JWK Set (RFC 7517) ─────┘
```

A **JWK** is a key as JSON. An RSA public key, for example, looks like this:

```json
{
  "kty": "RSA",
  "kid": "rsa-2026-12",
  "use": "sig",
  "alg": "RS256",
  "n": "0vx7agoebGcQSuuPiLJXZptN9nndrQmbXEps2aiAFbWhM78LhWx4...",
  "e": "AQAB"
}
```

A **JWK Set** (JWKS) is `{"keys": [ ... ]}`. Identity providers publish theirs at a URL such as `https://auth.shop.example/.well-known/jwks.json`, which OpenID Connect discovery advertises as `jwks_uri` in `/.well-known/openid-configuration`. Resource servers download it, cache it, and pick a key by the token's `kid`.

JWS also defines a **JSON serialisation** that can carry several signatures over the same payload, but JWTs always use the **compact serialisation**: the dot-separated form you have seen.

## Signing Algorithms

### HMAC: HS256, HS384, HS512

A **message authentication code** computed with a shared secret. The same key signs and verifies, so everyone who can verify can also forge. That is fine when issuer and verifier are the same service, or a small group of services you control, and a poor fit when many parties need to verify.

RFC 7518 requires a key at least as long as the hash output: 256 bits for HS256. Generate it randomly; a password-like string is not a key.

HMAC is fast and produces small signatures (32 bytes for HS256).

### RSA: RS256 and PS256

**RS256** is RSASSA-PKCS1-v1_5 with SHA-256; **PS256** is RSASSA-PSS with SHA-256, a more modern padding scheme with a stronger security proof. The issuer signs with a private key, and anyone with the public key can verify. RFC 7518 requires keys of at least 2048 bits. A 2048-bit key produces a 256-byte signature, so RSA tokens are noticeably longer.

RS256 is the most widely supported asymmetric JWT algorithm and the default in many identity providers.

### ECDSA: ES256, ES384, ES512

ECDSA over the NIST curves P-256, P-384 and P-521. ES256 offers security comparable to 3072-bit RSA with a 64-byte signature and much faster signing. Two implementation details trip people up:

- JWS encodes the signature as the raw concatenation `R || S` (32 bytes each for ES256). Many crypto libraries, including Java's `SHA256withECDSA`, produce an ASN.1 DER structure instead. In Java, use `SHA256withECDSAinP1363Format` or convert.
- ECDSA needs a fresh, unpredictable nonce for every signature. Reuse or bias leaks the private key. Use a library that does this correctly (deterministic nonces per RFC 6979 are one approach).

### EdDSA: Ed25519

Ed25519 (RFC 8032) is fast, has deterministic signatures (no nonce to get wrong), produces 64-byte signatures and is hard to misuse. JOSE originally registered it under the generic name `EdDSA` (RFC 8037), with the curve taken from the key. **RFC 9864** (October 2025) registered fully specified algorithm names such as `Ed25519` and deprecated the polymorphic `EdDSA`, because "EdDSA" alone does not say which curve a verifier must support. Expect to see both names for a while; libraries are catching up.

### Choosing an Algorithm

| Algorithm | Key type | Signature size | Who can verify | Good fit |
|---|---|---|---|---|
| HS256 | Shared secret ≥ 256 bits | 32 bytes | Anyone with the secret (who can also sign) | A single service issuing tokens for itself; one-time links |
| RS256 | RSA ≥ 2048 bits | 256 bytes (2048-bit key) | Anyone with the public key | Maximum interoperability, third-party verifiers |
| PS256 | RSA ≥ 2048 bits | 256 bytes | Anyone with the public key | Like RS256 where PSS is supported; some regulated profiles require it |
| ES256 | EC P-256 | 64 bytes | Anyone with the public key | Compact tokens, mobile, high signing volume |
| Ed25519 | Ed25519 | 64 bytes | Anyone with the public key | New systems where all verifiers support it |

The rule of thumb: **use asymmetric signatures whenever the verifier is not the issuer**. Otherwise every verifier holds a key that can mint tokens, and a compromise of the least protected service compromises them all.

### Asymmetric Signing, Key Sets and Key Rotation

The next program signs the same claims with RS256, ES256 and Ed25519. The verifier works like a production one: it selects the key by `kid` from a key set, and the **algorithm comes from the key entry, not from the token**. It also shows the classic algorithm confusion attack succeeding against a naive verifier and failing against the safe one, and what happens to old tokens when a key is rotated out.

```java
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.PrivateKey;
import java.security.PublicKey;
import java.security.Signature;
import java.security.interfaces.RSAPublicKey;
import java.security.spec.ECGenParameterSpec;
import java.util.Arrays;
import java.util.Base64;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class AsymmetricJwtDemo {

    private static final Base64.Encoder ENC = Base64.getUrlEncoder().withoutPadding();
    private static final Base64.Decoder DEC = Base64.getUrlDecoder();

    // A published verification key, as it would appear in a JWKS: kid, the one algorithm it is used with, the key.
    record VerificationKey(String kid, String alg, PublicKey key) {}

    // Maps JOSE algorithm names to JCA signature algorithms.
    static String jcaName(String alg) {
        return switch (alg) {
            case "RS256" -> "SHA256withRSA";
            case "ES256" -> "SHA256withECDSAinP1363Format"; // JWS wants raw R||S, not DER
            case "Ed25519" -> "Ed25519";                  // RFC 9864; older libraries call it "EdDSA"
            default -> throw new IllegalArgumentException("unsupported alg " + alg);
        };
    }

    static String sign(String alg, String kid, PrivateKey key, String payloadJson) throws Exception {
        String header = """
                {"alg":"%s","typ":"JWT","kid":"%s"}""".formatted(alg, kid);
        String input = encode(header) + "." + encode(payloadJson);
        Signature signer = Signature.getInstance(jcaName(alg));
        signer.initSign(key);
        signer.update(input.getBytes(StandardCharsets.US_ASCII));
        return input + "." + ENC.encodeToString(signer.sign());
    }

    // Safe: the key is chosen by kid, and the algorithm comes from the key, never from the token alone.
    static String verify(String token, Map<String, VerificationKey> jwks) throws Exception {
        String[] parts = token.split("\\.", -1);
        if (parts.length != 3) return "REJECTED malformed";
        String header = decode(parts[0]);
        VerificationKey vk = jwks.get(headerValue(header, "kid"));
        if (vk == null) return "REJECTED unknown kid " + headerValue(header, "kid");
        String alg = headerValue(header, "alg");
        if (!vk.alg().equals(alg)) return "REJECTED alg " + alg + " does not match key " + vk.kid();
        Signature verifier = Signature.getInstance(jcaName(alg));
        verifier.initVerify(vk.key());
        verifier.update((parts[0] + "." + parts[1]).getBytes(StandardCharsets.US_ASCII));
        return verifier.verify(DEC.decode(parts[2])) ? "ACCEPTED " + decode(parts[1]) : "REJECTED bad signature";
    }

    // Vulnerable: trusts the alg in the header and treats "the key" as bytes for any algorithm.
    static String naiveVerify(String token, PublicKey publicKey) throws Exception {
        String[] parts = token.split("\\.", -1);
        String alg = headerValue(decode(parts[0]), "alg");
        byte[] signature = DEC.decode(parts[2]);
        byte[] input = (parts[0] + "." + parts[1]).getBytes(StandardCharsets.US_ASCII);
        boolean ok;
        if (alg.equals("HS256")) {
            ok = Arrays.equals(hmac(publicKey.getEncoded(), input), signature);
        } else {
            Signature verifier = Signature.getInstance(jcaName(alg));
            verifier.initVerify(publicKey);
            verifier.update(input);
            ok = verifier.verify(signature);
        }
        return ok ? "ACCEPTED " + decode(parts[1]) : "REJECTED";
    }

    public static void main(String[] args) throws Exception {
        KeyPairGenerator rsaGen = KeyPairGenerator.getInstance("RSA");
        rsaGen.initialize(2048);
        KeyPair rsa = rsaGen.generateKeyPair();

        KeyPairGenerator ecGen = KeyPairGenerator.getInstance("EC");
        ecGen.initialize(new ECGenParameterSpec("secp256r1"));
        KeyPair ec = ecGen.generateKeyPair();

        KeyPair ed = KeyPairGenerator.getInstance("Ed25519").generateKeyPair(); // since Java 15

        Map<String, VerificationKey> jwks = new LinkedHashMap<>();
        jwks.put("rsa-2026-12", new VerificationKey("rsa-2026-12", "RS256", rsa.getPublic()));
        jwks.put("ec-2026-12", new VerificationKey("ec-2026-12", "ES256", ec.getPublic()));
        jwks.put("ed-2026-12", new VerificationKey("ed-2026-12", "Ed25519", ed.getPublic()));

        String claims = """
                {"iss":"https://auth.shop.example","sub":"user-42","aud":"orders-api","exp":1798107300}""";

        String rs = sign("RS256", "rsa-2026-12", rsa.getPrivate(), claims);
        String es = sign("ES256", "ec-2026-12", ec.getPrivate(), claims);
        String eddsa = sign("Ed25519", "ed-2026-12", ed.getPrivate(), claims);

        for (String token : new String[] {rs, es, eddsa}) {
            String alg = headerValue(decode(token.split("\\.")[0]), "alg");
            int sigBytes = DEC.decode(token.split("\\.")[2]).length;
            System.out.printf("%-8s signature %3d bytes, token %3d chars -> %s%n",
                    alg, sigBytes, token.length(), verify(token, jwks).substring(0, 8));
        }

        // The JWK form of the RSA public key: n and e as unsigned big-endian base64url.
        RSAPublicKey rsaPublic = (RSAPublicKey) rsa.getPublic();
        System.out.println("\nJWK e = " + ENC.encodeToString(unsigned(rsaPublic.getPublicExponent()))
                + ", n has " + ENC.encodeToString(unsigned(rsaPublic.getModulus())).length() + " chars");

        // Algorithm confusion: sign an HS256 token using the RSA *public* key bytes as the HMAC secret.
        String forgedHeader = encode("""
                {"alg":"HS256","typ":"JWT","kid":"rsa-2026-12"}""");
        String forgedPayload = encode(claims.replace("user-42", "admin"));
        String forgedInput = forgedHeader + "." + forgedPayload;
        String forged = forgedInput + "."
                + ENC.encodeToString(hmac(rsa.getPublic().getEncoded(), forgedInput.getBytes(StandardCharsets.US_ASCII)));

        System.out.println("\nForged HS256 token, naive verifier: " + naiveVerify(forged, rsa.getPublic()));
        System.out.println("Forged HS256 token, safe verifier:  " + verify(forged, jwks));

        // Key rotation: once the old key leaves the JWKS, tokens signed with it stop verifying.
        jwks.remove("rsa-2026-12");
        System.out.println("\nAfter rotating out rsa-2026-12: " + verify(rs, jwks));
    }

    static byte[] unsigned(BigInteger value) {
        byte[] bytes = value.toByteArray();
        return bytes[0] == 0 ? Arrays.copyOfRange(bytes, 1, bytes.length) : bytes;
    }

    static byte[] hmac(byte[] key, byte[] input) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(key, "HmacSHA256"));
        return mac.doFinal(input);
    }

    // Good enough for this demo's flat headers; use a JSON library in real code.
    static String headerValue(String json, String name) {
        Matcher m = Pattern.compile("\"" + name + "\"\\s*:\\s*\"([^\"]*)\"").matcher(json);
        return m.find() ? m.group(1) : null;
    }

    static String encode(String s) { return ENC.encodeToString(s.getBytes(StandardCharsets.UTF_8)); }

    static String decode(String s) { return new String(DEC.decode(s), StandardCharsets.UTF_8); }
}
```

Output:

```text
RS256    signature 256 bytes, token 523 chars -> ACCEPTED
ES256    signature  64 bytes, token 266 chars -> ACCEPTED
Ed25519  signature  64 bytes, token 268 chars -> ACCEPTED

JWK e = AQAB, n has 342 chars

Forged HS256 token, naive verifier: ACCEPTED {"iss":"https://auth.shop.example","sub":"admin","aud":"orders-api","exp":1798107300}
Forged HS256 token, safe verifier:  REJECTED alg HS256 does not match key rsa-2026-12

After rotating out rsa-2026-12: REJECTED unknown kid rsa-2026-12
```

Look at the forged token. The attacker took the RSA **public** key, which is public by definition, used its bytes as an HMAC secret and set `alg` to `HS256`. The naive verifier read `alg` from the token, saw HS256, and computed an HMAC with "the key" it had, which was the same public key. The forgery verified. This exact bug was found in several JWT libraries in 2015. The fix is to bind each key to one algorithm and to check the header's `alg` against it.

**Key rotation** follows from the `kid` mechanism:

1. Generate a new key pair and add its public key to the JWKS, while the old key is still there.
2. Wait until verifiers have refreshed their cached JWKS (respect your cache TTL).
3. Start signing new tokens with the new key.
4. Once the longest-lived token signed with the old key has expired, remove the old key from the JWKS.

Verifiers should cache the JWKS, refresh it periodically, and refresh on demand when they see an unknown `kid`, with rate limiting so that tokens with random `kid` values cannot make them hammer the identity provider.

## Validating a JWT Properly

Most JWT vulnerabilities are not broken cryptography. They are validation steps done in the wrong order, done loosely or skipped.

### The Order of Checks

1. **Parse the structure.** Exactly three parts for a JWS (five for a JWE), each valid base64url, header valid JSON.
2. **Check the header against policy.** `alg` must be in your allowlist for this token type, and match the key. Reject `none`. Reject unknown `crit` parameters. Check `typ` if you use explicit typing.
3. **Select the key from trusted configuration.** Use `kid` to look up a key in a key set you fetched from a configured URL. Never fetch keys from URLs in the token (`jku`, `x5u`) and never trust an embedded `jwk`, unless they are checked against a strict allowlist.
4. **Verify the signature** over the exact signing input, using constant-time comparison for MACs.
5. **Only now parse and trust the claims.** Reject duplicate claim names.
6. **Validate time claims**: `exp` required and in the future, `nbf` if present, with a small leeway.
7. **Validate `iss`** by exact string match.
8. **Validate `aud`**: your service's identifier must be present.
9. **Validate everything else your use case needs**: `sub` present, required scopes, `azp`, `nonce` for ID tokens, token binding (`cnf`) for sender-constrained tokens.

Reading claims before step 4 is acceptable only for selecting the key, for example looking at `iss` to choose which issuer's JWKS to use in a multi-tenant system. Even then, check that the issuer is one you trust before you use it.

### A Validator in Plain Java

The next program implements those steps for HS256 tokens, including a tiny JSON parser that rejects duplicate member names (RFC 8725 recommends rejecting such tokens, because two parsers may pick different values). It then runs a set of good and bad tokens through it.

```java
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Base64;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

public class JwtValidatorDemo {

    static final class JwtException extends RuntimeException {
        JwtException(String message) { super(message); }
    }

    record ValidationPolicy(String issuer, String audience, Set<String> allowedAlgorithms,
                            String expectedType, Duration clockSkew) {}

    record VerifiedToken(Map<String, Object> header, Map<String, Object> claims) {}

    // Verifies HS256 tokens in the order that matters: structure, header, signature, claims.
    static final class HmacJwtVerifier {
        private final byte[] key;
        private final ValidationPolicy policy;
        private final Clock clock;

        HmacJwtVerifier(byte[] key, ValidationPolicy policy, Clock clock) {
            this.key = key.clone();
            this.policy = policy;
            this.clock = clock;
        }

        VerifiedToken verify(String token) {
            String[] parts = token.split("\\.", -1);
            if (parts.length != 3) {
                throw new JwtException("expected 3 parts, got " + parts.length);
            }

            Map<String, Object> header = jsonObject(Jwt.decode(parts[0]), "header");
            Object alg = header.get("alg");
            if (!(alg instanceof String name) || !policy.allowedAlgorithms().contains(name)) {
                throw new JwtException("algorithm " + alg + " is not allowed");
            }
            if (header.containsKey("crit")) {
                throw new JwtException("unsupported critical header parameters");
            }
            Object typ = header.get("typ");
            if (!(typ instanceof String t) || !t.equalsIgnoreCase(policy.expectedType())) {
                throw new JwtException("unexpected token type " + typ);
            }

            byte[] expected = Jwt.hmacSha256(key, parts[0] + "." + parts[1]);
            byte[] actual = Jwt.decodeBytes(parts[2]);
            if (!MessageDigest.isEqual(expected, actual)) {
                throw new JwtException("invalid signature");
            }

            // Only now, with the signature checked, do we trust anything in the payload.
            Map<String, Object> claims = jsonObject(Jwt.decode(parts[1]), "payload");
            Instant now = clock.instant();
            Duration skew = policy.clockSkew();

            Instant exp = numericDate(claims, "exp");
            if (exp == null) throw new JwtException("missing exp");
            if (!now.isBefore(exp.plus(skew))) throw new JwtException("token expired at " + exp);

            Instant nbf = numericDate(claims, "nbf");
            if (nbf != null && now.plus(skew).isBefore(nbf)) {
                throw new JwtException("token not valid before " + nbf);
            }
            if (!policy.issuer().equals(claims.get("iss"))) {
                throw new JwtException("unexpected issuer " + claims.get("iss"));
            }
            if (!audienceContains(claims.get("aud"), policy.audience())) {
                throw new JwtException("token is not intended for " + policy.audience());
            }
            if (!(claims.get("sub") instanceof String)) {
                throw new JwtException("missing sub");
            }
            return new VerifiedToken(header, claims);
        }

        private static Instant numericDate(Map<String, Object> claims, String name) {
            Object value = claims.get(name);
            if (value == null) return null;
            if (value instanceof Long seconds) return Instant.ofEpochSecond(seconds);
            if (value instanceof Double seconds) return Instant.ofEpochMilli((long) (seconds * 1000));
            throw new JwtException(name + " must be a NumericDate");
        }

        // "aud" may be a single string or an array of strings (RFC 7519, section 4.1.3).
        private static boolean audienceContains(Object aud, String expected) {
            if (aud instanceof String single) return single.equals(expected);
            if (aud instanceof List<?> many) return many.contains(expected);
            return false;
        }

        @SuppressWarnings("unchecked")
        private static Map<String, Object> jsonObject(String json, String what) {
            try {
                if (Json.parse(json) instanceof Map<?, ?> map) return (Map<String, Object>) map;
            } catch (IllegalArgumentException e) {
                throw new JwtException("malformed " + what + ": " + e.getMessage());
            }
            throw new JwtException(what + " is not a JSON object");
        }
    }

    // Encoding and HMAC helpers.
    static final class Jwt {
        private static final Base64.Encoder ENC = Base64.getUrlEncoder().withoutPadding();
        private static final Base64.Decoder DEC = Base64.getUrlDecoder();

        static String hs256(byte[] key, String headerJson, String payloadJson) {
            String input = encode(headerJson) + "." + encode(payloadJson);
            return input + "." + ENC.encodeToString(hmacSha256(key, input));
        }

        static byte[] hmacSha256(byte[] key, String input) {
            try {
                Mac mac = Mac.getInstance("HmacSHA256");
                mac.init(new SecretKeySpec(key, "HmacSHA256"));
                return mac.doFinal(input.getBytes(StandardCharsets.US_ASCII));
            } catch (Exception e) {
                throw new IllegalStateException(e);
            }
        }

        static String encode(String json) {
            return ENC.encodeToString(json.getBytes(StandardCharsets.UTF_8));
        }

        static String decode(String part) {
            return new String(decodeBytes(part), StandardCharsets.UTF_8);
        }

        static byte[] decodeBytes(String part) {
            try {
                return DEC.decode(part);
            } catch (IllegalArgumentException e) {
                throw new JwtException("invalid base64url");
            }
        }
    }

    // A deliberately small JSON parser: objects, arrays, strings, numbers, booleans and null.
    // It rejects duplicate member names, as RFC 8725 recommends for JWTs. Use a real library in production.
    static final class Json {
        private final String s;
        private int i;

        private Json(String s) { this.s = s; }

        static Object parse(String text) {
            Json p = new Json(text);
            Object value = p.value();
            p.skipWhitespace();
            if (p.i != p.s.length()) throw new IllegalArgumentException("trailing data");
            return value;
        }

        private Object value() {
            skipWhitespace();
            if (i >= s.length()) throw new IllegalArgumentException("unexpected end");
            return switch (s.charAt(i)) {
                case '{' -> object();
                case '[' -> array();
                case '"' -> string();
                case 't' -> literal("true", Boolean.TRUE);
                case 'f' -> literal("false", Boolean.FALSE);
                case 'n' -> literal("null", null);
                default -> number();
            };
        }

        private Map<String, Object> object() {
            Map<String, Object> map = new LinkedHashMap<>();
            i++; // '{'
            skipWhitespace();
            if (peek() == '}') { i++; return map; }
            while (true) {
                skipWhitespace();
                if (peek() != '"') throw new IllegalArgumentException("expected member name");
                String name = string();
                skipWhitespace();
                expect(':');
                if (map.containsKey(name)) throw new IllegalArgumentException("duplicate member " + name);
                map.put(name, value());
                skipWhitespace();
                if (peek() == ',') { i++; continue; }
                expect('}');
                return map;
            }
        }

        private List<Object> array() {
            List<Object> list = new ArrayList<>();
            i++; // '['
            skipWhitespace();
            if (peek() == ']') { i++; return list; }
            while (true) {
                list.add(value());
                skipWhitespace();
                if (peek() == ',') { i++; continue; }
                expect(']');
                return list;
            }
        }

        private String string() {
            expect('"');
            StringBuilder out = new StringBuilder();
            while (true) {
                if (i >= s.length()) throw new IllegalArgumentException("unterminated string");
                char c = s.charAt(i++);
                if (c == '"') return out.toString();
                if (c < 0x20) throw new IllegalArgumentException("control character in string");
                if (c != '\\') { out.append(c); continue; }
                if (i >= s.length()) throw new IllegalArgumentException("unterminated escape");
                char e = s.charAt(i++);
                switch (e) {
                    case '"', '\\', '/' -> out.append(e);
                    case 'b' -> out.append('\b');
                    case 'f' -> out.append('\f');
                    case 'n' -> out.append('\n');
                    case 'r' -> out.append('\r');
                    case 't' -> out.append('\t');
                    case 'u' -> {
                        if (i + 4 > s.length()) throw new IllegalArgumentException("bad unicode escape");
                        out.append((char) Integer.parseInt(s.substring(i, i + 4), 16));
                        i += 4;
                    }
                    default -> throw new IllegalArgumentException("bad escape \\" + e);
                }
            }
        }

        private Object number() {
            int start = i;
            while (i < s.length() && "+-0123456789.eE".indexOf(s.charAt(i)) >= 0) i++;
            String text = s.substring(start, i);
            if (text.isEmpty()) throw new IllegalArgumentException("unexpected character at " + start);
            try {
                return text.matches("-?\\d+") ? (Object) Long.parseLong(text) : (Object) Double.parseDouble(text);
            } catch (NumberFormatException ex) {
                throw new IllegalArgumentException("bad number " + text);
            }
        }

        private Object literal(String word, Object value) {
            if (!s.startsWith(word, i)) throw new IllegalArgumentException("unexpected token at " + i);
            i += word.length();
            return value;
        }

        private void skipWhitespace() {
            while (i < s.length() && Character.isWhitespace(s.charAt(i))) i++;
        }

        private char peek() {
            if (i >= s.length()) throw new IllegalArgumentException("unexpected end");
            return s.charAt(i);
        }

        private void expect(char c) {
            if (peek() != c) throw new IllegalArgumentException("expected '" + c + "' at " + i);
            i++;
        }
    }

    public static void main(String[] args) {
        byte[] key = "orders-demo-secret-0123456789-abcdef".getBytes(StandardCharsets.UTF_8);
        Instant issuedAt = Instant.parse("2026-12-24T10:00:00Z");
        long iat = issuedAt.getEpochSecond();
        long exp = iat + 900; // 15 minutes

        ValidationPolicy policy = new ValidationPolicy(
                "https://auth.shop.example", "orders-api", Set.of("HS256"), "at+jwt", Duration.ofSeconds(30));

        String header = """
                {"alg":"HS256","typ":"at+jwt"}""";
        String claims = """
                {"iss":"https://auth.shop.example","sub":"user-42","aud":"orders-api",\
                "scope":"orders:read","iat":%d,"exp":%d,"jti":"7f3c9a"}""".formatted(iat, exp);

        String valid = Jwt.hs256(key, header, claims);
        String[] parts = valid.split("\\.");

        Map<String, String> cases = new LinkedHashMap<>();
        cases.put("valid token", valid);
        cases.put("tampered scope", parts[0] + "." + Jwt.encode(claims.replace("orders:read", "orders:admin"))
                + "." + parts[2]);
        cases.put("alg none", Jwt.encode("""
                {"alg":"none","typ":"at+jwt"}""") + "." + parts[1] + ".");
        cases.put("wrong audience", Jwt.hs256(key, header, claims.replace("orders-api", "billing-api")));
        cases.put("attacker's key", Jwt.hs256("guessed-secret".getBytes(StandardCharsets.UTF_8), header, claims));
        cases.put("reset token as access", Jwt.hs256(key, """
                {"alg":"HS256","typ":"reset+jwt"}""", claims));
        cases.put("duplicate claim", Jwt.hs256(key, header,
                claims.replace("\"jti\"", "\"scope\":\"orders:admin\",\"jti\"")));
        cases.put("not a JWT", "abc.def");

        Clock duringLifetime = Clock.fixed(issuedAt.plusSeconds(60), ZoneOffset.UTC);
        HmacJwtVerifier verifier = new HmacJwtVerifier(key, policy, duringLifetime);
        cases.forEach((label, token) -> System.out.printf("%-22s -> %s%n", label, check(verifier, token)));

        // Clock skew: 10 seconds after exp is still inside the 30-second leeway, 2 minutes is not.
        Instant expiry = Instant.ofEpochSecond(exp);
        for (Duration late : List.of(Duration.ofSeconds(10), Duration.ofMinutes(2))) {
            HmacJwtVerifier later = new HmacJwtVerifier(key, policy, Clock.fixed(expiry.plus(late), ZoneOffset.UTC));
            System.out.printf("%-22s -> %s%n", "exp + " + late.toSeconds() + "s", check(later, valid));
        }
    }

    static String check(HmacJwtVerifier verifier, String token) {
        try {
            VerifiedToken t = verifier.verify(token);
            return "ACCEPTED sub=" + t.claims().get("sub") + " scope=" + t.claims().get("scope");
        } catch (JwtException e) {
            return "REJECTED " + e.getMessage();
        }
    }
}
```

Output:

```text
valid token            -> ACCEPTED sub=user-42 scope=orders:read
tampered scope         -> REJECTED invalid signature
alg none               -> REJECTED algorithm none is not allowed
wrong audience         -> REJECTED token is not intended for orders-api
attacker's key         -> REJECTED invalid signature
reset token as access  -> REJECTED unexpected token type reset+jwt
duplicate claim        -> REJECTED malformed payload: duplicate member scope
not a JWT              -> REJECTED expected 3 parts, got 2
exp + 10s              -> ACCEPTED sub=user-42 scope=orders:read
exp + 120s             -> REJECTED token expired at 2026-12-24T10:15:00Z
```

Each rejected case is a real attack or bug pattern:

- **Tampered scope**: changing any claim invalidates the signature.
- **`alg none`**: an unsigned token. RFC 7519 defines "unsecured JWTs" with `"alg":"none"`, and early libraries accepted them wherever a signed token was expected. The allowlist stops it.
- **Wrong audience**: a valid token, from the right issuer, meant for another API.
- **Attacker's key**: a token signed with a guessed secret.
- **Reset token as access token**: a token correctly signed by the same key, but of a different type. Without explicit typing (`typ`) or other mutually exclusive checks, a password reset token could be replayed as an API access token. RFC 8725 calls this cross-JWT confusion.
- **Duplicate claim**: `{"scope":"orders:read", ..., "scope":"orders:admin"}`. Some parsers take the first value, others the last. If a WAF or gateway reads one and the application the other, an attacker can smuggle privileges past checks.
- **Clock skew**: ten seconds after `exp` is still inside the 30-second leeway; two minutes is not.

## Encrypted JWTs (JWE)

A JWE keeps the claims confidential. The compact form has five parts:

```text
BASE64URL(header) . BASE64URL(encrypted key) . BASE64URL(iv) . BASE64URL(ciphertext) . BASE64URL(tag)
```

JWE uses two algorithms:

- **`alg`, key management**: how the content encryption key (CEK) reaches the recipient. `RSA-OAEP-256` encrypts a random CEK with the recipient's RSA public key. `ECDH-ES` derives it with elliptic-curve Diffie-Hellman. `A256KW` wraps it with a shared AES key. `dir` means the shared key *is* the CEK, so the encrypted key part is empty.
- **`enc`, content encryption**: an authenticated cipher such as `A256GCM` or `A128CBC-HS256`.

The header is used as **additional authenticated data**, so it cannot be changed without failing decryption. The program below implements compact JWE with `dir` and `A256GCM` using only `javax.crypto`.

```java
import javax.crypto.AEADBadTagException;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.Arrays;
import java.util.Base64;

public class JweDirectDemo {

    private static final Base64.Encoder ENC = Base64.getUrlEncoder().withoutPadding();
    private static final Base64.Decoder DEC = Base64.getUrlDecoder();
    private static final SecureRandom RANDOM = new SecureRandom();

    // Compact JWE with "alg":"dir" (a pre-shared key used directly) and "enc":"A256GCM".
    static String encrypt(SecretKey key, String plaintext) throws Exception {
        String header = ENC.encodeToString("""
                {"alg":"dir","enc":"A256GCM","cty":"JWT"}""".getBytes(StandardCharsets.UTF_8));
        byte[] iv = new byte[12];          // 96-bit IV, never reused with the same key
        RANDOM.nextBytes(iv);

        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.ENCRYPT_MODE, key, new GCMParameterSpec(128, iv));
        cipher.updateAAD(header.getBytes(StandardCharsets.US_ASCII)); // the header is authenticated too
        byte[] out = cipher.doFinal(plaintext.getBytes(StandardCharsets.UTF_8));

        byte[] ciphertext = Arrays.copyOfRange(out, 0, out.length - 16);
        byte[] tag = Arrays.copyOfRange(out, out.length - 16, out.length);
        // header . encrypted key (empty for "dir") . iv . ciphertext . tag
        return header + ".." + ENC.encodeToString(iv) + "." + ENC.encodeToString(ciphertext)
                + "." + ENC.encodeToString(tag);
    }

    static String decrypt(SecretKey key, String jwe) throws Exception {
        String[] p = jwe.split("\\.", -1);
        if (p.length != 5 || !p[1].isEmpty()) throw new IllegalArgumentException("not a dir JWE");
        byte[] ciphertext = DEC.decode(p[3]);
        byte[] tag = DEC.decode(p[4]);
        byte[] combined = Arrays.copyOf(ciphertext, ciphertext.length + tag.length);
        System.arraycopy(tag, 0, combined, ciphertext.length, tag.length);

        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.DECRYPT_MODE, key, new GCMParameterSpec(128, DEC.decode(p[2])));
        cipher.updateAAD(p[0].getBytes(StandardCharsets.US_ASCII));
        return new String(cipher.doFinal(combined), StandardCharsets.UTF_8);
    }

    public static void main(String[] args) throws Exception {
        KeyGenerator generator = KeyGenerator.getInstance("AES");
        generator.init(256);
        SecretKey key = generator.generateKey();

        // In practice the plaintext is usually a signed JWT (a "nested JWT"): sign, then encrypt.
        String inner = "eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ1c2VyLTQyIiwiaWJhbiI6IkRFODkzNzA0MDA0NDA1MzIwMTMwMDAifQ.c2ln";
        String jwe = encrypt(key, inner);

        String[] parts = jwe.split("\\.", -1);
        System.out.println("Parts: " + parts.length);
        System.out.println("Header: " + new String(DEC.decode(parts[0]), StandardCharsets.UTF_8));
        System.out.println("Encrypted key part is empty: " + parts[1].isEmpty());
        System.out.println("IV bytes: " + DEC.decode(parts[2]).length + ", tag bytes: " + DEC.decode(parts[4]).length);
        System.out.println("Decrypted equals original: " + decrypt(key, jwe).equals(inner));

        // Flip one character of the ciphertext: GCM's authentication tag catches it.
        char[] chars = parts[3].toCharArray();
        chars[0] = chars[0] == 'A' ? 'B' : 'A';
        String tampered = parts[0] + "." + parts[1] + "." + parts[2] + "." + new String(chars) + "." + parts[4];
        try {
            decrypt(key, tampered);
            System.out.println("Tampered token decrypted (should never happen)");
        } catch (AEADBadTagException e) {
            System.out.println("Tampered token rejected: " + e.getClass().getSimpleName());
        }
    }
}
```

Output:

```text
Parts: 5
Header: {"alg":"dir","enc":"A256GCM","cty":"JWT"}
Encrypted key part is empty: true
IV bytes: 12, tag bytes: 16
Decrypted equals original: true
Tampered token rejected: AEADBadTagException
```

### Sign, Then Encrypt: Nested JWTs

Encryption with a key the recipient shares, or with the recipient's public key, proves nothing about who *created* the token. Anyone with the recipient's public key can encrypt. When you need both confidentiality and authenticity, **sign first, then encrypt** the signed JWT, and set `"cty":"JWT"` in the outer header. The recipient decrypts, then verifies the inner signature. OpenID Connect uses exactly this for encrypted ID tokens.

### When to Use JWE

Use JWE when a token must pass through parties that should not read it: a browser or mobile app carrying a token whose claims include personal data, a token passed through a third-party system, or a token stored in logs you do not fully control. In many systems a simpler answer is to keep sensitive data out of the token entirely, and give clients an opaque reference instead (see the phantom token pattern below).

Avoid `RSA1_5` key management (vulnerable to padding oracle attacks), and avoid compressing (`"zip":"DEF"`) content that mixes secrets with attacker-controlled data, since compression lengths leak information.

## Use Cases

The rest of this article is about where JWTs earn their place. The use cases fall into four families:

- **Delegated authorisation and identity**: OAuth access tokens, OpenID Connect ID tokens, sessions, gateways.
- **Machine identity**: services, clients, CI jobs, Kubernetes pods and third-party platform APIs proving who they are.
- **Signed, self-contained instructions**: one-time links, signed URLs, real-time connection tickets, licences.
- **Signed data exchange**: security events, signed requests, proof-of-possession, verifiable credentials.

For each, the question to ask is the same: **does this use case benefit from claims that can be verified offline, and can it live with the fact that the token stays valid until it expires?**

### 1. OAuth 2.0 Access Tokens for APIs

**What it is.** In OAuth 2.0, a client (a web app, mobile app or service) obtains an **access token** from an authorization server and presents it to a resource server (an API) as `Authorization: Bearer <token>`. OAuth does not mandate a format. Many providers (Auth0, Okta, Microsoft Entra ID, Amazon Cognito, Keycloak) issue JWTs, and **RFC 9068** standardises the profile.

**How it works.**

```text
┌────────┐ 1. log in, consent ┌───────────────┐
│ Client │ ─────────────────► │ Authorization │  signs with its private key
│        │ ◄───────────────── │    server     │  publishes /.well-known/jwks.json
└────────┘ 2. access token    └───────┬───────┘
     │         (JWT, 5-15 min)        │ 4. JWKS fetched once, cached
     │ 3. GET /orders                 ▼
     │    Authorization: Bearer ┌───────────┐
     └─────────────────────────►│ Orders API│ verifies locally: signature, iss, aud, exp, scope
                                └───────────┘
```

An RFC 9068 access token has `"typ":"at+jwt"` in the header and these claims:

```json
{
  "iss": "https://auth.shop.example",
  "sub": "user-42",
  "aud": "https://api.shop.example/orders",
  "client_id": "shop-web",
  "scope": "orders:read orders:write",
  "iat": 1798106400,
  "exp": 1798107000,
  "jti": "0b8e6f1c-4c55-4b1e-9d6a-5a1f0d1c7a92",
  "auth_time": 1798106380,
  "acr": "urn:shop:mfa"
}
```

**Why a JWT fits.** The API validates the token with a cached public key: no call to the authorization server per request, which matters when an API handles thousands of requests per second or lives in a different region. The token says who the user is (`sub`), which application is acting (`client_id`), what it may do (`scope`), and how strongly the user authenticated (`acr`, `amr`).

**Watch out for.**

- **Lifetimes**: keep access tokens short (5 to 15 minutes is typical) and use refresh tokens for continuity.
- **Audience**: request audience-restricted tokens per API (the `resource` parameter of RFC 8707 or provider-specific `audience` parameters), and check `aud`.
- **Scopes are not permissions on data.** `orders:read` means the client may read orders on the user's behalf, not that user 42 may read order 1001 placed by user 7. Object-level authorisation still happens in the API (see Broken Access Control in *[OWASP Top 10 2025 Explained](/blog/owasp-top-10-explained)*).
- **Bearer means bearer.** Whoever holds the token can use it. For high-value APIs, use sender-constrained tokens (DPoP or mTLS, use case 13).

### 2. OpenID Connect ID Tokens and Single Sign-On

**What it is.** OpenID Connect (OIDC) adds authentication on top of OAuth 2.0. Along with the access token, the provider returns an **ID token**: a JWT that tells the *client application* who signed in. "Sign in with Google", "Sign in with Microsoft" and most enterprise SSO built on Okta, Entra ID or Keycloak work this way.

```json
{
  "iss": "https://accounts.google.com",
  "sub": "110169484474386276334",
  "aud": "1234987819200.apps.googleusercontent.com",
  "azp": "1234987819200.apps.googleusercontent.com",
  "nonce": "n-0S6_WzA2Mj",
  "iat": 1798106400,
  "exp": 1798110000,
  "auth_time": 1798106395,
  "email": "asha@example.com",
  "email_verified": true,
  "name": "Asha Rao"
}
```

**How it works.** The client redirects the user to the provider, which authenticates them and sends back an authorization code. The client exchanges the code (with PKCE) for tokens, then validates the ID token: signature against the provider's JWKS, `iss`, `aud` equal to its own client ID, `exp`, and `nonce` equal to the value it sent (which ties the token to this login attempt and prevents replay). Then it creates its own local session.

**Why a JWT fits.** Federation is the textbook JWT scenario: the issuer and the consumer belong to different organisations, and the consumer needs a signed, verifiable statement about the user that it can check with the provider's published keys.

**Watch out for.**

- **An ID token is not an access token.** Its audience is the client, not your API. Do not send ID tokens to APIs as bearer tokens; APIs should accept access tokens with their own audience.
- **Identify users by (`iss`, `sub`)**, not by `email`. Emails change and can be reassigned, and some providers let users set unverified emails. Accounts have been taken over by linking on email.
- **Validate `nonce`** and, for the hybrid and implicit flows, `at_hash` and `c_hash`.
- **SSO means many applications trust one login.** Logout across applications needs OIDC back-channel or front-channel logout, because each application has its own session.

### 3. Session Tokens for Web and Mobile Apps

**What it is.** Instead of a server-side session, the application issues a signed JWT on login and the client presents it on every request. This is the use case behind most "JWT vs sessions" debates.

**Why people do it.**

- **No session store.** Any instance can validate the token, which suits horizontally scaled or serverless back ends.
- **Mobile and native clients** handle bearer tokens in headers more naturally than cookies.
- **One token works across several services and domains**, where cookies are scoped to a domain.

**Why it is often the wrong choice.**

- **Revocation.** "Log out", "log out all devices", "this account was suspended" and "the password just changed" all require the token to stop working *now*. A self-contained JWT keeps working until `exp` unless you add server-side state, at which point you have a session store again.
- **Stale claims.** Roles embedded at login stay in the token after an admin revokes them.
- **Size.** A JWT is hundreds of bytes and grows with each claim; it travels on every request. A session ID is about 32 characters.
- **Browser storage.** JavaScript-readable storage exposes the token to XSS; cookies bring back CSRF concerns (see "Where to Store Tokens in the Browser").

**A reasonable middle ground.** For a traditional web application with one back end, a classic server-side session (Spring Session with Redis, for example) is simpler and safer. If you choose JWTs, use **short-lived access tokens** (minutes), **rotating refresh tokens** stored server-side (so logout is possible), and a small revocation check for the cases that must take effect immediately. The refresh token and revocation sections below show both.

### 4. Service-to-Service Authentication in Microservices

**What it is.** In a microservice system, a request passes through several services. Each one needs to know *who the end user is* and *which service is calling*.

**How it works.** Common patterns, often combined:

- **Propagate the user's access token** downstream, so each service validates the same token. Simple, but every service must be in the token's audience, which widens the blast radius of a leaked token.
- **Token exchange (RFC 8693).** A service exchanges the incoming token at the authorization server for a new one, with the downstream service as audience and narrower scopes. The new token can carry an `act` (actor) claim saying "service A, acting for user 42".
- **Internal tokens minted at the edge.** The gateway validates the external token, then mints a short-lived internal JWT, signed with an internal key, containing exactly the claims internal services need (user ID, tenant, roles). Internal services trust only the internal issuer.
- **Service identity tokens.** Each service gets its own identity, for example a Kubernetes projected service account token or a SPIFFE JWT-SVID (use case 8), and presents it to other services, often alongside mutual TLS.

**Why a JWT fits.** Services validate locally with cached keys, so authentication does not add a network hop per call. Claims such as tenant ID and roles travel with the request, which also helps with logging and tracing. I compared the wider trade-offs of splitting services in *[Microservices vs Monolithic Architecture](/blog/microservices-vs-monolithic-architecture)*.

**Watch out for.**

- **Do not trust headers set by "the gateway"** (`X-User-Id: 42`) unless the network guarantees only the gateway can reach the service. A signed internal JWT proves where the identity came from; a plain header does not.
- Check `aud` in every service, so a token minted for the reporting service cannot call the payments service.
- Keep internal tokens very short-lived (seconds to minutes); they are minted per request or per short burst.

### 5. API Gateways and the Phantom Token Pattern

**What it is.** An API gateway (Kong, Envoy, NGINX, AWS API Gateway, Apigee) validates tokens at the edge so back ends do not each have to. AWS API Gateway HTTP APIs, for example, have built-in JWT authorizers that check issuer, audience and signature, as mentioned in *[AWS Explained](/blog/aws-services-explained)*.

**The phantom token (or split token) pattern** combines opaque and JWT tokens:

```text
Browser/mobile ──opaque token──► Gateway ──introspect (cached)──► Authorization server
                                    │                              returns a JWT
                                    └──JWT──► internal APIs
```

External clients receive an **opaque** reference token that reveals nothing and can be revoked centrally. The gateway introspects it (RFC 7662, optionally with RFC 9701 JWT responses), caches the result briefly, and forwards a **JWT** to internal APIs.

**Why it fits.** Clients never see the claims (good for privacy and for keeping internal details internal), revocation is immediate at the gateway, and internal services still get self-contained, verifiable tokens.

**Watch out for.** The gateway becomes critical infrastructure: introspection caching determines how quickly revocation takes effect, and an outage there is an outage everywhere.

### 6. Client Authentication with Signed Assertions

**What it is.** Instead of sending a client secret, an application proves its identity by signing a short-lived JWT with its private key. Two standard flavours exist (RFC 7523):

- **`private_key_jwt` client authentication**: when calling the token endpoint, the client sends `client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer` and a `client_assertion` JWT with `iss` and `sub` set to its client ID, `aud` set to the authorization server, a short `exp` and a unique `jti`.
- **JWT bearer grant**: the JWT itself is exchanged for an access token, using `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer`.

**Real-world examples.**

- **Google service accounts** sign a JWT with the service account's private key and exchange it at Google's token endpoint for an access token; the assertion may be valid for at most one hour.
- **GitHub Apps** authenticate as the app with an RS256 JWT signed with the app's private key (`iss` is the app's client ID or app ID, and `exp` may be at most 10 minutes in the future), then exchange it for a short-lived installation access token.
- **Open banking and other high-security profiles** (FAPI) require `private_key_jwt` or mutual TLS instead of shared secrets.

```json
{
  "iss": "reporting-service",
  "sub": "reporting-service",
  "aud": "https://auth.shop.example/oauth2/token",
  "jti": "c5a1e3f0-91d2-4e4b-8f1c-2b7d9e6a4c10",
  "iat": 1798106400,
  "exp": 1798106460
}
```

**Why it fits.** The private key never leaves the client and is never sent over the wire. The authorization server stores only the public key (or fetches the client's JWKS), so a database leak there exposes nothing that can impersonate the client. Short `exp` and a `jti` replay cache make captured assertions useless.

### 7. Authenticating to Third-Party Platform APIs

Several platforms ask you to authenticate by signing JWTs with a key they issued to you:

- **Apple Push Notification service (APNs)** token-based authentication: an ES256 JWT with the key ID in `kid`, your Team ID as `iss` and the issue time in `iat`, signed with a `.p8` key from your Apple developer account. Apple expects you to reuse a token for a while and refresh it periodically (it rejects tokens older than an hour), rather than signing one per notification.
- **Sign in with Apple** requires the client secret sent to Apple's token endpoint to be an ES256 JWT you sign yourself.
- Many video, maps and messaging SDKs let your back end mint short-lived JWTs for a client device, scoping what that device may do, so the platform's long-term API key never ships inside a mobile app.

**Why it fits.** The platform only needs your public key, tokens expire on their own, and you can scope each token. Compared with a static API key, a leaked token is useful for minutes, not forever.

### 8. Workload Identity Federation: CI/CD, Kubernetes and SPIFFE

**What it is.** Workloads (CI jobs, pods, functions) prove their identity to cloud providers and other systems with short-lived JWTs issued by their platform, instead of long-lived credentials stored as secrets.

**GitHub Actions to AWS.** A workflow with `permissions: id-token: write` can request an OIDC token from GitHub's issuer, `https://token.actions.githubusercontent.com`. Its claims describe the job:

```json
{
  "iss": "https://token.actions.githubusercontent.com",
  "aud": "sts.amazonaws.com",
  "sub": "repo:shop-org/orders-service:ref:refs/heads/main",
  "repository": "shop-org/orders-service",
  "ref": "refs/heads/main",
  "workflow": "deploy",
  "exp": 1798106700
}
```

AWS STS `AssumeRoleWithWebIdentity` verifies it against GitHub's JWKS and checks the role's trust policy, for example "only `sub` equal to `repo:shop-org/orders-service:ref:refs/heads/main`". GCP Workload Identity Federation and Azure federated credentials work the same way. No AWS access keys live in the repository.

**Kubernetes service account tokens.** Pods receive projected service account tokens: JWTs signed by the API server, bound to the pod, with an audience and an expiry, rotated automatically by the kubelet. Since Kubernetes 1.24 the old long-lived, secret-based tokens are no longer created automatically. The API server publishes its issuer discovery document and JWKS, so external systems (AWS IAM Roles for Service Accounts, Vault, other clusters) can verify these tokens too. The basics are covered in *[Kubernetes Basics Explained](/blog/kubernetes-basics)*.

**SPIFFE JWT-SVIDs.** SPIFFE gives each workload an identity like `spiffe://shop.example/ns/payments/sa/api`. SPIRE issues it as an X.509 certificate (for mTLS) or a JWT-SVID (when TLS terminates in a proxy or the identity must cross an HTTP hop).

**Why a JWT fits.** The issuer is the platform that actually knows what the workload is. Claims describe it precisely (repository, branch, namespace, service account), trust policies match on them, and tokens expire within minutes.

**Watch out for.** Trust policies that are too broad. A condition on `repository` alone, without `ref` or environment, lets any branch or pull request workflow in that repository assume a production role. Match `sub` and `aud` exactly.

### 9. One-Time Action Links: Password Reset, Email Verification, Invitations and Magic Links

**What it is.** A link in an email that lets someone do one specific thing: reset a password, verify an email address, accept an invitation to a team, log in without a password. The link carries a token that says "user 42 may reset their password until 10:15".

**Why a JWT fits.** The claims (who, what action, until when) are self-contained, and you do not need a table of pending tokens.

**What makes it hard.** These tokens must be **single-use** and **purpose-bound**. A neat trick for password resets is to derive the signing key from the user's **current password hash**. Once the password changes, the key changes, and every reset link issued before stops verifying, without storing anything.

```java
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Duration;
import java.time.Instant;
import java.util.Base64;
import java.util.HashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class PasswordResetTokenDemo {

    private static final Base64.Encoder ENC = Base64.getUrlEncoder().withoutPadding();
    private static final Base64.Decoder DEC = Base64.getUrlDecoder();
    private static final byte[] SERVER_SECRET =
            "reset-demo-secret-please-use-a-vault-0001".getBytes(StandardCharsets.UTF_8);

    record User(String id, String email, String passwordHash) {}

    private final Map<String, User> users = new HashMap<>();

    // The signing key depends on the user's current password hash. Once the password changes,
    // every reset link issued before stops verifying: single use without a token table.
    private static byte[] keyFor(User user) {
        return hmac(SERVER_SECRET, "password-reset:" + user.id() + ":" + user.passwordHash());
    }

    String issueResetToken(String userId, Instant now) {
        User user = users.get(userId);
        String header = encode("""
                {"alg":"HS256","typ":"reset+jwt"}""");
        String payload = encode("""
                {"iss":"https://shop.example","sub":"%s","aud":"password-reset","iat":%d,"exp":%d}"""
                .formatted(user.id(), now.getEpochSecond(), now.plus(Duration.ofMinutes(15)).getEpochSecond()));
        String input = header + "." + payload;
        return input + "." + ENC.encodeToString(hmac(keyFor(user), input));
    }

    // The link looks like https://shop.example/reset?user=user-42&token=<jwt>
    String resetPassword(String userId, String token, String newPasswordHash, Instant now) {
        User user = users.get(userId);
        if (user == null) return "rejected: unknown user";
        String[] parts = token.split("\\.", -1);
        if (parts.length != 3) return "rejected: malformed";
        if (!decode(parts[0]).contains("\"typ\":\"reset+jwt\"")) return "rejected: wrong token type";

        byte[] expected = hmac(keyFor(user), parts[0] + "." + parts[1]);
        if (!MessageDigest.isEqual(expected, DEC.decode(parts[2]))) return "rejected: invalid or already used";

        String claims = decode(parts[1]);
        if (!userId.equals(claim(claims, "sub")) || !"password-reset".equals(claim(claims, "aud"))) {
            return "rejected: token is for another user or purpose";
        }
        if (!now.isBefore(Instant.ofEpochSecond(Long.parseLong(claim(claims, "exp"))))) return "rejected: expired";

        users.put(userId, new User(user.id(), user.email(), newPasswordHash));
        return "password changed";
    }

    public static void main(String[] args) {
        PasswordResetTokenDemo app = new PasswordResetTokenDemo();
        app.users.put("user-42", new User("user-42", "asha@example.com", "$argon2id$v=19$old-hash"));
        app.users.put("user-7", new User("user-7", "ravi@example.com", "$argon2id$v=19$ravi-hash"));
        Instant now = Instant.parse("2026-12-24T10:00:00Z");

        String token = app.issueResetToken("user-42", now);
        System.out.println("First use:            " + app.resetPassword("user-42", token, "$argon2id$v=19$new-hash", now.plusSeconds(120)));
        System.out.println("Second use:           " + app.resetPassword("user-42", token, "$argon2id$v=19$evil-hash", now.plusSeconds(180)));

        String late = app.issueResetToken("user-42", now);
        System.out.println("After 20 minutes:     " + app.resetPassword("user-42", late, "$argon2id$v=19$x", now.plusSeconds(1200)));
        System.out.println("Replayed for user-7:  " + app.resetPassword("user-7", late, "$argon2id$v=19$x", now.plusSeconds(60)));
    }

    // Reads a top-level string or number claim from a payload we signed ourselves. Use a JSON library in real code.
    private static String claim(String json, String name) {
        Matcher m = Pattern.compile("\"" + name + "\":\"?([^\",}]*)").matcher(json);
        return m.find() ? m.group(1) : null;
    }

    private static byte[] hmac(byte[] key, String input) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(key, "HmacSHA256"));
            return mac.doFinal(input.getBytes(StandardCharsets.UTF_8));
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    private static String encode(String s) { return ENC.encodeToString(s.getBytes(StandardCharsets.UTF_8)); }

    private static String decode(String s) { return new String(DEC.decode(s), StandardCharsets.UTF_8); }
}
```

Output:

```text
First use:            password changed
Second use:           rejected: invalid or already used
After 20 minutes:     rejected: expired
Replayed for user-7:  rejected: invalid or already used
```

**Watch out for.**

- **Purpose binding.** A dedicated `typ` (`reset+jwt`), a dedicated `aud`, and ideally a dedicated key, so an email verification token can never be used as a reset token or an access token.
- **Single use for actions that do not change the key.** Email verification and invitations do not change a password hash. Either store the `jti` once used (in a table with an expiry), or include a value that changes after use (an email-verified flag, an invitation status).
- **Short lifetimes**: 15 to 60 minutes for resets and magic links; days for invitations.
- **Tokens in URLs leak** into browser history, server and proxy logs, and the `Referer` header of any third-party resource on the landing page. Send `Referrer-Policy: no-referrer` on that page, exchange the token for a session immediately, and redirect to a clean URL.
- **Link scanners.** Corporate email security tools fetch links to scan them, which can consume a single-use token before the user clicks. Make the GET show a confirmation page and do the action on a POST.

Honestly, a random 256-bit token stored hashed in a table with an expiry is equally good here, and simpler to reason about. Choose the JWT version when avoiding the table matters, for example in a stateless function.

### 10. Signed URLs and Delegated Access to Resources

**What it is.** A URL that grants temporary access to one resource: a private video, an invoice PDF, a file upload slot. Cloud storage presigned URLs (S3, GCS, Azure SAS) use their own signature schemes, but a JWT is a common choice when you build the scheme yourself, for example for a media server, a CDN edge function or an internal file service.

```text
https://files.shop.example/invoices/inv-2026-1001.pdf?token=eyJhbGciOiJFUzI1NiIs...
```

```json
{
  "iss": "https://shop.example",
  "sub": "user-42",
  "aud": "files.shop.example",
  "resource": "/invoices/inv-2026-1001.pdf",
  "action": "read",
  "exp": 1798106700
}
```

**Why a JWT fits.** The file server or CDN edge does not need access to the main application's database or session store. It verifies the token with a public key and checks that `resource` matches the requested path and `action` matches the method.

**Watch out for.** Bind the token to the exact resource and action, keep `exp` short (minutes), and remember the URL leaks like any URL. For downloads that should not be shareable, combine with a session cookie.

### 11. Real-Time Connections: WebSockets, Server-Sent Events and Mercure

**What it is.** Browsers cannot set an `Authorization` header on a WebSocket handshake, and the `EventSource` API for server-sent events cannot set custom headers either. Applications need another way to authenticate the connection.

**Common approaches.**

- **Short-lived connection ticket.** The client calls a normal authenticated endpoint to get a JWT valid for 30 to 60 seconds with `aud` set to the real-time service, then connects with it as a query parameter. The real-time server verifies it once at connection time.
- **Cookies**, if the real-time service shares the main site's domain.
- **First-message authentication**: open the socket, send the token as the first message, and close the connection if it does not arrive quickly.

**Mercure**, a protocol for pushing updates to browsers, uses JWTs for this: publishers and subscribers present JWTs whose `mercure` claim lists the topics they may publish or subscribe to.

**Why a JWT fits.** The real-time server is often a separate process (Node, Go, a managed service) without access to the session store; a signed ticket lets it authorise connections and topic subscriptions on its own.

**Watch out for.** A long-lived connection outlives the token. Decide what happens at `exp`: re-authenticate over the socket, or close the connection and let the client reconnect with a new ticket. Keep query-string tokens very short-lived, since they end up in access logs.

### 12. Database Row-Level Security

**What it is.** Some platforms pass the verified JWT all the way into the database. **PostgREST** (and Supabase, which builds on it) verifies the token, switches to the database role named in its `role` claim, and exposes the claims to SQL, so PostgreSQL row-level security policies can use them:

```sql
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;

CREATE POLICY customers_see_own_orders ON orders
  FOR SELECT
  USING (customer_id = (current_setting('request.jwt.claims', true)::json ->> 'sub'));
```

Supabase wraps this in helpers such as `auth.uid()`.

**Why a JWT fits.** The database enforces authorisation itself, based on claims that cannot be forged, so a client can query it through an auto-generated API without a hand-written authorisation layer.

**Watch out for.** The policies are now your access control: missing RLS on a table exposes it. Tokens that grant a privileged role (Supabase's service-role key is one) must never reach a browser.

### 13. Proof-of-Possession and Signed Requests: DPoP and JAR

JWTs are also used as **signed messages** rather than as tokens that grant access.

**DPoP (RFC 9449)** makes access tokens sender-constrained. The client generates a key pair and, with every request, sends a **DPoP proof**: a fresh JWT with `"typ":"dpop+jwt"`, its public key in the `jwk` header, and claims for the HTTP method (`htm`), URL (`htu`), time (`iat`), a unique `jti`, and a hash of the access token (`ath`):

```json
{ "typ": "dpop+jwt", "alg": "ES256", "jwk": { "kty": "EC", "crv": "P-256", "x": "...", "y": "..." } }
.
{ "jti": "e1j3V_bKic8-LAEB", "htm": "POST", "htu": "https://api.shop.example/orders", "iat": 1798106400,
  "ath": "fUHyO2r2Z3DZ53EsNrWBb0xWXoaNy59IiKCAqksmQEo" }
```

The access token contains `"cnf": {"jkt": "<thumbprint of that public key>"}`. A stolen access token is useless without the private key, which can live in a non-extractable WebCrypto key or a mobile secure enclave. Note that here the embedded `jwk` header is legitimate, because what is verified is possession of that key, and the binding comes from the access token's `cnf` claim. Mutual TLS (RFC 8705) achieves the same binding at the TLS layer, using a certificate thumbprint in `cnf`.

**JWT-Secured Authorization Requests (JAR, RFC 9101)** put OAuth authorization request parameters into a signed (and optionally encrypted) JWT, so they cannot be tampered with in the browser. Pushed Authorization Requests (PAR, RFC 9126) are often used alongside. High-security profiles such as FAPI 2.0 build on these.

### 14. Security Event Tokens and Shared Signals

**What it is.** A **Security Event Token (SET, RFC 8417)** is a JWT that describes something that happened, rather than granting access: "this user's session was revoked", "this account was disabled", "this credential was compromised". Its `events` claim holds the event types and details. The OpenID **Shared Signals Framework**, with its CAEP (Continuous Access Evaluation Profile) and RISC (Risk Incident Sharing and Coordination) event types, defines how identity providers, SaaS applications and security tools exchange SETs.

```json
{
  "iss": "https://idp.shop.example",
  "jti": "3d0c3cf7-97a8-4b1c-9a4e-6f9e2b1d5c88",
  "iat": 1798106400,
  "aud": "https://crm.vendor.example",
  "events": {
    "https://schemas.openid.net/secevent/caep/event-type/session-revoked": {
      "subject": { "format": "email", "email": "asha@example.com" },
      "event_timestamp": 1798106395
    }
  }
}
```

**Why a JWT fits.** The receiver must trust that the event really came from the identity provider, possibly delivered through a queue or an HTTP push, and SETs reuse the same signing and key infrastructure as tokens. Shared Signals is also one answer to the revocation problem: when an IdP revokes a session, it tells the applications to drop theirs.

OpenID Connect **back-channel logout** uses a similar idea: the provider POSTs a signed **logout token** (a JWT with an `events` claim) to each application.

### 15. Verifiable Credentials and Selective Disclosure

**What it is.** A digital credential, such as a driving licence, a diploma or a proof of age, issued by an authority, held in the user's wallet and presented to verifiers who check the issuer's signature.

A plain signed JWT forces all-or-nothing disclosure: to prove you are over 18 you would reveal your full name, address and birth date. **SD-JWT (Selective Disclosure for JWTs, RFC 9901, November 2025)** solves this. The issuer signs a JWT containing salted **hashes** of each claim (in `_sd` arrays) and gives the holder the matching **disclosures** separately. The holder presents the JWT plus only the disclosures they choose, separated by `~`:

```text
<issuer-signed JWT>~<disclosure: given_name>~<disclosure: age_over_18>~<optional key binding JWT>
```

The verifier hashes each disclosure and checks it appears in the signed JWT. An optional **key binding JWT**, signed with a key the credential is bound to (via `cnf`), proves that the presenter is the holder and stops replay. SD-JWT-based verifiable credentials (SD-JWT VC) are one of the credential formats in the EU Digital Identity Wallet architecture, alongside ISO mdoc.

**Why a JWT fits.** The verifier needs to check a credential offline, possibly years after issuance, from an issuer it has no relationship with beyond trusting its public key. That is the original JWT promise.

### 16. Offline Licences, Entitlements and Other Signed Statements

**What it is.** Any statement that one party issues and others must verify without calling back:

- **Software licence keys**: a JWT signed by the vendor with `sub` = customer, `features`, `seats` and `exp`. The installed product verifies it with an embedded public key, even in air-gapped environments. Renewal means issuing a new token.
- **Feature entitlements and plan limits** passed from a billing service to other services.
- **Signed configuration or manifests** whose origin must be checked.
- **Caller ID.** STIR/SHAKEN, used by phone networks to fight spoofed caller ID, signs call information as a **PASSporT** (RFC 8225), which is a JWT carried in SIP.
- **ACME**, the protocol behind Let's Encrypt, signs every request to the certificate authority as a JWS with the account key.

**Why a JWT fits.** The verifier has a public key and nothing else, and the format is supported in every language.

**Watch out for.** Asymmetric keys only: an HMAC secret embedded in an application lets anyone who extracts it mint licences. And plan for key rotation and revocation, for example a signed list of revoked licence IDs shipped with updates.

### Use Cases at a Glance

| Use case | Typical issuer | Typical verifier | Algorithm | Lifetime | Key claims |
|---|---|---|---|---|---|
| OAuth access token | Authorization server | APIs | RS256, ES256, PS256 | 5-15 min | `iss`, `sub`, `aud`, `scope`, `client_id`, `exp` |
| OIDC ID token | Identity provider | Client application | RS256, ES256 | Minutes to 1 h | `iss`, `sub`, `aud`, `nonce`, `auth_time` |
| App session token | Your back end | Your back end | HS256 or asymmetric | Minutes + refresh | `sub`, `exp`, `jti`, version |
| Internal service token | Gateway or STS | Internal services | ES256, Ed25519 | Seconds to minutes | `sub`, `act`, `aud`, tenant |
| Client assertion | The client | Authorization server | RS256, ES256, PS256 | ≤ 1 min | `iss`=`sub`, `aud`, `jti` |
| Platform API auth (APNs, GitHub App) | You | The platform | ES256, RS256 | 10-60 min | `iss`, `iat`, `kid` |
| Workload identity | CI platform, Kubernetes, SPIRE | Cloud STS, services | RS256, ES256 | Minutes | `sub`, `aud`, workload attributes |
| One-time link | Your back end | Your back end | HS256 | 15-60 min | `sub`, `aud`/purpose, `exp`, `jti` |
| Signed URL | Your back end | File server, CDN | ES256, HS256 | Minutes | `resource`, `action`, `exp` |
| Real-time ticket | Your back end | WebSocket or SSE server | ES256, HS256 | 30-60 s | `sub`, `aud`, topics |
| DPoP proof | The client | Authorization and resource servers | ES256 | Single request | `htm`, `htu`, `iat`, `jti`, `ath` |
| Security event token | IdP or security tool | Applications | RS256, ES256 | n/a (an event) | `events`, `iss`, `jti` |
| SD-JWT credential | Authority | Any verifier | ES256 | Months to years | `_sd` digests, `cnf` |
| Licence key | Vendor | Installed software | ES256, Ed25519 | Subscription term | `sub`, features, `exp` |

## When Not to Use a JWT

A JWT is the wrong tool when:

- **You need instant revocation on every request** and have a single back end anyway. A session ID with a server-side session is simpler, smaller and revocable by design.
- **The data changes often.** Permissions, balances, feature flags and account status read from a token are as old as the token.
- **The data is sensitive** and the token passes through clients or logs. Use an opaque reference, or JWE.
- **The data is large.** Putting a user's full permission matrix or profile into a token makes every request heavier and can exceed header and cookie limits (browsers cap a cookie at about 4 KB, and many servers and proxies cap total header size at 8 to 16 KB).
- **You would store it in a database to look it up anyway.** Then you have built a session with extra steps; use a random token.
- **You need a general-purpose encrypted data container.** JWE works, but if nobody else needs to parse it, your platform's authenticated encryption API is simpler.

A useful test: if every service that receives the token would call a central service to double-check it, use opaque tokens with introspection instead.

## Token Lifetimes and Refresh Tokens

Since a JWT cannot easily be revoked, the main defence is a **short lifetime**. That conflicts with usability: nobody wants to log in every ten minutes. **Refresh tokens** resolve the conflict:

- The **access token** is a JWT that lives 5 to 15 minutes and is sent to APIs.
- The **refresh token** lives days or weeks, is sent only to the authorization server's token endpoint, and is exchanged for a new access token. Refresh tokens are usually **opaque** and stored server-side, because that is where revocation happens.

For public clients (browser apps, mobile apps) that cannot keep a secret, the OAuth 2.0 Security Best Current Practice (RFC 9700) asks that refresh tokens be either sender-constrained or **rotated**: every refresh returns a new refresh token and invalidates the old one. If an old refresh token is ever presented again, one of the two parties holding it is an attacker, so the server revokes the whole token family.

```java
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.time.Duration;
import java.time.Instant;
import java.util.Base64;
import java.util.HexFormat;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public class RefreshTokenRotationDemo {

    record RefreshRecord(String userId, String familyId, Instant expiresAt, boolean used) {}

    record TokenPair(String accessToken, String refreshToken) {}

    static final class RefreshTokenService {
        private final SecureRandom random = new SecureRandom();
        private final Map<String, RefreshRecord> byHash = new ConcurrentHashMap<>();
        private final Set<String> revokedFamilies = ConcurrentHashMap.newKeySet();

        TokenPair login(String userId, Instant now) {
            return issue(userId, UUID.randomUUID().toString(), now);
        }

        // Each refresh token works once. Presenting a used one means it was copied: revoke the whole family.
        synchronized TokenPair refresh(String presented, Instant now) {
            String hash = sha256(presented);
            RefreshRecord record = byHash.get(hash);
            if (record == null) throw new SecurityException("unknown refresh token");
            if (revokedFamilies.contains(record.familyId())) throw new SecurityException("session revoked");
            if (record.used()) {
                revokedFamilies.add(record.familyId());
                throw new SecurityException("refresh token reuse detected, session revoked");
            }
            if (!now.isBefore(record.expiresAt())) throw new SecurityException("refresh token expired");

            byHash.put(hash, new RefreshRecord(record.userId(), record.familyId(), record.expiresAt(), true));
            return issue(record.userId(), record.familyId(), now);
        }

        private TokenPair issue(String userId, String familyId, Instant now) {
            byte[] bytes = new byte[32];
            random.nextBytes(bytes);
            String refreshToken = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
            // Store only a hash, so a database leak does not hand out live refresh tokens.
            byHash.put(sha256(refreshToken), new RefreshRecord(userId, familyId, now.plus(Duration.ofDays(14)), false));
            String accessToken = "<signed JWT for " + userId + ", exp in 10 minutes>";
            return new TokenPair(accessToken, refreshToken);
        }

        private static String sha256(String value) {
            try {
                byte[] digest = MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.US_ASCII));
                return HexFormat.of().formatHex(digest);
            } catch (Exception e) {
                throw new IllegalStateException(e);
            }
        }
    }

    public static void main(String[] args) {
        RefreshTokenService service = new RefreshTokenService();
        Instant now = Instant.parse("2026-12-24T10:00:00Z");

        TokenPair first = service.login("user-42", now);
        TokenPair second = service.refresh(first.refreshToken(), now.plusSeconds(600));
        System.out.println("Legitimate refresh: " + second.accessToken());

        attempt("Attacker replays the stolen first token", () -> service.refresh(first.refreshToken(), now.plusSeconds(700)));
        attempt("Legitimate client uses its current token", () -> service.refresh(second.refreshToken(), now.plusSeconds(1200)));
    }

    static void attempt(String label, Runnable action) {
        try {
            action.run();
            System.out.println(label + ": succeeded");
        } catch (SecurityException e) {
            System.out.println(label + ": " + e.getMessage());
        }
    }
}
```

Output:

```text
Legitimate refresh: <signed JWT for user-42, exp in 10 minutes>
Attacker replays the stolen first token: refresh token reuse detected, session revoked
Legitimate client uses its current token: session revoked
```

The legitimate client is logged out too. That is intended: the server cannot tell which party is the attacker, so it ends the session and forces a fresh login. In production, allow a grace period of a few seconds for a client that retries a refresh after a network failure, store records with an expiry, and enforce an absolute session lifetime so a session cannot be refreshed forever.

## Revocation and Logout

"Logout" with self-contained tokens means deciding which of these you need:

| Strategy | How it works | Takes effect | Cost |
|---|---|---|---|
| Short `exp` only | Do nothing; wait for expiry | Up to the token lifetime | None |
| Revoke the refresh token | Delete it server-side | At the next refresh (minutes) | Refresh tokens stored server-side |
| `jti` denylist | Store revoked token IDs until their `exp` | Immediately | A fast lookup per request (Redis, in-memory with pub/sub) |
| Token version per user | Embed `ver`; bump the user's version to revoke all their tokens | Immediately | A lookup per request, cacheable |
| Introspection | Ask the authorization server on each request (with a short cache) | Within the cache TTL | A network call per request or per TTL |
| Push events (CAEP, back-channel logout) | The IdP tells services to drop sessions | Seconds | Event infrastructure |
| Rotate the signing key | Remove the key from the JWKS | After caches refresh | Everyone is logged out; emergencies only |

A denylist sounds like it defeats the purpose of JWTs, but its size is bounded: it holds only *revoked* tokens that have *not yet expired*, which with 10-minute tokens is tiny. It fits comfortably in Redis with a TTL per entry, a pattern from *[Caching Explained](/blog/caching-types-and-techniques)*.

```java
import java.time.Instant;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

public class RevocationDemo {

    // The claims a resource server has already verified (signature, exp, iss, aud).
    record AccessClaims(String sub, String jti, int ver, Instant exp) {}

    static final class RevocationChecker {
        // jti -> original expiry. In production: Redis SET revoked:<jti> 1 EX <seconds until exp>.
        private final Map<String, Instant> revokedJtis = new ConcurrentHashMap<>();
        // sub -> current token version. Bumping it invalidates every token issued before.
        private final Map<String, Integer> tokenVersions = new ConcurrentHashMap<>();

        void revoke(AccessClaims token) {
            revokedJtis.put(token.jti(), token.exp());
        }

        void logOutEverywhere(String sub) {
            tokenVersions.merge(sub, 1, Integer::sum);
        }

        int currentVersion(String sub) {
            return tokenVersions.getOrDefault(sub, 0);
        }

        boolean isActive(AccessClaims token) {
            return !revokedJtis.containsKey(token.jti()) && token.ver() >= currentVersion(token.sub());
        }

        // Entries only need to live as long as the token would have: after exp, the exp check rejects it anyway.
        int purgeExpired(Instant now) {
            int before = revokedJtis.size();
            revokedJtis.values().removeIf(exp -> !now.isBefore(exp));
            return before - revokedJtis.size();
        }
    }

    public static void main(String[] args) {
        RevocationChecker checker = new RevocationChecker();
        Instant now = Instant.parse("2026-12-24T10:00:00Z");
        Instant exp = now.plusSeconds(600);

        AccessClaims laptop = new AccessClaims("user-42", "jti-laptop", checker.currentVersion("user-42"), exp);
        AccessClaims phone = new AccessClaims("user-42", "jti-phone", checker.currentVersion("user-42"), exp);

        checker.revoke(laptop); // "log out" on the laptop only
        System.out.println("After laptop logout:     laptop=" + checker.isActive(laptop) + " phone=" + checker.isActive(phone));

        checker.logOutEverywhere("user-42"); // password change or "sign out of all devices"
        System.out.println("After logout everywhere: laptop=" + checker.isActive(laptop) + " phone=" + checker.isActive(phone));

        AccessClaims fresh = new AccessClaims("user-42", "jti-new", checker.currentVersion("user-42"), exp.plusSeconds(600));
        System.out.println("Token issued afterwards: " + checker.isActive(fresh));

        System.out.println("Purged denylist entries at exp: " + checker.purgeExpired(exp));
    }
}
```

Output:

```text
After laptop logout:     laptop=false phone=true
After logout everywhere: laptop=false phone=false
Token issued afterwards: true
Purged denylist entries at exp: 1
```

The denylist handles "log out this device"; the token version handles "log out everywhere", "password changed" and "account suspended". Both lookups are cheap, and both can be skipped for low-risk read endpoints if you accept the lifetime window there.

## Where to Store Tokens in the Browser

There is no perfect option, only trade-offs:

| Storage | XSS can steal it? | CSRF risk? | Survives reload? | Notes |
|---|---|---|---|---|
| `localStorage` / `sessionStorage` | Yes | No | Yes / per tab | Any injected script can read and exfiltrate the token |
| JavaScript memory | Harder (not persistent) | No | No | Needs a silent refresh on reload; XSS can still use it while the page is open |
| `HttpOnly`, `Secure`, `SameSite` cookie | Cannot read it (but can make requests with it while on the page) | Mitigated by `SameSite` and CSRF tokens | Yes | Size limit about 4 KB; tied to a domain |
| Back end for front end (BFF) | No tokens in the browser at all | Mitigated as above | Yes | A server-side component holds the tokens; the browser gets a session cookie |

The current IETF guidance for browser-based OAuth applications favours the **BFF pattern** for applications with sensitive data: a thin server-side component (often part of the app's own back end) runs the OAuth flow as a confidential client, keeps access and refresh tokens server-side, and gives the browser only an `HttpOnly` session cookie. The browser calls the BFF, which attaches the access token when proxying to APIs.

If tokens must live in the browser, keep the access token in memory, keep it short-lived, use refresh token rotation (or DPoP with a non-extractable key), and invest in XSS prevention with a strict Content Security Policy. Remember that XSS defeats every storage option in some way; it just changes what the attacker can do.

## A Production Resource Server in Spring Boot

Spring Security's OAuth 2.0 resource server support does everything the hand-written validator did, using the Nimbus JOSE + JWT library underneath. The configuration below compiles against Spring Boot 4.0 (Spring Security 7); the same API exists in Spring Boot 3.x.

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-oauth2-resource-server</artifactId>
</dependency>
```

```yaml
# application.yml
auth:
  issuer: https://auth.shop.example
  jwk-set-uri: https://auth.shop.example/.well-known/jwks.json
```

```java
package com.shop.orders;

import com.nimbusds.jose.JOSEObjectType;
import com.nimbusds.jose.proc.DefaultJOSEObjectTypeVerifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.oauth2.core.DelegatingOAuth2TokenValidator;
import org.springframework.security.oauth2.core.OAuth2TokenValidator;
import org.springframework.security.oauth2.jose.jws.SignatureAlgorithm;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtClaimNames;
import org.springframework.security.oauth2.jwt.JwtClaimValidator;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtValidators;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.web.SecurityFilterChain;

import java.util.List;

@Configuration
public class SecurityConfig {

    @Bean
    SecurityFilterChain api(HttpSecurity http) throws Exception {
        http
            .authorizeHttpRequests(auth -> auth
                .requestMatchers(HttpMethod.GET, "/orders/**").hasAuthority("SCOPE_orders:read")
                .requestMatchers(HttpMethod.POST, "/orders/**").hasAuthority("SCOPE_orders:write")
                .anyRequest().authenticated())
            .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .csrf(csrf -> csrf.disable()) // bearer tokens in the Authorization header, no cookies
            .oauth2ResourceServer(oauth -> oauth.jwt(jwt -> {}));
        return http.build();
    }

    @Bean
    JwtDecoder jwtDecoder(@Value("${auth.issuer}") String issuer,
                          @Value("${auth.jwk-set-uri}") String jwkSetUri) {
        NimbusJwtDecoder decoder = NimbusJwtDecoder.withJwkSetUri(jwkSetUri)
                .jwsAlgorithm(SignatureAlgorithm.ES256)                       // algorithm allowlist
                .jwtProcessorCustomizer(processor -> processor.setJWSTypeVerifier(
                        new DefaultJOSEObjectTypeVerifier<>(new JOSEObjectType("at+jwt"))))
                .build();

        OAuth2TokenValidator<Jwt> audience = new JwtClaimValidator<List<String>>(
                JwtClaimNames.AUD, aud -> aud != null && aud.contains("orders-api"));

        // createDefaultWithIssuer checks exp and nbf (60 s default skew) and iss.
        decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(
                JwtValidators.createDefaultWithIssuer(issuer), audience));
        return decoder;
    }
}
```

Using the claims in a controller:

```java
package com.shop.orders;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
public class OrderController {

    record OrderSummary(String orderId, String status) {}

    @GetMapping("/orders/mine")
    List<OrderSummary> myOrders(@AuthenticationPrincipal Jwt jwt) {
        String customerId = jwt.getSubject(); // from the verified token, never from a request parameter
        return List.of(new OrderSummary("ord-1001", "SHIPPED " + customerId));
    }
}
```

What each piece does:

- **`jwsAlgorithm(SignatureAlgorithm.ES256)`** is the algorithm allowlist. The default is RS256 only; set it to what your issuer actually uses.
- **`setJWSTypeVerifier`** enforces `typ: at+jwt`, so ID tokens and other JWTs from the same issuer are rejected.
- **`JwtValidators.createDefaultWithIssuer`** validates `exp` and `nbf` (with a default 60-second clock skew) and `iss`. **Audience is not checked by default** unless you add a validator, as above (recent Spring Boot versions also offer an `audiences` property).
- The JWKS is fetched lazily and cached, and an unknown `kid` triggers a refresh.
- **Scopes become authorities** with a `SCOPE_` prefix by default. To map a `roles` claim instead, configure a `JwtAuthenticationConverter` with a `JwtGrantedAuthoritiesConverter` whose claim name is `roles`.
- **CSRF protection is disabled** because the API reads tokens only from the `Authorization` header. If you put tokens in cookies, keep CSRF protection on.

If you only have an issuer URL, `spring.security.oauth2.resourceserver.jwt.issuer-uri` lets Spring Boot discover the JWKS through OpenID Connect discovery and validate `iss` automatically.

## Verifying and Issuing JWTs in Node.js

In Node.js, the `jose` library (no dependencies, works in Node, Deno, Bun, browsers and edge runtimes) is a solid choice. This example signs an RFC 9068-style access token and verifies it with an explicit issuer, audience, algorithm allowlist and type, tested with `jose` 6.3.1 on Node 20:

```javascript
import { SignJWT, jwtVerify, generateKeyPair, exportJWK, createLocalJWKSet } from 'jose';

// Auth server side: an ES256 key pair, its public half published as a JWKS.
const { publicKey, privateKey } = await generateKeyPair('ES256');
const jwks = { keys: [{ ...(await exportJWK(publicKey)), kid: 'ec-2026-12', alg: 'ES256', use: 'sig' }] };

const token = await new SignJWT({ scope: 'orders:read' })
  .setProtectedHeader({ alg: 'ES256', typ: 'at+jwt', kid: 'ec-2026-12' })
  .setIssuer('https://auth.shop.example')
  .setSubject('user-42')
  .setAudience('orders-api')
  .setIssuedAt()
  .setExpirationTime('10m')
  .setJti(crypto.randomUUID())
  .sign(privateKey);

// API side. In production: createRemoteJWKSet(new URL('https://auth.shop.example/.well-known/jwks.json'))
const keySet = createLocalJWKSet(jwks);

async function authenticate(token, audience) {
  try {
    const { payload } = await jwtVerify(token, keySet, {
      issuer: 'https://auth.shop.example',
      audience,
      algorithms: ['ES256'],
      typ: 'at+jwt',
      clockTolerance: 30,
    });
    return `ACCEPTED sub=${payload.sub} scope=${payload.scope}`;
  } catch (err) {
    return `REJECTED ${err.code}`;
  }
}

console.log('orders-api: ', await authenticate(token, 'orders-api'));
console.log('billing-api:', await authenticate(token, 'billing-api'));
```

Output:

```text
orders-api:  ACCEPTED sub=user-42 scope=orders:read
billing-api: REJECTED ERR_JWT_CLAIM_VALIDATION_FAILED
```

`createRemoteJWKSet` caches the key set, refreshes it on an unknown `kid`, and applies a cooldown between fetches. Whatever library you choose, check that you pass the `algorithms`, `issuer` and `audience` options explicitly: some libraries validate them only when asked.

## Security Pitfalls and Their Fixes

Most of these come from RFC 8725 (*JSON Web Token Best Current Practices*), which the IETF is updating as "RFC 8725bis" to cover attacks discovered since 2020. Each pitfall has the mistake and the fix next to it.

### Decoding Instead of Verifying

**Mistake:** calling a `decode()` function, which only base64-decodes, and trusting the result. In Node's `jsonwebtoken`, `jwt.decode()` does no verification; `jwt.verify()` does. The same split exists in most libraries.

**Fix:** never make security decisions on decoded but unverified claims. Grep your code base for `decode(` near tokens.

### Accepting `alg: none`

**Mistake:** a verifier that honours the header's `"alg":"none"` and skips the signature.

**Fix:** an explicit allowlist of algorithms per token type. No production verifier should ever accept `none`.

### Algorithm Confusion (RS256 to HS256)

**Mistake:** a verifier that picks the algorithm from the header and uses the "key" it has with whatever algorithm the header names. An attacker signs an HS256 token using the public RSA key as the HMAC secret, as the asymmetric demo above showed.

**Fix:** bind each key to one algorithm, as JWKS `alg` entries and typed key objects do, and reject tokens whose `alg` does not match.

### Weak HMAC Secrets

**Mistake:** `secret`, `changeme`, the application name, or a short password as the HS256 key. Anyone with one token can run an offline brute-force or dictionary attack: hashcat supports JWTs directly (mode 16500), and every guess can be checked without contacting your server.

**Fix:** at least 256 bits of randomness (`openssl rand -base64 32`), stored in a secrets manager, rotated like any credential. Better, use asymmetric keys if more than one service verifies.

### Not Checking `aud`, `iss` or `exp`

**Mistake:** verifying the signature and nothing else. A valid token from the right key, but for another API, another tenant or from last year, is accepted.

**Fix:** require `exp`, check `iss` exactly, check `aud` contains your service, check `nbf` if present. In multi-tenant systems, also check that the tenant in the token matches the tenant of the requested resource.

### Trusting `kid`, `jku`, `x5u` and Embedded `jwk`

**Mistakes:**

- `kid` used in a file path (`keys/<kid>.pem`) or a SQL query enables path traversal or injection. A `kid` of `../../dev/null` has been used to make a server verify HMAC tokens against an empty key.
- `jku` or `x5u` followed blindly lets the attacker host their own JWKS, and turns your verifier into an SSRF tool for reaching internal URLs.
- An embedded `jwk` header trusted as the verification key lets the attacker sign with their own key. This was CVE-2018-0114 in `node-jose`.

**Fix:** treat every header parameter as attacker input. Look `kid` up in an in-memory map of keys from a configured JWKS URL. Ignore `jku`, `x5u` and `jwk`, or check them against a strict allowlist.

### Cross-JWT Confusion

**Mistake:** the same issuer and key sign several kinds of tokens (access tokens, ID tokens, reset tokens), and a verifier for one kind accepts another.

**Fix:** explicit typing (`typ: at+jwt`, `typ: reset+jwt`), distinct audiences, and ideally distinct keys per token type.

### Sensitive Data in the Payload

**Mistake:** emails, phone numbers, internal IDs that reveal business volumes, or worse, put into a signed JWT that is stored in browser storage and logged by proxies.

**Fix:** minimal claims, usually just identifiers. Fetch the rest from an API, or use JWE when claims must be confidential.

### Tokens in URLs and Logs

**Mistake:** access tokens in query strings, which end up in access logs, browser history, analytics tools and `Referer` headers; or logging the full `Authorization` header.

**Fix:** send tokens in the `Authorization` header. Where a URL token is unavoidable (WebSocket tickets, email links), make it very short-lived and single-purpose, and redact tokens in logs.

### Long-Lived Bearer Tokens

**Mistake:** access tokens that live for days or never expire, because refresh was hard to implement.

**Fix:** minutes-long access tokens, rotating refresh tokens, and sender-constrained tokens (DPoP or mTLS) where theft is a real risk.

### Library and Platform Bugs

The format is simple, but implementations have had serious bugs. One example: **CVE-2022-21449** ("psychic signatures") in Java 15 to 18, where the ECDSA implementation accepted a signature with `r = s = 0` as valid for *any* message and key, so every ES256 token could be forged. It was fixed in the April 2022 Critical Patch Update. In JWE, invalid curve attacks on `ECDH-ES` (reported in 2017) let attackers recover private keys from libraries that did not check that received public keys were on the curve.

**Fix:** use a maintained library, keep it and the runtime patched, and test your verifier with tools such as `jwt_tool` that try known attacks.

### Validation Checklist

- [ ] Algorithm allowlist; `none` rejected; `alg` must match the key.
- [ ] Keys from a configured JWKS URL, selected by `kid`, cached with refresh and rate limiting.
- [ ] Signature verified before any claim is trusted.
- [ ] `exp` required; `nbf` honoured; leeway of 60 seconds or less.
- [ ] `iss` exact match; `aud` contains this service.
- [ ] `typ` checked where several token types share an issuer.
- [ ] Duplicate claims rejected; size limits on tokens.
- [ ] Users identified by (`iss`, `sub`).
- [ ] Revocation strategy defined for logout, password change and account suspension.
- [ ] No sensitive data in signed payloads; tokens redacted in logs.

## JWT Compared with the Alternatives

| Option | Self-contained? | Revocation | Readable by client? | Strengths | Weaknesses |
|---|---|---|---|---|---|
| Session ID + server session | No | Immediate | No | Simple, small, revocable | Needs a shared session store |
| Opaque token + introspection | No | Immediate (or cache TTL) | No | Revocable, private | Network call per request (or cache) |
| JWT (JWS) | Yes | Needs extra state | Yes | Offline verification, standard, everywhere | Revocation, size, many footguns |
| JWE | Yes | Needs extra state | No | Confidential claims | More complex, larger |
| PASETO | Yes | Needs extra state | `public`: yes, `local`: no | Versioned protocols with no algorithm choice in the token, fewer footguns | Less ecosystem support, not used by OAuth/OIDC |
| Macaroons, Biscuit | Yes | Needs extra state | Varies | Holders can attenuate (narrow) a token without the issuer; Biscuit adds a Datalog policy language | Niche, fewer libraries |
| SAML assertion | Yes | Needs extra state | Yes | Mature enterprise federation | XML, verbose, complex to implement safely |

**PASETO** (Platform-Agnostic Security Tokens) deserves a mention because it was designed as a response to JWT's footguns: each version (`v4.public`, `v4.local` ...) fixes the algorithms, so there is no `alg` header to abuse. It is a good choice for tokens you issue and consume yourself. For anything that must interoperate with OAuth, OpenID Connect, cloud providers or identity platforms, JWT is the standard.

## Decision Guide

| Situation | Recommendation |
|---|---|
| Traditional web app, one back end | Server-side session with an `HttpOnly` cookie. No JWT needed |
| SPA or mobile app calling your APIs, with an identity provider | OAuth 2.0 + OIDC; short-lived JWT access tokens; rotating refresh tokens; BFF for sensitive web apps |
| "Sign in with X" or enterprise SSO | OIDC ID token, validated and then exchanged for your own session |
| Many microservices need the caller's identity | JWT access tokens with per-service audiences, or token exchange, or internal tokens minted at the gateway |
| External clients must not see claims, revocation must be immediate | Opaque tokens externally, JWTs internally (phantom token) |
| A service or client authenticating to a token endpoint | `private_key_jwt` or mTLS instead of client secrets |
| CI/CD or pods accessing cloud APIs | Workload identity federation with platform-issued OIDC tokens |
| Email links for reset, verification or invitations | Purpose-bound, short-lived HS256 JWT with single-use protection, or a random token in a table |
| Temporary access to a file or stream | Signed URL with a resource-bound, short-lived token |
| Stolen tokens are a serious risk | Sender-constrained tokens: DPoP or mTLS |
| Credentials verified offline with selective disclosure | SD-JWT |
| Tokens only your own service issues and reads, no interoperability needed | Consider PASETO or opaque tokens |

## Conclusion

A JWT is a small idea: a JSON claims set, encoded in base64url and protected by a signature or encryption described in its header. Its value comes from one property, **verification without a round trip**: any party with the right key can check who issued the claims and that nobody changed them. That property is exactly what federated login, OAuth access tokens, workload identity, signed requests, security events and verifiable credentials need, which is why JWTs underpin so much of modern identity infrastructure.

The same property is also the source of the trade-offs. A self-contained token cannot simply be deleted, so revocation needs short lifetimes, refresh token rotation and, where it matters, a small amount of server state. Readable claims mean the payload is no place for secrets. And a format flexible enough to name its own algorithm needs verifiers that refuse to let the token make security decisions: allowlisted algorithms bound to keys, keys from trusted configuration, and strict checks of `exp`, `iss`, `aud` and `typ`.

Use JWTs where offline verification across boundaries is the point, keep them short-lived and minimal, validate them with a maintained library configured explicitly, and reach for plain sessions or opaque tokens when a single back end can simply look the answer up.

## Sources

- RFC 7519, [JSON Web Token (JWT)](https://www.rfc-editor.org/rfc/rfc7519)
- RFC 7515, [JSON Web Signature (JWS)](https://www.rfc-editor.org/rfc/rfc7515)
- RFC 7516, [JSON Web Encryption (JWE)](https://www.rfc-editor.org/rfc/rfc7516)
- RFC 7517, [JSON Web Key (JWK)](https://www.rfc-editor.org/rfc/rfc7517)
- RFC 7518, [JSON Web Algorithms (JWA)](https://www.rfc-editor.org/rfc/rfc7518)
- RFC 8037, [CFRG Elliptic Curve Diffie-Hellman (ECDH) and Signatures in JOSE](https://www.rfc-editor.org/rfc/rfc8037)
- RFC 9864, [Fully-Specified Algorithms for JOSE and COSE](https://www.rfc-editor.org/rfc/rfc9864.html)
- RFC 8725, [JSON Web Token Best Current Practices](https://www.rfc-editor.org/rfc/rfc8725)
- IETF draft, [JSON Web Token Best Current Practices (RFC 8725bis)](https://datatracker.ietf.org/doc/draft-ietf-oauth-rfc8725bis/)
- RFC 9068, [JWT Profile for OAuth 2.0 Access Tokens](https://www.rfc-editor.org/rfc/rfc9068)
- RFC 9700, [Best Current Practice for OAuth 2.0 Security](https://www.rfc-editor.org/rfc/rfc9700)
- RFC 7523, [JWT Profile for OAuth 2.0 Client Authentication and Authorization Grants](https://www.rfc-editor.org/rfc/rfc7523)
- RFC 7662, [OAuth 2.0 Token Introspection](https://www.rfc-editor.org/rfc/rfc7662)
- RFC 8693, [OAuth 2.0 Token Exchange](https://www.rfc-editor.org/rfc/rfc8693)
- RFC 9449, [OAuth 2.0 Demonstrating Proof of Possession (DPoP)](https://www.rfc-editor.org/rfc/rfc9449)
- RFC 8705, [OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens](https://www.rfc-editor.org/rfc/rfc8705)
- RFC 9101, [JWT-Secured Authorization Request (JAR)](https://www.rfc-editor.org/rfc/rfc9101)
- RFC 8417, [Security Event Token (SET)](https://www.rfc-editor.org/rfc/rfc8417)
- RFC 9901, [Selective Disclosure for JSON Web Tokens (SD-JWT)](https://www.rfc-editor.org/rfc/rfc9901)
- RFC 8225, [PASSporT: Personal Assertion Token](https://www.rfc-editor.org/rfc/rfc8225)
- OpenID Foundation, [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html)
- GitHub Docs, [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect)
- Kubernetes documentation, [Service Accounts](https://kubernetes.io/docs/concepts/security/service-accounts/)
- Spring Security reference, [OAuth 2.0 Resource Server JWT](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html)
- panva/jose, [JavaScript module for JOSE, JWT and JWK](https://github.com/panva/jose)
- PostgREST documentation, [Authentication](https://docs.postgrest.org/en/stable/references/auth.html)
