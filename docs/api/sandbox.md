# sandbox public Java declarations

Candidate API revision 2. Java 25, compiled with JDK 27. Each Java fence is one source unit for an isolated declaration check. Throwing bodies only make signatures compilable. They describe no runtime path. Implement only the public surface specified here and the corresponding behavior in the design contract.

Apply the Sandbox policy contract, especially Admission algorithm, Control and recovery ports and Lifecycle and ownership. Require non-null fields, parameters and nested members. Null raises NullPointerException. Reject malformed shape with IllegalArgumentException before any effect. Copy collections and expose immutable snapshots. Use Workspace ID and digest grammar. Opaque IDs allow 1–128 ASCII letters, digits, underscore or hyphen unless a dedicated digest format is stated. Timestamps are UTC millisecond instants. Durations are integral milliseconds, 1 ms–24 h except stop grace. No implicit permissions or runtime defaults.

Calls on the same lease serialize transitions. Never perform host callbacks under the state lock. The journal and HostControls are synchronous worker ports. Stage failures carry SandboxException. Cancelling an observer never changes a lifecycle state. Every execution must account separately for stream, process, group and authority cleanup.

For each type, the text immediately below its heading is the Javadoc obligation and maps the named members and compiler-generated record or enum members to the indicated acceptance scenarios. A public record declares its public canonical constructor with exactly the component list, a public zero-argument accessor of the declared type for each component, and value equality, hash and string rendering. Compare binary components by contents. Render records as the simple type name plus `[redacted]`. Use normal enum `values()` and `valueOf(String)`. Persist exact names, never ordinals. No additional overloads, setters, builders or checked exceptions. Utility constructors are private.

## Assurance

SB-A. ENFORCED requires a current proof covering the complete requested scope. OBSERVE_ONLY records telemetry. UNSUPPORTED records a known absence. UNKNOWN covers missing, expired or conflicting evidence.

```java
package io.github.izuloom.korda.sandbox;

public enum Assurance { ENFORCED, OBSERVE_ONLY, UNSUPPORTED, UNKNOWN }
```

## Feature

SB-A/B. Stable policy axes in the admission algorithm. Validate each value against its feature before collecting evidence. Never collapse GPU scheduling into VRAM enforcement or process observation into tree ownership.

```java
package io.github.izuloom.korda.sandbox;

public enum Feature { FILESYSTEM, TOOL_IDENTITY, EXEC_ALLOWLIST, ENVIRONMENT, NETWORK,
               CPU, MEMORY, PIDS, DISK, GPU, VRAM, WALL, PROCESS_TREE, REUSE }
```

## Mode

SB-A, SM-E. ONE_SHOT permits one launch attempt. REUSABLE requires a separate verified REUSE guarantee. No mode inference.

```java
package io.github.izuloom.korda.sandbox;

public enum Mode { ONE_SHOT, REUSABLE }
```

## Phase

SB-C, SM-C/D. Observable lifecycle in declaration order. A proven reusable lease may return ACTIVE to READY after full process cleanup. A failed create still owes compensation.

```java
package io.github.izuloom.korda.sandbox;

public enum Phase { PLANNED, CREATED, READY, ACTIVE, STOPPING, STOPPED, DESTROYED }
```

## Cleanup

SB-C, SM-D. CLEAN requires complete release and verified evidence. CLEANUP_PENDING quarantines the reservation and blocks reuse.

```java
package io.github.izuloom.korda.sandbox;

public enum Cleanup { CLEAN, CLEANUP_PENDING }
```

## Requirement

SB-A/B. Value uses the feature-specific grammar. Explicit required=false records a requested observation and cannot weaken mandatory isolation. Duplicate feature entries are invalid.

```java
package io.github.izuloom.korda.sandbox;

public record Requirement(Feature feature, String value, boolean required) {}
```

## Evidence

SB-A. One normalized requested value and proof on the given source. Require a 64-character digest and a strictly increasing time interval of at most 60 s. Expired evidence cannot grant authority.

```java
package io.github.izuloom.korda.sandbox;

import java.time.Instant;

public record Evidence(Feature feature, String value, Assurance assurance, String source,
                String proofDigest, Instant observedAt, Instant expiresAt) {}
```

## CapabilityReport

SB-A, SM-A. Bind discovery to target, backend and host fingerprint. Enforce expiry within 60 s and evidence scope within the report. Empty evidence is valid and proves nothing.

```java
package io.github.izuloom.korda.sandbox;

import io.github.izuloom.korda.workspace.TargetRef;
import java.time.Instant;
import java.util.List;

public record CapabilityReport(TargetRef target, String backend, String hostBuild,
                        Instant observedAt, Instant expiresAt, List<Evidence> evidence) {}
```

## SandboxSpec

SB-A/B, SM-B. Exact workspace, narrow grants, tool, allowed key set, requested limits, mode and TTL. Digests bind immutable policy and launch values. At most one requested value per Feature. Preserve the requested representation for hashing before normalization.

```java
package io.github.izuloom.korda.sandbox;

import io.github.izuloom.korda.workspace.Grant;
import io.github.izuloom.korda.workspace.WorkspaceRef;
import java.time.Duration;
import java.util.List;
import java.util.Set;

public record SandboxSpec(WorkspaceRef workspace, List<Grant> grants, String toolId, String toolDigest,
                   Set<String> environmentKeys, List<Requirement> requirements, Mode mode,
                   Duration ttl, String policyDigest, String launchDigest) {}
```

## PolicyDecision

SB-A/B, SM-A. Store requested-input, mapping and policy digests, normalized requirements, sorted gaps and earliest expiry. Empty ID means unsigned. Denied decisions never authorize. A live ID is 64 lowercase hex digits.

```java
package io.github.izuloom.korda.sandbox;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public record PolicyDecision(String id, String specDigest, String mappingDigest, String policyDigest,
                      CapabilityReport report, List<Requirement> effective,
                      List<Feature> gaps, Optional<String> denial, Instant expiresAt) {}
```

## Launch

SB-B, SM-B. Registered tool with exact ordered argument vector, pinned cwd, referenced environment, optional immutable script and positive millisecond timeout. A missing script forbids interpreter selection. Reject mutable or secret-bearing environment values.

```java
package io.github.izuloom.korda.sandbox;

import io.github.izuloom.korda.workspace.BlobRef;
import io.github.izuloom.korda.workspace.FileRef;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.Optional;

public record Launch(String toolId, String toolDigest, FileRef cwd, List<String> argv,
              Map<String,String> environmentRefs, Optional<BlobRef> script, Duration timeout) {}
```

## Exit

SM-C. Keep the actual signed exit value, stable reason name and timeout flag. The reason is EXITED, EXECUTION_TIMEOUT, CANCELLED, TERMINATED, CLIENT_CLOSED or CAPTURE_LIMIT. Never fabricate this value after an unconfirmed start.

```java
package io.github.izuloom.korda.sandbox;

public record Exit(int value, String reason, boolean timedOut) {}
```

## Status

SB-C, SM-C/D. Immutable phase observation. Preserve process and exit fields only after detection. Warnings contain stable codes, never native strings. A process exit alone cannot advance to DESTROYED.

```java
package io.github.izuloom.korda.sandbox;

import io.github.izuloom.korda.workspace.WorkspaceRef;
import java.time.Instant;
import java.util.List;
import java.util.Optional;

public record Status(String sandboxId, Phase phase, WorkspaceRef workspace, Instant expiresAt,
              Optional<String> processRef, Optional<Exit> exit, List<String> warnings) {}
```

## CleanupReceipt

SB-C, SM-D. Revision begins at one. CLEAN requires empty outstanding obligations. CLEANUP_PENDING requires at least one stable reason. A new observation appends a revision to the same sandbox ID.

```java
package io.github.izuloom.korda.sandbox;

import java.time.Instant;
import java.util.List;

public record CleanupReceipt(String sandboxId, long revision, Cleanup disposition,
                      Instant observedAt, List<String> outstanding, String evidenceDigest) {}
```

## SandboxProvider

`probe` (SB-A, SM-A) obtains fresh target evidence. `evaluate` (SB-A/B) rechecks the workspace and policy before issuing a short-lived registry ticket or a denial. `create` (SM-A) consumes exactly one live provider ticket and durably reserves a group. `closeAsync` (SM-D) seals admissions and joins compensation. `close` observes that same operation synchronously on an administrative thread. Both are idempotent. A pending cleanup remains visible even after a failed close.

```java
package io.github.izuloom.korda.sandbox;

import io.github.izuloom.korda.workspace.TargetRef;
import io.github.izuloom.korda.workspace.WorkspaceLease;
import java.util.concurrent.CompletionStage;

public interface SandboxProvider extends AutoCloseable {
    public CompletionStage<CapabilityReport> probe(TargetRef target);
    public CompletionStage<PolicyDecision> evaluate(SandboxSpec spec, WorkspaceLease lease);
    public CompletionStage<SandboxLease> create(SandboxSpec spec, PolicyDecision decision);
    public CompletionStage<Void> closeAsync();
    public void close();
}
```

## SandboxLease

`id` (SB-C) returns the stable registry ID. `start` and `execute` (SM-A/B) move through prepared and launched states, revalidating all bindings, and admit at most one concurrent process. `inspect` (SM-C) returns the last committed state. `stop` (SM-C/D) seals admission and escalates after explicit 0–30000 ms grace capped by remaining lease time. `destroy` (SB-C, SM-D) joins resource cleanup and returns the durable disposition. Repeated terminal operations share results.

```java
package io.github.izuloom.korda.sandbox;

import java.time.Duration;
import java.util.concurrent.CompletionStage;

public interface SandboxLease {
    public String id();
    public CompletionStage<Void> start();
    public CompletionStage<SandboxedProcess> execute(Launch launch);
    public CompletionStage<Status> inspect();
    public CompletionStage<Status> stop(Duration grace);
    public CompletionStage<CleanupReceipt> destroy();
}
```

## SandboxedProcess

`processRef` (SM-A) returns a target-scoped opaque identity. Claim `stdin`, `stdout` and `stderr` (SM-C) once per stream before any wait. Repeated access returns the same borrowed wrapper. Drain concurrently. `awaitExit` (SM-C) observes the authoritative exit. `requestStop` and `forceStop` (SM-C/D) acknowledge initiation only. `closeAsync` (SM-D) joins stream and process cleanup and reports remaining obligations. It does not release the workspace.

```java
package io.github.izuloom.korda.sandbox;

import java.io.InputStream;
import java.io.OutputStream;
import java.util.concurrent.CompletionStage;

public interface SandboxedProcess {
    public String processRef();
    public OutputStream stdin();
    public InputStream stdout();
    public InputStream stderr();
    public CompletionStage<Exit> awaitExit();
    public CompletionStage<Void> requestStop();
    public CompletionStage<Void> forceStop();
    public CompletionStage<CleanupReceipt> closeAsync();
}
```

## SandboxException

SB-B, SM-A/D. `of` rejects unrecognized codes and malformed trace IDs, suppresses raw causes and uses the code as message. `code` and `traceId` return those immutable validated values. The allowed codes are exactly the closed v1 set in the policy contract.

```java
package io.github.izuloom.korda.sandbox;

public final class SandboxException extends RuntimeException {
    SandboxException(String code, String traceId) { throw new UnsupportedOperationException(); }
    public static SandboxException of(String code, String traceId) { throw new UnsupportedOperationException(); }
    public String code() { throw new UnsupportedOperationException(); }
    public String traceId() { throw new UnsupportedOperationException(); }
}
```

## SandboxDigests

SB-B, SM-B. `launch` computes the launch digest. `spec` hashes the unexpanded spec. Both return lowercase SHA-256 hex over the precise framing in the contract, with no I/O or ambient configuration. Require both SB-B vectors.

```java
package io.github.izuloom.korda.sandbox;

public final class SandboxDigests {
    private SandboxDigests() { throw new UnsupportedOperationException(); }
    public static String launch(Launch launch) { throw new UnsupportedOperationException(); }
    public static String spec(SandboxSpec spec) { throw new UnsupportedOperationException(); }
}
```

## Admission

`decide` (SB-A/B) is a pure diagnostic against the supplied UTC instant. Normalize mandatory requirements and apply the exact precedence and expiry rules. Always return an empty decision ID, even when all checks succeed.

```java
package io.github.izuloom.korda.sandbox;

import io.github.izuloom.korda.workspace.WorkspaceLease;
import java.time.Instant;

public final class Admission {
    private Admission() { throw new UnsupportedOperationException(); }
    public static PolicyDecision decide(SandboxSpec spec, WorkspaceLease lease,
                                        CapabilityReport report, Instant now) { throw new UnsupportedOperationException(); }
}
```

## LeaseEntry

SB-C. One version of the control record. Require revision ≥1, consistent status and receipt identities, monotonic heartbeat, host build and immutable creation fingerprint. Only claimExpired may replace the owner. Require a 64-character lowercase hex launchIntentDigest after the one-shot intent CAS, absent before it. Never clear a committed one-shot intent during recovery. A PLANNED entry uses its preallocated reservation key as groupIdentity until reserve returns a verified identity. Never infer an identity from PID.

```java
package io.github.izuloom.korda.sandbox;

import java.time.Instant;
import java.util.Optional;

public record LeaseEntry(String id, long revision, Status status, String hostBuild,
                  String decisionDigest, String owner, String groupIdentity,
                  String creationFingerprint, Optional<String> launchIntentDigest, Instant heartbeat,
                  Optional<CleanupReceipt> receipt) {}
```

## LeaseJournal

`record` (SB-C) forces a successful revision CAS before true. Return false for a competing owner or stale revision. `get` (SB-C) returns the latest committed entry or empty. `listExpired` (SB-C) returns one immutable page in next-check, expiry then ID order, 1–256 requested. Read the same durable store on restart. Never translate a storage fault into an empty result. Throw CLEANUP_PENDING on uncertain writes. `claimExpired` (SB-H) conditionally takes a due revision under a new owner only after host fencing, atomically returning its committed successor entry. Return empty on a lost race or non-due owner. A surviving owner cannot be taken over solely from an overdue heartbeat. Quarantine any authority gap.

```java
package io.github.izuloom.korda.sandbox;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface LeaseJournal {
    public boolean record(long expectedRevision, LeaseEntry next);
    public Optional<LeaseEntry> get(String id);
    public List<LeaseEntry> listExpired(Instant now, int limit);
    public Optional<LeaseEntry> claimExpired(LeaseEntry observed, String newOwner, Instant now);
}
```

## HostControls

`verify` and `authorize` (SB-A, SM-A) recheck identity, binding and proof on the actual host. Empty optional spec means discovery only. `reserve` (SB-C/SM-A) persists the fenced group associated with the sandbox ID and returns its verified identity. `empty` and `terminate` (SM-C/D) operate on the full verified group. `revoke` (SB-C) releases owned authority once. `quarantine` (SB-C/SM-D) durably isolates a resource with an audited stable reason even when the primary store is full. Each control must be idempotent for a matching entry and reject a mismatched owner.

```java
package io.github.izuloom.korda.sandbox;

import io.github.izuloom.korda.workspace.TargetRef;
import io.github.izuloom.korda.workspace.WorkspaceLease;
import java.time.Instant;
import java.util.Optional;

public interface HostControls {
    public CapabilityReport verify(TargetRef target, Optional<SandboxSpec> spec);
    public String reserve(String id, SandboxSpec spec, Instant expiry);
    public boolean authorize(SandboxSpec spec, WorkspaceLease lease);
    public boolean empty(LeaseEntry entry);
    public void terminate(LeaseEntry entry);
    public void revoke(LeaseEntry entry);
    public void quarantine(LeaseEntry entry, String reason);
}
```

## Reaper

The constructor (SB-C) borrows the durable journal, control provider, UTC clock and executor. `reconcile` (SB-C, SM-D) claims one recoverable entry or returns existing proof. Unknown or unverified groups require quarantine. `sweep` (SB-C) processes 1–256 expired entries in journal order and returns the immutable ordered receipts. Schedule startup and 5 s periodic sweeps externally, never create an implicit daemon.

```java
package io.github.izuloom.korda.sandbox;

import java.time.Clock;
import java.util.List;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;

public final class Reaper {
    public Reaper(LeaseJournal journal, HostControls controls, Clock clock, Executor io) { throw new UnsupportedOperationException(); }
    public CompletionStage<CleanupReceipt> reconcile(String id) { throw new UnsupportedOperationException(); }
    public CompletionStage<List<CleanupReceipt>> sweep(int limit) { throw new UnsupportedOperationException(); }
}
```
