# harness-api · public declarations

HNS-01 revision 4, USG-01 revision 3. Declaration revision 3. This JDK-only publication owns every type below, including its usage subpackage. No Google, skill-reader, execution, MCP, database or Spring classes cross this boundary.

This catalog fixes the Java surface. Every fenced declaration is a separate compilation unit. Placeholder method bodies are solely for signature compilation. No SDK, consumer or runtime behavior is delivered here. All public record constructors, accessors, enum constants and interface operations are included in the section’s acceptance mapping. Each handwritten declaration must document its purpose, validation, concurrency, failure and ownership at the declaration site.

## Identity and lifecycle

Identifiers are case-sensitive 1–128 ASCII alphanumerics, underscore or hyphen. Require at least 128 random bits for generated IDs. All components and collection elements are non-null. Reject null synchronously with NullPointerException, invalid shapes with IllegalArgumentException. Collections are immutable copies. Text is strict UTF-8. SHA-256 is lowercase hex. Times are UTC, durations positive and checked with monotonic elapsed time. Revisions and sequences are nonnegative. Views use Optional for unavailable fields. No caller-supplied role, model output or request field authenticates a subject. Reauthorize every operation including replay. Exceptions from asynchronous domain work carry safe Problem details. Subject, namespace, grant revision, operation and scope determine access. Never emit raw user content in exceptions, diagnostics or toString.

**Consumer checks** HA-T01, HA-T05, HA-T08, HA-T09, HA-T10.

```java
package io.github.izuloom.korda.harness;

public record SessionId(String value) {}
```

```java
package io.github.izuloom.korda.harness;

public record BranchId(String value) {}
```

```java
package io.github.izuloom.korda.harness;

public record MessageId(String value) {}
```

```java
package io.github.izuloom.korda.harness;

public record RunId(String value) {}
```

```java
package io.github.izuloom.korda.harness;

public record ApprovalId(String value) {}
```

```java
package io.github.izuloom.korda.harness;

public record ToolCallId(String value) {}
```

```java
package io.github.izuloom.korda.harness;

public record ModelCallId(String value) {}
```

```java
package io.github.izuloom.korda.harness;

public record AttemptId(String value) {}
```

```java
package io.github.izuloom.korda.harness;

public record SnapshotId(String value) {}
```

```java
package io.github.izuloom.korda.harness;

public record CheckpointId(String value) {}
```

```java
package io.github.izuloom.korda.harness;

public record ArtifactId(String value) {}
```

```java
package io.github.izuloom.korda.harness;

public record MemoryId(String value) {}
```

Empty value selects the first authorized page or stream origin. Otherwise accept opaque unpadded base64url values of at most 512 bytes, issued for this scope, filter and watermark. A cursor grants no permission.

```java
package io.github.izuloom.korda.harness;

public record Cursor(String value) {}
```

Default limit 50, maximum 200 items. Apply access filtering before the limit. Empty next marks exhaustion.

```java
package io.github.izuloom.korda.harness;

import java.util.List;
import java.util.Optional;

public record Page<T>(List<T> items, Optional<Cursor> next, long snapshotSeq) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Set;

public record CallContext(String subject, String namespace, Set<String> scopes, long grantRevision, String requestId, String traceId, Instant deadline, String idempotencyKey) {}
```

Codes are stable uppercase ASCII names from HNS-01 and USG-01. Preserve unknown codes, default retryable to false. Never auto-retry a possibly dispatched effect.

```java
package io.github.izuloom.korda.harness;

import java.time.Duration;
import java.util.Map;
import java.util.Optional;

public record Problem(String code, String message, boolean retryable, Optional<Duration> retryAfter, String traceId, Map<String,String> details) {}
```

```java
package io.github.izuloom.korda.harness;

public final class HarnessException extends RuntimeException {
    private static final long serialVersionUID = 1L;
    public HarnessException(Problem problem) { throw new UnsupportedOperationException(); }
    public Problem problem() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.harness;

public enum HarnessState { NEW, STARTING, READY, DRAINING, CLOSED, FAILED }
```

```java
package io.github.izuloom.korda.harness;

public enum Durability { EPHEMERAL, DURABLE }
```

```java
package io.github.izuloom.korda.harness;

import java.util.Map;
import java.util.Set;

public record ReadyReport(Durability durability, Set<String> enabled, Map<String,Problem> failed, int schemaVersion) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;

public record DrainReport(List<RunId> closed, List<RunId> pendingRuns, List<AttemptId> pendingAttempts, List<String> pendingExecutions, List<Problem> flushErrors) {}
```

Start is single-flight. Accessors return stable, borrowed, scoped service views. Optional capabilities report UNSUPPORTED on invocation. Drain fences admission and flushes usage, events and receipts. Close is idempotent, uses a 30-second grace on management threads and leaves injected resources alive.

```java
package io.github.izuloom.korda.harness;

import io.github.izuloom.korda.harness.usage.UsageService;
import java.time.Duration;
import java.util.concurrent.CompletionStage;

public interface Harness extends AutoCloseable {
    CompletionStage<ReadyReport> start();
    HarnessState state();
    ModelCatalog models();
    Sessions sessions();
    Messages messages();
    Branches branches();
    ContextService contexts();
    Memories memories();
    Retrieval retrieval();
    Skills skills();
    ToolRegistry tools();
    Approvals approvals();
    Runs runs();
    UsageService usage();
    Artifacts artifacts();
    Checkpoints checkpoints();
    Traces traces();
    CompletionStage<DrainReport> drain(Duration grace);
    void close();
}
```

## Admission and recovery

A branch head carries the exact last committed node and revision. An empty branch has no message. Admission requires a present head matching inputMessageId. A new idempotency key atomically reserves a head. The same key and digest returns the same run. Stale or mismatched requests fail with HEAD_CONFLICT or IDEMPOTENCY_CONFLICT. Tool placement uses host-bound references, never an executable path. Generation, concurrency and output limits include descendants. Default limits are 16 model calls, 32 tool calls, four parallel tools, 1 MiB and 300 seconds. Apply the earliest deadline.

**Consumer checks** HA-T01, HA-T03, HA-T05, HA-T08, HA-T09.

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;

public record Head(Optional<MessageId> messageId, long revision) {}
```

```java
package io.github.izuloom.korda.harness;

public record ToolTarget(String deviceId, String applicationId, String instanceId) {}
```

```java
package io.github.izuloom.korda.harness;

public record WorkspaceBinding(ToolTarget target, String workspaceId, long generation) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Duration;

public record RunLimits(int maxModelCalls, int maxToolCalls, int maxParallelTools, long outputBytes, Duration timeout) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Optional;
import java.util.Set;

public record RunRequest(SessionId sessionId, BranchId branchId, Head expectedHead, MessageId inputMessageId, String agentVersion, ModelSelection modelSelection, ContextPolicy contextPolicy, Set<ToolKey> allowedTools, Optional<ToolTarget> toolTarget, Optional<WorkspaceBinding> workspace, RunLimits limits, Instant deadline, Optional<SnapshotId> contextId) {}
```

```java
package io.github.izuloom.korda.harness;

public enum RunState { ACCEPTED, BUILDING_CONTEXT, RUNNING, WAITING_APPROVAL, WAITING_TOOL, SUSPENDED, CANCEL_REQUESTED, COMPLETED, FAILED, CANCELLED }
```

```java
package io.github.izuloom.korda.harness;

import io.github.izuloom.korda.harness.usage.Coverage;
import java.util.List;
import java.util.Optional;

public record RunSnapshot(RunId id, SessionId sessionId, BranchId branchId, RunState state, long revision, Head head, long lastSeq, Cursor cursor, List<ApprovalId> activeApprovalIds, List<String> pendingExecutions, long usageRevision, Coverage usageCompleteness, Optional<Problem> problem, Optional<MessageId> finalMessageId) {}
```

```java
package io.github.izuloom.korda.harness;

public record CancelRequest(String reason, long expectedRevision) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;

public record CancelAck(RunState state, long revision, List<String> pendingExecutions) {}
```

```java
package io.github.izuloom.korda.harness;

public record ResumeRequest(RunId runId, CheckpointId checkpointId, long expectedRevision) {}
```

```java
package io.github.izuloom.korda.harness;

public enum ResumeStatus { RESUMED, RESUME_UNSUPPORTED, RECONCILIATION_REQUIRED, CONFLICT }
```

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;

public record ResumeDecision(ResumeStatus status, long revision, Optional<String> reason) {}
```

Get and watch are read-only. Cancel marks scheduling stopped independently of downstream receipts. Resume requires a durable checkpoint, exclusive claim, known effects and a verified adapter. No implicit restart.

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;
import java.util.concurrent.Flow;

public interface Runs {
    CompletionStage<RunHandle> submit(RunRequest request, CallContext caller);
    CompletionStage<RunSnapshot> get(RunId id, CallContext caller);
    Flow.Publisher<RunEvent> watch(RunId id, Cursor after, CallContext caller);
    CompletionStage<CancelAck> cancel(RunId id, CancelRequest request, CallContext caller);
    CompletionStage<ResumeDecision> resume(ResumeRequest request, CallContext caller);
}
```

Capture the subject on creation, revalidate it on access. Completion resolves to one terminal snapshot, including failed or cancelled runs. A cancelled observer has no effect on execution.

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;
import java.util.concurrent.Flow;

public interface RunHandle {
    RunId id();
    CompletionStage<RunSnapshot> snapshot();
    Flow.Publisher<RunEvent> events(Cursor after);
    CompletionStage<RunSnapshot> completion();
}
```

## Session tree and messages

Create allocates an empty default branch. Rename requires a nonblank title, other changes omit it. Archive bars writes, delete hides content and schedules purge, restore succeeds only before irreversible purge. Session retention is host-supplied. Messages are committed immutable nodes. Uncommitted text belongs only to event projections. A revision creates a sibling on a new branch. Regeneration returns a branch at the preceding user input with no model call. Fork verifies the original head. Select updates preference only. Compare returns shared ancestor and unique suffixes.

**Consumer checks** HA-T01, HA-T02, HA-T03, HA-T06, HA-T10.

```java
package io.github.izuloom.korda.harness;

public enum SessionState { ACTIVE, ARCHIVED, DELETED, PURGED }
```

```java
package io.github.izuloom.korda.harness;

import java.time.Duration;

public record SessionSpec(String app, String title, Duration retention) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Duration;
import java.time.Instant;

public record Session(SessionId id, String app, String subject, String namespace, String title, long revision, BranchId defaultBranch, BranchId selectedBranch, Duration retention, SessionState state, Instant createdAt) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;
import java.util.Set;

public record SessionFilter(Optional<String> app, Set<SessionState> states, int limit) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;

public record SessionChange(SessionId id, long expectedRevision, Optional<String> title) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface Sessions {
    CompletionStage<Session> create(SessionSpec spec, CallContext caller);
    CompletionStage<Session> get(SessionId id, CallContext caller);
    CompletionStage<Page<Session>> list(SessionFilter filter, Cursor cursor, CallContext caller);
    CompletionStage<Session> rename(SessionChange change, CallContext caller);
    CompletionStage<Session> archive(SessionChange change, CallContext caller);
    CompletionStage<Session> delete(SessionChange change, CallContext caller);
    CompletionStage<Session> restore(SessionChange change, CallContext caller);
}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;

public record Branch(BranchId id, SessionId sessionId, Optional<BranchId> parent, Optional<MessageId> forkPoint, Head head, Optional<ModelSelection> model) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;
import java.util.Optional;

public record BranchDiff(Optional<MessageId> ancestor, List<MessageId> left, List<MessageId> right) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface Branches {
    CompletionStage<Branch> fork(MessageId at, Head expectedHead, CallContext caller);
    CompletionStage<Page<Branch>> list(SessionId sessionId, Cursor cursor, CallContext caller);
    CompletionStage<Branch> select(BranchId branchId, long expectedRevision, CallContext caller);
    CompletionStage<Head> head(BranchId branchId, CallContext caller);
    CompletionStage<BranchDiff> compare(BranchId left, BranchId right, CallContext caller);
}
```

```java
package io.github.izuloom.korda.harness;

public enum Role { SYSTEM, DEVELOPER, USER, ASSISTANT, TOOL }
```

```java
package io.github.izuloom.korda.harness;

public enum MessageStatus { COMMITTED, REDACTED, TOMBSTONED }
```

Part IDs are unique per message. The public history stores a safe projection of tool input and output. Recover opaque model continuation state from restricted storage only.

```java
package io.github.izuloom.korda.harness;

public sealed interface Part permits Part.Text, Part.Attachment, Part.Invocation, Part.Result, Part.Reference, Part.Artifact {
    String id();
    record Text(String id, String text) implements Part {}
    record Attachment(String id, Blob blob, String mediaType) implements Part {}
    record Invocation(String id, ToolCallId callId, ToolKey key, String argumentsDigest) implements Part {}
    record Result(String id, ToolCallId callId, ToolStatus status, String summary) implements Part {}
    record Reference(String id, Citation citation) implements Part {}
    record Artifact(String id, ArtifactId artifactId, long version) implements Part {}
}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public record Message(MessageId id, Optional<MessageId> parentId, BranchId branchId, Role role, List<Part> parts, MessageStatus status, String source, Instant createdAt, long revision) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;

public record MessageDraft(BranchId branchId, Role role, List<Part> parts, String source) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;

public record MessageEdit(MessageId id, List<Part> replacement, String reason) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface Messages {
    CompletionStage<Message> append(MessageDraft draft, Head expectedHead, CallContext caller);
    CompletionStage<Message> get(MessageId id, CallContext caller);
    CompletionStage<Page<Message>> page(BranchId branchId, Cursor cursor, CallContext caller);
    CompletionStage<Message> revise(MessageEdit edit, Head expectedHead, CallContext caller);
    CompletionStage<Branch> regenerate(MessageId id, Head expectedHead, CallContext caller);
}
```

## Model and request snapshots

A selection is immutable for one run. Require a fresh authoritative model check for each mandatory operation. Never guess absent limits. Use finite temperature and topP in provider ranges, positive output cap and an explicit model version. A model switch between runs verifies signatures, history, tool capabilities and cache. Preview locally, authorize Cloud counting separately. Record included and dropped items. Truncate oldest optional material only after low-priority retrieval. Compact once per authorized interval through ADK, then recount. Unknown exact coverage blocks hard admission.

**Consumer checks** HA-T02, HA-T06, HA-T09, US-T04, US-T05, UA-T04.

```java
package io.github.izuloom.korda.harness;

public enum ModelFeature { GENERATE, STREAM, TOOLS, MEDIA, STRUCTURED_OUTPUT, THINKING, CACHE, COUNT, EMBED }
```

```java
package io.github.izuloom.korda.harness;

public enum Support { SUPPORTED, UNSUPPORTED, UNKNOWN }
```

```java
package io.github.izuloom.korda.harness;

public enum ModelReason { AVAILABLE, SDK_PATH_MISSING, ADK_UNSUPPORTED, REGION_UNAVAILABLE, IAM_DENIED, RATE_LIMITED, MODEL_UNKNOWN, UNVERIFIED }
```

```java
package io.github.izuloom.korda.harness;

public record ModelRef(String publisher, String name, String version) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Map;
import java.util.Optional;
import java.util.OptionalDouble;

public record GenerationOptions(OptionalDouble temperature, OptionalDouble topP, int maxOutputTokens, Optional<String> thinkingConfigJson, Optional<String> responseMimeType, Optional<String> responseSchemaJson, String toolMode, Map<String,String> safetySettings) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Set;

public record ModelSelection(ModelRef model, GenerationOptions options, Set<ModelFeature> required) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Set;

public record ModelFilter(String location, Set<ModelFeature> required, int limit) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.List;
import java.util.Map;

public record ModelCheck(ModelRef model, Map<ModelFeature,Support> features, ModelReason reason, String provenance, String location, Instant verifiedAt, List<String> limitations) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.OptionalLong;

public record ModelCard(ModelRef model, OptionalLong inputLimit, OptionalLong outputLimit, OptionalLong combinedLimit, ModelCheck check) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface ModelCatalog {
    CompletionStage<Page<ModelCard>> list(ModelFilter filter, Cursor cursor, CallContext caller);
    CompletionStage<ModelCard> describe(ModelRef model, CallContext caller);
    CompletionStage<ModelCard> refresh(ModelRef model, CallContext caller);
    CompletionStage<ModelCheck> check(ModelSelection selection, CallContext caller);
    CompletionStage<Head> select(BranchId branch, ModelSelection selection, Head expectedHead, CallContext caller);
}
```

```java
package io.github.izuloom.korda.harness;

public record ContextPolicy(String version, long reservedOutput, long safetyMargin, boolean hardLimit, boolean allowCompaction, int maxRetrievalItems) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;
import java.util.Optional;
import java.util.Set;

public record ContextQuery(SessionId sessionId, BranchId branchId, Head head, ModelSelection model, ContextPolicy policy, Set<ToolKey> tools, List<SkillSelection> skills, List<MemoryId> memories, List<Hit> retrieval, List<ArtifactId> attachments, Optional<String> cacheRef) {}
```

```java
package io.github.izuloom.korda.harness;

import io.github.izuloom.korda.harness.usage.ContextBudget;
import io.github.izuloom.korda.harness.usage.ContextComponent;
import java.time.Instant;
import java.util.List;
import java.util.Optional;

public record ContextSnapshot(SnapshotId id, ContextQuery query, String requestDigest, List<ContextComponent> components, List<String> exclusionReasons, long grantRevision, String catalogDigest, Instant preparedAt, Optional<ContextBudget> budget) {}
```

```java
package io.github.izuloom.korda.harness;

import io.github.izuloom.korda.harness.usage.ContextBudget;
import java.util.concurrent.CompletionStage;

public interface ContextService {
    CompletionStage<ContextSnapshot> preview(ContextQuery query, CallContext caller);
    CompletionStage<ContextSnapshot> compose(ContextQuery query, CallContext caller);
    CompletionStage<ContextBudget> count(SnapshotId id, CallContext caller);
    CompletionStage<ContextSnapshot> truncate(SnapshotId id, ContextPolicy policy, CallContext caller);
    CompletionStage<ContextSnapshot> compact(SnapshotId id, ContextPolicy policy, CallContext caller);
    CompletionStage<ContextSnapshot> inspect(SnapshotId id, CallContext caller);
}
```

## Memory, retrieval and citations

A memory grant is independent of chat history. Mutations require a current scope and version. Forget and purge revoke access before asynchronous cleanup. Query topK is 1–100. Check source version, transfer permission and authorization both before search and before disclosure. A hit contains exactly one of text or blob. Use half-open Unicode scalar offsets, 1-based page and 0-based block. Only compare scores within their declared metric. Merge by reciprocal rank with denominator 60 plus the one-based rank, then break ties by source, version and chunk ID. Reranking requires an authorized strategy and independent metering for any model request.

**Consumer checks** HA-T02, HA-T06, HA-T09, UA-T04.

```java
package io.github.izuloom.korda.harness;

public record MemoryScope(String namespace, String subject, String collection) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;

public record MemoryDraft(MemoryScope scope, String text, String source, String consentRef, Instant expiresAt) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;

public record Memory(MemoryId id, MemoryDraft value, long version, Instant updatedAt) {}
```

```java
package io.github.izuloom.korda.harness;

public record MemoryQuery(MemoryScope scope, String query, Cursor cursor, int limit) {}
```

```java
package io.github.izuloom.korda.harness;

public record MemoryEdit(MemoryId id, long expectedRevision, MemoryDraft replacement) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;

public record PurgeReceipt(List<MemoryId> revoked, List<String> pendingInvalidations, long revision) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.concurrent.CompletionStage;

public interface Memories {
    CompletionStage<Memory> put(MemoryDraft draft, CallContext caller);
    CompletionStage<Memory> get(MemoryId id, CallContext caller);
    CompletionStage<Page<Memory>> find(MemoryQuery query, CallContext caller);
    CompletionStage<Page<Memory>> list(MemoryScope scope, Cursor cursor, CallContext caller);
    CompletionStage<Memory> correct(MemoryEdit edit, CallContext caller);
    CompletionStage<PurgeReceipt> forget(MemoryId id, long expectedRevision, CallContext caller);
    CompletionStage<PurgeReceipt> purgeExpired(Instant through, CallContext caller);
}
```

```java
package io.github.izuloom.korda.harness;

public record SourceRef(String origin, String sourceId, String version, String digest) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.OptionalInt;

public record Locator(OptionalInt page, OptionalInt block, long start, long end, String anchorDigest) {}
```

```java
package io.github.izuloom.korda.harness;

public record Citation(SourceRef source, String chunkId, Locator location, String quoteDigest) {}
```

```java
package io.github.izuloom.korda.harness;

public enum Direction { HIGHER_FIRST, LOWER_FIRST }
```

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;

public record Hit(String chunkId, SourceRef source, Locator locator, Optional<String> text, Optional<Blob> blob, String scoreKind, Direction direction, double score, String digest) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Map;
import java.util.Set;

public record QuerySpec(String query, Set<SourceRef> sources, Set<String> scopes, Map<String,String> filters, int topK, Instant deadline, boolean transferAllowed) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;

public record RetrievalPlan(QuerySpec query, List<SourceRef> authorizedSources, String policyDigest, long grantRevision) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;
import java.util.Map;
import java.util.Optional;

public record RetrievalPage(List<Hit> hits, Map<SourceRef,Problem> unavailable, Optional<Cursor> next) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;

public record RankingPolicy(String version, Optional<ModelRef> reranker, int topK) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface Retriever {
    CompletionStage<RetrievalPage> search(QuerySpec query, Cursor after, CallContext caller);
}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;
import java.util.concurrent.CompletionStage;

public interface Retrieval {
    CompletionStage<RetrievalPlan> plan(QuerySpec query, CallContext caller);
    CompletionStage<RetrievalPage> retrieve(RetrievalPlan plan, CallContext caller);
    CompletionStage<RetrievalPage> next(RetrievalPlan plan, Cursor after, CallContext caller);
    CompletionStage<RetrievalPage> merge(RetrievalPlan plan, java.util.Map<String,RetrievalPage> streams, CallContext caller);
    CompletionStage<RetrievalPage> rerank(RetrievalPage page, RankingPolicy policy, CallContext caller);
    CompletionStage<Citation> cite(Hit hit, CallContext caller);
}
```

## Skill projection and artifacts

Skill activation never grants a tool right. Use exact immutable origin, version and digest across the reader boundary. A blob is a SHA-256 content reference with nonnegative length. Never expose a raw storage URI. Creating a version binds an already staged, verified blob. The first revision uses expectedRevision=0. Describe and open resolve the exact version-specific artifact ID. The caller owns the verified stream. Delete revokes access before cleanup. Retain applies host retention policy.

**Consumer checks** SK-T04, HA-T06, HA-T07, HE-T05.

```java
package io.github.izuloom.korda.harness;

public record SkillSelection(String origin, String name, String version, String digest, long expectedRevision) {}
```

```java
package io.github.izuloom.korda.harness;

public record SkillSummary(SkillSelection selection, String description, boolean active) {}
```

```java
package io.github.izuloom.korda.harness;

public record SkillBinding(SkillSelection selection, long revision, long grantRevision) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface Skills {
    CompletionStage<Page<SkillSummary>> list(Cursor cursor, CallContext caller);
    CompletionStage<SkillBinding> activate(SkillSelection selection, CallContext caller);
    CompletionStage<String> instructions(SkillSelection selection, CallContext caller);
    CompletionStage<Long> disable(SkillSelection selection, CallContext caller);
}
```

```java
package io.github.izuloom.korda.harness;

public record Blob(String algorithm, String digest, long length) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Optional;

public record ArtifactDraft(String logicalId, long expectedRevision, RunId runId, Optional<ToolCallId> toolCallId, String producer, String mediaType, Blob blob, String policyRef, Instant expiresAt) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;

public record ArtifactVersion(ArtifactId id, long version, ArtifactDraft source, Instant createdAt) {}
```

```java
package io.github.izuloom.korda.harness;

public record ArtifactReceipt(ArtifactId id, long revision, boolean available, boolean cleanupPending) {}
```

```java
package io.github.izuloom.korda.harness;

import java.io.InputStream;
import java.util.concurrent.CompletionStage;

public interface Artifacts {
    CompletionStage<ArtifactVersion> createVersion(ArtifactDraft draft, CallContext caller);
    CompletionStage<ArtifactVersion> describe(ArtifactId id, CallContext caller);
    CompletionStage<Page<ArtifactVersion>> list(RunId id, Cursor cursor, CallContext caller);
    CompletionStage<InputStream> open(ArtifactId id, CallContext caller);
    CompletionStage<ArtifactReceipt> retain(ArtifactId id, long expectedRevision, CallContext caller);
    CompletionStage<ArtifactReceipt> delete(ArtifactId id, long expectedRevision, CallContext caller);
}
```

## Tool dispatch and grants

Tool keys are local namespace, exact name and version. Registry mutation is synchronous and host-only until start. Reject duplicate keys. Codec I/O uses immutable values and strict JSON, 64 KiB arguments, depth 32, no duplicate keys. Preserve absent, empty and null distinctly. Reject unregistered or unknown schema dialects. Canonical digest covers actual arguments and authorized target. A handler receives a capability-limited context only. It cannot obtain host credentials. Commit one intent before dispatch and one receipt before returning. A receipt ambiguity never causes an automatic retry. Return a bounded model projection of at most 16 KiB plus authorized references.

**Consumer checks** HA-T04, HA-T05, HA-T07, AD-T03, HM-T02, HE-T02.

```java
package io.github.izuloom.korda.harness;

public enum Effect { READ, WRITE, EXECUTE }
```

```java
package io.github.izuloom.korda.harness;

public enum ApprovalMode { NEVER, ONCE, BOUNDED }
```

```java
package io.github.izuloom.korda.harness;

public enum ToolStatus { SUCCESS, TOOL_ERROR, REFUSED, CANCELLED, UNKNOWN }
```

```java
package io.github.izuloom.korda.harness;

public enum RetryClass { NEVER, SAFE_READ, RECONCILE_FIRST }
```

```java
package io.github.izuloom.korda.harness;

public record ToolKey(String namespace, String name, String version) {}
```

Decode and encode validate against the pinned schema, returning no partially valid value. Compute the digest of the exact UTF-8 declaration. Never resolve remote schemas.

```java
package io.github.izuloom.korda.harness;

public interface ToolCodec<T> {
    String schemaJson();
    String schemaDigest();
    T decode(String json);
    String encode(T value);
}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Duration;
import java.util.Set;

public record ToolDefinition<I,O>(ToolKey key, String description, ToolCodec<I> input, ToolCodec<O> output, Effect effect, Set<ToolTarget> targets, ApprovalMode approval, Duration timeout, int resultBytes, boolean cancellable) {}
```

```java
package io.github.izuloom.korda.harness;

public record ToolSummary(ToolKey key, String description, String inputSchema, String outputSchema, Effect effect, ApprovalMode approval) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Optional;

public record ToolCall<I>(ToolCallId toolCallId, RunId runId, ModelCallId modelCallId, Optional<String> providerCallId, ToolKey key, I arguments, String argumentsDigest, Optional<ToolTarget> target, Optional<WorkspaceBinding> workspace, String idempotencyKey, Instant deadline) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;
import java.util.Map;
import java.util.Optional;

public record ToolResult<O>(ToolStatus status, Optional<O> value, String modelText, List<ArtifactId> artifacts, List<Citation> sources, Map<String,Long> resources, Optional<String> receiptId, boolean truncated, RetryClass retry) {}
```

Caller returns an attenuated authenticated context. Cancellation resolves once when requested. Progress is increasing, best effort and never an execution receipt. Ports recheck scope, including any attempted substitution of a caller.

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface ToolContext {
    Retrieval retrieval();
    Artifacts artifacts();
    CallContext caller();
    boolean cancelled();
    CompletionStage<Void> cancellation();
    void progress(long sequence, String safeMessage);
}
```

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface ToolHandler<I,O> {
    CompletionStage<ToolResult<O>> invoke(ToolCall<I> call, ToolContext context);
}
```

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface ToolRegistry {
    <I,O> void register(RegisteredTool<I,O> binding);
    void freeze();
    CompletionStage<RegisteredTool<?,?>> resolve(ToolKey key, CallContext caller);
    <I,O> void register(ToolDefinition<I,O> definition, ToolHandler<I,O> handler);
    CompletionStage<Page<ToolSummary>> list(Cursor cursor, CallContext caller);
}
```

```java
package io.github.izuloom.korda.harness;

public enum DecisionKind { DENY, ALLOW_ONCE, ALLOW_BOUNDED }
```

```java
package io.github.izuloom.korda.harness;

public enum ApprovalState { PENDING, ALLOWED, DENIED, REVOKED, EXPIRED, CONSUMED }
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

public record ApprovalRequest(ApprovalId id, RunId runId, ToolCallId toolCallId, ToolKey tool, Effect effect, String argumentsDigest, Set<String> inputDigests, String planDigest, String policyDigest, Optional<ToolTarget> target, Optional<WorkspaceBinding> workspace, Set<String> scopes, Map<String,Long> ceilings, Instant expiresAt, String safeDiff) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;

public record ApprovalDecision(ApprovalId id, long expectedRevision, DecisionKind decision, String requestDigest, int uses, Instant expiresAt) {}
```

```java
package io.github.izuloom.korda.harness;

public record ApprovalView(ApprovalRequest request, ApprovalState state, long revision, int remainingUses) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;

public record DecisionReceipt(ApprovalId id, long revision, ApprovalState state, String decisionDigest, Instant decidedAt) {}
```

Expiry defaults to the earlier of run deadline and 120 seconds. Require 0 uses for denial, 1 for allow-once and positive bounded uses only with explicit host policy. Recheck the exact request digest before consuming. Revocation prevents future use and requests cancellation of outstanding work.

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface Approvals {
    CompletionStage<ApprovalView> get(ApprovalId id, CallContext caller);
    CompletionStage<DecisionReceipt> decide(ApprovalDecision decision, CallContext caller);
    CompletionStage<DecisionReceipt> revoke(ApprovalId id, long expectedRevision, CallContext caller);
}
```

## Host resolution and effect preparation

**Consumer checks** HA-T11, AD-S01…AD-S08, HE-T07. A handler cannot synthesize a grant. The composition root injects one trusted ToolRegistry. The host retains its mutable reference until startup. A user-facing `Harness.tools()` facade exposes scoped summaries only. Its registration, freeze and resolve operations reject with SecurityException. The trusted instance accepts registration synchronously before freeze. Its freeze is atomic and idempotent. Racing registration either enters the complete snapshot or fails with IllegalStateException. Before freeze resolve fails with IllegalStateException. After freeze, resolve performs live grant filtering and returns one typed binding, with the same absent result problem for an unknown and a forbidden key. Resolve before schema projection, after a decision and immediately before dispatch. A typed private generic method captures the pair of wildcards once. Decode through definition.input(), invoke only its paired handler, and validate against definition.output(). Mixing bindings is forbidden.

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Map;
import java.util.Set;

public record ToolProposal(String ref, String planDigest, String policyDigest, Set<String> inputs,
                           Map<String,Long> ceilings, Instant expiresAt, String safeDiff) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface ToolPreparation<I> {
    CompletionStage<ToolProposal> prepare(ToolCall<I> call, ToolContext context);
}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;

public record RegisteredTool<I,O>(ToolDefinition<I,O> definition,
                                  Optional<ToolPreparation<I>> preparation,
                                  ToolHandler<I,O> handler) {}
```

`register(definition,handler)` is only the shorthand for an empty preparation on READ with NEVER approval. Every WRITE, EXECUTE or gated tool requires preparation. Never allow NEVER on WRITE or EXECUTE. The planner runs without effect privileges. It may read capability evidence and persist an immutable operation identity. It cannot launch, write a user file, or claim approval. Its scoped opaque ref is 1–128 ASCII identifier characters. Validate lowercase SHA-256 digests, at most 256 input hashes, at most 32 named nonnegative limits and a 1024-byte sanitized UTF-8 display summary. Require a future expiry no later than the request deadline. Validate the reference on reload against the full run, tool, subject, version, operation and target tuple. Persist the proposal, approval and original call identity together before notifying. A changed value requires a new decision. The dispatcher invokes the handler only after durable intent and grant consumption. Recovery never invokes the handler for an unresolved intent.

## Durable operations and checkpoints

Trusted stores partition by namespace, subject and application. The scanner reads immutable rows in (table,key) order after the last key, with one commit watermark. Carry zero for initial watermark selection and revision zero for absent rows. Require expected revisions for every write, unique keys, and a valid lease for changes to active execution. Reject stale claims with CONFLICT. Store time governs lease expiry. Renew every 10 seconds within a 30-second term. Use canonical UTF-8 JSON for row values and version the schema. An absent row value is a tombstone. Apply rows, events and outbox inserts in one all-or-none transaction. An exact repeated mutation ID returns the same commit. A changed digest conflicts. Event reads start strictly after seq and stop at limit 1–200. Host owns connections.

**Consumer checks** HA-T01, HA-T02, HA-T04, HA-T05, HA-T10, AD-T04.

```java
package io.github.izuloom.korda.harness;

public record StoreScope(String namespace, String subject, String app) {}
```

```java
package io.github.izuloom.korda.harness;

public enum Table { SESSION, BRANCH, MESSAGE, RUN, REQUEST, TOOL, APPROVAL, CHECKPOINT, MEMORY, ARTIFACT, OUTBOX }
```

```java
package io.github.izuloom.korda.harness;

public record RowKey(Table table, String key) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;

public record Row(RowKey key, long revision, int schemaVersion, Optional<String> canonicalJson) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;

public record Lease(RunId runId, String owner, long epoch, Instant expiresAt) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;
import java.util.Map;
import java.util.Optional;

public record Mutation(String mutationId, String digest, Map<RowKey,Long> expected, Optional<Lease> lease, List<Row> writes, List<RunEvent> events) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Map;

public record Commit(long watermark, Map<RowKey,Long> revisions, Instant committedAt) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;

public record Selector(Table table, String prefix, Optional<String> afterKey, long watermark, int limit) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public record Snapshot(long watermark, List<Row> rows, Optional<String> nextKey, Instant storeTime) {}
```

Claim issues epoch 1 from expected 0 or increments an expired epoch. Renew preserves epoch and owner. Both are atomic. Flush waits for durable local writes through the given commit. Require schema 1 and DURABLE for recovery.

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface RunStore {
    CompletionStage<Commit> transact(StoreScope scope, Mutation mutation);
    CompletionStage<Snapshot> snapshot(StoreScope scope, Selector selector);
    CompletionStage<Page<RunEvent>> readAfter(StoreScope scope, RunId stream, long seq, int limit);
    CompletionStage<java.util.Optional<Commit>> proof(StoreScope scope, String mutationId);
    CompletionStage<Lease> claim(StoreScope scope, RunId run, String owner, long expectedEpoch);
    CompletionStage<Lease> renew(StoreScope scope, Lease lease);
    CompletionStage<java.util.Optional<Lease>> currentLease(StoreScope scope, RunId run);
    CompletionStage<Page<StoreScope>> partitions(String app, Cursor after, int limit);
    CompletionStage<Void> flush(StoreScope scope, long through);
    int schemaVersion();
    Durability durability();
}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Optional;
import java.util.Set;

public record Checkpoint(CheckpointId id, RunId runId, BranchId branchId, Head head, Cursor cursor, long seq, String agentVersion, ModelRef model, String invocationRef, String sessionRef, Set<ToolCallId> pendingTools, Optional<WorkspaceBinding> workspace, String stateDigest, Set<String> objectDigests, int schemaVersion, Instant createdAt) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;

public record Verification(CheckpointId id, boolean valid, List<Problem> failures) {}
```

Create captures one durable event boundary. Verify checks all references, versions and grants on each restore. Restore creates an authorized branch, without effect replay or automatic resumption.

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface Checkpoints {
    CompletionStage<Checkpoint> create(RunId run, CallContext caller);
    CompletionStage<Page<Checkpoint>> list(RunId run, Cursor cursor, CallContext caller);
    CompletionStage<Checkpoint> inspect(CheckpointId id, CallContext caller);
    CompletionStage<Verification> verify(CheckpointId id, CallContext caller);
    CompletionStage<Branch> restoreAsBranch(CheckpointId id, Head head, CallContext caller);
}
```

## Run event algebra and telemetry

Each nested record is a public final RunEvent subtype. The v1 wire kind is its exact simple type name, serialized alongside the flattened EventHeader fields and a payload object containing the remaining record components. Reject unrecognized critical kinds. First durable sequence is 1 per run. StreamGap is synthetic, carries the last delivered seq, never enters durable replay and requires a new snapshot. The exclusive cursor binds scope, stream and sequence. Keep 256 queued references at most. Coalesce text at 8 KiB or 50 ms, whichever occurs first. Offsets count Unicode scalars. Replacements and final messages supersede prior drafts. IDs and redacted status only in external telemetry.

**Consumer checks** HA-T03, HA-T05, HA-T09, HA-T10, US-T01, US-T02.

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Optional;

public record EventHeader(int schemaVersion, RunId streamId, long seq, String eventId, Instant occurredAt, String correlationId, Optional<String> causationId, Cursor cursor) {}
```

```java
package io.github.izuloom.korda.harness;

import io.github.izuloom.korda.harness.usage.UsageEvent;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.Optional;

public sealed interface RunEvent permits
        RunEvent.RunAccepted,
        RunEvent.RunStateChanged,
        RunEvent.RunSuspended,
        RunEvent.RunFinished,
        RunEvent.MessageStarted,
        RunEvent.TextDelta,
        RunEvent.PartReplaced,
        RunEvent.MessageCommitted,
        RunEvent.ContextPrepared,
        RunEvent.ContextCompacted,
        RunEvent.RetrievalCompleted,
        RunEvent.ModelCallStarted,
        RunEvent.UsageEstimated,
        RunEvent.UsageConfirmed,
        RunEvent.UsageCorrected,
        RunEvent.ToolRequested,
        RunEvent.ApprovalPending,
        RunEvent.ApprovalDecided,
        RunEvent.ToolStarted,
        RunEvent.ToolFinished,
        RunEvent.ExecutionChanged,
        RunEvent.OutputAvailable,
        RunEvent.ArtifactPublished,
        RunEvent.CheckpointSaved,
        RunEvent.RetryScheduled,
        RunEvent.StreamGap,
        RunEvent.FailureReported {
    EventHeader header();
    record RunAccepted(EventHeader header, SessionId sessionId, BranchId branchId, long revision) implements RunEvent {}
    record RunStateChanged(EventHeader header, RunState previous, RunState current, long revision) implements RunEvent {}
    record RunSuspended(EventHeader header, CheckpointId checkpointId, String reason) implements RunEvent {}
    record RunFinished(EventHeader header, RunSnapshot snapshot) implements RunEvent {}
    record MessageStarted(EventHeader header, MessageId messageId, long revision) implements RunEvent {}
    record TextDelta(EventHeader header, MessageId messageId, String partId, long offset, long revision, String text) implements RunEvent {}
    record PartReplaced(EventHeader header, MessageId messageId, Part part, long revision) implements RunEvent {}
    record MessageCommitted(EventHeader header, Message message) implements RunEvent {}
    record ContextPrepared(EventHeader header, SnapshotId snapshotId, String requestDigest) implements RunEvent {}
    record ContextCompacted(EventHeader header, SnapshotId before, SnapshotId after, ModelCallId modelCallId) implements RunEvent {}
    record RetrievalCompleted(EventHeader header, List<Citation> citations, Map<SourceRef,Problem> unavailable) implements RunEvent {}
    record ModelCallStarted(EventHeader header, ModelCallId modelCallId, String agentId, ModelRef model) implements RunEvent {}
    record UsageEstimated(EventHeader header, UsageEvent fact) implements RunEvent {}
    record UsageConfirmed(EventHeader header, UsageEvent fact) implements RunEvent {}
    record UsageCorrected(EventHeader header, UsageEvent fact) implements RunEvent {}
    record ToolRequested(EventHeader header, ToolCallId toolCallId, ToolKey tool, String argumentsDigest) implements RunEvent {}
    record ApprovalPending(EventHeader header, ApprovalView approval) implements RunEvent {}
    record ApprovalDecided(EventHeader header, DecisionReceipt decision) implements RunEvent {}
    record ToolStarted(EventHeader header, ToolCallId toolCallId, String effectKey) implements RunEvent {}
    record ToolFinished(EventHeader header, ToolCallId toolCallId, ToolStatus status, Optional<String> receiptId) implements RunEvent {}
    record ExecutionChanged(EventHeader header, String executionId, long revision, String state) implements RunEvent {}
    record OutputAvailable(EventHeader header, String executionId, String channel, long from, long through) implements RunEvent {}
    record ArtifactPublished(EventHeader header, ArtifactId artifactId, long version) implements RunEvent {}
    record CheckpointSaved(EventHeader header, CheckpointId checkpointId) implements RunEvent {}
    record RetryScheduled(EventHeader header, String operation, int attempt, Instant retryAt) implements RunEvent {}
    record StreamGap(EventHeader header, long firstAvailable, long lastAvailable) implements RunEvent {}
    record FailureReported(EventHeader header, Problem problem) implements RunEvent {}
}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Optional;

public record TraceQuery(SessionId sessionId, Optional<RunId> runId, Instant from, Instant to) {}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;

public record TraceLink(SessionId sessionId, RunId runId, Optional<ModelCallId> modelCallId, Optional<ToolCallId> toolCallId, Optional<String> executionId) {}
```

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;
import java.util.Map;
import java.util.Optional;

public record SpanView(String spanId, String operation, TraceLink correlation, Instant startedAt, Optional<Instant> endedAt, Optional<String> outcome, Map<String,Long> metrics) {}
```

Trusted nonblocking sink. Allowlist metric keys and outcomes. Ignore duplicate end for the same span. Telemetry loss cannot invalidate usage facts or trigger a new effect.

```java
package io.github.izuloom.korda.harness;

import java.time.Instant;

public interface TraceSink {
    String startSpan(String operation, TraceLink correlation, Instant startedAt);
    void link(String spanId, TraceLink correlation);
    void record(String spanId, String metric, long value);
    void end(String spanId, String outcome, Instant endedAt);
}
```

```java
package io.github.izuloom.korda.harness;

import java.util.concurrent.CompletionStage;

public interface Traces {
    CompletionStage<Page<SpanView>> export(TraceQuery filter, Cursor cursor, CallContext caller);
}
```

## Usage values and admission

Count states enforce optional value semantics in USG-01. Reject negative values. Use checked signed 64-bit arithmetic. Unknown or inapplicable fields require a reason and forbid values. Explicit zero is valid. A forecast applies to its exact digest only. Combined capacity is separately documented, never inferred. Complete generation totals require verified observed sends and provider values. Preserve overlapping cached counts and modality details as subordinate dimensions. Never add a derived total to an official total.

**Consumer checks** US-T01, US-T04, US-T05, US-T06, US-T09, UA-T01, UA-T03, UA-T04.

```java
package io.github.izuloom.korda.harness.usage;

public record UsageFactId(String value) {}
```

```java
package io.github.izuloom.korda.harness.usage;

public enum CountState { UNKNOWN, NOT_APPLICABLE, ESTIMATED, COUNTED, CONFIRMED, DERIVED }
```

```java
package io.github.izuloom.korda.harness.usage;

public enum Confidence { EXACT, UPPER_BOUND, UNKNOWN }
```

```java
package io.github.izuloom.korda.harness.usage;

public enum Coverage { COMPLETE, PARTIAL, UNKNOWN }
```

```java
package io.github.izuloom.korda.harness.usage;

public enum Operation { GENERATE, COUNT, EMBED, CACHE_CREATE, CACHE_DELETE, LIVE }
```

```java
package io.github.izuloom.korda.harness.usage;

public enum Purpose { ANSWER, SUBAGENT, COMPACT, RERANK, CONTEXT, INDEX, CACHE, OTHER }
```

```java
package io.github.izuloom.korda.harness.usage;

public enum AttemptStatus { STARTED, STREAMING, SUCCEEDED, FAILED, CANCELLED, UNCERTAIN }
```

```java
package io.github.izuloom.korda.harness.usage;

public enum CaptureKind { WIRE_USAGE, SDK_SNAPSHOT }
```

```java
package io.github.izuloom.korda.harness.usage;

import java.time.Instant;
import java.util.Optional;
import java.util.OptionalLong;

public record Count(OptionalLong value, CountState state, String source, Instant asOf, Optional<String> reason) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.OptionalLong;

public record TokenVector(Count input, Count cachedInput, Count uncachedInput, Count candidateOutput, Count reasoning, Count providerToolPrompt, Count providerTotal, Count derivedTotal, Map<String,Map<String,Count>> byModality, Optional<String> trafficType, OptionalLong firstHopPromptTokenCount, List<String> discrepancies) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import java.util.Optional;

public record ContextComponent(String kind, String refId, Count estimatedTokens, String modality, boolean included, Optional<String> truncation, String sourceVersion, String measurementMethod, Optional<String> cacheCoverage) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.ModelRef;
import java.time.Instant;

public record ConfirmedPrompt(ModelRef model, String requestDigest, Count tokens, Instant confirmedAt) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.Head;
import io.github.izuloom.korda.harness.ModelRef;
import java.time.Instant;
import java.util.List;
import java.util.Optional;

public record ContextBudget(ModelRef modelRef, Head branchHead, Count inputLimit, Count outputLimit, Count combinedLimit, long reservedOutput, long safetyMargin, Count preparedInput, Optional<ConfirmedPrompt> lastConfirmedPrompt, Count remainingInput, Count overflow, List<ContextComponent> components, String requestDigest, Instant snapshotTime, Confidence confidence) {}
```

Pure admission calculator. Preserve upper-bound and unknown states. Reject invalid reserve and arithmetic overflow. No I/O and no mutation of session usage.

```java
package io.github.izuloom.korda.harness.usage;

public final class BudgetCalculator {
    private BudgetCalculator() { throw new UnsupportedOperationException(); }
    public static ContextBudget calculate(BudgetInput input) { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.Head;
import io.github.izuloom.korda.harness.ModelRef;
import java.time.Instant;
import java.util.List;
import java.util.Optional;

public record BudgetInput(ModelRef modelRef, Head branchHead, Count inputLimit, Count outputLimit, Count combinedLimit, boolean sharedWindowRequired, long reservedOutput, long safetyMargin, Count preparedInput, Optional<ConfirmedPrompt> lastConfirmedPrompt, List<ContextComponent> components, String requestDigest, String measuredDigest, Instant snapshotTime, boolean hardLimit) {}
```

Measured durations allow explicit zero. First visible text may be absent even on a confirmed call.

```java
package io.github.izuloom.korda.harness.usage;

import java.time.Duration;
import java.time.Instant;
import java.util.Optional;
import java.util.Set;

public record CallTimings(Instant submittedAt, Optional<Instant> requestStartedAt, Optional<Instant> firstChunk, Optional<Instant> firstVisibleText, Optional<Instant> lastChunk, Optional<Instant> finishedAt, Optional<Duration> providerLatency, Duration queueTime, Duration approvalTime, Duration toolWall, Set<String> executionRefs) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import java.time.Instant;

public record RawUsageRef(String sdkType, String sdkVersion, String apiVersion, String captureLayer, CaptureKind kind, String objectId, String sha256, String accessPolicy, Instant expiresAt) {}
```

The deepest present identifier selects the exact scope. Call scope requires its originating run. The session partitions membership at attempt creation.

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.ModelCallId;
import io.github.izuloom.korda.harness.RunId;
import io.github.izuloom.korda.harness.SessionId;
import java.util.Optional;

public record UsageScope(SessionId sessionId, Optional<RunId> runId, Optional<ModelCallId> modelCallId, String namespace) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.AttemptId;
import io.github.izuloom.korda.harness.ModelCallId;
import io.github.izuloom.korda.harness.ModelRef;
import java.util.List;
import java.util.Optional;

public record AttemptUsage(UsageScope scope, ModelCallId modelCallId, AttemptId attemptId, Optional<String> providerResponseId, Operation operation, Purpose purpose, ModelRef requestedModel, Optional<ModelRef> resolvedModel, String projectRef, String location, AttemptStatus status, TokenVector tokenVector, CallTimings timings, Optional<RawUsageRef> rawRef, long revision, Coverage coverage, List<String> reasons) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.Problem;
import java.util.Optional;
import java.util.OptionalLong;

public record FieldSubtotal(OptionalLong value, long known, long missing, long inapplicable, Optional<Problem> problem) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import java.util.Map;

public record UsageTotals(Map<String,FieldSubtotal> fields) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.AttemptId;
import io.github.izuloom.korda.harness.ModelCallId;
import io.github.izuloom.korda.harness.RunId;
import java.util.List;
import java.util.Optional;

public record CallUsage(ModelCallId modelCallId, RunId runId, String agentId, Purpose purpose, List<AttemptId> attempts, Optional<AttemptId> selectedResult, UsageTotals knownUsage, long missingAttempts) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.ModelRef;
import java.time.Instant;
import java.util.Map;

public record UsageSummary(UsageScope scope, Instant from, Instant to, long asOfSeq, long observedAttempts, long confirmedAttempts, long unresolvedAttempts, UsageTotals knownTotals, UsageTotals provisional, Coverage coverage, Map<ModelRef,UsageTotals> byModel, Map<Operation,UsageTotals> byOperation, long revision) {}
```

```java
package io.github.izuloom.korda.harness.usage;

public enum Grouping { MODEL, OPERATION, PURPOSE, AGENT, STATUS }
```

Default includeChildren=true, current committed watermark and unbounded time. An explicit time range is half-open at the upper bound.

```java
package io.github.izuloom.korda.harness.usage;

import java.time.Instant;
import java.util.Optional;
import java.util.OptionalLong;

public record RollupOptions(boolean includeChildren, OptionalLong asOfSeq, Optional<Instant> from, Optional<Instant> to) {}
```

```java
package io.github.izuloom.korda.harness.usage;

public record UsageQuery(UsageScope scope, RollupOptions options, Grouping groupBy) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import java.util.Map;

public record UsageBreakdown(Map<String,UsageSummary> groups, long asOfSeq) {}
```

## Usage capture and audit

For US-D03 and US-D05 the immutable ancestorRunIds list is ordered from root to direct parent and excludes the originating run. An empty list denotes a root. A selectedResult=true observation must identify an actual observed attempt and its adopted result. Accept at most one selected attempt per logical call. Selection is independent of count availability and never adds another amount. A persisted UsageEvent has an empty cursor. Each authorized watch delivery replaces that sentinel with the newly issued scope-bound exclusive resume cursor. Do not persist delivery credentials in the ledger.

One scoped collector owns the write side. Source sequence orders cumulative snapshots or contiguous deltas. An opaque retry gap without a known physical attempt omits the attempt and includes a gap reason. Only authoritative confirmation contributes to known usage. Replayed observations and corrections match both ID and canonical digest. Conflict is quarantined. Corrections replace the current revision, preserving old watermarks. Use signed deltas only once per revision and field. Scope, event ID, sequence and grant checks precede every observation. Raw object access requires a distinct auditor grant.

**Consumer checks** US-T01, US-T02, US-T03, US-T06, US-T07, US-T08, US-T10, UA-T02, UA-T05.

```java
package io.github.izuloom.korda.harness.usage;

public enum StreamMode { CUMULATIVE, DELTA, UNKNOWN, SINGLE }
```

```java
package io.github.izuloom.korda.harness.usage;

public enum UsageKind { ESTIMATED, CONFIRMED, CORRECTED, COVERAGE_CHANGED }
```

```java
package io.github.izuloom.korda.harness.usage;

public enum IngestStatus { RECORDED, DUPLICATE, PROVISIONAL, QUARANTINED }
```

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.ModelCallId;
import io.github.izuloom.korda.harness.RunId;
import java.time.Instant;
import java.util.List;
import java.util.Optional;

public record UsageObservation(String observationId, UsageScope scope, List<RunId> ancestorRunIds, String providerScope, ModelCallId modelCallId, String agentId, Operation operation, Purpose purpose, Optional<AttemptUsage> attempt, String source, long sourceSeq, StreamMode mode, Instant observedAt, boolean authoritativeFinal, boolean selectedResult, Optional<String> gapReason, Optional<TokenVector> unresolvedVector) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import java.time.Instant;

public record UsageCorrection(UsageFactId factId, String correctionId, long expectedRevision, TokenVector replacement, String proofDigest, Instant correctedAt, String reason) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.Cursor;
import java.time.Instant;
import java.util.Map;

public record UsageEvent(UsageKind kind, String eventId, UsageScope scope, long seq, Cursor cursor, UsageFactId factId, long revision, Map<String,Long> delta, Coverage coverage, Instant occurredAt) {}
```

```java
package io.github.izuloom.korda.harness.usage;

public record IngestResult(IngestStatus status, UsageFactId factId, long revision) {}
```

```java
package io.github.izuloom.korda.harness.usage;

public record CorrectionReceipt(UsageFactId factId, long revision, long sequence) {}
```

Return capacity independently of historical consumption. Rollups use set union by physical identity and a fixed watermark. Watch starts strictly after the cursor. A cancelled observer cannot alter capture.

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.CallContext;
import io.github.izuloom.korda.harness.ContextQuery;
import io.github.izuloom.korda.harness.Cursor;
import io.github.izuloom.korda.harness.ModelCallId;
import io.github.izuloom.korda.harness.Page;
import io.github.izuloom.korda.harness.RunId;
import io.github.izuloom.korda.harness.SessionId;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Flow;

public interface UsageService {
    CompletionStage<ContextBudget> context(ContextQuery query, CallContext caller);
    CompletionStage<CallUsage> call(ModelCallId id, CallContext caller);
    CompletionStage<Page<AttemptUsage>> attempts(ModelCallId id, Cursor after, CallContext caller);
    CompletionStage<UsageSummary> run(RunId id, RollupOptions options, CallContext caller);
    CompletionStage<UsageSummary> session(SessionId id, RollupOptions options, CallContext caller);
    CompletionStage<UsageBreakdown> breakdown(UsageQuery filter, CallContext caller);
    Flow.Publisher<UsageEvent> watch(UsageScope scope, Cursor after, CallContext caller);
    CompletionStage<RawUsageRef> raw(UsageFactId id, CallContext auditor);
}
```

```java
package io.github.izuloom.korda.harness.usage;

import java.util.concurrent.CompletionStage;

public interface UsageSink {
    CompletionStage<IngestResult> record(UsageObservation observation);
    CompletionStage<CorrectionReceipt> correct(UsageCorrection correction);
}
```

## Durable usage writer

Use the USG-01 append, CAS, digest and projection rules. Watermarks start at zero. Append is exclusive per partition at expectedSeq plus one, with duplicate detection before CAS. Include exactly one observation or correction. An absent event denotes no visible change. Read in increasing sequence strictly after the lower bound through the inclusive upper bound, 1–200 rows. Acknowledge the contiguous delivered prefix atomically. Flush waits for local durability only. No consumer is allowed to acknowledge unseen events. Schema version 1 and durable=true are required for durable startup. Borrow all host resources.

**Consumer checks** US-T07, US-T08, US-T10, US-T11, AD-T04.

```java
package io.github.izuloom.korda.harness.usage;

public record StoreHead(int schemaVersion, boolean durable, long committed, long acknowledged) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import java.util.Optional;

public record StoreEntry(long seq, String sourceId, String sourceDigest, UsageFactId factId, long revision, Optional<UsageObservation> observation, Optional<UsageCorrection> correction, Optional<UsageEvent> event) {}
```

```java
package io.github.izuloom.korda.harness.usage;

public record StoreCommit(boolean duplicate, long seq, UsageFactId factId, long revision) {}
```

```java
package io.github.izuloom.korda.harness.usage;

import java.util.List;
import java.util.concurrent.CompletionStage;

public interface UsageStore {
    CompletionStage<StoreHead> head(String partition);
    CompletionStage<StoreCommit> append(String partition, long expectedSeq, StoreEntry entry);
    CompletionStage<List<StoreEntry>> read(String partition, long after, long through, int limit);
    CompletionStage<Long> acknowledge(String partition, long expectedAck, long through);
    CompletionStage<Void> flush(String partition, long through);
}
```

The trusted host resolves current grants for each query and supplies the count preview. Reject a false, absent or failed check before exposing existence or material.

```java
package io.github.izuloom.korda.harness.usage;

import io.github.izuloom.korda.harness.CallContext;
import io.github.izuloom.korda.harness.ContextQuery;
import java.util.concurrent.CompletionStage;

public interface UsageAccess {
    CompletionStage<Boolean> permits(UsageScope scope, boolean raw, CallContext caller);
    CompletionStage<ContextBudget> context(ContextQuery query, CallContext caller);
}
```

Recover validates the committed prefix and rebuilds projections before new writes. Flush waits through the captured head. Close is idempotent and rejects new operations. Keep the sink confined to trusted collectors.

```java
package io.github.izuloom.korda.harness.usage;

import java.util.concurrent.CompletionStage;

public interface UsageLedger extends AutoCloseable {
    UsageService service();
    UsageSink sink();
    CompletionStage<Void> recover();
    CompletionStage<Void> flush();
    void close();
}
```

Construct the independent API ledger against one trusted partition. Never schedule a cloud or tool request on recovery.

```java
package io.github.izuloom.korda.harness.usage;

import java.time.Clock;
import java.util.concurrent.Executor;

public final class UsageLedgers {
    private UsageLedgers() { throw new UnsupportedOperationException(); }
    public static UsageLedger open(String partition, UsageStore store, UsageAccess access, Clock clock, Executor worker) { throw new UnsupportedOperationException(); }
}
```

## Standalone coordinator and trusted driver

Use HA-R01 through HA-R06. No other artifact may import an implementation under this module's internal packages. The trusted adapter uses the factories below. Its driver receives one serialized RunChannel per run, inaccessible to end users, handlers and observers. Stages signal acceptance only after the corresponding state transition is committed. All references are borrowed except the harness returned by open. Factories validate synchronously without opening a connection. Models supplies read operations only. Branch selection remains owned by the coordinator. Missing optional capabilities fail with UNSUPPORTED. UsageService routes reads and the driver owns its corresponding trusted sinks. Authorities and object ownership are defined in the [rehearsal contract](../libraries/harness.md#rehearsal-decisions).

```java
package io.github.izuloom.korda.harness;

import java.time.Clock;
import java.util.concurrent.Executor;

public final class Harnesses {
    private Harnesses() { throw new UnsupportedOperationException(); }
    public static ToolRegistry registry() { throw new UnsupportedOperationException(); }
    public static RunStore memoryStore(Clock clock, Executor worker) { throw new UnsupportedOperationException(); }
    public static RetrievalPage fuse(RetrievalPlan plan, java.util.Map<String,RetrievalPage> streams) { throw new UnsupportedOperationException(); }
    public static Harness open(EnginePorts ports, AgentDriver driver) { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.harness;

import io.github.izuloom.korda.harness.usage.UsageService;
import java.time.Clock;
import java.util.Optional;
import java.util.concurrent.Executor;

public record EnginePorts(String app, RunStore store, ModelCatalog models, UsageService usage, ToolRegistry tools,
                          Optional<Skills> skills, Optional<Memories> memories, Optional<Retrieval> retrieval,
                          Optional<Artifacts> artifacts, Optional<TraceSink> traces, Optional<Checkpoints> checkpoints,
                          Clock clock, Executor worker) {}
```

```java
package io.github.izuloom.korda.harness;

import io.github.izuloom.korda.harness.usage.ContextBudget;
import java.util.Optional;
import java.util.concurrent.CompletionStage;

public interface AgentDriver {
    CompletionStage<Void> start();
    CompletionStage<Boolean> permits(String operation, String resourceDigest, CallContext caller);
    CompletionStage<ContextBudget> measure(ContextSnapshot snapshot, CallContext caller);
    CompletionStage<ContextSnapshot> compact(ContextSnapshot snapshot, ContextPolicy policy, CallContext caller);
    CompletionStage<Void> drive(RunChannel channel, Optional<Checkpoint> resume);
    CompletionStage<Void> stop();
}
```

```java
package io.github.izuloom.korda.harness;

import java.util.List;
import java.util.Optional;
import java.util.concurrent.CompletionStage;
import java.util.function.Function;

public interface RunChannel {
    RunId id();
    RunRequest request();
    CallContext caller();
    ContextSnapshot context();
    CompletionStage<List<Message>> history();
    CompletionStage<String> skillText(SkillSelection selection);
    CompletionStage<Memory> memory(MemoryId id);
    CompletionStage<Lease> writer();
    CompletionStage<Void> cancelled();
    CompletionStage<ModelCallId> reserveModel(String agent, ModelRef model, String requestDigest);
    CompletionStage<Commit> project(String sessionRef, String eventId, String digest, long sourceSeq,
                                    List<Function<EventHeader,RunEvent>> events);
    CompletionStage<ToolGate> prepare(ToolCall<?> call);
    CompletionStage<Void> correlate(ToolCallId id, String invocationId, String confirmationId);
    CompletionStage<DecisionReceipt> decision(ApprovalId id);
    CompletionStage<ToolResult<?>> invoke(ToolCallId id);
    CompletionStage<Void> suspend(CheckpointId checkpoint, String reason);
    CompletionStage<Void> finish(Optional<MessageDraft> output, Optional<Problem> failure);
}
```

```java
package io.github.izuloom.korda.harness;

import java.util.Optional;

public record ToolGate(ToolCallId id, Optional<ApprovalView> approval, Optional<ToolResult<?>> completed) {}
```


RunRequest.contextId is absent for a minimal context or identifies the exact authorized result of compose/truncate/compact. A preview is never executable. currentLease returns the last issued record even if expired, or empty before the first claim. partitions is a host-only enumeration of authenticated store registrations for this app, 1–200 per stable page in partition hash order. Retain prior epochs until the run tombstone is safely removed. Retriever.search accepts the empty cursor at entry and a source-issued continuation thereafter. Retrieval.next accepts only its own issued continuation. A merge takes one terminal page per unique ranked stream and the original scope and topK through the plan.

EnginePorts is an immutable borrowed-service binding. AgentDriver.start and stop are called once each, with stop also on partial start failure. The driver has no public setter after open. Driver stages must honor asynchronous cancellation. commit callbacks for project are deterministic detached factories, never executed inside a store transaction. channel.writer returns a checked current lease, never an unfenced epoch number. ToolGate.completed and approval cannot both be present. Two absent optionals mean already prepared and exempt from approval. The gate alone cannot dispatch an action. The adapter must close each active channel using finish or suspend, or return an exceptional stage. Failure to do so yields DRIVER_INCOMPLETE. No closure sends a second request.


The synchronous fuse function is the pure bounded ranking step for already authorized complete inputs. It never grants access. Retrieval.merge performs authorization and freshness checks before and after calling it. Skills.instructions resolves only a currently activated and authorized SKILL.md body. Memories.get reads the exact authorized current version. RunChannel.history, skillText and memory are narrowed to the bound snapshot with revalidation on delivery. They cannot read an excluded component. History contains the selected committed order, with current input last exactly once. The driver must not append that input from a second source.

RunStore.proof is a trusted partition-scoped lookup of the original committed watermark, revisions and time by mutation identity. Return empty when absent. Verify exact source digest separately against the protected outbox row before returning a duplicate proof. It never renews a lease or creates an entry.
