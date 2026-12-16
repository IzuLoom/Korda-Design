# execution-device public Java declarations

EXD-C01 revision 4 · declaration revision 3 · `io.github.izuloom.korda:execution-device:0.1.0` · Java 25 baseline · execution wire v1.

Each unit is a declaration specimen only. The descriptions are Javadoc obligations for each listed member, including canonical record constructors and accessors. The only other public Korda types are imported from the exact 0.1.0 releases of workspace, execution-api and device-contracts. Domain-specific CallContext, CancelAck, Observation and ExecutionException always come from execution-api. Jackson Core 3.3.0 is private. No implementation types, credentials, file paths or remote exception classes cross these signatures.

Factories return thread-safe instances. No unchecked nulls or null elements. Throw NullPointerException for null local input, IllegalArgumentException for invalid local shapes and IllegalStateException for lifecycle violations. Represent missing values as Optional.empty(). Positive integer revisions, whole milliseconds, lowercase 64-digit SHA-256 strings and case-sensitive DEV-C01 IDs apply unless a stricter execution-api contract governs. Copy buffers before scheduling and on output. Keep lists immutable and diagnostics free of identifiers, permissions, application data and peer text. Public synchronous accessors only return bound values or views and do no I/O. All remote work occurs off callbacks. Operational failures complete an exceptional stage using execution-api ExecutionException.of with the EXD-C01 safe mapping. A successful CompletionStage<Void> has the standard null result.

## RemoteExecution

Bind exactly one resolved endpoint, authenticated device client and scoped route store. No implicit connection, local resolver or device fallback. The factory borrows the client, policy, store, exchange, clock, timer and executor. outputs exposes authorized range reads from that target only. transfers returns its HTTPS receiver view. artifacts returns filtered immutable version operations, always denies collect and requires explicit authority for export and expire. observation reads the latest authorized coordinator state without changing execution. closeAsync atomically stops admission, detaches observers, drains owned callbacks and returns the same completion on every call. close waits for this only on the administrative caller. Close never sends a cancel or terminates borrowed services.

```java
package io.github.izuloom.korda.execution.device;

import io.github.izuloom.korda.device.DeviceClient;
import io.github.izuloom.korda.device.Endpoint;
import io.github.izuloom.korda.execution.ArtifactStore;
import io.github.izuloom.korda.execution.CallContext;
import io.github.izuloom.korda.execution.ExecutionId;
import io.github.izuloom.korda.execution.ExecutionService;
import io.github.izuloom.korda.execution.Observation;
import io.github.izuloom.korda.execution.OutputReader;
import io.github.izuloom.korda.execution.TransferService;
import java.time.Clock;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;
import java.util.concurrent.ScheduledExecutorService;

public interface RemoteExecution extends ExecutionService, AutoCloseable {
    static RemoteExecution open(Endpoint target, DeviceClient client, GrantResolver grants,
                                RouteStore routes, Exchange exchange, Clock utc,
                                ScheduledExecutorService timer, Executor io) { throw new UnsupportedOperationException(); }
    OutputReader outputs();
    TransferService transfers();
    ArtifactStore artifacts();
    CompletionStage<Observation> observation(ExecutionId id, CallContext context);
    CompletionStage<Void> closeAsync();
    @Override void close();
}
```

Verification · EXD-01, EXD-03 through EXD-08, EXD-10 through EXD-13.

## DeviceExecutionEndpoint

Borrow a single authenticated self identity, restricted executor, approvals, journal, evidence and transfer services, scoped stores, policy, sender, clock and worker executor. Host must attest that the executor and journal reference the same target and launch authority. bind registers all nine EXD-C01 method descriptors once on the startup thread before Services freezes. Fail startup on collision and discard the unexposed table. recover reads the next stable page of unresolved routes and outbox entries, limit 1…256 total, returning the number examined. Use the execution journal for facts and replay identical delivery bytes only. No launch, input write or approval in recovery. Serialize distinct recovery calls in arrival order, each with its own budget. Continue both persisted keysets and alternate the preferred lane after each examined row, including limit 1. Bound a missing receipt reply and durably defer it. The two close operations follow the same ownership and idempotency contract as RemoteExecution. A bound handler called after closure rejects admission.

```java
package io.github.izuloom.korda.execution.device;

import io.github.izuloom.korda.device.Endpoint;
import io.github.izuloom.korda.device.Services;
import io.github.izuloom.korda.execution.ApprovalPort;
import io.github.izuloom.korda.execution.ArtifactStore;
import io.github.izuloom.korda.execution.ExecutionJournal;
import io.github.izuloom.korda.execution.ExecutionService;
import io.github.izuloom.korda.execution.OutputReader;
import io.github.izuloom.korda.execution.TransferService;
import java.time.Clock;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;

public final class DeviceExecutionEndpoint implements AutoCloseable {
    private DeviceExecutionEndpoint() { throw new UnsupportedOperationException(); }
    public static DeviceExecutionEndpoint open(Endpoint self, ExecutionService restricted,
                                               ApprovalPort approvals, ExecutionJournal journal,
                                               OutputReader outputs, TransferService transfers,
                                               ArtifactStore artifacts, GrantResolver grants,
                                               RouteStore routes, Exchange exchange,
                                               ReceiptSender sender, Clock utc, Executor io) { throw new UnsupportedOperationException(); }
    public void bind(Services services) { throw new UnsupportedOperationException(); }
    public CompletionStage<Integer> recover(int limit) { throw new UnsupportedOperationException(); }
    public CompletionStage<Void> closeAsync() { throw new UnsupportedOperationException(); }
    @Override public void close() { throw new UnsupportedOperationException(); }
}
```

Verification · EXD-01 through EXD-09, EXD-12.

## GrantResolver

tenant returns the verified tenant of a live authority. approved retrieves the complete immutable existing approval and never creates consent. issue returns an opaque reference for an exact operation ID from the nine-entry method table, endpoint, execution ID, inner SHA-256, DEV-C01 dispatch digest, host identity, call key and expiry. resolve verifies those facts, current epoch, trace and trusted forwarded principal, then returns the bound ID and attenuated execution context. Allow a second live resolution of this exact invocation after an asynchronous load. A narrowed deadline is the minimum of live host, grant and operation limits. confirmRestricted attests the exact service, endpoint and live sandbox capability before plan and immediately before submit. False or absence of proof produces ISOLATION_UNAVAILABLE before a launch. Never build authority from peer fields alone. watchWriter atomically verifies and subscribes to the authenticated submit connection and grant while the InvocationContext is live. Return a separate loss signal tied to the exact execution, subject, endpoint and connection epoch, without retaining invocation callbacks. Fail closed on a missing watcher.

```java
package io.github.izuloom.korda.execution.device;

import io.github.izuloom.korda.device.Endpoint;
import io.github.izuloom.korda.device.InvocationContext;
import io.github.izuloom.korda.execution.ApprovedPlan;
import io.github.izuloom.korda.execution.CallContext;
import io.github.izuloom.korda.execution.ExecutionId;
import io.github.izuloom.korda.execution.ExecutionService;
import java.util.concurrent.CompletionStage;

public interface GrantResolver {
    CompletionStage<String> tenant(CallContext context);
    CompletionStage<ApprovedPlan> approved(String planId, CallContext context);
    CompletionStage<String> issue(String operation, Endpoint target, ExecutionId executionId,
                                  String inputDigest, String dispatchDigest,
                                  CallContext authority);
    CompletionStage<ResolvedGrant> resolve(String operation, InvocationContext invocation,
                                           String inputDigest, String dispatchDigest);
    CompletionStage<WriterLease> watchWriter(InvocationContext invocation, ExecutionId id,
                                              CallContext context);
    CompletionStage<Boolean> confirmRestricted(Endpoint target, ExecutionService service,
                                               CallContext context);
}
```

Verification · EXD-02, EXD-04, EXD-05, EXD-08, EXD-10, EXD-V07.

## ResolvedGrant

Host-authenticated immutable binding. Require a non-null original execution ID and a non-null reduced execution-api context for this invocation. No credential material. Compare the complete binding again after a referenced load and before any execution call. Redact diagnostic rendering.

```java
package io.github.izuloom.korda.execution.device;

import io.github.izuloom.korda.execution.CallContext;
import io.github.izuloom.korda.execution.ExecutionId;

public record ResolvedGrant(ExecutionId executionId, CallContext context) {}
```

Verification · EXD-R01, EXD-R02.

## WriterLease

The worker owns this single-use observation of a live writer binding. active is an immediate monotone flag, false by the time loss is signalled. lost returns the same non-cancellable observation of disconnect, owner replacement, lease expiry, revoked authority, failure of the watcher or close, including loss before subscription. An exceptional completion also seals input. close is idempotent and unregisters this watcher only. Closing never closes the transport or invokes process cancellation.

```java
package io.github.izuloom.korda.execution.device;

import java.util.concurrent.CompletionStage;

public interface WriterLease extends AutoCloseable {
    boolean active();
    CompletionStage<Void> lost();
    @Override void close();
}
```

Verification · EXD-V03, EXD-V07.

## Route

One durable local view per authorized execution. Copy stdin from the verified command and keep it immutable. submitClaimed starts false and can change only once to true in a successful route CAS. The flag proves neither admission nor process creation. Bind tenant, subject reference, ID, target from workspace, workspace generation, approved epoch, digests, plan and expiry immutably. Validate positive epoch and revision. A present cursor follows the execution-api opaque cursor format. receiptRevision is zero only for absent receiptId, positive otherwise. Record later receipt revisions only after verifying matching identity and effect. Never infer a target outcome from this record's observation.

```java
package io.github.izuloom.korda.execution.device;

import io.github.izuloom.korda.execution.ExecutionId;
import io.github.izuloom.korda.execution.InputMode;
import io.github.izuloom.korda.execution.Observation;
import io.github.izuloom.korda.workspace.WorkspaceRef;
import java.time.Instant;
import java.util.Optional;

public record Route(String tenant, String subjectRef, ExecutionId executionId, WorkspaceRef workspace, InputMode stdin, String specDigest, String policyDigest, String planId, long approvedEpoch, Instant expiresAt, long revision, boolean submitClaimed, Observation observation, Optional<String> cursor, Optional<String> receiptId, long receiptRevision) {}
```

Verification · EXD-03, EXD-04, EXD-05, EXD-09.

## RouteStore

Authenticate and scope each store instance to one tenant. get and forPlan use unique execution and plan indexes and return empty for absent authorized records, never for an authority outage. compareAndSet persists both indexes atomically. Insert only with expected=0 and revision=1. Update only with a matching revision and next revision exactly one greater, preserving immutable identity. Return false for a concurrent writer, reread before deciding. Reject incompatible identity or plan reuse with IDEMPOTENCY_CONFLICT. pending starts with Optional.empty(), limit 1…256. Scan the fixed insertion ceiling by unsigned UTF-8 execution ID. Recheck freshness before acting on each row. receipt reauthorizes read on the bound route and returns an exact positive revision from the committed coordinator inbox at or below its contiguous watermark. Return empty only if that authorized revision has yet to commit contiguously. A denied, expired, corrupt, pruned or unavailable read fails explicitly. recovery reads the authoritative worker checkpoint. advance compares its revision and writes the next revision exactly one greater. CAS loss returns false and requires a fresh read. Bind each worker checkpoint to the tenant, exact target tuple and journal partition.

```java
package io.github.izuloom.korda.execution.device;

import io.github.izuloom.korda.execution.CallContext;
import io.github.izuloom.korda.execution.ExecutionId;
import io.github.izuloom.korda.execution.ExecutionReceipt;
import java.util.Optional;
import java.util.concurrent.CompletionStage;

public interface RouteStore {
    CompletionStage<Optional<Route>> get(ExecutionId executionId);
    CompletionStage<Optional<Route>> forPlan(String planId);
    CompletionStage<Boolean> compareAndSet(long expectedRevision, Route next);
    CompletionStage<RoutePage> pending(Optional<String> cursor, int limit);
    CompletionStage<Optional<ExecutionReceipt>> receipt(ExecutionId id, long revision,
                                                         CallContext context);
    CompletionStage<RecoveryPosition> recovery();
    CompletionStage<Boolean> advance(long expectedRevision, RecoveryPosition next);
}
```

Verification · EXD-04, EXD-05, EXD-06, EXD-09, EXD-V04, EXD-V11, EXD-V12.

## RecoveryPosition

Worker checkpoint independent of route and receipt revisions. Start at revision 0, both continuations empty and outboxFirst=false. A present routeNext continues RouteStore.pending. A present outboxNext continues ExecutionJournal.outbox. Neither token confers authority. Require nonnegative revisions, nonempty canonical unpadded base64url tokens when present and an immutable copy of both positions. outboxFirst selects the next preferred lane.

```java
package io.github.izuloom.korda.execution.device;

import java.util.Optional;

public record RecoveryPosition(long revision, Optional<String> routeNext,
                               Optional<String> outboxNext, boolean outboxFirst) {}
```

Verification · EXD-V04, EXD-V11, EXD-V12.

## RoutePage

Return 0…limit routes in strict key order up to the initial insertion ceiling. A missing next cursor ends the sweep. Bind next to tenant, target partition, ceiling and the last returned key. Resume across restart and arbitrarily slow sweeps. A corrupted token fails explicitly and needs an audited checkpoint reset.

```java
package io.github.izuloom.korda.execution.device;

import java.util.List;
import java.util.Optional;

public record RoutePage(List<Route> values, Optional<String> next) {}
```

Verification · EXD-05, EXD-09.

## DocumentRef

Immutable reference to authorized metadata bytes. Treat objectId as opaque. Purpose is the exact EXD-C01 input/output schema ID. Require 1…8388608 bytes and exact lowercase digest. Check expiry at use. A short-lived reference never substitutes for durable receipt retention.

```java
package io.github.izuloom.korda.execution.device;

import java.time.Instant;

public record DocumentRef(String objectId, String purpose, long length, String sha256, Instant expiresAt) {}
```

Verification · EXD-02, EXD-08, EXD-10.

## Exchange

store keeps exact metadata bytes at the configured HTTPS origin for at most 15 minutes and no longer than authority validity. For execution.write.in.v1 require one-shot in-memory storage, at most 30 s and destruction at first read. load checks target, tenant, subject, scope, purpose, freshness, length and digest before returning an owned copy. Never follow redirects or nested references. transfers and artifacts return receiver-bound views governed by the EXD-C01 HTTPS profile. No implicit expansion, retries of uncertain writes or exposure of private host services.

```java
package io.github.izuloom.korda.execution.device;

import io.github.izuloom.korda.device.Endpoint;
import io.github.izuloom.korda.execution.ArtifactStore;
import io.github.izuloom.korda.execution.CallContext;
import io.github.izuloom.korda.execution.TransferService;
import java.util.concurrent.CompletionStage;

public interface Exchange {
    CompletionStage<DocumentRef> store(Endpoint target, String purpose, byte[] payload,
                                        CallContext context);
    CompletionStage<byte[]> load(Endpoint target, DocumentRef ref, CallContext context);
    TransferService transfers(Endpoint target);
    ArtifactStore artifacts(Endpoint target);
}
```

Verification · EXD-02, EXD-08, EXD-10 through EXD-13.

## ReceiptSender

Deliver one immutable DEV-C01 receipt to the configured authenticated receiver. The receiver verifies identity, route and both digest layers before durable inbox commit. Return a committed contiguous prefix only. A retry retains stream ID, sequence, receipt ID, revision and exact bytes. The worker owns acknowledgement validation and execution journal compaction. A failed or mismatched Ack never advances the local watermark. Bound transport resources and abandon the wait within 5 s. An uncertain send can be redelivered with the same bytes.

```java
package io.github.izuloom.korda.execution.device;

import io.github.izuloom.korda.device.Ack;
import io.github.izuloom.korda.device.Receipt;
import java.util.concurrent.CompletionStage;

public interface ReceiptSender {
    CompletionStage<Ack> send(Receipt receipt);
}
```

Verification · EXD-03, EXD-05, EXD-09.

## Inherited member contracts and verification

Do not redeclare inherited execution-api signatures with local mirror types. The following mapping also fixes Javadoc and tests for the returned handles and borrowed ports.

| Java operation | Binding and terminal condition | Required cases |
| --- | --- | --- |
| `ExecutionService.plan` | Compare endpoint, workspace, execution digest and SANDBOX_REQUIRED before dispatch. Persist an eligible decision and the original epoch before permitting submit. A denial creates no usable route. | EXD-01, EXD-02, EXD-04 |
| `submit` | Read the host approval by plan ID. Require equal scope, target, epoch, policy, evidence, expiry and authorized subject. After admission attach the existing ID. Never resubmit on transport loss. | EXD-03, EXD-04, EXD-05 |
| `inspect`, `reconcile` | Bind query and reconcile to the original execution. Require read permission and emit no effect. Retain UNKNOWN when the target cannot corroborate a result. | EXD-05, EXD-09 |
| `attach`, `ExecutionHandle.events` | Send the immutable floor and current after separately. Require target-side resolution, 1…64 events per page, positive demand and one subscriber. On cursor loss require snapshot recovery. Detach never stops work. | EXD-06 |
| `cancel` | Send one separately authorized cancel with the execution reason and grace. Preserve the execution cancellation status and actual result. No transport CancelAck conversion. | EXD-07 |
| `ExecutionHandle.id`, `completion` | Expose the original ID and authorized receipt revision 1 via query or RouteStore.receipt. Poll at 250 ms doubling to 5 s. Unresolvable loss terminates the waiter with UNKNOWN only. | EXD-03, EXD-05, EXD-09 |
| `write`, `closeInput` | Permit only the original live writer. Confirm sequence and exact position. Ambiguous flush seals the writer and yields INPUT_UNKNOWN. EOF after a settled write is idempotent. | EXD-08 |
| `OutputReader.read` | Use the output operation with exact channel, offset, maxBytes and fresh permissions. Respect raw-output policy and truncation. | EXD-03, EXD-10 |
| `TransferService.begin, putPart, status, commit, abort` | HTTPS only. Enforce 4 MiB parts, exact final remainder and length, full SHA-256 verification, then atomic publication. Abort cannot remove committed bytes. | EXD-11, EXD-12 |
| `ArtifactStore.list, open, export, expire, collect` | Authorize every operation on the exact target and version. Reject remote collect unconditionally. Reject a changed validator or destination before visible bytes move. | EXD-12, EXD-13 |

The separate worker and submitter consumer applications must compile against these signatures without an implementation dependency in the bridge POM. Execute identical negative and positive cases under JVM and Native Image in EXD-E. A missing host capability leaves its positive lane open.
