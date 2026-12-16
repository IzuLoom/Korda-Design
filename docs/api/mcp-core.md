# mcp-core public Java declarations

MCP-01 · H1 · revision 1. This catalog fixes the exported surface. Each compilation unit represents a separate file. No implementation is supplied. Stub exceptions only enable declaration checking. The paragraphs give the Javadoc contract and applicable acceptance cases for every member. MC01–MC04 apply in this artifact. ML, MS and MX are additional consumer checks and impose no dependency on those artifacts.

All fields, arguments, elements, optionals and successful non-void results are non-null. Use `Optional.empty()` for absence. Null is a synchronous `NullPointerException`. Invalid value shape, size, range or enum name is an `IllegalArgumentException` before I/O. Immutable records have their public canonical constructor, field-named accessors, component equality and hash. Snapshot collection contents in the constructor and return immutable views. Never include caller or authority data in diagnostics. Override generated record text with the simple type name. Enum `values()` and `valueOf(String)` use standard Java semantics. Wire values are exact names, never ordinals. Nothing in this API selects a transport, scheduler, credential source or default allow policy.

Opaque identifiers are case-sensitive ASCII letters, digits, underscore or hyphen, 1–128 characters. Tool names additionally allow dot. Scope tokens also allow colon, dot and slash. All time instants are UTC. Unless explicitly described, construction validates shape only. Expiry and current authority are checked at use. UTF-8 sizes include all bytes of each input, without Unicode normalization. A stage represents one computation. Do not block on an application callback or cancel a business effect by cancelling an observer.

## Profile

ML01. MODERN_20260728 selects per-request metadata on 2026-07-28. LEGACY_20251125 selects the initialization handshake on 2025-11-25. No negotiation across profiles, implicit default or retry downgrade.

```java
package io.github.izuloom.korda.mcp;

public enum Profile { MODERN_20260728, LEGACY_20251125 }
```

## Outcome

MC04, ML03, MS03. SUCCESS is validated completion, TOOL_ERROR a known application failure, REFUSED a pre-effect denial, CANCELLED a verified stop and UNKNOWN an unresolved effect. A lost reply cannot imply success or failure.

```java
package io.github.izuloom.korda.mcp;

public enum Outcome { SUCCESS, TOOL_ERROR, REFUSED, CANCELLED, UNKNOWN }
```

## CancelStatus

ML02, ML03. REQUESTED confirms a request to stop, UNSUPPORTED the absence of that control, ALREADY_TERMINAL a previously observed end and UNKNOWN uncertain delivery. None asserts rollback.

```java
package io.github.izuloom.korda.mcp;

public enum CancelStatus { REQUESTED, UNSUPPORTED, ALREADY_TERMINAL, UNKNOWN }
```

## Decision

MS01, MS04. Only ALLOW admits this exact request. DENY refuses it. APPROVAL_REQUIRED starts no work until a separate host decision and a freshly authorized call.

```java
package io.github.izuloom.korda.mcp;

public enum Decision { ALLOW, DENY, APPROVAL_REQUIRED }
```

## Identity

MC01, MS01. The authenticated host issues a domain and opaque subject reference. Copy at most 64 unique scopes, including the legal empty set. Require a nonnegative policy epoch. Expiry is exclusive. Any authority change invalidates older directory snapshots. No wire principal becomes an identity by construction.

```java
package io.github.izuloom.korda.mcp;

import java.time.Instant;
import java.util.Set;

public record Identity(String domain, String subjectRef, Set<String> scopes,
                       long policyEpoch, Instant expiresAt) {}
```

## ToolKey

MC01, ML06. Pin origin, exact name and immutable version. All are required. For an unversioned upstream, hash input schema and output schema UTF-8 in order using SHA-256 and lowercase hex. Prefix each with its unsigned 32-bit big-endian byte count. An absent output schema contributes four zero bytes.

```java
package io.github.izuloom.korda.mcp;

public record ToolKey(String origin, String name, String version) {}
```

## ToolDef

MC02–MC03. Description up to 2048 bytes, each schema up to 32768 bytes. Retain exact strings for identity. Validate schemas with McpValidation.definition before assignment. Accept absent output schema. The boolean is advisory and conveys no grant.

```java
package io.github.izuloom.korda.mcp;

import java.util.Optional;

public record ToolDef(ToolKey key, String description, String inputSchemaJson,
                      Optional<String> outputSchemaJson, boolean readOnlyHint) {}
```

## ToolRequest

MC02, ML02. Bind the selected key, object JSON up to 65536 bytes, an opaque call ID, a separate stable operation key and exclusive absolute deadline. An omitted wire argument object becomes `{}`. Explicit JSON null fails. The key does not guarantee third-party deduplication.

```java
package io.github.izuloom.korda.mcp;

import java.time.Instant;

public record ToolRequest(ToolKey key, String argumentsJson, String toolCallId,
                          String idempotencyKey, Instant deadline) {}
```

## Invocation

MS01, MS04. Authenticated identity, server-issued request reference and trace ID travel with the exact request. The server retains typed external request-ID correlation privately. No bearer or ambient thread context is carried.

```java
package io.github.izuloom.korda.mcp;

public record Invocation(Identity identity, String requestRef, String traceId,
                         ToolRequest request) {}
```

## Page

MC01, MS02. Snapshot ordered non-null immutable items. The caller must supply immutable T values. Empty list is legal. A present next cursor is opaque and nonempty. Absence ends traversal. On the server, use at most 64 entries and 256 KiB per page after authorization. A client may apply stricter bounds.

```java
package io.github.izuloom.korda.mcp;

import java.util.List;
import java.util.Optional;

public record Page<T>(List<T> items, Optional<String> next) {}
```

## Block

MC04. Retain a validated content object as immutable JSON. Only text and resource_link are admitted. Require matching wire type and reject executable metadata. Resource links remain inert. No automatic fetch.

```java
package io.github.izuloom.korda.mcp;

public record Block(String type, String json) {}
```

## ToolResult

MC04, MS03. Up to 64 ordered blocks, 256 KiB serialized result. Structured data, when present, is an object. Require it on success if the definition has an output schema. Receipt ID comes from a verified mapping, never an untrusted content block. Refusal and unknown outcomes may carry empty content.

```java
package io.github.izuloom.korda.mcp;

import java.util.List;
import java.util.Optional;

public record ToolResult(Outcome outcome, List<Block> content,
                         Optional<String> structuredJson, Optional<String> receiptId) {}
```

## Progress

ML02. Positive sequence starting at one. Value finite and nonnegative. Optional total positive and finite with value at most total. Optional sanitized message up to 256 bytes. Sequence increases per call, gaps are explicit through the sequence. Reject malformed constructed values, discard malformed remote progress with a counter.

```java
package io.github.izuloom.korda.mcp;

import java.util.Optional;

public record Progress(long sequence, double value, Optional<Double> total,
                       Optional<String> message) {}
```

## ToolCall

ML02–ML03. result returns the same read-only terminal stage, with operational outcomes represented in ToolResult. progress accepts one subscriber with positive demand and coalesces to the newest pending sample. Drop undemanded samples at termination. Further subscribers fail with IllegalStateException and nonpositive demand with IllegalArgumentException via onError. Dropping a subscriber does not stop the operation. cancel signals at most once and shares the pending acknowledgement. After terminal resolution return ALREADY_TERMINAL. All accessors are nonblocking and thread-safe.

```java
package io.github.izuloom.korda.mcp;

import java.util.concurrent.CompletionStage;
import java.util.concurrent.Flow;

public interface ToolCall {
    public CompletionStage<ToolResult> result();
    public Flow.Publisher<Progress> progress();
    public CompletionStage<CancelStatus> cancel();
}
```

## ToolHandler

MS03, MS05. Start one validated, authorized invocation and return a handle without blocking. Implementations must permit concurrent independent calls, preserve the supplied operation and trace identity and abstain from implicit retries. Resolve post-dispatch ambiguity as UNKNOWN.

```java
package io.github.izuloom.korda.mcp;

public interface ToolHandler {
    public ToolCall invoke(Invocation invocation);
}
```

## ToolPolicy

MS01, MS04. visible is a synchronous, bounded, local predicate used before enumeration and lookup. authorize compares the current identity, deadline, target, schema version and exact arguments asynchronously immediately before the operation. Host callbacks may overlap. Exceptions, null results and expiry all deny. Visibility alone never admits execution.

```java
package io.github.izuloom.korda.mcp;

import java.util.concurrent.CompletionStage;

public interface ToolPolicy {
    public boolean visible(Identity identity, ToolKey key);
    public CompletionStage<Decision> authorize(Invocation invocation);
}
```

## ToolDirectory

MS01–MS02, MS05. Concurrent reads capture an immutable catalog revision. listFor filters before sorting by ASCII name and paginating. Empty cursor starts. Reject stale, foreign or expired tokens with McpFailure BAD_CURSOR. resolve requires full key equality and current visibility, returning empty for missing and inaccessible entries alike. Reads are local without network I/O.

```java
package io.github.izuloom.korda.mcp;

import java.util.Optional;

public interface ToolDirectory {
    public Page<ToolDef> listFor(Identity identity, Optional<String> cursor);
    public Optional<ToolDef> resolve(Identity identity, ToolKey key);
}
```

## McpFailure

MC02–MC04, ML03. The constructor stores an opaque trace ID and one code from AUTH, DEADLINE, CLOSED, UNAVAILABLE, BAD_CURSOR, PROTOCOL, LIMIT, BAD_SCHEMA, BAD_INPUT, BAD_OUTPUT or VERSION. No argument text or remote diagnostic in message or cause. code and traceId return the original sanitized fields. Use trace ID local during pre-dispatch validation. Do not serialize exceptions across the protocol.

```java
package io.github.izuloom.korda.mcp;

public final class McpFailure extends RuntimeException {
    public McpFailure(String code, String traceId) { throw new UnsupportedOperationException(); }
    public String code() { throw new UnsupportedOperationException(); }
    public String traceId() { throw new UnsupportedOperationException(); }
}
```

## McpValidation

MC02–MC04. Static, deterministic, concurrent, no I/O. definition rejects unsupported or unsafe schema syntax as BAD_SCHEMA. arguments checks exact key first (VERSION), then strict object parsing and input schema (BAD_INPUT). result validates type tags, size, content, structured output and declared schema (BAD_OUTPUT). All three return normally on success. Use the contract's bounded JSON Schema 2020-12 subset, no references, dynamic lookup or header reflection. The constructor prevents instance creation.

```java
package io.github.izuloom.korda.mcp;

public final class McpValidation {
    private McpValidation() { throw new UnsupportedOperationException(); }
    public static void definition(ToolDef def) { throw new UnsupportedOperationException(); }
    public static void arguments(ToolDef def, ToolRequest request) { throw new UnsupportedOperationException(); }
    public static void result(ToolDef def, ToolResult result) { throw new UnsupportedOperationException(); }
}
```
