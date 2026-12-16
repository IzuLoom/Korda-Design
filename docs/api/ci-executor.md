# ci-executor · public Java declarations

**CI-1.1–1.2 · revision 2 · Java 25.** This is the closed declaration set for the independent job executor. No transport, native provider or GitLab-specific type enters these signatures. Each method note specifies Javadoc and test coverage. Compile the declarations against public workspace, sandbox, execution-api and execution-sandbox only. Throwing bodies stand in for future implementations.

Every record exposes its public canonical constructor and named component accessors. Validate all fields in constructor order. Reject nulls anywhere with NullPointerException and invalid shapes synchronously with IllegalArgumentException. Recursively snapshot collections, preserve sequence order and expose immutable views. UTC instants have millisecond precision. Every digest is 64 lowercase SHA-256 hex digits. Identifier syntax and bounds are in CI-1.2. No ambient fallback, generated grant or silently rounded value. Record equals and hashCode use component values. toString must redact identity, environment, paths, grants and all opaque references. Stable enum names are the only persisted spelling. Document generated members on the owning type. Test constructor validation, accessors, equality and copy isolation for each record and values()/valueOf(String) for each enum under its listed fixture family.

**Trust · C01–C03.** PROTECTED requires an allowlisted protected assignment and dedicated execution identity. ISOLATED additionally requires a one-use host boundary. Neither option grants signing authority.

```java
package io.github.izuloom.korda.ci;

public enum Trust { PROTECTED, ISOLATED }
```

**ScriptType · C02, C07, C08.** Select Bash, PowerShell Core or Windows PowerShell explicitly. Bind the matching interpreter identity and version. Never substitute a different family.

```java
package io.github.izuloom.korda.ci;

public enum ScriptType { BASH, PWSH, WINDOWS_POWERSHELL }
```

**Phase · C04–C07, C11, C12.** RESERVED holds durable allocation intent. READY accepts an authorized next stage. ACTIVE has exactly one durable stage intent. DRAINING blocks ingress. RECONCILING queries uncertain effects. QUARANTINED withholds unverified resources. FINISHED requires confirmed release. No ordinal-based transitions.

```java
package io.github.izuloom.korda.ci;

public enum Phase { RESERVED, READY, ACTIVE, DRAINING, RECONCILING, QUARANTINED, FINISHED }
```

**Outcome · C05, C08, C09, C11.** A completion, script or required-output failure, cancellation, timeout or unresolved effect. Cleanup remains independent. An unproved result is UNKNOWN even after the original observation channel has closed.

```java
package io.github.izuloom.korda.ci;

public enum Outcome { SUCCEEDED, FAILED, CANCELLED, TIMED_OUT, UNKNOWN }
```

**FinishReason · C08, C09, C11, C12.** Requested finish after valid work, failure, cancellation, deadline or owner loss. The reason cannot replace a durable observed outcome. COMPLETE cannot turn a failed mandatory stage into success.

```java
package io.github.izuloom.korda.ci;

public enum FinishReason { COMPLETE, FAILED, CANCELLED, EXPIRED, LOST }
```

**CleanupState · C09–C12.** CLEAN requires positive scope-specific proof. Unconfirmed process, credential or root cleanup is PENDING, which excludes promotion and slot reuse.

```java
package io.github.izuloom.korda.ci;

public enum CleanupState { CLEAN, PENDING }
```

**CancelAck · C09.** RECORDED acknowledges intent only. STOPPED requires group termination. ALREADY_FINISHED preserves a known terminal result. UNKNOWN requires original-ID reconciliation.

```java
package io.github.izuloom.korda.ci;

public enum CancelAck { RECORDED, STOPPED, ALREADY_FINISHED, UNKNOWN }
```

**JobKey · C01, C04–C06.** Opaque installation-scoped project ID, job ID and positive one-based authorized attempt. Distinct attempts never share a lease. Do not infer a new attempt from transport retries.

```java
package io.github.izuloom.korda.ci;

public record JobKey(String projectScope, String jobId, int attempt) {}
```

**Tool · C01–C03.** Stable tool ID, nonblank exact version without selectors, and executable digest. Host-owned resolution determines the immutable installation, never a user-provided search path.

```java
package io.github.izuloom.korda.ci;

public record Tool(String id, String version, String sha256) {}
```

**NodeRequirements · C01–C03.** Require the exact advertised target. Accepted OS and architecture pairs are linux/x64, macos/arm64 and windows/x64. Use a nonempty lock of at most 256 tools with unique IDs and unique control features. Apply mandatory CI-1.2 controls even if the caller omits them.

```java
package io.github.izuloom.korda.ci;

import io.github.izuloom.korda.sandbox.Requirement;
import io.github.izuloom.korda.workspace.TargetRef;
import java.util.List;

public record NodeRequirements(
        TargetRef target, String os, String arch, Trust trust,
        List<Tool> lock, List<Requirement> controls) {}
```

**NodeReport · C01, C02.** Return observed capabilities for the requested identity, observed tools sorted by ID and distinct sorted gap codes. Missing enforcement or expired proof is a gap. An empty list is advisory until preparation rechecks it.

```java
package io.github.izuloom.korda.ci;

import io.github.izuloom.korda.sandbox.CapabilityReport;
import java.util.List;

public record NodeReport(
        CapabilityReport capabilities, List<Tool> observed, List<String> gaps) {}
```

**OutputRules · C01, C10.** Explicit distinct ARTIFACTS entries for one workspace generation, subject to READ and EXPORT. Require 0..1,024 files and 0..1 GiB aggregate budget, files.size() at most maxFiles. A zero file cap permits only an empty list. Empty files remain valid within a zero byte budget. No pattern expansion.

```java
package io.github.izuloom.korda.ci;

import io.github.izuloom.korda.workspace.FileRef;
import java.util.List;

public record OutputRules(List<FileRef> files, long maxBytes, int maxFiles) {}
```

**JobSpec · C01–C05, C07, C10.** Bind the full 40- or 64-hex revision, exact workspace target and policy, declared exports, 1–256 stage IDs and absolute deadline. Every export must belong to that same workspace reference. At preparation verify the earlier live deadline, at most 24 h with at least 60 s cleanup reserve. Reauthorize every transition.

```java
package io.github.izuloom.korda.ci;

import io.github.izuloom.korda.workspace.WorkspaceRequest;
import java.time.Instant;
import java.util.Set;

public record JobSpec(
        JobKey key, String sourceRevision, NodeRequirements node,
        WorkspaceRequest workspace, String cachePolicyDigest, OutputRules exports,
        Set<String> allowedStages, Instant deadline) {}
```

**JobLease · C04–C06, C12.** Fence equals the positive workspace generation. Expiry cannot exceed the workspace expiry or effective authority. A handle identifies a persisted reservation only. Revalidate owner, generation, phase, policy and expiry at each call.

```java
package io.github.izuloom.korda.ci;

import io.github.izuloom.korda.workspace.WorkspaceLease;
import java.time.Instant;

public record JobLease(
        JobKey key, long fence, WorkspaceLease workspace, Instant expiresAt) {}
```

**StageSpec · C02, C07–C09.** Sequence and tryNumber are positive, at most 1,024, with tryNumber never greater than sequence. Use a sealed 1-byte to 8-MiB script, granted directory, at most 128 case-unambiguous versioned environment references and distinct narrowing control features. A deadline may only shorten the live job window. Reject control or managed variable overrides. New retries require independent approval.

```java
package io.github.izuloom.korda.ci;

import io.github.izuloom.korda.sandbox.Requirement;
import io.github.izuloom.korda.workspace.BlobRef;
import io.github.izuloom.korda.workspace.FileRef;
import java.time.Instant;
import java.util.List;
import java.util.Map;

public record StageSpec(
        String stageId, int sequence, int tryNumber, ScriptType interpreter,
        BlobRef script, FileRef cwd, Map<String, String> environmentRefs,
        List<Requirement> restrictions, Instant deadline) {}
```

**StageReceipt · C05, C07–C09.** Persist the original stage ID, sequence and try, CI stage digest, deterministic execution ID, observed result and actual normal exit code if any. A signal or failure before launch does not invent an exit code. receiptRef identifies the immutable execution receipt and underlying spec digest. Report stage cleanup separately.

```java
package io.github.izuloom.korda.ci;

import java.util.OptionalInt;

public record StageReceipt(
        String stageId, int sequence, int tryNumber, String specDigest, String executionId,
        Outcome outcome, OptionalInt exit, String receiptRef, CleanupState cleanup) {}
```

**CollectedOutputs · C01, C10.** Immutable original logical refs mapped to sealed BlobRefs and their ci/output/1 digest, including the framed empty-list digest when there are no exports. Authorization for later blob access belongs to the host.

```java
package io.github.izuloom.korda.ci;

import io.github.izuloom.korda.workspace.BlobRef;
import io.github.izuloom.korda.workspace.FileRef;
import java.util.Map;

public record CollectedOutputs(Map<FileRef, BlobRef> files, String manifestDigest) {}
```

**CancelRequest · C09.** Stable request ID plus a whole-millisecond grace period of 1 ms..30 s. Effective wait cannot exceed the remaining job budget. A changed grace under the same ID conflicts.

```java
package io.github.izuloom.korda.ci;

import java.time.Duration;

public record CancelRequest(String requestId, Duration grace) {}
```

**JobReceipt · C05, C06, C08–C12.** Retain key, positive fence and monotonically increasing receipt revision, job digest, actual locked tools, contiguous execution history and exact frozen outputs. A successful command with PENDING cleanup is possible. CLEAN requires no residual references. Hash the preceding fields in order with ci/receipt/1. The host additionally signs the bound assignment envelope. Never derive release status from outcome alone.

```java
package io.github.izuloom.korda.ci;

import java.util.List;

public record JobReceipt(
        JobKey key, long fence, long revision, String specDigest,
        List<Tool> observed, List<StageReceipt> stages, CollectedOutputs exports,
        Outcome outcome, List<String> residualRefs, CleanupState cleanup,
        String evidenceDigest) {}
```

**CleanupReport · C11, C12.** Nonnegative examined and verified-clear counts, distinct still-pending keys ordered by expiry then key. Each examined key is counted exactly once. pending.size() plus cleared equals examined.

```java
package io.github.izuloom.korda.ci;

import java.util.List;

public record CleanupReport(int examined, int cleared, List<JobKey> pending) {}
```

**CancelIntent · C17, C22.** Retain the first authorized request, its UTC acceptance time and latest observed acknowledgement. Only the acknowledgement can change. RECORDED can become UNKNOWN, STOPPED or ALREADY_FINISHED. UNKNOWN can later advance to either proved final state. Terminal acknowledgements cannot be reversed.

```java
package io.github.izuloom.korda.ci;

import java.time.Instant;

public record CancelIntent(CancelRequest request, Instant recordedAt, CancelAck ack) {}
```

**JobState · C04–C06, C11, C12.** Privileged recovery snapshot. A reservation begins without a lease or intent. Persist each finished step in contiguous sequence, at most one next intent, and terminal intent before cleanup. Persist boundExecutionDigest only with an active intent, before releasing it to planning. Persist cancellation through cleanup. Freeze rules and outputs together. A receipt requires both fields even for an empty manifest. If a receipt is present it must match the snapshot key, fence, history and outputs.

```java
package io.github.izuloom.korda.ci;

import java.util.List;
import java.util.Optional;

public record JobState(
        JobSpec spec, Optional<JobLease> lease, List<StageReceipt> done,
        Optional<StageSpec> intent, Optional<String> boundExecutionDigest,
        Optional<CancelIntent> cancellation, Optional<OutputRules> frozenRules,
        Optional<CollectedOutputs> outputs,
        Optional<FinishReason> finish, Optional<JobReceipt> receipt) {}
```

**JobRecord · C04–C06, C11, C12.** Key and positive generation must agree with the embedded job request. Revisions begin at 1 and never wrap. Validate phase-dependent presence of lease, unfinished intent and final receipt. During recovery retain the last known durable fact. An unknown phase, gap or lost fence requires quarantine.

```java
package io.github.izuloom.korda.ci;

import java.time.Instant;

public record JobRecord(
        JobKey key, long fence, long revision, Phase phase, Instant expiresAt,
        JobState state) {}
```

**CiException · C02, C04–C12.** Package-private construction. code returns a stable CI-1.2 failure identifier, traceId an opaque correlation ID, retryable true for BUSY only. Never expose host paths, native diagnostics, scripts or credential material through the message or cause. An uncertain result permits a query, never automatic re-execution.

```java
package io.github.izuloom.korda.ci;

public final class CiException extends RuntimeException {
    CiException(String code, String traceId, boolean retryable) { throw new UnsupportedOperationException(); }
    public String code() { throw new UnsupportedOperationException(); }
    public String traceId() { throw new UnsupportedOperationException(); }
    public boolean retryable() { throw new UnsupportedOperationException(); }
}
```

**JobHost · C01–C12.** Implement on a trusted concurrent host. Each synchronous method runs on a bounded I/O worker outside journal locks. Returned objects never grant ambient authority. An unchecked host failure is translated to a sanitized operation failure, never successful authorization. See the obligation table below.

```java
package io.github.izuloom.korda.ci;

import io.github.izuloom.korda.execution.ExecutionSpec;
import java.time.Duration;
import io.github.izuloom.korda.sandbox.CapabilityReport;
import io.github.izuloom.korda.workspace.CallContext;
import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface JobHost {
    NodeReport inspect(NodeRequirements r, CapabilityReport c);
    boolean authorize(JobSpec s, CallContext c);
    boolean authorizeStage(JobRecord current, StageSpec next, CallContext ctx);
    boolean confirmCompletion(JobRecord current, CollectedOutputs outputs);
    Optional<JobRecord> load(JobKey key);
    boolean store(long expectedRevision, JobRecord next);
    List<JobRecord> overdue(Instant now, int limit);
    ExecutionSpec bind(JobSpec s, JobLease l, StageSpec stage, String executionId,
                       Duration queueTimeout, Duration runTimeout);
    CollectedOutputs snapshot(JobLease l, OutputRules rules);
    List<String> residuals(JobLease l);
    boolean revoke(JobLease l);
}
```

**CiExecutor · C01–C12.** Concurrent callers are supported, linearized by job key and generation. Permit one active stage per job. Operation failures complete the returned stage exceptionally with CiException. A script exit including nonzero is a normal StageReceipt. Cancelling the observing future cannot cancel the job. closeAsync returns the one terminal shutdown stage. close joins it on an administrative thread only and exposes a failed shutdown as CompletionException. Both are idempotent. No operations after sealing except shutdown. See table below.

```java
package io.github.izuloom.korda.ci;

import io.github.izuloom.korda.workspace.CallContext;
import java.time.Instant;
import java.util.concurrent.CompletionStage;
import java.util.Optional;

public interface CiExecutor extends AutoCloseable {
    CompletionStage<NodeReport> probe(NodeRequirements requirements);
    CompletionStage<Optional<JobRecord>> inspect(JobKey key, CallContext ctx);
    CompletionStage<JobLease> prepare(JobSpec spec, CallContext ctx);
    CompletionStage<StageReceipt> execute(JobLease job, StageSpec stage);
    CompletionStage<CollectedOutputs> collect(JobLease job, OutputRules rules);
    CompletionStage<CancelAck> cancel(JobLease job, CancelRequest request);
    CompletionStage<JobReceipt> finish(JobLease job, FinishReason reason);
    CompletionStage<CleanupReport> reapExpired(Instant now);
    CompletionStage<Void> closeAsync();
    @Override void close();
}
```

**CiExecutors.open · C01–C03, C05, C12.** Synchronously initialize on an administrative thread using the caller-supplied, authority-bound Workspaces session, trusted provider, matching host components, live authority, UTC clock, monotonic nanoseconds and bounded I/O executor. Create and own the runtime via SandboxExecution.open(services, provider, bindings). Require successful recovery before new work. Refuse incompatible bindings or unavailable stores with CiException. All injected resources remain borrowed. No convenience factory that selects an unguarded implementation.

```java
package io.github.izuloom.korda.ci;

import io.github.izuloom.korda.execution.ApprovalPort;
import io.github.izuloom.korda.execution.HostServices;
import io.github.izuloom.korda.execution.sandbox.SandboxBindings;
import io.github.izuloom.korda.sandbox.SandboxProvider;
import io.github.izuloom.korda.workspace.CallContext;
import io.github.izuloom.korda.workspace.Workspaces;
import java.time.Clock;
import java.util.concurrent.Executor;
import java.util.function.LongSupplier;

public final class CiExecutors {
    private CiExecutors() { throw new UnsupportedOperationException(); }
    public static CiExecutor open(
            Workspaces workspaces, SandboxProvider provider, HostServices services,
            SandboxBindings bindings, ApprovalPort approvals, JobHost host,
            CallContext authority, Clock utc, LongSupplier tickerNanos, Executor io) { throw new UnsupportedOperationException(); }
}
```

| Member | Required effect and observable failure | Cases |
| --- | --- | --- |
| JobHost.inspect | Compare control proofs to actual target identity and tool fingerprints, report all gaps, never launch job code. | C01–C03 |
| JobHost.authorize | Return true only for the exact currently authorized spec, subject, scopes and policy. False or an exception denies access before revealing state. | C02–C04 |
| JobHost.authorizeStage | Check the exact next step or matching active intent against the trusted ordered profile, prior receipts and grants. A false result precludes a new launch. | C21, C22 |
| JobHost.confirmCompletion | Verify mandatory successful stages and the required frozen outputs against the bound policy before accepting COMPLETE. Fail closed if the proof is missing. | C21, C23 |
| JobHost.load | Return the latest linearizable snapshot or empty for verified absence. Never translate failed storage reads into absence. | C04–C06 |
| JobHost.store | Compare expected revision, key and fence atomically. Revision 0 means create-only, next revision equals expected + 1. Commit receipt and outbox together. False means conflict, reread before action. | C04–C06 |
| JobHost.overdue | Return up to limit (1–256) expired or unresolved entries ordered by expiry, project, job and attempt. Select only due entries. Atomically defer the selected page until now plus 15 seconds before returning it. Preserve the actual expiry and job revision. | C11, C12 |
| JobHost.bind | Use both supplied budgets without recomputation to create the CI-1.1 isolated ExecutionSpec, validating every binding and its digest. Never approve, spawn, or normalize a changed script. | C02, C07, C08 |
| JobHost.snapshot | Require verified quiescence and a pinned identity. Copy only authorized exports, close every read handle before releasing the pin, verify lengths and digest. | C01, C10 |
| JobHost.residuals | Return an immutable list of unresolved ownership IDs. Missing proof must yield a nonempty marker or failure, never implicit success. | C09–C12 |
| JobHost.revoke | Seal access exactly once. Return true only upon independently confirmed invalidation, false requires pending cleanup. | C09, C11 |
| CiExecutor.probe | Probe actual target and compare required controls without acquiring a job lease. Gaps are data, operational failure is exceptional. | C01, C02 |
| CiExecutor.inspect | Require the configured administrative principal and scopes. Return an immutable serialized observation of the last committed state. Empty only for authorized absence, ACCESS_DENIED for a rejected principal and STORE_UNAVAILABLE for a failed read. Never start, resume or clean a job. | C21, G19 |
| CiExecutor.prepare | Authorize, reserve, acquire a workspace, persist READY and return its lease. Identical live replay returns the lease. Changed input conflicts. Compensate partial allocation. | C01–C06 |
| CiExecutor.execute | Validate sequence and retry authorization, persist intent, bind, approve and submit, append and seal receipt. Duplicate requests observe prior intent or return stored results. Missing effect proof leads to reconciliation. | C05–C09 |
| CiExecutor.collect | Between steps only, apply a non-widening output selection once under a mutation fence. Return the existing immutable manifest on identical replay. Changed input or bytes invalidate approval. | C01, C10 |
| CiExecutor.cancel | Persist the request, stop admission, cancel the original execution and report the latest confirmed acknowledgement. Preserve completed outcomes. | C09 |
| CiExecutor.finish | Persist finish reason, stop and drain, collect, revoke and release. Return the latest receipt even when cleanup is PENDING. Later reconciliation may only advance revision with new proof. | C08–C12 |
| CiExecutor.reapExpired | Administrative sweep at startup and every 15 s. Use the earlier of supplied time and trusted UTC as cutoff. Process one page of up to 256 records per call. Deduplicate concurrent sweeps by revision, retain unresolved resources. | C11, C12 |
| CiExecutor.closeAsync and close | Seal admission, cancel owned work, persist unresolved cleanup within 60 s, close the owned runtime and scheduler, leave host resources available. | C09, C12 |

**Recovery contract.** Preserve an execution's original request, approval and correlation identifier across lost acknowledgements. If close begins after the observation was lost, reconcile under that identity and quarantine unverified live state. Only the separate release verifier can use a signed receipt for promotion. Public CI data types never expose an engine handle, raw script, absolute job path or signing key.
