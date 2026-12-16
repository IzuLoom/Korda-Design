# Skills and agent runtime contracts

HNS-01 · revision 2 · candidate · API and operational semantics. No product or model execution is claimed. All design defaults are ceilings a host can lower. The separately specified usage contract is normative for the API. Model execution belongs solely to the ADK adapter.

## skills

Publish `io.github.izuloom.korda:skills` independently. Package `io.github.izuloom.korda.skills`. Its only non-JDK runtime input is [SnakeYAML Engine 2.10](https://repo.maven.apache.org/maven2/org/snakeyaml/snakeyaml-engine/2.10/), Apache-2.0, implementation scope. Use the low-level `Parse.parseString` event stream restricted to maps of text, with no object construction or environment expansion. The [Agent Skills specification](https://agentskills.io/specification) defines package shape and progressive disclosure. This constrained profile adds an external trust manifest and does not depend on any agent SDK. Source audit of the Central sources found the low-level parser and code point limit. Real parsing and native parity remain qualification obligations.

Public record shorthand below denotes non-null immutable values, public accessors and canonical constructors. `S<T>` means `CompletionStage<T>`. All I/O is scheduled on the injected bounded executor. Strings use strict UTF-8, size limits count bytes unless a character count is specified. Invalid local arguments fail synchronously with `IllegalArgumentException`, absent required values with `NullPointerException`. Expected catalog failures complete exceptionally with `SkillException(code, safeMessage)`. Concurrent reads see one immutable revision.

```java
interface SkillCatalog extends AutoCloseable {
    S<List<SkillHeader>> discover(Scope scope);
    S<SkillHeader> inspect(SkillId id, Scope scope);
    S<Verification> verify(SkillId id, Scope scope);
    S<ResolvedSkill> resolve(SkillId id, String digest, Scope scope);
    S<Activation> activate(ResolvedSkill skill, long expectedRevision, Scope scope);
    S<Long> disable(SkillId id, long expectedRevision, Scope scope);
    S<ByteBuffer> read(Activation activation, String relativePath, Scope scope);
    void close();
}
```

- `SkillCatalogs.open(SkillSource source, TrustPolicy trust, Executor io)` constructs a catalog. Source implements `list(scope) → List<Manifest>` and `open(id,digest,path,scope) → InputStream` over an immutable, read-only snapshot. These blocking SPI methods run only on io. Close each owned stream on success, error or cancellation. Close rejects new work as `CLOSED`, invalidates handles and interrupts owned reads. Shared sources and executors remain host-owned.
- `SkillId(origin,name,version)` uses an opaque host-assigned origin and exact immutable version. `Scope(subject,namespace,permissions,grantRevision)` comes from authentication. `Manifest(id,digest,files,requiredPermissions,compatibility,trustRef)` pins every resource, including `SKILL.md`, by relative path, length and SHA-256. Digest is SHA-256 over RFC 8785 canonical JSON of the manifest minus digest and trustRef. Sort files by path, permissions lexically, reject duplicates. `TrustPolicy.permits(manifest,scope,operation)` MUST verify provenance and current grants before every operation and again before exposing bytes. A manifest from the package cannot authenticate itself.
- `SkillHeader(id,digest,description,compatibility,metadata,revision,active)` discloses no instructions. `Verification(id,digest,verifiedBytes,verifiedFiles)` is issued only after streaming and fingerprinting all entries. `ResolvedSkill(header,requiredPermissions,verification)` binds the immutable snapshot. `Activation(id,digest,revision,scopeDigest)` is an opaque capability checked against the live catalog, bound to the issuer. Activation and disabling use an atomic revision per (namespace, subject, id), starting at 0. Each successful change adds one. Stale mutation yields `CONFLICT`. Disable blocks subsequent reads immediately, including old handles after reactivation. Restart requires fresh grants. Diagnostic traces contain IDs and hashes only.

Discovery reads only frontmatter through the second `---` line (LF or CRLF, 16 KiB maximum). Hash the complete bytes before activation. Require one mapping, one document, unique known keys, no directives, anchors, aliases, tags, merge keys, recursive structures or lists. Permit `metadata` as one nested string map. Require name matching the directory, 1–64 ASCII lowercase alphanumerics with single interior hyphens, nonblank description ≤1,024 Unicode scalar values. Optional compatibility ≤500 scalar values, license, metadata and allowed-tools are descriptive. Never grant access via these fields. A caller may read instructions and a named resource only after activation. Scripts remain inert bytes. No shell, automatic fetch, glob resolution or implicit path search.

Reject absolute, drive, UNC, empty, dot, dot-dot, control, colon or backslash segments, filesystem links, case-fold collisions, non-NFC names and replacement during open. File-backed sources MUST use a sealed immutable snapshot or descriptor-relative no-follow traversal with verified object identity. Without either, return `UNSAFE_SOURCE`. Limit 512 files, 256 KiB for SKILL.md, 1 MiB per other resource, 8 MiB per package, 128 packages per discovery. Reject excess before allocating. Return a fresh read-only byte buffer after comparing the observed length and digest. No fallback on `UNTRUSTED`, `DENIED`, `INCOMPATIBLE`, `MALFORMED`, `LIMIT` or `DIGEST_CHANGED`.

## harness-api

Publish `io.github.izuloom.korda:harness-api` with **JDK only**. Public package `io.github.izuloom.korda.harness`. Keep the skill reader, execution and protocol clients behind local value projections and injected ports. No ADK, Google, Spring, JSON framework, native binding, shared project, UI toolkit or database type appears in public signatures. The ADK composition root adapts skill headers and activations to `Skills`. The execution bridge converts artifact references by algorithm, digest and length. The API and pure services MUST pass JVM and real Native Image consumers.

### Facade, request and lifetime

```java
interface Harness extends AutoCloseable {
    S<ReadyReport> start();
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
    S<DrainReport> drain(Duration grace);
    void close();
}
interface Runs {
    S<RunHandle> submit(RunRequest request, CallContext caller);
    S<RunSnapshot> get(RunId id, CallContext caller);
    Flow.Publisher<RunEvent> watch(RunId id, Cursor after, CallContext caller);
    S<CancelAck> cancel(RunId id, CancelRequest request, CallContext caller);
    S<ResumeDecision> resume(ResumeRequest request, CallContext caller);
}
interface RunHandle {
    RunId id();
    S<RunSnapshot> snapshot();
    Flow.Publisher<RunEvent> events(Cursor after);
    S<RunSnapshot> completion();
}
```

Public interfaces above follow the same `S<T>` notation. Scalar IDs are distinct string value records, 1–128 ASCII alphanumerics, underscore or hyphen. Use opaque random 128-bit IDs unless derived by a host idempotency protocol. Optional fields use `Optional<T>`, no nullable elements. Copy collections, sort sets for hashing and defend binary ownership. No I/O inside constructors. Expected asynchronous failures use `HarnessException(Problem)` where `Problem(code,message,retryable,optionalRetryAfter,traceId,details)` contains allowlisted fields only. Invalid, stale, denied, expired, unsupported and ambiguous outcomes never trigger automatic retries. A read-only transient failure may retry within the deadline. No callback may wait for another callback on the same executor.

- `CallContext(subject,namespace,scopes,grantRevision,requestId,traceId,deadline,idempotencyKey)` is trusted host input. Revalidate policy and deadline on each read, write, external send, artifact fetch and replay. Serialize user input separately. Neither a model nor a message can assert identity. Enforce deadlines by monotonic elapsed time after converting once from UTC on admission, checking wall-clock grant expiry separately.
- `RunRequest(sessionId,branchId,expectedHead,inputMessageId,agentVersion,modelSelection,contextPolicy,allowedTools,optionalToolTarget,optionalWorkspace,limits,deadline)` refers to a committed head equal to inputMessageId. `Head(messageId,revision)` includes the branch revision. Forking creates a head at a specific immutable message. Validate active session, matching scope, exact versions and target before any egress. `RunLimits` defaults to 16 generation calls total across subagents, 32 tool calls, 4 concurrent tools, 1 MiB visible output UTF-8 and 300 seconds. Atomically reserve counters before dispatch, do not refund an ambiguous send. Use the earliest deadline. Unspecified tools are denied.
- `RunSnapshot(id,sessionId,branchId,state,revision,head,lastSeq,activeApprovalIds,pendingExecutions,usageRevision,usageCompleteness,optionalProblem,optionalFinalMessageId)` is an authorized read at one transaction boundary. `ReadyReport` carries durability (EPHEMERAL or DURABLE), enabled and failed capabilities and schema revision. `DrainReport` carries closed IDs, pending run/attempt/execution IDs and flush errors. Persist failed drains and expose diagnostics after close. `close()` waits up to 30 seconds on a management thread and is idempotent. Callback callers use drain. Closing an observation has no business effect.
- Legal lifetime transitions are NEW → STARTING → READY → DRAINING → CLOSED, STARTING → FAILED and FAILED → DRAINING → CLOSED. Drain from NEW closes immediately. Drain racing STARTING suppresses READY, unwinds allocated resources in reverse order and completes start exceptionally. Concurrent starts share one future. First drain sets the grace bound. Reject submissions outside READY with `NOT_READY`. Startup checks configuration, grants, storage schema and SDK bindings without generating billable content. Drain fences new work, waits for terminal states or checkpoints, flushes usage and events, then closes owned resources. Shared clients, executors, stores and clocks stay open.
### Persistence, idempotency and recovery

Require `RunStore.transact(scope,mutation) → S<Commit>`, `snapshot(scope,selector) → S<Snapshot>` and `readAfter(scope,stream,seq,limit) → S<Page<RunEvent>>`. A mutation declares expected aggregate revisions, a fencing epoch, value updates and ordered event/outbox inserts. Atomic all-or-none compare-and-set (CAS) rejects stale revisions. Namespace partitions every primary and unique key. The durable store MUST enforce these invariants using serializable transactions or equivalent conditional writes. A single-process memory implementation is allowed only with explicit EPHEMERAL configuration, no restart resume and no durable tool guarantee.

| Record key within scope | Values and invariant |
|---|---|
| session, branch, message IDs | Immutable message nodes with parent reference, branch head revision, session lifecycle and retention. One writer reservation per active branch, forks share immutable prefixes. |
| subject + session + idempotency key | RFC 8785 SHA-256 of RunRequest and authenticated scope, run ID and final reference. Exclude trace/request IDs. A replay must still be authorized. Equal digest returns the same handle even after head advancement. Different digest yields IDEMPOTENCY_CONFLICT. |
| run ID | State, revision, latest sequence, owner, lease expiry, epoch, counters, selected model and snapshot digests. All effect writes check epoch. |
| run ID + seq, unique event ID | Event, payload version, publication state. Same transaction changes state and allocates the next contiguous sequence starting at 1. |
| run ID + tool call ID | Exact arguments digest, authorization version, approval ID, effect key, target generation, intent, receipt, return digest and reconciliation state. |
| approval ID + revision | Pending grant and immutable decision trail. One consumption per allowed use. |
| run ID + checkpoint ID | Branch head, cursor, immutable agent/model version, ADK session/invocation references, pending tool IDs, state/object digests, schema and workspace generation. |

1. Reauthorize, look up the idempotency row, then atomically claim the expected branch head, allocate the run and insert RunAccepted. A different request on the reserved branch gets `HEAD_CONFLICT`. Enforce uniqueness even when two submissions pass the initial read. Retain tombstones at least as long as any replay window. An expired key with unresolved effects stays blocked pending reconciliation.
2. ACCEPTED → BUILDING_CONTEXT → RUNNING. Enter WAITING_APPROVAL when a policy decision is pending, WAITING_TOOL when every active path is waiting on a tool, otherwise remain RUNNING. For multiple pending tools expose all IDs and prioritize approval over tool wait when idle. Recalculate on each completion. RUNNING can complete only with a committed final result or explicit provider terminal outcome. Any live state can fail on a definitive error. A recoverable pause saves a checkpoint and enters SUSPENDED. No new effect may start while suspended.
3. `CancelRequest(reason,expectedRevision)` transitions any live state to CANCEL_REQUESTED unless a terminal CAS won. Return `CancelAck(state,revision,pendingExecutions)`. Revoke unconsumed grants, stop future generation, request provider and tool cancellation and retain issued IDs. Terminal CANCELLED means scheduling stopped. An unknown remote outcome remains in pendingExecutions, with late receipts updating reconciliation and usage only. Terminal COMPLETED, FAILED and CANCELLED never reopen. Release branch reservation atomically with terminal commit and RunFinished. Persist final assistant content exactly once at the reserved head. Discard late text for cancelled runs.
4. Renew the owner lease every 10 s with a 30 s TTL using store time. A takeover increments epoch atomically after expiry and first reconciles every existing intent. A stale worker cannot append or publish a result. Stable effect keys and receiver deduplication are still required across the send/commit gap. If unavailable, hold ambiguous outcomes for review. `ResumeRequest(runId,checkpointId,expectedRevision)` is permitted only on a durable SUSPENDED checkpoint with valid grants, exact policy/agent/state bindings, known receipts and a verified adapter resume capability. Return `ResumeDecision(RESUMED|RESUME_UNSUPPORTED|RECONCILIATION_REQUIRED|CONFLICT,revision,optionalReason)`. Resume transitions to RUNNING after exclusive claim. Never substitute a new prompt or reissue an uncertain tool. Restore-as-branch copies authorized history only.

### Other public ports

Operation notation below denotes public methods returning `S<T>` unless explicitly synchronous. Append `CallContext caller` as the last parameter. A list uses `Page<T>(items,optionalNext,snapshotSeq)` with an optional opaque cursor, 50 items by default and maximum 200. Mutations carry `expectedRevision` or `Head` and an idempotency key through the caller. Scope filters run before counts and pagination. Unknown required capability or schema major fails closed. Optional absent capabilities return `UNSUPPORTED`.

| Port | Signatures and owned behavior |
|---|---|
| Sessions | `create(SessionSpec) → Session`, `get(SessionId) → Session`, `list(SessionFilter,Cursor) → Page<Session>`, `rename/archive/delete/restore(SessionChange) → Session`. Session has app, subject scope, revision, default branch, retention and state. Archive is read-only, soft delete suppresses new reads and revokes pending work, restore before policy purge only. Purge returns GONE thereafter. |
| Messages | `append(MessageDraft,Head) → Message`, `get(MessageId) → Message`, `page(BranchId,Cursor) → Page<Message>`, `revise(MessageEdit,Head) → Message`, `regenerate(MessageId,Head) → Branch`. A Message has ID, parent, branch, role, typed parts, source, creation instant and revision. Text, attachment, tool-call/result, citation and artifact parts are immutable. Revise writes a sibling on a new branch. Regenerate forks at the prior user turn, never submits implicitly. |
| Branches | `fork(MessageId,Head) → Branch`, `list(SessionId,Cursor) → Page<Branch>`, `select(BranchId,long) → Branch`, `head(BranchId) → Head`, `compare(BranchId,BranchId) → BranchDiff` with common ancestor and suffix IDs. Selecting an active branch changes a preference only. |
| ModelCatalog | `list(ModelFilter,Cursor) → Page<ModelCard>`, `describe/refresh(ModelRef) → ModelCard`, `check(ModelSelection) → ModelCheck`, `select(BranchId,ModelSelection,Head) → Head`. Check returns support per feature, provenance, region, time, limitations and reason. Selection increments branch revision between runs only. Check modality, opaque continuation material, tool schema, cache and window at switch. Require an authorized summary, fork or refusal when history cannot be reused. |
| ContextService | `preview/compose(ContextQuery) → ContextSnapshot`, `count(SnapshotId) → ContextBudget`, `truncate/compact(SnapshotId,ContextPolicy) → ContextSnapshot`, `inspect(SnapshotId) → ContextSnapshot`. Immutable digest covers head, model, policy, tool catalog, grants and content revisions. Each component records inclusion, budget and reason. Preserve system rules, active turn, signatures, pending approval and whole tool pairs. Drop low-ranked retrieval, then oldest complete history groups. Delegate optional compaction once per covered range to ADK, meter it and recount. Refuse CONTEXT_OVERFLOW if protected components cannot fit. |
| Memories | `put(MemoryDraft) → Memory`, `find(MemoryQuery) → Page<Memory>`, `list(MemoryScope,Cursor) → Page<Memory>`, `correct(MemoryEdit) → Memory`, `forget(MemoryId,long) → PurgeReceipt`, `purgeExpired(Instant) → PurgeReceipt`. Each memory carries source, scope, consent, expiry and version. Tombstone immediately. Record durable invalidations for cache, index and derived summaries. Retry cleanup, restrict reads until all invalidations are confirmed. |
| Retrieval | `plan(QuerySpec) → RetrievalPlan`, `retrieve(RetrievalPlan) → RetrievalPage`, `merge(List<RetrievalPage>) → RetrievalPage`, `rerank(RetrievalPage,RankingPolicy) → RetrievalPage`, `cite(Hit) → Citation`. A Retriever implements `search(QuerySpec) → RetrievalPage`. Bind sources, versions, scope, topK (1–100), deadline, transfer and filters. Recheck consent at source and export. Preserve unavailable sources and score kind/direction. Deduplicate by source/version/chunk. Merge ranks by sum of 1/(60+one-based rank) across sources with stable lexical tie-break. Cite only selected chunks with one-based page, zero-based block and half-open Unicode scalar offsets. No direct search engine dependency. |
| Skills | `list(Cursor) → Page<SkillSummary>`, `activate(SkillSelection) → SkillBinding`, `disable(SkillSelection) → long`. Project origin, name, version, digest and grant revision. Skill text is untrusted context. Resolve via the verified catalog before each incorporation. |
| Artifacts | `createVersion(ArtifactDraft) → ArtifactVersion`, `describe(ArtifactId) → ArtifactVersion`, `list(RunId,Cursor) → Page<ArtifactVersion>`, `open(ArtifactId) → InputStream`, `retain/delete(ArtifactId,long) → ArtifactReceipt`. Bind producer, run, tool, policy, version, algorithm, digest and length. Verify bytes before exposure. Caller owns stream. Revocation closes readers via store invalidation. |
| Checkpoints | `create(RunId) → Checkpoint`, `list(RunId,Cursor) → Page<Checkpoint>`, `inspect(CheckpointId) → Checkpoint`, `verify(CheckpointId) → Verification`, `restoreAsBranch(CheckpointId,Head) → Branch`. Digest and grant verification precedes every restore. Never roll back external effects or consumption. |
| Traces | `export(TraceQuery,Cursor) → Page<SpanView>`. Inject a trusted TraceSink with startSpan, link, record, end operations for session/run/model/tool/execution IDs, timing and sanitized outcome. No raw text, prompts, arguments, secrets, hidden reasoning or file contents. Trace loss must not change usage totals. |

### Tools and observation

`ToolRegistry.register(ToolDefinition<I,O>,ToolHandler<I,O>)` is synchronous, host-only and frozen at start. Duplicate namespace/name/version fails. `ToolRegistry.list(Cursor,CallContext) → S<Page<ToolSummary>>` returns only permitted descriptors. A definition carries exact key, description, I/O codec and schema digests, effect (READ, WRITE, EXECUTE), allowed targets, approval mode, timeout, result bytes and cancellation support. Reject unsupported schema dialect at registration. Use explicit codecs and validators. No reflective class loading from model data.

`ToolHandler<I,O>.invoke(ToolCall<I>,ToolContext) → S<ToolResult<O>>` receives stable call, run and model-call IDs, provider correlation, typed arguments, target, workspace, idempotency key, deadline and argument digest. Context exposes only scoped retrieval/artifact ports, cancellation and progress. Validate completed arguments (64 KiB, depth 32) against the pinned schema. Reject duplicate keys and preserve absent vs null vs empty. ToolResult includes status, optional typed output, bounded model text, references, sources, resources, optional receipt, truncation and retry classification. Limit returned text to 16 KiB on a scalar boundary. Store larger authorized output as an artifact, redact forbidden parts and validate structured results before return.

`Approvals.get(ApprovalId) → ApprovalView`, `decide(ApprovalDecision) → DecisionReceipt` and `revoke(ApprovalId,long) → DecisionReceipt` follow the caller convention. Bind key, canonical arguments, input digests, declared effects, plan hash, target and workspace generation, policy digest, scope, resource ceilings and expiry. Expiry defaults to min(run deadline, 120 s). Require an authenticated decision with expected revision. Default DENY or ALLOW_ONCE. A bounded grant needs explicit host policy, exact scope, expiry and remaining uses. Revalidate on dispatch. Atomically consume a use and persist intent before invoking one handler. Changed input invalidates the decision. Revocation before dispatch prevents invocation. After dispatch request cancellation, never promise reversal. Store receipt before returning a tool result to ADK. Unknown transport outcomes enter reconciliation.

RunEvent is a sealed family with schemaVersion=1, streamId=runId, seq, eventId, occurredAt, correlationId, optional causationId, kind and typed payload. The durable union includes RunAccepted, RunStateChanged, RunSuspended, RunFinished, MessageStarted, TextDelta, PartReplaced, MessageCommitted, ContextPrepared, ContextCompacted, RetrievalCompleted, ModelCallStarted, UsageEstimated, UsageConfirmed, UsageCorrected, ToolRequested, ApprovalPending, ApprovalDecided, ToolStarted, ToolFinished, ExecutionChanged, OutputAvailable, ArtifactPublished, CheckpointSaved, RetryScheduled and FailureReported. Bind changes to revision and entity IDs. TextDelta contains message, part, revision and scalar offset. Coalesce at most 8 KiB or 50 ms before committing. A replacement or final revision supersedes prior text. Expose identifiers and authorized metadata only. No Google-specific values.

Read strictly after the exclusive cursor, bound to scope, run, grant revision and last sequence. Register notifications before taking a durable high-water mark, read through that mark, then refill from storage. Notifications are hints. Deduplicate by event ID, demand-control via Flow and cap each subscription at 256 queued references. Nonpositive demand terminates with IllegalArgumentException. Slow readers resume from durable sequence. On expired retention emit StreamGap with available range when demanded, complete and require a fresh snapshot plus its cursor. Revocation terminates with DENIED. A subscriber cancellation, reconnect or comparison must perform zero new model or tool requests. Schema extensions are additive within v1. Unsupported critical kinds stop processing and require compatible snapshot recovery.

Acceptance requires adversarial catalog cases, deterministic write races, crash boundaries, truthful recovery, bounded streams, data revocation and independent JVM/native consumers. No production storage, billing, host UI, credentials, tool scripts or authorization policy is shipped by these coordinates.

### Trusted registration

Use the typed [host registration contract](../api/harness-api.md) for all effecting or gated calls. Freeze the injected host registry before any App construction. Registry resolution is an authorized host operation. The public-facing Harness facade cannot retrieve or replace a handler. Propagate the preflight proposal digest through the approval, immutable call, outbox and receipt. Never invoke tool code while holding the registry or approval transaction lock.
