# mcp-device public Java declarations

MCP-02 · H1 revision 1. One Java unit per public type. Bodies mark the declaration probe only. The prose fixes Javadoc, ownership and test obligations. Public records have canonical constructors, component accessors and component equality and hash. Snapshot lists, sets and maps, including their elements, and expose immutable collections. Diagnostic text is limited to type names and safe codes. Require non-null references, elements and completion values except the null success value of Void. Omissions use Optional.empty(). Null is a synchronous NullPointerException. Invalid shape or range is an IllegalArgumentException before I/O. Use the MCP-01 case-sensitive identifiers and strict UTF-8 byte limits. Record instants denote exclusive UTC deadlines or expiries. Concurrent operations use monotonic remaining time. No callback thread blocks. Injected services and executors remain host-owned. The first drain seals admission and creates a shared stage. Subsequent drain calls observe that stage. close initiates one nonblocking drain with a five-second ceiling. Require a successful drain stage for cleanup proof, with McpFailure UNAVAILABLE on missing proof. JVM and Native Image must agree for every applicable case.

Import domain types only from the public MCP core and Device contracts. Claim no ownership of the caller's DeviceClient, a server or device transport. The bridge owns only its timers, subscriptions, permits and correlation updates. Delivery errors before possible dispatch become REFUSED and ambiguous post-dispatch failures become UNKNOWN. A credential or journal callback unable to decide must deny admission. No operation is retried implicitly. All public operations tolerate concurrent calls. MD01–MD07 and MB01–MB02 cover the declarations.

## DeviceRoute

MD01–MD02. A configured route fixes one approved definition and an exact device, application and process instance. The route token contains 1–64 ASCII letters, digits, underscore or hyphen. Validate definition and endpoint during registration. Never resolve an alternative target after approval or accept an endpoint override from tool arguments.

```java
package io.github.izuloom.korda.mcp.device;

import io.github.izuloom.korda.device.Endpoint;
import io.github.izuloom.korda.mcp.ToolDef;

public record DeviceRoute(String route, ToolDef definition, Endpoint target) {}
```

## DeviceInput

MD01–MD03. Encode in declaration order using the exact wire codec. The route must resolve within the frozen table and version must match its tool key. Preserve the validated inner arguments JSON string byte-for-byte. Enforce object shape, serialized payload ≤32768 bytes and the negotiated envelope limit after encoding. No actor, headers, caller credential, method override or raw attachment.

```java
package io.github.izuloom.korda.mcp.device;

public record DeviceInput(String route, String version, String argumentsJson) {}
```

## DeviceOutput

MD01, MD03, MD05. Encode fields in declaration order and omit absent optionals. Require matching content shape and the route output contract. Only verified opaque IDs may enter receiptId. Enforce both MCP-01 and the smaller device wire budget. Never truncate. When a completed effect cannot be represented, persist the uncertainty then return UNKNOWN with empty content and no fields carrying unverified data.

```java
package io.github.izuloom.korda.mcp.device;

import io.github.izuloom.korda.mcp.Block;
import io.github.izuloom.korda.mcp.Outcome;
import java.util.List;
import java.util.Optional;

public record DeviceOutput(Outcome outcome, List<Block> content,
                           Optional<String> structuredJson, Optional<String> receiptId) {}
```

## DeviceGrant

MD02, MD07. The opaque local grant reference identifies one authorized combination of principal, endpoint, capability, key, digest, policy and deadline. expiresAt must cover the exact transmitted deadline and remain live at admission. It conveys no reusable bearer credential.

```java
package io.github.izuloom.korda.mcp.device;

import java.time.Instant;

public record DeviceGrant(String grantRef, Instant expiresAt) {}
```

## BridgeAuthority

MD02, MD04, MD07. issue authorizes the verified incoming principal, fixed route, fresh device request ID, dispatch digest and absolute UTC milliseconds. The method-specific effect key comes from the incoming request. receive must validate live context, target, capability, grant, lease epoch and digest and return a newly attenuated MCP identity. disclosure returns true only for still-permitted result access on the exact route, at both ends. A stale decision, false, exception or unavailable policy cannot release content. Complete exceptional denials with McpFailure AUTH and sanitized trace only.

```java
package io.github.izuloom.korda.mcp.device;

import io.github.izuloom.korda.device.InvocationContext;
import io.github.izuloom.korda.mcp.Identity;
import io.github.izuloom.korda.mcp.Invocation;
import java.util.concurrent.CompletionStage;

public interface BridgeAuthority {
    public CompletionStage<DeviceGrant> issue(Invocation incoming, DeviceRoute route,
                                              String requestId, String digest, long deadlineMs);
    public CompletionStage<Identity> receive(InvocationContext context, DeviceRoute route,
                                              String digest);
    public CompletionStage<Boolean> disclosure(Identity identity, DeviceRoute route);
}
```

## Correlations

MD04–MD05, MD07. append durably commits an audit transition in the identity domain and subject partition before success. Store references, never secrets. Distinguish gateway and receiver namespaces. The unique transition key includes requestRef, deviceRequestId and state. An identical replay succeeds without a second transition or dispatch. MD14 requires outputDigest on OBSERVED only. Supply lowercase SHA-256 of canonical DeviceOutput bytes, even for receiptless results. Else both outputDigest and receiptId are empty. Reject a changed request digest, output digest, key or receipt against an existing fact with McpFailure BAD_INPUT. Recheck the authoritative Device dispatch journal for effect consumption. Journal outage fails the stage with McpFailure UNAVAILABLE. States and retry boundaries are fixed below.

```java
package io.github.izuloom.korda.mcp.device;

import io.github.izuloom.korda.mcp.Identity;
import java.util.Optional;
import java.util.concurrent.CompletionStage;

public interface Correlations {
    public CompletionStage<Void> append(Identity identity, String requestRef, String toolCallId,
                                        String deviceRequestId, String idempotencyKey,
                                        String digest, String state, Optional<String> receiptId,
                                        Optional<String> outputDigest);
}
```

## McpDeviceBridge

MD01–MD07, MB02. The constructor borrows a client, authority, journal, local policy, scheduler, bounded worker executor and UTC clock. Establish no connection and grant no route during construction. Use the table below as member-level acceptance and Javadoc requirements.

```java
package io.github.izuloom.korda.mcp.device;

import io.github.izuloom.korda.device.DeviceClient;
import io.github.izuloom.korda.device.Method;
import io.github.izuloom.korda.device.ServiceHandler;
import io.github.izuloom.korda.mcp.ToolHandler;
import io.github.izuloom.korda.mcp.ToolPolicy;
import java.time.Clock;
import java.time.Instant;
import java.util.Map;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;
import java.util.concurrent.ScheduledExecutorService;

public final class McpDeviceBridge implements AutoCloseable {
    public McpDeviceBridge(DeviceClient client, BridgeAuthority authority, Correlations journal,
                           ToolPolicy localPolicy, ScheduledExecutorService timer,
                           Executor worker, Clock clock) { throw new UnsupportedOperationException(); }
    public static Method<DeviceInput,DeviceOutput> method() { throw new UnsupportedOperationException(); }
    public ToolHandler expose(DeviceRoute route) { throw new UnsupportedOperationException(); }
    public ServiceHandler<DeviceInput,DeviceOutput> receiver(Map<DeviceRoute,ToolHandler> routes) { throw new UnsupportedOperationException(); }
    public CompletionStage<Void> drain(Instant deadline) { throw new UnsupportedOperationException(); }
    public void close() { throw new UnsupportedOperationException(); }
}
```

### McpDeviceBridge member obligations

| Member | Exact observable contract | Cases |
| --- | --- | --- |
| method | Return the immutable Device method for service mcp, method invoke, version 1, scope mcp.invoke, maxParallel 4, progress and cancellation enabled. Its codecs use mcp.invoke.input.v1 and mcp.invoke.output.v1. Register once before manifest freeze. | MD01, MD03 |
| expose | Return a handler pinned to exactly one route. Validate policy and schema before issuing a grant and again before dispatch. Generate a distinct 128-bit random device request ID as lowercase hex. Clamp deadline to invocation, credential and 60-second cap. Store the reservation first, then submit once with the exact endpoint. Reject saturation at four calls per route or 32 per bridge before submission. | MD02, MD04, MD07 |
| receiver | Snapshot at most 64 distinct route tokens and local handlers. Reject duplicated tokens, incompatible capabilities and configured forwarding loops before returning the service handler. Resolve only exact configured tokens and versions. Revalidate received grants and local policy. Reject absent identity proof. No second device hop. | MD01–MD03, MD07 |
| drain | Reject new acquisitions, await prior handlers to the earlier operation or drain deadline, request pending stops and persist uncertain outcomes. Dispose timers, subscriptions and permits on every path. Fail if durability or cleanup cannot be confirmed. | MD05–MD06 |
| close | Begin the common nonblocking drain once and leave borrowed services active. Later expose and receiver calls fail with McpFailure CLOSED. Existing handlers refuse new work. | MD06, MB01 |

Correlations.append allows RESERVED → SENT → OBSERVED or RECONCILE, RESERVED → OBSERVED for refusal before send, RESERVED → RECONCILE for uncertainty after write and RECONCILE → OBSERVED after fresh proof. A state string must be exactly one of those four values. Retain unresolved records and keep other facts through the authoritative journal retention window. The authorized Device journal serializes consumption. A receipt replay never reopens admission.

Poll target cancellation at 100 ms with one active watcher per call. Stop once after a valid request. REGISTERED, DELIVERED and STOPPED project to REQUESTED pending final proof. FINISHED projects to ALREADY_TERMINAL and lost confirmation to UNKNOWN. Keep one latest increasing sample per call under backpressure, drop free-form messages and never use progress for final settlement.
