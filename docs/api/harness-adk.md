# harness-adk · public declarations

ADK-01 revision 4, HNS-01 revision 4, USG-01 revision 3. Declaration revision 3. This is the Google Cloud implementation of Harness. The public surface uses only the declared Korda API and skill-reader types plus JDK classes. All com.google.adk, Google Gen AI, authentication library and reactive classes remain behind the implementation boundary.

This catalog fixes the Java surface. Every fenced declaration is a separate compilation unit. Placeholder method bodies are solely for signature compilation. No SDK, consumer or runtime behavior is delivered here. All public record constructors, accessors, enum constants and interface operations are included in the section’s acceptance mapping. Each handwritten declaration must document its purpose, validation, concurrency, failure and ownership at the declaration site.

## Assembly and ownership

Create a thread-confined builder, supply one explicit Cloud profile, identity, agent, instruction source, policy and exactly one storage mode. Duplicate settings or contradictory modes fail synchronously with IllegalArgumentException. Missing required fields or a reused builder fail with IllegalStateException. Null inputs raise NullPointerException. Build validates and snapshots without I/O and returns a NEW Harness. Settings return the same builder. Optional services default to unsupported. An absent tool registry has no tools. An omitted runtime uses a UTC system clock and a private bounded worker with four active threads and 128 queued operations. Rejection yields CAPACITY. Borrow injected resources. Never close shared stores, registry, skill catalog or worker. Owned resources drain and close under HNS-01.

**Consumer checks** AD-T01, AD-T02, AD-T05, AD-T07, AD-T08, AD-T10, HB-T02, HB-T03.

```java
package io.github.izuloom.korda.harness.adk;

import io.github.izuloom.korda.harness.Harness;
import io.github.izuloom.korda.harness.RunStore;
import io.github.izuloom.korda.harness.ToolRegistry;
import io.github.izuloom.korda.harness.usage.UsageStore;
import io.github.izuloom.korda.skills.SkillCatalog;
import java.time.Clock;
import java.util.concurrent.ExecutorService;

public final class HarnessBuilder {
    private HarnessBuilder() { throw new UnsupportedOperationException(); }
    public static HarnessBuilder create() { throw new UnsupportedOperationException(); }
    public HarnessBuilder cloud(CloudProfile profile, IdentitySource identity) { throw new UnsupportedOperationException(); }
    public HarnessBuilder instructions(InstructionSource source) { throw new UnsupportedOperationException(); }
    public HarnessBuilder agent(AgentDefinition definition) { throw new UnsupportedOperationException(); }
    public HarnessBuilder durable(RunStore runs, SessionJournal history, UsageStore usage) { throw new UnsupportedOperationException(); }
    public HarnessBuilder ephemeral() { throw new UnsupportedOperationException(); }
    public HarnessBuilder policy(PolicyService policy) { throw new UnsupportedOperationException(); }
    public HarnessBuilder tools(ToolRegistry registry) { throw new UnsupportedOperationException(); }
    public HarnessBuilder services(HostServices services) { throw new UnsupportedOperationException(); }
    public HarnessBuilder skills(SkillCatalog catalog) { throw new UnsupportedOperationException(); }
    public HarnessBuilder runtime(Clock clock, ExecutorService worker) { throw new UnsupportedOperationException(); }
    public Harness build() { throw new UnsupportedOperationException(); }
}
```

Expose only the host ports required by the deployment. Every selected port enforces the caller grant and deadline. Supplying a checkpoint port cannot change EPHEMERAL semantics.

```java
package io.github.izuloom.korda.harness.adk;

import io.github.izuloom.korda.harness.Artifacts;
import io.github.izuloom.korda.harness.Checkpoints;
import io.github.izuloom.korda.harness.Memories;
import io.github.izuloom.korda.harness.Retrieval;
import io.github.izuloom.korda.harness.TraceSink;
import java.util.Optional;

public record HostServices(Optional<Memories> memories, Optional<Retrieval> retrieval, Optional<Artifacts> artifacts, Optional<TraceSink> traces, Optional<Checkpoints> checkpoints) {}
```

```java
package io.github.izuloom.korda.harness.adk;

public enum Workflow { SINGLE, SEQUENTIAL, PARALLEL }
```

Version the instruction reference and resolve it only from trusted approved configuration. SINGLE is a leaf. SEQUENTIAL and PARALLEL require nonempty ordered children. Enforce depth 8, total 32, distinct names and no cycles. One root budget across all nodes. Keep experimental graph extensions disabled in this revision.

```java
package io.github.izuloom.korda.harness.adk;

import io.github.izuloom.korda.harness.GenerationOptions;
import io.github.izuloom.korda.harness.ModelRef;
import io.github.izuloom.korda.harness.ToolKey;
import java.util.List;
import java.util.Set;

public record AgentDefinition(String name, String version, String instructionRef, ModelRef model, GenerationOptions options, Set<ToolKey> toolKeys, List<AgentDefinition> children, Workflow workflow) {}
```

## Cloud identity and egress

This adapter supports the explicit Google Cloud endpoint family only. Reject blank project, location, credential reference and API version, nonpositive timeouts, redirects, unauthorized regions and unknown hosts. Use lower-case DNS names, the configured project, HTTPS and trusted platform certificates. Never fall back to ambient API keys. Bind each identity to one namespace and subject, refresh with single-flight ownership and fail closed on a stale grant. Credential material cannot appear in logs, serialized records, tool contexts or errors.

**Consumer checks** AD-T01, AD-T07, AD-T08, AD-T09, AD-T11, UA-T02, UA-T04.

```java
package io.github.izuloom.korda.harness.adk;

import java.util.Optional;
import java.util.Set;

public record EgressPolicy(Set<String> approvedHosts, Set<String> approvedRegions, Optional<String> proxyRef) {}
```

```java
package io.github.izuloom.korda.harness.adk;

import java.time.Duration;

public record CloudProfile(String project, String location, String apiVersion, String credentialRef, Duration connectTimeout, Duration requestTimeout, EgressPolicy egressPolicy) {}
```

```java
package io.github.izuloom.korda.harness.adk;

import java.time.Instant;
import java.util.Set;

public record Scope(String namespace, String subject, Set<String> permissions, long grantRevision, Instant deadline) {}
```

Resolve a short-lived grant from a trusted reference. Resolve once per outstanding refresh. Returning an absent, expired or mismatched identity is a denial. On success transfer ownership of the grant to the adapter.

```java
package io.github.izuloom.korda.harness.adk;

import java.util.concurrent.CompletionStage;

public interface IdentitySource {
    CompletionStage<AccessGrant> resolve(String credentialRef, Scope scope);
}
```

Copy input on receipt, return a fresh copy from copyToken and require the receiving adapter to clear that copy in a finally block. Close idempotently clears the held array. Reject subsequent token reads with IllegalStateException. The printable representation is always redacted. No Serializable implementation.

```java
package io.github.izuloom.korda.harness.adk;

import java.time.Instant;

public final class AccessGrant implements AutoCloseable {
    public AccessGrant(char[] token, Instant expiresAt, Scope scope) { throw new UnsupportedOperationException(); }
    public char[] copyToken() { throw new UnsupportedOperationException(); }
    public Instant expiresAt() { throw new UnsupportedOperationException(); }
    public Scope scope() { throw new UnsupportedOperationException(); }
    public boolean closed() { throw new UnsupportedOperationException(); }
    public void close() { throw new UnsupportedOperationException(); }
    public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.harness.adk;

public enum Action { AUTHORIZE, EGRESS, COUNT, GENERATE, TOOL, RETRIEVE, ARTIFACT, RESUME, AUDIT }
```

```java
package io.github.izuloom.korda.harness.adk;

public record InputDigest(String sha256, String policyVersion, String requestId) {}
```

```java
package io.github.izuloom.korda.harness.adk;

import io.github.izuloom.korda.harness.ModelRef;
import io.github.izuloom.korda.harness.ToolKey;
import io.github.izuloom.korda.harness.ToolTarget;
import io.github.izuloom.korda.harness.WorkspaceBinding;
import java.util.Optional;
import java.util.Set;

public record Target(String operation, Optional<ModelRef> model, Optional<ToolKey> tool, Optional<ToolTarget> device, Optional<WorkspaceBinding> workspace, Set<String> sourceRefs) {}
```

```java
package io.github.izuloom.korda.harness.adk;

import io.github.izuloom.korda.harness.Problem;
import java.time.Instant;
import java.util.Optional;

public record Decision(boolean allowed, String policyDigest, long grantRevision, Instant expiresAt, Optional<Problem> denial) {}
```

Require an explicit unexpired allowance bound to action, input digest, target and grant revision. A denial carries a safe reason. Failed policy evaluation denies the operation. Independently gate cloud egress, tool dispatch and return transfer.

```java
package io.github.izuloom.korda.harness.adk;

import java.util.concurrent.CompletionStage;

public interface PolicyService {
    CompletionStage<Decision> evaluate(Action action, Scope scope, InputDigest input, Target target);
}
```

## Durable ADK journal

Map namespace, app, opaque user and branch to one isolated ADK session. Schema version 1 carries SDK version, a protected state object and an immutable authorized prefix hash. Never deserialize executable objects. All values are immutable snapshots. Store only encrypted state and event references with authenticated digests. Bind state, event and outbox in one transaction under the active writer epoch. Deduplicate by session and event ID before revision CAS. A changed event digest fails JOURNAL_CONFLICT. Stale epochs and replay gaps block resume. The durable implementation must be reopenable in a second JVM.

**Consumer checks** AD-T04, AD-T05, AD-T06, AD-T08, HA-T05, HA-T10.

```java
package io.github.izuloom.korda.harness.adk;

import io.github.izuloom.korda.harness.BranchId;
import io.github.izuloom.korda.harness.SessionId;

public record JournalKey(String namespace, String app, String userRef, String sessionRef, SessionId sessionId, BranchId branchId) {}
```

```java
package io.github.izuloom.korda.harness.adk;

public record ProtectedValue(String objectRef, String digest, String keyVersion, long length) {}
```

```java
package io.github.izuloom.korda.harness.adk;

public record SessionImage(JournalKey key, int schemaVersion, String sdkVersion, long revision, long lastSeq, String prefixDigest, ProtectedValue state, boolean deleted) {}
```

```java
package io.github.izuloom.korda.harness.adk;

import io.github.izuloom.korda.harness.RunId;
import java.time.Instant;
import java.util.List;
import java.util.Optional;

public record JournalEvent(String eventId, long seq, RunId runId, String invocationId, String author, String agentBranch, String digest, ProtectedValue event, Optional<ProtectedValue> stateDelta, ProtectedValue resultingState, List<String> actionRefs, Instant occurredAt) {}
```

```java
package io.github.izuloom.korda.harness.adk;

import io.github.izuloom.korda.harness.Lease;

public record JournalAppend(JournalKey key, long expectedRevision, Lease writer, JournalEvent event, String outboxId) {}
```

```java
package io.github.izuloom.korda.harness.adk;

public record JournalCommit(JournalKey key, long revision, long seq, boolean duplicate) {}
```

Create revision zero once. Get omits missing or unauthorized records. List filters before paging by an opaque HNS cursor. Append advances revision and a contiguous sequence. Read strictly after seq through the committed upper bound, limit 1–200. Delete tombstones and revokes state before cleanup. Flush waits for local persistence through the requested watermark. The trusted adapter validates policy before every journal call and consumes projections by stable source event ID.

```java
package io.github.izuloom.korda.harness.adk;

import io.github.izuloom.korda.harness.Cursor;
import io.github.izuloom.korda.harness.Durability;
import io.github.izuloom.korda.harness.Page;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.CompletionStage;

public interface SessionJournal {
    CompletionStage<ProtectedValue> stage(JournalSlot slot, JournalBytes plaintext);
    CompletionStage<JournalBytes> open(JournalSlot slot, ProtectedValue value);
    CompletionStage<List<Projection>> pending(JournalKey key, int limit);
    CompletionStage<Void> acknowledge(JournalKey key, String outboxId, String digest, long runWatermark);
    CompletionStage<Integer> rewrap(JournalKey key, String fromWrappingKey, String toWrappingKey, int limit);
    CompletionStage<Integer> sweep(JournalKey key, int limit);
    int schemaVersion();
    Durability durability();
    CompletionStage<SessionImage> create(SessionImage initial);
    CompletionStage<Optional<SessionImage>> get(JournalKey key);
    CompletionStage<Page<SessionImage>> list(String namespace, String app, String userRef, Cursor cursor);
    CompletionStage<JournalCommit> append(JournalAppend change);
    CompletionStage<List<JournalEvent>> readAfter(JournalKey key, long seq, long through, int limit);
    CompletionStage<JournalCommit> delete(JournalKey key, long expectedRevision, long epoch);
    CompletionStage<Void> flush(JournalKey key, long through);
}
```


### Protected content and recovery

These are host-only ports. Never forward them to a model, tool or service consumer. JournalSlot binds the key, role, destination sequence and source event. Sequence zero takes a STATE with eventId `seed`. Sequences one and later take EVENT and STATE with an optional DELTA. Opening a different role or sequence must fail. Never use an arbitrary reference as a filesystem path or URL.

```java
package io.github.izuloom.korda.harness.adk;

public enum ValueRole { STATE, EVENT, DELTA }
```

```java
package io.github.izuloom.korda.harness.adk;

public record JournalSlot(JournalKey key, ValueRole role, long seq, String eventId) {}
```

```java
package io.github.izuloom.korda.harness.adk;

public final class JournalBytes implements AutoCloseable {
    public JournalBytes(byte[] bytes) { throw new UnsupportedOperationException(); }
    public int length() { throw new UnsupportedOperationException(); }
    public byte[] copy() { throw new UnsupportedOperationException(); }
    public boolean closed() { throw new UnsupportedOperationException(); }
    public void close() { throw new UnsupportedOperationException(); }
    public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.harness.adk;

public record Projection(JournalKey key, String outboxId, JournalEvent event, String prefixDigest) {}
```

JournalBytes takes a defensive copy of 1 through 4194304 bytes. Never print contents. Keep original length after idempotent close. Serialize copy against close. A closed copy request fails with IllegalStateException. Clear the owned buffer on close. Stage copies synchronously before returning a stage and clears temporary copies on both paths. The caller closes its own input immediately after stage returns, and closes every successful open result. A cancelled open that cannot transfer ownership closes the result internally. No serialized Java objects, direct arrays in records or SDK types.

Stage durably reserves one encrypted immutable object, never a visible event. Open authenticates a committed live reference, returns one owned buffer or no bytes on failure. Pending lists unacknowledged projections in increasing sequence order. Acknowledge binds the event digest to a verified RunStore receipt. Repeating the identical acknowledgment is harmless. Rewrap changes only the host wrapping key of up to limit live or staged objects in objectRef order. Never mutate the logical keyVersion of a ProtectedValue. Sweep reclaims at most limit eligible objects using database time. Maintenance returns the count changed. All three bounded methods accept 1 through 200. Different wrapping keys and a separately authorized maintenance identity are mandatory for rewrap. Sweep and rewrap never advance a session's visible revision. Journal operations report HarnessException with the codes in the paired [transaction contract](../libraries/adk.md#implementation-decisions). No administrative operation is inferred from a model permission.

**Consumer checks** AD-J01 through AD-J10 and AD-S02 through AD-S05.

## Trusted instructions

The builder requires exactly one borrowed source. The trusted host resolves the immutable instruction reference within the current scope, independently from model configuration or user-controlled skill content. Complete exceptionally when unavailable. Return an owned JournalBytes that the adapter closes after digest validation and strict decoding, including on early denial and cancellation. Never interpolate state variables. AUTHORIZE is the general non-transport decision for local operations. It does not grant outbound transfer. See AD-R01 through AD-R04 in the [integration contract](../libraries/adk.md#rehearsal-decisions).

```java
package io.github.izuloom.korda.harness.adk;

import java.util.concurrent.CompletionStage;

public interface InstructionSource {
    CompletionStage<JournalBytes> resolve(String instructionRef, Scope scope);
}
```
