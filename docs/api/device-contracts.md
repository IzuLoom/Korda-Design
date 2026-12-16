# device-contracts public Java declarations

DEV-C01 revision 4 · declaration revision 3 · wire v1 · `io.github.izuloom.korda:device-contracts:0.1.0` · Java 17 baseline · JDK only.

Each fenced unit is a public declaration specimen. Throwing bodies permit signature compilation only. Every description and verification line applies to the complete following member set, including canonical constructor, component accessors, enum constants and inherited value operations. Carry those constraints into declaration Javadoc, adding parameter, return and exception details at the member itself. No bean setters, extra constructors or implicit routable names.

Values are immutable. Record constructors validate all components. Accessors return the declared value, copying arrays including optional arrays and exposing immutable collection snapshots. Compare byte arrays by content including nested optionals. Hash the same fields used for equality. Sanitize toString to the type name for all carriers with sensitive inputs, identities, transport metadata or payloads. No public fields. Each enum uses its spelled constant names for interoperability. Never serialize ordinals or general Java objects. The three mobile DTOs are ordinary final classes with the exact accessors below.

Apply DEV-C01 Wire v1 bounds to every identifier, schema, string, integer and payload. Missing optionals use Optional.empty(). Null references or elements fail synchronously with NullPointerException, invalid local shapes with IllegalArgumentException, invalid lifecycle with IllegalStateException. Runtime operational failures use DeviceException through the returned stage or publisher and never a null outcome. CompletionStage<Void> has the standard successful null result. SPI implementations are safe for concurrent calls. Borrowed resources remain caller-owned. Async contracts do no blocking work on transport callbacks. Each publisher signals onSubscribe first, rejects nonpositive demand with IllegalArgumentException and stops delivery on subscriber cancellation without cancelling business work.

## Endpoint

Identify a device, installed application and running incarnation within one trusted tenant. Preserve case and require the DEV-C01 ID grammar for all three. All three participate in equality and hashing. An instance restart allocates a fresh instanceId. No routing fallback.

```java
package io.github.izuloom.korda.device;

public final class Endpoint {
    public Endpoint(String deviceId, String applicationId, String instanceId) { throw new UnsupportedOperationException(); }
    public String deviceId() { throw new UnsupportedOperationException(); }
    public String applicationId() { throw new UnsupportedOperationException(); }
    public String instanceId() { throw new UnsupportedOperationException(); }
    @Override public boolean equals(Object other) { throw new UnsupportedOperationException(); }
    @Override public int hashCode() { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

Verification · DEV-W01, DEV-W02, DEV-W05, DEV-MOBILE.

## Capability

Publish a single authorized service declaration. Service, scope and schema permit dotted IDs. Method ID uses plain ID grammar. Numbers are 1…65535. The flags enable progress and explicit cancellation respectively. Schema IDs are opaque immutable names. Equality compares the entire shape including both flags.

```java
package io.github.izuloom.korda.device;

public final class Capability {
    public Capability(String service, String methodId, int version, String scope, int maxParallel, boolean progress, boolean cancellable, String inputSchema, String outputSchema) { throw new UnsupportedOperationException(); }
    public String service() { throw new UnsupportedOperationException(); }
    public String methodId() { throw new UnsupportedOperationException(); }
    public int version() { throw new UnsupportedOperationException(); }
    public String scope() { throw new UnsupportedOperationException(); }
    public int maxParallel() { throw new UnsupportedOperationException(); }
    public boolean progress() { throw new UnsupportedOperationException(); }
    public boolean cancellable() { throw new UnsupportedOperationException(); }
    public String inputSchema() { throw new UnsupportedOperationException(); }
    public String outputSchema() { throw new UnsupportedOperationException(); }
    @Override public boolean equals(Object other) { throw new UnsupportedOperationException(); }
    @Override public int hashCode() { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

Verification · DEV-W01, DEV-W02, DEV-G02, DEV-P05.

## Problem

Expose a stable machine code, safe UTF-8 message ≤256 bytes, retry permission, nonnegative delay and trace identity. The message must omit grants, proof, network details and provider responses. An absent delay is encoded as 0. An opaque unknown code remains non-retryable. Compare all fields.

```java
package io.github.izuloom.korda.device;

public final class Problem {
    public Problem(String code, String message, boolean retryable, long retryAfterMs, String traceId) { throw new UnsupportedOperationException(); }
    public String code() { throw new UnsupportedOperationException(); }
    public String message() { throw new UnsupportedOperationException(); }
    public boolean retryable() { throw new UnsupportedOperationException(); }
    public long retryAfterMs() { throw new UnsupportedOperationException(); }
    public String traceId() { throw new UnsupportedOperationException(); }
    @Override public boolean equals(Object other) { throw new UnsupportedOperationException(); }
    @Override public int hashCode() { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

Verification · DEV-W01, DEV-W02, DEV-P02, DEV-T01.

## DeviceException

Report exactly the provided problem. Use the safe code as exception message, leave cause unset and suppress exception serialization on the wire. There is no public constructor accepting a throwable.

```java
package io.github.izuloom.korda.device;

public final class DeviceException extends RuntimeException {
    private static final long serialVersionUID = 1L;
    public DeviceException(Problem problem) { throw new UnsupportedOperationException(); }
    public Problem problem() { throw new UnsupportedOperationException(); }
}
```

Verification · DEV-P02, DEV-G02, DEV-T01.

## Codec

Declare a stable schema ID and a thread-safe, deterministic UTF-8 JSON object codec. Encode returns an owned copy. Decode validates a bounded, non-null copy with no peer-selected implementation. Malformed data produces IllegalArgumentException, translated to INVALID_ARGUMENT at an inbound adapter.

```java
package io.github.izuloom.korda.device;

public interface Codec<T> {
    String schemaId();
    byte[] encode(T value);
    T decode(byte[] payload);
}
```

Verification · DEV-W01, DEV-P01, DEV-P02.

## Method

Bind input/output schemas to a typed service operation. Apply Capability validation to the derived value at construction. capability() returns the same logical fields with the two schema IDs from the supplied codecs. Never look up a decoder by network class name.

```java
package io.github.izuloom.korda.device;

public record Method<I, O>(String service, String methodId, int version, String scope, int maxParallel, boolean progress, boolean cancellable, Codec<I> inputCodec, Codec<O> outputCodec) {
    public Capability capability() { throw new UnsupportedOperationException(); }
}
```

Verification · DEV-W01, DEV-P01, DEV-P02, DEV-P05.

## CallOptions

Attempt, stable logical key, UTC deadline, trace and opaque authorization reference. Require valid IDs and a positive deadline. Check remaining time when admitting and cap by grant, credential and 60 s call budget. A repeated intent keeps the key but changes attempt ID.

```java
package io.github.izuloom.korda.device;

public record CallOptions(String requestId, String idempotencyKey, long deadlineMs, String traceId, String grantRef) {}
```

Verification · DEV-W02, DEV-W03, DEV-P03, DEV-T04.

## InvocationContext

Pass the resolved target, verified caller, attenuated options, positive fencing epoch and cooperative callbacks to an already authorized handler. The constructor validates shape only. A hand-built value does not confer authority. Keep callbacks scoped to the lifetime of their single invocation.

```java
package io.github.izuloom.korda.device;

public record InvocationContext(Endpoint target, Principal principal, CallOptions options, long epoch, Cancellation cancellation, ProgressSink sink) {}
```

Verification · DEV-W03, DEV-W05, DEV-G02, DEV-G03.

## Cancellation

Read a thread-safe monotonic cancellation flag. False at admission. An authorized cancellation moves it to true once. Never infer a physical stop from this value.

```java
package io.github.izuloom.korda.device;

public interface Cancellation {
    boolean requested();
}
```

Verification · DEV-T03, DEV-P05.

## ProgressSink

Offer a copied progress notice without waiting for the subscriber. True means queued. False means coalesced or closed. Reject wrong stream, nonincreasing sequence or undeclared progress. No terminal evidence travels through this method.

```java
package io.github.izuloom.korda.device;

public interface ProgressSink {
    boolean offer(Progress progress);
}
```

Verification · DEV-P04, DEV-P05.

## Principal

Represent a verified caller scoped by tenant. Use ID syntax for tenant and subject, positive UTC validity limit and a nonnegative revocation fence. A new policy check must compare the current fence before every protected operation.

```java
package io.github.izuloom.korda.device;

public record Principal(String tenant, String subject, long validUntilMs, long revocationVersion) {}
```

Verification · DEV-G02, DEV-G03, DEV-T01.

## Verdict

ALLOW admits only within live constraints. DENY and APPROVAL_REQUIRED prohibit execution. Neither an absent value nor an unknown wire value grants permission.

```java
package io.github.izuloom.korda.device;

public enum Verdict { ALLOW, DENY, APPROVAL_REQUIRED }
```

Verification · DEV-G01, DEV-G02.

## Decision

Bind a verdict to a policy ID, positive UTC expiry and opaque decision ID. Resolve the host record on consume. Verify policy and revocation again even for an equal-key replay.

```java
package io.github.izuloom.korda.device;

public record Decision(Verdict verdict, String policyVersion, long expiresMs, String decisionRef) {}
```

Verification · DEV-W03, DEV-G02, DEV-G03.

## Progress

Describe one stream position starting at 1. Copy the JSON payload up to 32768 bytes. Sequence gaps are acceptable for progress only. An empty byte array is not a JSON object.

```java
package io.github.izuloom.korda.device;

public record Progress(String streamId, long seq, byte[] payload) {}
```

Verification · DEV-P01, DEV-P05.

## CancelState

REGISTERED records intent. DELIVERED confirms target delivery. STOPPED requires a reliable stop fact. FINISHED preserves prior completion. UNKNOWN means insufficient evidence. No ordinal serialization or assumed state progression.

```java
package io.github.izuloom.korda.device;

public enum CancelState { REGISTERED, DELIVERED, STOPPED, FINISHED, UNKNOWN }
```

Verification · DEV-T03, DEV-T04, EXD-07.

## CancelAck

Correlate a cancellation report to its original request within direction and epoch. A stale acknowledgment cannot resolve a later attempt. Execution-api cancellation uses its separate domain enum.

```java
package io.github.izuloom.korda.device;

public record CancelAck(String requestId, CancelState state) {}
```

Verification · DEV-P03, DEV-T03, EXD-07.

## Lease

Bind a registered endpoint to its owner node, connection, positive epoch and authoritative positive UTC expiry. Renewal preserves all identity fields. Unavailable authority suspends admission.

```java
package io.github.izuloom.korda.device;

public record Lease(Endpoint instance, String node, String connectionId, long epoch, long expiresMs) {}
```

Verification · DEV-W05, DEV-G03, DEV-T02.

## Manifest

Advertise 0…64 immutable capabilities in registration order with positive revision. Reject duplicate service, method and version tuples. The authority rechecks all grants before publication.

```java
package io.github.izuloom.korda.device;

import java.util.List;

public record Manifest(Endpoint instance, List<Capability> methods, long revision) {}
```

Verification · DEV-W01, DEV-G01, DEV-G02.

## DeviceClient

Start a single asynchronous typed exchange returning immediately. Validate before consuming permits. Only a proved pre-admission failure can be retried by the host. No transparent invoke replay, automatic retargeting or ambient credential lookup.

```java
package io.github.izuloom.korda.device;

public interface DeviceClient {
    <I, O> CallHandle<O> call(Endpoint target, Method<I, O> method, I input, CallOptions options);
}
```

Verification · DEV-P01, DEV-P03, DEV-P05, DEV-T04.

## CallHandle

result() observes one stable terminal response. Cancelling a derived future detaches only that observation. progress() exposes one positive-demand subscriber, coalesces to the latest position and completes even without demand when the result settles. For a non-progress method it is empty. cancel accepts one safe reason ID. First authorized cancellation creates one attempt. Repeated local requests share that stage and never resend. A non-cancellable method fails cancellation with UNSUPPORTED.

```java
package io.github.izuloom.korda.device;

import java.util.concurrent.CompletionStage;
import java.util.concurrent.Flow;

public interface CallHandle<O> {
    CompletionStage<O> result();
    Flow.Publisher<Progress> progress();
    CompletionStage<CancelAck> cancel(String reason);
}
```

Verification · DEV-P03, DEV-P05, DEV-T03, DEV-T04.

## ServiceHandler

Run on a bounded application worker after policy, lease and consume checks. Do not return null or a stage resolving to null. Translate unexpected synchronous failures and invalid output to a safe INTERNAL problem, preserving local diagnostics only.

```java
package io.github.izuloom.korda.device;

import java.util.concurrent.CompletionStage;

public interface ServiceHandler<I, O> {
    CompletionStage<O> handle(InvocationContext context, I input);
}
```

Verification · DEV-P01, DEV-P04, DEV-G02.

## Services

Construct empty. One thread registers at most 64 distinct tuples before first manifest. A duplicate throws IllegalArgumentException. manifest freezes permanently and can subsequently describe the same immutable table for new registrations. Registering after freeze or invoking before freeze throws IllegalStateException. The public invoke bridge lets independently released transports use the frozen table. Only trusted transport code calls it after authorization and successful atomic journal consume. Require exact capability equality, decode once with its input codec, call its handler and encode with its output codec. Reject unsupported descriptors before decoding. No unchecked class cast from peer data.

```java
package io.github.izuloom.korda.device;

import java.util.concurrent.CompletionStage;

public final class Services {
    public Services() { throw new UnsupportedOperationException(); }
    public <I, O> void register(Method<I, O> method, ServiceHandler<I, O> handler) { throw new UnsupportedOperationException(); }
    public Manifest manifest(Endpoint instance, long revision) { throw new UnsupportedOperationException(); }
    public CompletionStage<byte[]> invoke(Capability capability, InvocationContext context, byte[] input) { throw new UnsupportedOperationException(); }
}
```

Verification · DEV-W01, DEV-P01, DEV-P02, DEV-G02.

## Evidence

Represent a short-lived handshake proof bound to a connection ID. Accept 1…16384 bytes. Defensive copies on input and output. close synchronously zeroes the retained bytes and is idempotent. A read racing close returns an entire pre-close copy or throws IllegalStateException, never a partial buffer. Keep the transport ID available after close. Each caller erases its own temporary copies. Diagnostics omit both fields. Identity equality only.

```java
package io.github.izuloom.korda.device;

public final class Evidence implements AutoCloseable {
    public Evidence(String transportId, byte[] credential) { throw new UnsupportedOperationException(); }
    public String transportId() { throw new UnsupportedOperationException(); }
    public byte[] credential() { throw new UnsupportedOperationException(); }
    @Override public void close() { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

Verification · DEV-T01, DEV-T03, DEV-G02.

## DeviceAuthenticator

Authenticate verified transport evidence, validate issuer, audience, validity and revocation. Resolve grants for the exact endpoint and method before contextual authorization. Revoke atomically increments the authority fence and invalidates matching leases and watchers. Repeated revoke of the same revision has one effect. Missing or mismatched evidence fails with ACCESS_DENIED. Borrow evidence until the returned stage settles.

```java
package io.github.izuloom.korda.device;

import java.util.concurrent.CompletionStage;

public interface DeviceAuthenticator {
    CompletionStage<Principal> authenticate(Evidence evidence);
    CompletionStage<Principal> resolve(String grantRef, Endpoint target, Capability method);
    CompletionStage<Void> revoke(Principal principal);
}
```

Verification · DEV-T01, DEV-G01, DEV-G02, DEV-G03.

## DeviceAuthorizer

Decide under current policy for a verified subject, full capability, fixed target, call constraints and 64 lowercase hex digits of DEV-C01 dispatch digest. Recheck before a repeated reply. Never turn an exception, expiry or missing verdict into ALLOW.

issueDownstream is a gateway-only operation. Require a NEW reservation, matching current lease, allowed invoke decision and a distinct owner-generated downstream ID. The trusted host atomically records the immutable upstream attempt, downstream grant and worker delivery binding while the reservation remains unconsumed. Return CallOptions containing the requested downstream ID, original effect key and trace ID, bounded deadline and fresh grant reference. Reject any mismatch or repeated issuance for a different attempt. A lost response never authorizes a second send. A worker-only implementation must fail issuance with ACCESS_DENIED.

decideCancellation evaluates the independent CANCEL permission for the original principal, verified local grant, current invocation attempt, operation, digest and safe reason. The host resolves the authoritative delivery mapping by that attempt. A successful invoke decision grants no cancellation rights. Require a cancellable capability. Do not admit a new invocation or issue an alternative grant. An active receiving endpoint only signals its cancellation flag after ALLOW. Recheck revocation at use.

```java
package io.github.izuloom.korda.device;

import java.util.concurrent.CompletionStage;

public interface DeviceAuthorizer {
    CompletionStage<Decision> decide(Principal principal, Capability method, Endpoint target,
                                      CallOptions options, String digest);
    CompletionStage<CallOptions> issueDownstream(Dispatch original, Lease owner,
                                                  Reservation reservation, Decision decision,
                                                  String downstreamRequestId);
    CompletionStage<Decision> decideCancellation(Dispatch original, String reason);
}
```

Verification · DEV-W03, DEV-G01, DEV-G02, DEV-D16, DEV-D17, DEV-D18.

## ConnectionRegistry

claim atomically increments a durable positive counter and installs current owner. renew returns a new expiry only for a matching active tuple. Require a positive TTL at most 30000 ms under v1. ownerOf returns empty for missing or expired authority records, and an exceptional stage if the authority itself is unavailable. releaseIfOwner returns true only on removal of that same current tuple. Never erase epoch history.

```java
package io.github.izuloom.korda.device;

import java.util.Optional;
import java.util.concurrent.CompletionStage;

public interface ConnectionRegistry {
    CompletionStage<Lease> claim(String tenant, Endpoint instance, String node,
                                 String connectionId, long ttlMs);
    CompletionStage<Lease> renew(String tenant, Lease observed, long ttlMs);
    CompletionStage<Optional<Lease>> ownerOf(String tenant, Endpoint instance);
    CompletionStage<Boolean> releaseIfOwner(String tenant, Lease observed);
}
```

Verification · DEV-W05, DEV-T02, DEV-G03, DEV-G04.

## CatalogPage

Return 0…limit authorized manifests, immutable and sorted by device, application and instance IDs. Exactly one cursor is present. An intermediate page supplies next. The last page, including an empty initial snapshot, supplies watchCursor only, bound to the original catalog cut. An opaque cursor binds subject, tenant, policy, service and revision. Do not reveal filtered counts.

```java
package io.github.izuloom.korda.device;

import java.util.List;
import java.util.Optional;

public record CatalogPage(List<Manifest> entries, Optional<String> next, Optional<String> watchCursor) {}
```

Verification · DEV-W01, DEV-G02.

## CatalogChange

Require positive revision. withdrawn=true requires absent current. Otherwise require matching instance and populated manifest. Withhold changes outside current visibility.

```java
package io.github.izuloom.korda.device;

import java.util.Optional;

public record CatalogChange(long revision, Endpoint instance, boolean withdrawn, Optional<Manifest> current) {}
```

Verification · DEV-G02, DEV-G04.

## ServiceCatalog

publish compares the active owner, lease and manifest revision, suppressing exact duplicates. discover requires limit 1…100 and starts from Optional.empty(). watch accepts only the terminal page’s watchCursor, requires positive demand, serializes changes and terminates on stale authority, invalid cursor or overflow with RESYNC_REQUIRED. withdraw returns true only for a current matching publication. No delayed disconnect may hide a replacement.

```java
package io.github.izuloom.korda.device;

import java.util.Optional;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Flow;

public interface ServiceCatalog {
    CompletionStage<Void> publish(Principal owner, Lease lease, Manifest approved);
    CompletionStage<CatalogPage> discover(Principal caller, String service,
                                          Optional<String> after, int limit);
    Flow.Publisher<CatalogChange> watch(Principal caller, String cursor);
    CompletionStage<Boolean> withdraw(String tenant, Lease observed);
}
```

Verification · DEV-G02, DEV-G03, DEV-G04.

## Selection

FIXED requires an exact target. LOCAL and AUTO require empty fixed. LOCAL is the authenticated invoking application instance. AUTO runs only under an explicit host policy before approval. Never interpret LOCAL as a user's other machine.

```java
package io.github.izuloom.korda.device;

import java.util.Optional;

public record Selection(Mode mode, Optional<Endpoint> fixed) {
    public enum Mode { LOCAL, FIXED, AUTO }
}
```

Verification · DEV-G02, DEV-G03, EXD-04.

## RouteResolver

Use a host-authenticated active origin lease only for LOCAL. Other modes require Optional.empty(). Revalidate the origin and caller together under the authority. Return one authorized endpoint matching the complete capability before approval. Surface OFFLINE if an authorized route is unavailable. Return ACCESS_DENIED for a hidden target. Never choose an alternate instance after approval.

```java
package io.github.izuloom.korda.device;

import java.util.concurrent.CompletionStage;

import java.util.Optional;

public interface RouteResolver {
    CompletionStage<Endpoint> resolve(Principal caller, Optional<Lease> origin,
                                      Selection choice, Capability requirement);
}
```

Verification · DEV-G02, DEV-G03, EXD-04.

## Dispatch

Bind verified identity and authority to exact method, input and lowercase SHA-256 dispatch digest. Verify digest against copied input. hops=0 on the first node and 1 after an authenticated relay. Reject all other values.

```java
package io.github.izuloom.korda.device;

public record Dispatch(Principal caller, Endpoint target, Capability method, CallOptions options, String digest, byte[] input, int hops) {}
```

Verification · DEV-W03, DEV-G02, DEV-G03.

## DispatchResult

Require exactly one present value. Copy successful bytes on construction and access, validating the bounded JSON body. Keep failures safe and compare successful content byte-for-byte.

```java
package io.github.izuloom.korda.device;

import java.util.Optional;

public record DispatchResult(Optional<byte[]> output, Optional<Problem> failure) {}
```

Verification · DEV-W03, DEV-P02, DEV-T04.

## GatewayRelay

Forward exactly one authorized hop to the recorded owner. Recheck lease on arrival and reject a second hop with STALE_ROUTE. Resolve a known completed result through fresh authorization. Convert lost post-send authority to UNKNOWN.

forward returns immediately with a non-null Forward. Its accepted stage completes once after verified durable owner reservation or authorized observation of that reservation. On rejection before acceptance both accepted and result fail with the same sanitized DeviceException. After acceptance, result returns a single DispatchResult or an exceptional observation on loss. Progress, cancellation and terminal notifications follow CallHandle rules. Use the upstream call identity for observations and CancelAck. A cancelled observer cannot release the dispatch or issue a Cancel. Relay transport must authenticate both nodes. A WebSocket client cannot submit a Dispatch or choose a hop count.

```java
package io.github.izuloom.korda.device;

import java.util.concurrent.CompletionStage;

public interface GatewayRelay {
    Forward forward(Lease owner, Dispatch request);

    interface Forward extends CallHandle<DispatchResult> {
        CompletionStage<Void> accepted();
    }
}
```

Verification · DEV-G03, DEV-T04, DEV-D16, DEV-D18.

## Reservation

Use a lowercase SHA-256 handle over length-framed tenant, subject and idempotencyKey. The journal still enforces uniqueness on that exact tuple. Require a positive epoch and exact dispatch digest. NEW and IN_FLIGHT have no previous value. COMPLETE requires the previously committed result. Only the authoritative store can authorize consumption.

```java
package io.github.izuloom.korda.device;

import java.util.Optional;

public record Reservation(String key, String digest, long epoch, State state, Optional<DispatchResult> previous) {
    public enum State { NEW, IN_FLIGHT, COMPLETE }
}
```

Verification · DEV-W03, DEV-W05, DEV-T04.

## DispatchJournal

reserve serializes with ownership changes and returns a fresh, pending or completed reservation. Reject changed bytes under an existing key. consume atomically verifies live grant, lease and revocation state and returns true exactly once for the eligible handler. complete persists only for an already consumed entry, idempotently accepting identical results and quarantining conflicts. Recovery of an unresolved outcome never automatically repeats an effect.

joinDelivery is a read of the trusted delivery and reservation by the exact authenticated worker, owner epoch, downstream grant, request, target and digest. Never create a reservation in this call. NEW means this recorded delivery can compete for consumption. observe is the reauthorized non-creating read for original waiters. It returns IN_FLIGHT or COMPLETE, never NEW. Both reject missing or unauthorized rows, and neither can authorize an effect by itself. See DEV-R03.

rejectBeforeConsume attempts a conditional terminal denial of a NEW, still RESERVED dispatch. Compare dispatch key, digest, original owner and revision under the same serialized fence as consume. Persist the safe failure and release its durable quota atomically. Return true on this winning transition or identical committed pre-consume denial. Return false on a different winning transition or changed owner. No caller may infer non-delivery from false or an indeterminate write. A worker must never run after a terminal denial.

```java
package io.github.izuloom.korda.device;

import java.util.concurrent.CompletionStage;

public interface DispatchJournal {
    CompletionStage<Reservation> joinDelivery(Lease owner, Dispatch downstream);
    CompletionStage<Reservation> observe(Dispatch request);
    CompletionStage<Reservation> reserve(Lease owner, Dispatch request);
    CompletionStage<Boolean> consume(Reservation reservation, Lease owner, Decision decision);
    CompletionStage<Void> complete(Reservation reservation, DispatchResult result);
    CompletionStage<Boolean> rejectBeforeConsume(Reservation reservation, Lease owner,
                                                   Problem failure);
}
```

Verification · DEV-W03, DEV-W05, DEV-G03, DEV-T04, DEV-D16, DEV-D18.

## Receipt

Require positive sequence and revision, verified IDs and lowercase SHA-256 of exact copied JSON bytes. New delivery connections retain immutable body and identity. A transport receipt does not itself prove a physical outcome.

```java
package io.github.izuloom.korda.device;

public record Receipt(String streamId, long seq, String receiptId, long revision, String digest, byte[] payload) {}
```

Verification · DEV-W04, DEV-G04, EXD-09.

## Ack

Acknowledge a durable contiguous prefix. Value zero marks no committed items. Ignore a stale or impossibly high acknowledgment without dropping outbox data.

```java
package io.github.izuloom.korda.device;

public record Ack(String streamId, long through) {}
```

Verification · DEV-W04, DEV-G04, EXD-09.

## ReceiptInbox

Recheck sender and stream authorization, persist immutable bytes and both unique indexes transactionally, then acknowledge the committed contiguous prefix. Reject conflicting duplicates with IDEMPOTENCY_CONFLICT and quarantine the stream. The caller retains all unacknowledged data across failures. Bind delivery to the actual presenting connection. positions reads only the current authorized contiguous prefixes for 0…64 requested streams in sorted order, including zero for an authorized empty stream. Never create receipts from a cursor. DEV-R04 and DEV-R05 cover both operations.

```java
package io.github.izuloom.korda.device;

import java.util.concurrent.CompletionStage;

import java.util.List;

public interface ReceiptInbox {
    CompletionStage<Ack> accept(Principal sender, Lease delivery, Receipt receipt);
    CompletionStage<List<Ack>> positions(Principal sender, Lease delivery, List<Ack> requested);
}
```

Verification · DEV-W04, DEV-G04, EXD-09.

## Error and compatibility ledger

`INVALID_ARGUMENT` rejects malformed data. `UNSUPPORTED` rejects a known but unavailable capability. `ACCESS_DENIED` covers hidden and unauthorized resources. `APPROVAL_REQUIRED` pauses before any effect. `IDEMPOTENCY_CONFLICT` marks inconsistent reuse. `RESYNC_REQUIRED` invalidates a filtered catalog cursor. `DEADLINE_EXCEEDED` ends the caller wait. `UNKNOWN` requires reconciliation. `INTERNAL` is a sanitized local failure. All are non-retryable with zero delay. Only `BUSY`, `OFFLINE` and `STALE_ROUTE` before possible dispatch set retryable=true with 1000 ms default. A peer cannot grant retries by changing a field. Cover each code by an independent negative subcase under DEV-P02, DEV-G02, DEV-G03 and DEV-T04 as applicable.

The registered service invocation bridge is the sole typed dispatch route between published artifacts. Evidence destruction and service invocation are explicit public operations, so consumers need no package access, reflection or source sharing. DEV-W01 must compile every signature, instantiate all values and invoke each handler from a separate Java 17 consumer. DEV-NATIVE repeats the contract behavior without fallback. Wire changes require the old and new peer checks in DEV-INTEROP.

## ReceiptReplay

The connector host owns its durable outbound positions. At each connection, pending returns an immutable sorted list of active stream IDs and last confirmed contiguous positions, after completing any host-only snapshot refresh. The list must fit the current registration or Resume message. prepare verifies the exact immutable pending row and records the offered upper bound before a send. It returns the durable highest offered sequence on that stream. reconcile validates the observed remote prefixes against local durable evidence and refreshes via the authorized host path when requested. Never advance an execution journal on a Snapshot alone. All three methods are scoped to the configured principal and endpoint. A host with no receipts returns no positions, rejects prepare with UNSUPPORTED and accepts only an empty, non-refresh observation.

```java
package io.github.izuloom.korda.device;

import java.util.List;
import java.util.concurrent.CompletionStage;

public interface ReceiptReplay {
    CompletionStage<List<Ack>> pending(Endpoint instance);
    CompletionStage<Long> prepare(Lease delivery, Receipt receipt);
    CompletionStage<Void> reconcile(Lease delivery, List<Ack> observed, boolean refreshRequired);
}
```

Verification · DEV-R04, DEV-R05.

## Transfer negotiation

TransferOffer uses request and transfer IDs, an explicit direction relative to the connector, length 0…1099511627776, lowercase SHA-256, positive UTC expiry and opaque grant. TransferBroker is a host SPI for the accepted lease and principal. Its ready operation only reserves immutable metadata with the configured host. Return exactly 4194304 for the v1 part size. Never return a redirect or content. Reject unauthorized or changed offers before creating a second reservation. Rejection of a disabled broker yields UNSUPPORTED only for an authorized caller. See DEV-R06.

```java
package io.github.izuloom.korda.device;

public record TransferOffer(String requestId, String transferId, Direction directionOfBytes,
                            long length, String digest, long expiresMs, String grantRef) {
    public enum Direction { UPLOAD, DOWNLOAD }
}
```

```java
package io.github.izuloom.korda.device;

import java.util.concurrent.CompletionStage;

public interface TransferBroker {
    CompletionStage<Long> ready(Principal caller, Lease delivery, TransferOffer offer);
}
```
