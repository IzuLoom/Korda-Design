# execution-api public Java declarations

Candidate API revision 3. Java 25, compiled with JDK 27. Each Java fence is one source unit for an isolated declaration check. Throwing bodies only make signatures compilable. They describe no runtime path. Implement only the public surface specified here and the corresponding behavior in the design contract.

Read the Execution contract's Canonical inputs and authorization, Coordinator and host SPI, Lifecycle and races, and Stream, measurement and file contracts together. No runner, MXC, AI or transport dependency. All fields, arguments and collection elements are required and non-null. Reject nulls with NullPointerException, invalid shape with IllegalArgumentException before I/O. Defensive-copy collections and byte arrays on entry, expose immutable collections and return fresh bytes. Binary equality and hash use contents. Optional absence is explicit. IDs match `[A-Za-z0-9_-]{1,128}` unless a dedicated grammar is given. Use lowercase 64-character SHA-256 hex for digests. UTC instants and durations have whole millisecond precision. Default duration bounds are 1–86400000 ms. No implicit default values.

Ordinary service methods return thread-safe stages. Complete failures exceptionally with this package's ExecutionException. Cancelling a waiter or Flow subscription never stops the execution. Synchronous store, policy and workspace ports run on bounded host workers, never subscriber, websocket or scheduler callbacks. Serialize state transitions by fenced CAS per execution. Preserve independent progress for I/O and cleanup. All binary and serialized values remain versioned as in the contract.

For each type, the text immediately below its heading is the Javadoc obligation and maps the named members and compiler-generated record or enum members to the indicated acceptance scenarios. A public record declares its public canonical constructor with exactly the component list, a public zero-argument accessor of the declared type for each component, and value equality, hash and string rendering. Compare binary components by contents. Render records as the simple type name plus `[redacted]`. Use normal enum `values()` and `valueOf(String)`. Persist exact names, never ordinals. No additional overloads, setters, builders or checked exceptions. Utility constructors are private.

## CallContext

XA-A/B. Require nonempty subject and replay key each ≤256 UTF-8 bytes with no control characters, at most 256 such scope tokens, valid trace and request IDs and a UTC absolute deadline. Reject expired authorization at access time. An empty scope set confers no permission.

```java
package io.github.izuloom.korda.execution;

import java.time.Instant;
import java.util.Set;

public record CallContext(String subject, Set<String> scopes, String traceId, String requestId,
                   Instant deadline, String idempotencyKey) {}
```

## Problem

XA-A/B/F. Bound code to `[A-Z][A-Z0-9_]{0,63}`, safe message to 512 UTF-8 bytes and details to 16 entries with keys ≤64 and values ≤256 UTF-8 bytes. No control characters or credentials. A retry hint requires retryable=true and 1–60000 ms. The exception boundary further restricts the visible values.

```java
package io.github.izuloom.korda.execution;

import java.time.Duration;
import java.util.Map;
import java.util.Optional;

public record Problem(String code, String message, boolean retryable, Optional<Duration> retryAfter,
               String traceId, Map<String,String> details) {}
```

## ExecutionId

XA-B/E. Stable, caller-assigned process-effect ID scoped to the exact target. It is distinct from a request ID, job ID or grant ID. Reuse cannot authorize another start.

```java
package io.github.izuloom.korda.execution;

public record ExecutionId(String value) {}
```

## Cursor

XA-F. Opaque, unpadded base64url, maximum 512 characters. Empty starts replay at the original first event if retained. A nonempty token must match subject, scope, execution and retention epoch.

```java
package io.github.izuloom.korda.execution;

public record Cursor(String value) {}
```

## ExecutionMode

XA-B, XL-A, XS-A. Explicit immutable trust choice. The backend must match at admission. A refused restricted request can never become trusted.

```java
package io.github.izuloom.korda.execution;

public enum ExecutionMode { LOCAL_TRUSTED, SANDBOX_REQUIRED }
```

## Channel

XA-G. Independent raw byte streams. Each has its own offsets, retention, digest and EOF.

```java
package io.github.izuloom.korda.execution;

public enum Channel { STDOUT, STDERR }
```

## InputMode

XA-H. CLOSED sends EOF immediately. STREAM permits one authorized original writer.

```java
package io.github.izuloom.korda.execution;

public enum InputMode { CLOSED, STREAM }
```

## Overflow

XA-G. GAP drains and hashes after prefix exhaustion. TERMINATE starts stopping and continues to drain.

```java
package io.github.izuloom.korda.execution;

public enum Overflow { GAP, TERMINATE }
```

## Phase

XA-C/D/E. Durable target phase. Follow Lifecycle and races, changing it only under journal CAS. RECORDED is terminal.

```java
package io.github.izuloom.korda.execution;

public enum Phase { PLANNED, REJECTED, QUEUED, STARTING, RUNNING, STOPPING, FINALIZING, RECORDED }
```

## Observation

XA-E/F. Coordinator confidence independent of the target phase. Disconnection alone never proves cancellation or exit.

```java
package io.github.izuloom.korda.execution;

public enum Observation { OBSERVED, DISCONNECTED, RECONCILING, UNKNOWN }
```

## Outcome

XA-D. Classify by actual exit, required products, timeout and effective intervention. Cleanup status is orthogonal.

```java
package io.github.izuloom.korda.execution;

public enum Outcome { SUCCEEDED, FAILED, CANCELLED, TIMED_OUT }
```

## Cleanup

XA-D/E. CLEAN requires evidence. Outstanding obligations are CLEANUP_PENDING, even when the process succeeds.

```java
package io.github.izuloom.korda.execution;

public enum Cleanup { CLEAN, CLEANUP_PENDING }
```

## Cancellation

XA-C/D. Server registration, target receipt and confirmed stop are distinct. ALREADY_FINISHED preserves the actual outcome. UNKNOWN requires reconciliation.

```java
package io.github.izuloom.korda.execution;

public enum Cancellation { REGISTERED, RECEIVED, STOPPED, ALREADY_FINISHED, UNKNOWN }
```

## ToolRef

XA-A, XL-A, XS-A. An immutable catalog ID and content digest, never a path or a search token.

```java
package io.github.izuloom.korda.execution;

public record ToolRef(String toolId, String digest) {}
```

## Command

XA-A, XL-A/B, XS-A. Exact tokens in order, cwd, versioned references, stdin and optional script. Apply the argument limits and environment restrictions of Canonical inputs. No implicit shell. Script presence requires an approved interpreter.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.BlobRef;
import io.github.izuloom.korda.workspace.FileRef;
import java.util.List;
import java.util.Map;
import java.util.Optional;

public record Command(ToolRef tool, List<String> argv, FileRef cwd, Map<String,String> environmentRefs,
               InputMode stdin, Optional<BlobRef> script) {}
```

## Bound

XA-A, XS-A. Nonempty policy value with explicit enforcement requirement. Validate syntax when bound to its concrete ResourceRequest dimension. Reject mutable profile aliases.

```java
package io.github.izuloom.korda.execution;

public record Bound(String value, boolean required) {}
```

## ResourceRequest

XA-A, XS-A. Empty optionals mean unrequested. Validate the dimension grammar from Canonical inputs, positive byte/count values, CPU period 1000–1000000 µs, canonical selector or network profile. No unbounded sentinel.

```java
package io.github.izuloom.korda.execution;

import java.util.Optional;

public record ResourceRequest(Optional<Bound> cpuQuota, Optional<Bound> memoryBytes,
                       Optional<Bound> gpuSelector, Optional<Bound> pids,
                       Optional<Bound> diskBytes, Optional<Bound> networkPolicy,
                       Optional<Bound> vramBytes) {}
```

## OutputPolicy

XA-G. Require 1–1073741824 bytes independently per channel and explicit overflow handling. Suggested 8388608 with GAP is a caller choice only.

```java
package io.github.izuloom.korda.execution;

public record OutputPolicy(long bytesPerChannel, Overflow overflow) {}
```

## ArtifactSpec

XA-K. A unique logical name matching the ID grammar, ARTIFACTS area file, registered media type in lowercase ASCII type/subtype form without parameters, max bytes 1–1099511627776 and explicit requirement flag. Required collection failure fails the execution.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.FileRef;

public record ArtifactSpec(String name, FileRef source, String mediaType, long maxBytes, boolean required) {}
```

## ExecutionSpec

XA-A/B. Validate the entire graph before admission. Each path shares the exact workspace and generation. Reject duplicate logical names, conflicting destinations and an encoded spec over 1 MiB. Require both time budgets explicitly. Normalize nothing that would change execution identity.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.BlobRef;
import io.github.izuloom.korda.workspace.FileRef;
import io.github.izuloom.korda.workspace.WorkspaceRef;
import java.time.Duration;
import java.util.List;
import java.util.Map;

public record ExecutionSpec(ExecutionId executionId, WorkspaceRef workspace, Command command,
                     Map<FileRef,BlobRef> inputs, ResourceRequest resources, OutputPolicy output,
                     List<ArtifactSpec> artifacts, ExecutionMode mode,
                     Duration queueTimeout, Duration runTimeout) {}
```

## PlanDecision

XA-B. Immutable evaluation, selected workspace and evidence binding. A populated denial carries no usable grant. The expiry is the earliest trusted bound.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.WorkspaceRef;
import java.time.Instant;
import java.util.Optional;

public record PlanDecision(String planId, String specDigest, WorkspaceRef workspace, String policyDigest,
                    String evidenceDigest, Instant expiresAt, Optional<Problem> denial) {}
```

## ApprovedPlan

XA-B. Host-issued authorization reference and exact approved identifiers, digests and deadline. Every submit resolves against the authoritative registry. The constructor conveys no authority.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.WorkspaceRef;
import java.time.Instant;

public record ApprovedPlan(String planId, String specDigest, WorkspaceRef workspace, String policyDigest,
                    String evidenceDigest, String authorizationRef, Instant expiresAt) {}
```

## CancelRequest

XA-C/D. Require an uppercase safe reason code matching the Problem code grammar. Grace is 0–30000 ms, capped by the remaining budget.

```java
package io.github.izuloom.korda.execution;

import java.time.Duration;

public record CancelRequest(String reason, Duration grace) {}
```

## CancelAck

XA-C/D. Report status and current positive journal revision. Never synthesize a stop result from mere local acceptance.

```java
package io.github.izuloom.korda.execution;

public record CancelAck(Cancellation status, long revision) {}
```

## ProcessView

XA-D/E. Immutable target-side process snapshot. Parent and positive PID are optional diagnostics. While running, exit code and signal are absent. Otherwise at most one is present. A PID alone is insufficient for ownership.

```java
package io.github.izuloom.korda.execution;

import java.time.Instant;
import java.util.Optional;
import java.util.OptionalInt;
import java.util.OptionalLong;

public record ProcessView(String processRef, Optional<String> parent, Instant startedAt,
                   OptionalLong pid, boolean running, OptionalInt exitCode, OptionalInt signal) {}
```

## ResourceSample

XA-I. Record positive interval, scope, UTC sample instant and source plus nonnegative observed counters and explicit missing names. The disjoint sets cover the nine metrics in Stream, measurement and file contracts. A missing sample cannot become zero.

```java
package io.github.izuloom.korda.execution;

import java.time.Duration;
import java.time.Instant;
import java.util.Map;
import java.util.Set;

public record ResourceSample(String scope, Instant sampledAt, Duration interval,
                      Map<String,Long> observations, String source, Set<String> missing) {}
```

## ArtifactManifest

XA-K. Bind ID, positive version, source execution, logical name, media type, immutable bytes, origin, authorization reference and expiry. Origin is opaque and unavailable does not imply zero bytes.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.BlobRef;
import java.time.Instant;

public record ArtifactManifest(String artifactId, long version, ExecutionId executionId, String name,
                        String mediaType, BlobRef blob, String origin, String authorizationRef,
                        Instant expiresAt, boolean available) {}
```

## ChannelEnd

XA-G. Require 0 ≤ retained ≤ observed. If observed exceeds retained, truncated must be true. Both SHA-256 digests describe actual bytes even if EOF is missing. No omitted suffix can be reported as complete.

```java
package io.github.izuloom.korda.execution;

public record ChannelEnd(long observed, long retained, boolean truncated, boolean eof,
                  String observedDigest, String retainedDigest) {}
```

## ExecutionReceipt

XA-D/E/F/K. Stable ID and revision starting at one. Require both channel end values, including empty digests on no launch. A missing start prohibits fabricated exit information. Keep cleanup independent. Retain original outcome on all later revisions.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.WorkspaceRef;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.OptionalInt;

public record ExecutionReceipt(String receiptId, long revision, ExecutionId executionId,
                        String specDigest, WorkspaceRef workspace, String policyDigest,
                        Optional<Instant> startedAt, Instant endedAt, Outcome outcome,
                        OptionalInt exitCode, OptionalInt signal, Map<Channel,ChannelEnd> output,
                        List<ResourceSample> summary, List<ArtifactManifest> artifacts,
                        Cleanup cleanup, Optional<Problem> problem, String evidenceDigest) {}
```

## ExecutionSnapshot

XA-E/F. One committed view of the target with a positive revision, current observation and authorized cursor. Include receipt exactly for RECORDED. If present its ID must match.

```java
package io.github.izuloom.korda.execution;

import java.util.Optional;

public record ExecutionSnapshot(ExecutionId id, long revision, Phase phase, Observation observation,
                         Optional<ProcessView> process, Cursor cursor, Optional<ExecutionReceipt> receipt) {}
```

## Reconciliation

XA-E. Return the verified snapshot with all unresolved obligation codes. UNKNOWN never implies restart permission.

```java
package io.github.izuloom.korda.execution;

import java.util.List;

public record Reconciliation(ExecutionSnapshot snapshot, List<String> outstanding) {}
```

## InputChunk

XA-H. Sequence starts at one, 1–65536 bytes. The constructor and bytes accessor copy. Never retain content in event history.

```java
package io.github.izuloom.korda.execution;

public record InputChunk(long seq, byte[] bytes) {}
```

## WriteAck

XA-H. Positive sequence with positive cumulative acknowledged-through byte offset. Pipe delivery never implies consumption.

```java
package io.github.izuloom.korda.execution;

public record WriteAck(long seq, long acceptedThrough) {}
```

## OutputChunk

XA-G. Nonnegative raw start offset, 0–65536 bytes, explicit EOF and truncation. Copy on construction and access. An empty, nonterminal range is a live tail.

```java
package io.github.izuloom.korda.execution;

public record OutputChunk(Channel channel, long offset, byte[] bytes, boolean eof, boolean truncated) {}
```

## ExecutionEvent

XA-F/G. Require schema version 1, positive contiguous sequence per execution, unique event ID, occurrence time and correlation ID. Optional cause is an event ID. Cursor is observation-specific. Payload is exactly one Detail variant.

```java
package io.github.izuloom.korda.execution;

import java.time.Instant;
import java.util.Optional;

public record ExecutionEvent(int schemaVersion, ExecutionId executionId, long seq, String eventId,
                      Instant occurredAt, String correlationId, Optional<String> causationId,
                      Cursor cursor, Detail detail) {}
```

## Detail

XA-F/G/I/K. Sealed event union with explicit case-sensitive tags equal to the permitted record names. Reject unknown variants before interpreting an effect.

```java
package io.github.izuloom.korda.execution;

public sealed interface Detail permits Changed, OutputAvailable, OutputGap, Sampled, Published, Fault, Recorded {}
```

## Changed

XA-C, XA-F. A new committed phase. The snapshot and event must be from the same transaction.

```java
package io.github.izuloom.korda.execution;

public record Changed(Phase phase) implements Detail {}
```

## OutputAvailable

XA-G. Per-channel nonempty half-open byte range with 0 ≤ from < through. Announce only retained, readable bytes after persistence.

```java
package io.github.izuloom.korda.execution;

public record OutputAvailable(Channel channel, long from, long through) implements Detail {}
```

## OutputGap

XA-G. One nonempty half-open omitted range in the named channel, with 0 ≤ from < through. Signal before the terminal receipt.

```java
package io.github.izuloom.korda.execution;

public record OutputGap(Channel channel, long from, long through) implements Detail {}
```

## Sampled

XA-I. An immutable single-scope resource observation with provenance, never a host-wide allocation.

```java
package io.github.izuloom.korda.execution;

public record Sampled(ResourceSample sample) implements Detail {}
```

## Published

XA-K. The immutable manifest after atomic publication and authorization. No raw path or temporary location.

```java
package io.github.izuloom.korda.execution;

public record Published(ArtifactManifest artifact) implements Detail {}
```

## Fault

XA-D/F. A sanitized, typed operational failure. Preserve trusted correlation. Its presence alone cannot change process state.

```java
package io.github.izuloom.korda.execution;

public record Fault(Problem problem) implements Detail {}
```

## Recorded

XA-E/F. The durable receipt ends the current observation. Later reconciliation revisions are separately available through inspect and receipt delivery.

```java
package io.github.izuloom.korda.execution;

public record Recorded(ExecutionReceipt receipt) implements Detail {}
```

## ExecutionService

`plan` (XA-A/B) evaluates and stores the exact request or denial. `submit` (XA-B/C) verifies a registered grant, atomically reserves and returns the unique accepted handle. Duplicate submissions return an observer with no additional stdin authority. `inspect` (XA-E/F) gives an authorized atomic snapshot. `attach` (XA-F/H) creates an observation-only handle with a replay floor. `cancel` (XA-C/D) durably records a stop request and returns its proven status. `reconcile` (XA-E) rechecks process and receipt identity, without retrying a launch.

```java
package io.github.izuloom.korda.execution;

import java.util.concurrent.CompletionStage;

public interface ExecutionService {
    public CompletionStage<PlanDecision> plan(ExecutionSpec spec, CallContext ctx);
    public CompletionStage<ExecutionHandle> submit(ApprovedPlan plan, CallContext ctx);
    public CompletionStage<ExecutionSnapshot> inspect(ExecutionId id, CallContext ctx);
    public CompletionStage<ExecutionHandle> attach(ExecutionId id, Cursor after, CallContext ctx);
    public CompletionStage<CancelAck> cancel(ExecutionId id, CancelRequest req, CallContext ctx);
    public CompletionStage<Reconciliation> reconcile(ExecutionId id, CallContext ctx);
}
```

## ApprovalPort

`approve` (XA-B) issues only an authenticated authorization for this exact stored decision, valid target, grant and live scope. Reject denial, expiry and mismatches with no side effect. An authorized duplicate returns the previous identical approval while still live. It never creates a second execution.

```java
package io.github.izuloom.korda.execution;

import java.util.concurrent.CompletionStage;

public interface ApprovalPort {
    public CompletionStage<ApprovedPlan> approve(String planId, CallContext ctx);
}
```

## ExecutionHandle

`id` (XA-B) always returns the original identity. `events` (XA-F/G) returns a new single-subscriber publisher honoring demand and its attach floor. `write` and `closeInput` (XA-H) serialize one writer and an idempotent EOF, with sequence and uncertainty handling in the contract. `completion` (XA-D/E) observes the durable initial receipt or explicit ambiguity. Repeated observers cannot release or cancel execution.

```java
package io.github.izuloom.korda.execution;

import java.util.concurrent.CompletionStage;
import java.util.concurrent.Flow;

public interface ExecutionHandle {
    public ExecutionId id();
    public Flow.Publisher<ExecutionEvent> events(Cursor after);
    public CompletionStage<WriteAck> write(InputChunk chunk);
    public CompletionStage<Void> closeInput();
    public CompletionStage<ExecutionReceipt> completion();
}
```

## OutputReader

`read` (XA-G) requires raw-read authority, nonnegative channel offset and maxBytes 1–65536. Return bytes within the retained prefix. At the live tail return an empty nonterminal range. Report an omitted range as OUTPUT_GAP. Reject offsets beyond observed data before scheduling a read.

```java
package io.github.izuloom.korda.execution;

import java.util.concurrent.CompletionStage;

public interface OutputReader {
    public CompletionStage<OutputChunk> read(ExecutionId id, Channel channel, long offset,
                                     int maxBytes, CallContext ctx);
}
```

## ExecutionException

XA-A, XA-B, XA-F. `of` validates the code, trace and retry fields then builds the safe exception documented under Public Java surface. Discard untrusted causes and detail values. `problem` returns the immutable safe problem. Redact unrecognized well-formed codes to UNKNOWN. The exception message is only the accepted code.

```java
package io.github.izuloom.korda.execution;

public final class ExecutionException extends RuntimeException {
    ExecutionException(Problem problem) { throw new UnsupportedOperationException(); }
    public static ExecutionException of(Problem problem) { throw new UnsupportedOperationException(); }
    public Problem problem() { throw new UnsupportedOperationException(); }
}
```

## ExecutionDigests

`spec` (XA-A) hashes the exact framed request using the execution/spec/1 domain and lowercase hexadecimal SHA-256. Confirm the two 570-byte vectors. No I/O, ambient target, wall clock or caller credentials participate.

```java
package io.github.izuloom.korda.execution;

public final class ExecutionDigests {
    private ExecutionDigests() { throw new UnsupportedOperationException(); }
    public static String spec(ExecutionSpec spec) { throw new UnsupportedOperationException(); }
}
```

## ExecutionRuntime

`open` (XA-B/E) validates the backend, borrows host ports and starts journal recovery. Refuse admission until the startup barrier clears. `drain` (XA-C/D/E) seals admission, waits 0–30000 ms, requests cancellation, records unresolved state and completes after settlement or with UNKNOWN. Repeated drains join the first. `close` invokes a 30 s drain once on a management thread and keeps injected services open. Inherited service and reader methods retain all obligations above.

```java
package io.github.izuloom.korda.execution;

import java.time.Duration;
import java.util.concurrent.CompletionStage;

public interface ExecutionRuntime extends ExecutionService, OutputReader, AutoCloseable {
    public static ExecutionRuntime open(ExecutionBackend backend, HostServices host) { throw new UnsupportedOperationException(); }
    public CompletionStage<Void> drain(Duration grace);
    public void close();
}
```

## HostServices

XA-B through XA-K. Non-null borrowed collaborators. Require queue capacity 1–4096 and execution slots 1–256. Pre-reserve independent progress for both output pumps, writes, controls and timers per slot. Executor rejection before effect yields BUSY. Never substitute an inline executor or volatile journal.

```java
package io.github.izuloom.korda.execution;

import java.time.Clock;
import java.util.concurrent.Executor;
import java.util.concurrent.ScheduledExecutorService;
import java.util.function.LongSupplier;

public record HostServices(AdmissionPolicy policy, ExecutionJournal journal,
                    WorkspaceAccess workspaces, ArtifactStore artifacts,
                    EvidenceStore evidence, ResourceObserver resources, Clock utc,
                    LongSupplier tickerNanos, Executor io, ScheduledExecutorService timers,
                    int queueLimit, int slots) {}
```
## AdmissionPolicy

`evaluate` (XA-B) authorizes and durably stores the plan and inputs. `resolve` (XA-B/E) checks principal, live decision and immutable binding and loads the spec without consuming grant use. Existing authorized duplicate lookup is allowed after grant consumption. `require` (XA-B/F/H) authorizes an existing execution operation by its lower-camel Java method name before any disclosure or effect. Deny unknown operations. `reauthorizeQueued` (XA-R) uses a current, fenced QUEUED row to resolve the original submission through the trusted host only. Revalidate the unmodified approval, owner epoch, grant, scope and remaining deadline. Return newly verified equal-or-narrower authority with no replay-key change. Reject a missing principal, stale policy, unavailable proof or any post-intent row. Each call runs on the supplied worker.

```java
package io.github.izuloom.korda.execution;

public interface AdmissionPolicy {
    public PlanDecision evaluate(ExecutionSpec spec, CallContext ctx);
    public ExecutionSpec resolve(ApprovedPlan plan, CallContext ctx);
    public CallContext reauthorizeQueued(RuntimeRow claimed);
    public void require(ExecutionId id, String operation, CallContext ctx);
}
```

## WorkspaceAccess

`current` (XA-B/K) returns only the exact live authorized generation. `acquireSlot` (XA-C/E/K) fences a writer and stages verified snapshots without changing the caller's lease ownership. Close once after collection. Quarantine on unverified cleanup. A close exception is a cleanup failure.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.WorkspaceLease;
import io.github.izuloom.korda.workspace.WorkspaceRef;

public interface WorkspaceAccess {
    public WorkspaceLease current(WorkspaceRef ref, CallContext ctx);
    public AutoCloseable acquireSlot(ExecutionSpec spec, CallContext ctx);
}
```

## ExecutionBackend

`mode` (XL-A, XS-A) is constant. `start` (XA-C/E, XL-B, XS-B) begins a single launch only after durable intent. Reject any mode, ownership or grant mismatch. `recover` (XA-E, XL-C, XS-C) may report or safely reattach to an already verified process. It must never create a new one. Both operations are fenced by the target-scoped intent ID.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.WorkspaceLease;
import java.util.concurrent.CompletionStage;

public interface ExecutionBackend {
    public ExecutionMode mode();
    public CompletionStage<Running> start(ExecutionSpec spec, WorkspaceLease lease,
                                   String intentId, CallContext ctx);
    public CompletionStage<Recovery> recover(String intentId);
}
```

## Recovery

XA-E. At most one of a live Running and a verified ExitFact is present. A live handle requires OBSERVED and pending cleanup. A lost result must retain UNKNOWN and pending cleanup until independently proven.

```java
package io.github.izuloom.korda.execution;

import java.util.Optional;

public record Recovery(Observation observation, Optional<Running> running,
                Optional<ExitFact> exit, Cleanup cleanup) {}
```

## Running

`view` (XA-D/E) returns an immutable process snapshot. `stdin`, `stdout` and `stderr` (XA-G/H) supply borrowed independent endpoints before first wait. `exit` (XA-D) observes exit and carries no stop side effect. `stop` (XA-C/D) initiates idempotent cooperative stop then escalation within the requested grace, 0–30000 ms. `finish` (XA-D/K) proves quiescence and backend release separately from exit. It is safe to retry. No caller can infer cleanup from completed exit.

```java
package io.github.izuloom.korda.execution;

import java.io.InputStream;
import java.io.OutputStream;
import java.time.Duration;
import java.util.concurrent.CompletionStage;

public interface Running {
    public ProcessView view();
    public OutputStream stdin();
    public InputStream stdout();
    public InputStream stderr();
    public CompletionStage<ExitFact> exit();
    public CompletionStage<Void> stop(Duration grace);
    public CompletionStage<Cleanup> finish();
}
```

## ExitFact

XA-D. An authoritative end instant with optional code or signal, never both. Preserve whether intervention was effective and whether a deadline caused it. An ambiguous absence of exit evidence yields UNKNOWN via recovery, never a guessed ExitFact.

```java
package io.github.izuloom.korda.execution;

import java.time.Instant;
import java.util.OptionalInt;

public record ExitFact(OptionalInt exitCode, OptionalInt signal, boolean timedOut,
                boolean stopped, Instant endedAt) {}
```

## Reservation

XA-B/C. A newly committed reservation returns created=true. An exact prior mapping gives created=false and its current snapshot. No conflicting reuse can yield a Reservation.

```java
package io.github.izuloom.korda.execution;

public record Reservation(ExecutionSnapshot snapshot, boolean created) {}
```

## RuntimeRow

XA-C/D/E. A target's privileged state including immutable approved spec, current fencing epoch, lease bounds and cancellation or launch evidence. Initial owner is the reserving host ID, epoch 1 and lease for 30 s. On takeover advance epoch. A process fingerprint is mandatory once RUNNING. Unlaunched rows have no start time. Never serialize ports or credentials.

```java
package io.github.izuloom.korda.execution;

import java.time.Instant;
import java.util.Optional;

public record RuntimeRow(ExecutionSnapshot snapshot, ExecutionSpec spec, ApprovedPlan grant,
                  String owner, long epoch, Instant leaseUntil, Instant queuedAt,
                  Optional<Instant> startedAt, Instant jobDeadline,
                  Optional<CancelRequest> stop, Optional<String> stopCause,
                  Optional<String> creationFingerprint) {}
```

## JournalPage

XA-E/F/M. A privileged keyset page for exactly one pending-job or due-receipt sweep in the bound runtime partition. Copy 0…limit non-null values in strict increasing immutable ordinal order. A present next is a nonempty unpadded base64url continuation of this same scan. Empty values require absent next. An absent next ends this sweep, even if the last page is full. Never return a next token representing an unexamined row. These are internal store positions distinct from an event Cursor.

```java
package io.github.izuloom.korda.execution;

import java.util.List;
import java.util.Optional;

public record JournalPage<T>(List<T> values, Optional<String> next) {}
```

## ReceiptAttempt

XA-E/F/M. One durable outbox head. The receipt is immutable, attempts counts prior failed deliveries starting at zero and dueAt is a millisecond instant from the journal clock. Never infer acknowledgement from the counter. Retrying cannot replace the receipt bytes.

```java
package io.github.izuloom.korda.execution;

import java.time.Instant;

public record ReceiptAttempt(ExecutionReceipt receipt, long attempts, Instant dueAt) {}
```

## EventPage

XA-F/N. resolved is the nonnegative sequence of the later validated input position. Copy at most limit contiguous events starting at resolved+1. next is the last delivered event cursor, or the token for the resolved position on an empty page, preferring floor on a tie. more means a subsequent retained event exists in this read. complete means the terminal Recorded position has been reached. Empty pages never have more. more and complete cannot both hold. A live tail can have neither flag.

```java
package io.github.izuloom.korda.execution;

import java.util.List;

public record EventPage(long resolved, List<ExecutionEvent> events, Cursor next, boolean more, boolean complete) {}
```

## ExecutionJournal

`reserve` (XA-B/C) atomically enforces both uniqueness constraints, capacity and grant consumption. `load` and `row` (XA-E) return the committed snapshot and privileged row. `initialReceipt` (XA-S) reads immutable revision 1 under current receipt authority, even when the latest snapshot has advanced or the outbox was acknowledged. Empty means a known execution with no terminal commit yet. Retired bodies use NOT_FOUND. A missing committed row is INTEGRITY_FAILURE. `claim` (XA-E) renews or acquires by revision, owner and store time. Stale CAS yields empty. `commit` (XA-C/D/E/F) applies one new revision plus contiguous event rows, including terminal outbox, atomically and returns false on CAS loss. Recheck fences after any false CAS and never treat store failure as empty.

`pending` and `outbox` (XA-E/F/M) begin with Optional.empty(), capture a finite committed ordinal ceiling and continue strictly beyond the previous key. The first selects nonterminal or unconfirmed-cleanup snapshots by reservation ordinal. The second selects due unacknowledged stream heads by receipt insertion ordinal. Continue even past locked jobs and failed deliveries. `defer` (XA-F/M) compares the exact unacknowledged receipt revision and prior nonnegative failure count, increments it and records store time plus the supplied 1000…60000 whole milliseconds atomically. Return false for a stale count or already acknowledged row. `ack` (XA-F/M) idempotently records authenticated committed delivery of the exact revision, including a delayed valid acknowledgement of a deferred attempt. An unknown identity is an error.

`events` (XA-F/N) validates both positions under current authority at the target and reads after their resolved maximum in one consistent event view. `cursor` mints a scoped opaque position for a retained sequence. Page limits are 1…256. Routing a continuation to another partition or scan fails before returning data. An invalid event token fails even if the other position is newer.

```java
package io.github.izuloom.korda.execution;

import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface ExecutionJournal {
    public Reservation reserve(ExecutionSpec spec, ApprovedPlan plan, CallContext ctx);
    public ExecutionSnapshot load(ExecutionId id);
    public Optional<ExecutionReceipt> initialReceipt(ExecutionId id, CallContext ctx);
    public boolean commit(long expectedRevision, RuntimeRow next, List<ExecutionEvent> events);
    public JournalPage<ExecutionSnapshot> pending(Optional<String> continuation, int limit);
    public EventPage events(ExecutionId id, Cursor floor, Cursor after, int limit, CallContext ctx);
    public JournalPage<ReceiptAttempt> outbox(Optional<String> continuation, int limit);
    public boolean defer(String receiptId, long revision, long expectedAttempts, Duration delay);
    public void ack(String receiptId, long revision);
    public RuntimeRow row(ExecutionId id);
    public Optional<RuntimeRow> claim(ExecutionId id, long expectedRevision, String owner, Instant until);
    public Cursor cursor(ExecutionId id, long seq, CallContext ctx);
}
```

## EvidenceStore

`append` (XA-G) synchronously copies the next bytes, hashes the full stream and retains at most the execution's per-channel cap. Obtain cap from the immutable reserved spec. `read` (XA-G) enforces raw-read permission and OutputReader bounds. `freeze` (XA-G) seals one channel exactly once after draining. Compare writerEpoch and the authenticated owner to the live store fence on append and freeze, including after a file write but before its index commit. A stale owner gets ACCESS_DENIED. A failed drain supplies eof=false and atomically seals truncated=true even when retained equals observed. Freeze repeats return the identical stored record, never upgrade a failed EOF to success. Preserve both hashes. See XA-T.

```java
package io.github.izuloom.korda.execution;

public interface EvidenceStore {
    public void append(ExecutionId id, long writerEpoch, Channel channel, long offset, byte[] bytes);
    public OutputChunk read(ExecutionId id, Channel channel, long offset, int maxBytes, CallContext ctx);
    public ChannelEnd freeze(ExecutionId id, long writerEpoch, Channel channel, boolean eof);
}
```

## ResourceObserver

`sample` and `summary` (XA-I) return bounded observations for the verified process or job scope. Sample at one-second intervals and termination. Before storing a sample, atomically match the live owner and epoch, execution and process binding. Require successive ordinals starting at one per execution and epoch. An existing ordinal for the same view returns its stored sample without polling again. Never merge records selected by PID alone. Compute aggregate deltas with resets and missing intervals using the stated resource rules (XA-U). Return immutable summaries in scope then source order.

```java
package io.github.izuloom.korda.execution;

import java.util.List;

public interface ResourceObserver {
    public ResourceSample sample(ExecutionId id, long writerEpoch, long sampleOrd, ProcessView view);
    public List<ResourceSample> summary(ExecutionId id);
}
```

## Direction

XA-J. UPLOAD sends to the target, DOWNLOAD to the caller. The receiving store owns quota, part publication, expiry and commit.

```java
package io.github.izuloom.korda.execution;

public enum Direction { UPLOAD, DOWNLOAD }
```

## TransferSpec

XA-J. Require a matching workspace and file generation, a non-directory reference, immutable length ≤1 TiB and a live expiry no more than 24 hours from begin. Bind direction and logical destination.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.BlobRef;
import io.github.izuloom.korda.workspace.FileRef;
import io.github.izuloom.korda.workspace.WorkspaceRef;
import java.time.Instant;

public record TransferSpec(WorkspaceRef workspace, Direction direction, FileRef file,
                    BlobRef blob, Instant expiresAt) {}
```

## TransferState

XA-J. The receiver reports fixed partSize=4194304, copied distinct zero-based indexes, immutable identity, committed status and expiry. Zero-length input has no parts. Never infer publication from part count.

```java
package io.github.izuloom.korda.execution;

import java.time.Instant;
import java.util.Set;

public record TransferState(String id, int partSize, Set<Integer> present,
                     boolean committed, Instant expiresAt) {}
```

## TransferService

`open` (XA-J) borrows a worker, clock and durable receiving store. `begin` reserves quota and returns an idempotent transfer. `putPart` copies, checks size, index and SHA-256 before staging, comparing duplicate bytes on replay. `status` returns a freshly authorized snapshot. `commit` rereads in index order, checks length and whole digest and atomically exposes bytes once. `abort` idempotently removes uncommitted staging only. A committed transfer survives abort. Report conflicting bytes as IDEMPOTENCY_CONFLICT and integrity errors as INTEGRITY_FAILURE. No full-object heap buffering.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.BlobRef;
import java.time.Clock;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;

public interface TransferService {
    public static TransferService open(TransferStore store, Clock utc, Executor io) { throw new UnsupportedOperationException(); }
    public CompletionStage<TransferState> begin(TransferSpec spec, CallContext ctx);
    public CompletionStage<TransferState> putPart(String id, int index, byte[] bytes,
                                           String digest, CallContext ctx);
    public CompletionStage<TransferState> status(String id, CallContext ctx);
    public CompletionStage<BlobRef> commit(String id, CallContext ctx);
    public CompletionStage<Void> abort(String id, CallContext ctx);
}
```

## TransferRow

XA-J. Durable receiver view. Require a positive increasing revision, matching expiry and compatible state. Committed and aborted cannot both be true. An aborted row retains the replay key and zero staged indexes.

```java
package io.github.izuloom.korda.execution;

public record TransferRow(TransferSpec spec, TransferState state, long revision, boolean aborted) {}
```

## TransferStore

All methods are trusted synchronous worker calls for XA-J. `reserve` binds the live context, identity, quota and full immutable spec under the replay key before returning revision 1. `load` reauthorizes and returns one consistent view, including committed or aborted status for idempotent replay. `stage` conditionally installs a verified copy and increments revision. `openPart` returns an owned immutable stream at one revision. `publish` rechecks authorization and commits only the same revision, validated digest and file target. `discard` conditionally marks an uncommitted row aborted and frees staging. CAS methods return false on stale revision. Reload on conflict, at most three attempts per operation, then BUSY for known pre-effect contention or UNKNOWN for uncertain writes. Close streams even on faults. `sweep` processes at most 1–256 expired uncommitted rows by expiry then ID and returns the number removed. The host runs it at startup and once per minute.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.BlobRef;
import java.io.InputStream;
import java.time.Instant;

public interface TransferStore {
    public TransferRow reserve(TransferSpec spec, CallContext ctx);
    public TransferRow load(String id, CallContext ctx);
    public boolean stage(String id, long revision, int index, byte[] bytes, String digest, CallContext ctx);
    public InputStream openPart(String id, long revision, int index, CallContext ctx);
    public boolean publish(String id, long revision, BlobRef blob, CallContext ctx);
    public boolean discard(String id, long revision, CallContext ctx);
    public int sweep(Instant now, int limit);
}
```

## ArtifactStore

`collect` (XA-D/K) copies a frozen declared source once after verified quiescence. `list` (XA-K) returns an immutable authorized list by name then version. `open` validates ID, positive version and offset 0 through length and returns a caller-owned stream. `export` verifies source access, target generation and quota before atomic publication and returns the resulting BlobRef. `expire` seals the exact version idempotently and prevents further reads. Never mutate released workspace data or leak an actual storage address.

```java
package io.github.izuloom.korda.execution;

import io.github.izuloom.korda.workspace.BlobRef;
import io.github.izuloom.korda.workspace.FileRef;
import io.github.izuloom.korda.workspace.WorkspaceLease;
import java.io.InputStream;
import java.util.List;
import java.util.concurrent.CompletionStage;

public interface ArtifactStore {
    public CompletionStage<ArtifactManifest> collect(ExecutionId id, ArtifactSpec spec,
                                              WorkspaceLease lease, CallContext ctx);
    public CompletionStage<List<ArtifactManifest>> list(ExecutionId id, CallContext ctx);
    public CompletionStage<InputStream> open(String id, long version, long offset, CallContext ctx);
    public CompletionStage<BlobRef> export(String id, long version, FileRef to, CallContext ctx);
    public CompletionStage<Void> expire(String id, long version, CallContext ctx);
}
```
