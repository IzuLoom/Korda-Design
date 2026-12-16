# Execution from approval to durable receipt

## execution-api

Candidate revision 1. Package `io.github.izuloom.korda.execution`. Only public `workspace` plus JDK. The artifact contains the data model, service ports and a callable coordinator. Constructing a remote client requires none of the coordinator's host services. No provider scanning, scheduling singleton, product identities or transport dependency. No launch implementation in the API. Any operation with a possible external effect has a durable identity before the effect.

### Public Java surface

Each declaration is public in its own file. Value constructors are canonical, require non-null fields and elements, make immutable collection snapshots and copy binary values both on entry and access. Binary equality/hash is by contents. Public diagnostics exclude secrets, context values, argv, native errors and bytes. `Optional.empty()` denotes absence. Durations use whole milliseconds and range 1 ms through 24 h unless an operation explicitly allows zero. Shape failures throw `IllegalArgumentException`, nulls `NullPointerException` at construction or call entry. Operational failures use exceptional stages with `ExecutionException extends RuntimeException` exposing `Problem problem()` and a package-private constructor. Qualify the name to avoid the JDK checked exception. Expose public static `ExecutionException.of(Problem problem) → ExecutionException` to all providers, including execution-device. Null rejects immediately. Codes use `[A-Z][A-Z0-9_]{0,63}`, trace IDs follow Workspace syntax, and retryAfter requires retryable=true and a duration within 1 ms–60 s. Reject malformed inputs. Rebuild the problem from the code, trace and allowed retry facts. The exception message is the code. Preserve only validated `channel` (STDOUT or STDERR), `limit` and `offset` (nonnegative decimal long) detail keys. Replace unrecognized well-formed codes with UNKNOWN, retryable=false and no delay. Never attach a raw cause or transport text. The recognized v1 codes are those in the errors paragraph and the following local failures: CURSOR_EXPIRED, OUTPUT_GAP, INPUT_GAP, INPUT_UNKNOWN, OUTPUT_LIMIT, OUTPUT_INCOMPLETE, START_FAILED, ARTIFACT_MISSING, INTEGRITY_FAILURE, TRANSFER_EXPIRED, CANCELLED, DEADLINE_EXCEEDED, CLOSED, POLICY_REJECTED, ARGUMENTS_UNREPRESENTABLE, UNSUPPORTED, STALE_DECISION, UNAVAILABLE and NOT_FOUND. Only BUSY or pre-effect UNAVAILABLE may retain retryable=true. The application can map stable codes to localized messages outside the exception.

```java
record CallContext(String subject, Set<String> scopes, String traceId, String requestId,
                   Instant deadline, String idempotencyKey) {}
record Problem(String code, String message, boolean retryable, Optional<Duration> retryAfter,
               String traceId, Map<String,String> details) {}
record ExecutionId(String value) {}
record Cursor(String value) {}
enum ExecutionMode { LOCAL_TRUSTED, SANDBOX_REQUIRED }
enum Channel { STDOUT, STDERR }
enum InputMode { CLOSED, STREAM }
enum Overflow { GAP, TERMINATE }
enum Phase { PLANNED, REJECTED, QUEUED, STARTING, RUNNING, STOPPING, FINALIZING, RECORDED }
enum Observation { OBSERVED, DISCONNECTED, RECONCILING, UNKNOWN }
enum Outcome { SUCCEEDED, FAILED, CANCELLED, TIMED_OUT }
enum Cleanup { CLEAN, CLEANUP_PENDING }
enum Cancellation { REGISTERED, RECEIVED, STOPPED, ALREADY_FINISHED, UNKNOWN }
record ToolRef(String toolId, String digest) {}
record Command(ToolRef tool, List<String> argv, FileRef cwd, Map<String,String> environmentRefs,
               InputMode stdin, Optional<BlobRef> script) {}
record Bound(String value, boolean required) {}
record ResourceRequest(Optional<Bound> cpuQuota, Optional<Bound> memoryBytes,
                       Optional<Bound> gpuSelector, Optional<Bound> pids,
                       Optional<Bound> diskBytes, Optional<Bound> networkPolicy,
                       Optional<Bound> vramBytes) {}
record OutputPolicy(long bytesPerChannel, Overflow overflow) {}
record ArtifactSpec(String name, FileRef source, String mediaType, long maxBytes, boolean required) {}
record ExecutionSpec(ExecutionId executionId, WorkspaceRef workspace, Command command,
                     Map<FileRef,BlobRef> inputs, ResourceRequest resources, OutputPolicy output,
                     List<ArtifactSpec> artifacts, ExecutionMode mode,
                     Duration queueTimeout, Duration runTimeout) {}
record PlanDecision(String planId, String specDigest, WorkspaceRef workspace, String policyDigest,
                    String evidenceDigest, Instant expiresAt, Optional<Problem> denial) {}
record ApprovedPlan(String planId, String specDigest, WorkspaceRef workspace, String policyDigest,
                    String evidenceDigest, String authorizationRef, Instant expiresAt) {}
record CancelRequest(String reason, Duration grace) {}
record CancelAck(Cancellation status, long revision) {}
record ProcessView(String processRef, Optional<String> parent, Instant startedAt,
                   OptionalLong pid, boolean running, OptionalInt exitCode, OptionalInt signal) {}
record ResourceSample(String scope, Instant sampledAt, Duration interval,
                      Map<String,Long> observations, String source, Set<String> missing) {}
record ArtifactManifest(String artifactId, long version, ExecutionId executionId, String name,
                        String mediaType, BlobRef blob, String origin, String authorizationRef,
                        Instant expiresAt, boolean available) {}
record ChannelEnd(long observed, long retained, boolean truncated, boolean eof,
                  String observedDigest, String retainedDigest) {}
record ExecutionReceipt(String receiptId, long revision, ExecutionId executionId,
                        String specDigest, WorkspaceRef workspace, String policyDigest,
                        Optional<Instant> startedAt, Instant endedAt, Outcome outcome,
                        OptionalInt exitCode, OptionalInt signal, Map<Channel,ChannelEnd> output,
                        List<ResourceSample> summary, List<ArtifactManifest> artifacts,
                        Cleanup cleanup, Optional<Problem> problem, String evidenceDigest) {}
record ExecutionSnapshot(ExecutionId id, long revision, Phase phase, Observation observation,
                         Optional<ProcessView> process, Cursor cursor, Optional<ExecutionReceipt> receipt) {}
record Reconciliation(ExecutionSnapshot snapshot, List<String> outstanding) {}
record InputChunk(long seq, byte[] bytes) {}
record WriteAck(long seq, long acceptedThrough) {}
record OutputChunk(Channel channel, long offset, byte[] bytes, boolean eof, boolean truncated) {}
record ExecutionEvent(int schemaVersion, ExecutionId executionId, long seq, String eventId,
                      Instant occurredAt, String correlationId, Optional<String> causationId,
                      Cursor cursor, Detail detail) {}
sealed interface Detail permits Changed, OutputAvailable, OutputGap, Sampled, Published, Fault, Recorded {}
record Changed(Phase phase) implements Detail {}
record OutputAvailable(Channel channel, long from, long through) implements Detail {}
record OutputGap(Channel channel, long from, long through) implements Detail {}
record Sampled(ResourceSample sample) implements Detail {}
record Published(ArtifactManifest artifact) implements Detail {}
record Fault(Problem problem) implements Detail {}
record Recorded(ExecutionReceipt receipt) implements Detail {}

interface ExecutionService {
    CompletionStage<PlanDecision> plan(ExecutionSpec spec, CallContext ctx);
    CompletionStage<ExecutionHandle> submit(ApprovedPlan plan, CallContext ctx);
    CompletionStage<ExecutionSnapshot> inspect(ExecutionId id, CallContext ctx);
    CompletionStage<ExecutionHandle> attach(ExecutionId id, Cursor after, CallContext ctx);
    CompletionStage<CancelAck> cancel(ExecutionId id, CancelRequest req, CallContext ctx);
    CompletionStage<Reconciliation> reconcile(ExecutionId id, CallContext ctx);
}
interface ApprovalPort {
    CompletionStage<ApprovedPlan> approve(String planId, CallContext ctx);
}
interface ExecutionHandle {
    ExecutionId id();
    Flow.Publisher<ExecutionEvent> events(Cursor after);
    CompletionStage<WriteAck> write(InputChunk chunk);
    CompletionStage<Void> closeInput();
    CompletionStage<ExecutionReceipt> completion();
}
interface OutputReader {
    CompletionStage<OutputChunk> read(ExecutionId id, Channel channel, long offset,
                                     int maxBytes, CallContext ctx);
}
```

Use `TargetRef`, `WorkspaceRef`, `BlobRef`, `FileRef` and `WorkspaceLease` from workspace. Execution's CallContext is domain-local. Map from trusted host context by value, including scope attenuation. Its deadline is the operation's absolute UTC bound. The host binds a separate authority expiry and maximum total job deadline. Waiting, queue and run budgets are distinct. A handle retains only attenuated live authority and no credential string. Renew access through a freshly authorized attach. A handle created by attach has no stdin writer rights.

### Canonical inputs and authorization

* Require caller-assigned execution, receipt and opaque public IDs of 1–128 ASCII letters, digits, underscore or hyphen. Use 128 random bits minimum for server-issued IDs. Request, trace, subject and idempotency keys obey Workspace limits. A `Cursor` is an opaque unpadded base64url token up to 512 characters. Empty string starts at the first authorized retained event only if no history has been pruned. Store the random token mapping to (subject, scope digest, execution, sequence, retention epoch, expiry) on the target. Reject stale, foreign or tampered cursors.
* `ExecutionDigests.spec(ExecutionSpec) → String` is public static. SHA-256 the Workspace framed encoding prefixed by framed `execution/spec/1`. Records use declaration order. Lists preserve order, maps sort by unsigned encoded key, optionals have a one-byte 0/1 presence marker, booleans one byte 0/1. Strings are strict UTF-8 without implicit normalization or embedded NUL. Reject duplicate keys at the decoder. Bind all input snapshots, script bytes by reference, environment **versioned** refs and outputs. Never hash a shell-rendered command, host path, display name or access token. Durable events and receipts use `execution/event/1` and `execution/receipt/1` domains, enum names and UTC epoch milliseconds, explicit payload type tags. Unordered sets use the sorted list representation. Authenticated transport or trusted storage establishes origin independently from hashes.
* Limit total encoded spec to 1 MiB, arguments to 1024 and 128 KiB combined, environment entries to 128, input bindings to 4096 and artifacts to 256. Reject duplicate logical destinations and artifact names, mismatched generations, cwd outside granted areas, outputs outside ARTIFACTS and mutable script references. Require a registered executable identity, an explicit script grant for an interpreter and exact argument semantics. Never inherit the parent environment. Resolve refs only after authorization and clear material on cleanup. Reject any injection of managed HOME, temporary directories or launcher options by a lower trust caller.
* Bounds are positive decimal integers without leading zeroes for bytes and counts, CPU quota/period in microseconds with period 1,000–1,000,000, registered GPU ID, network `deny` or `profile/<sha256>`. Missing means no specific request. No magic zero or unlimited sentinel. Keep requested and actual enforcement distinct. Set per-channel output 1 byte–1 GiB, recommended 8 MiB with GAP, artifact max 1 byte–1 TiB. A zero-byte artifact is valid. Recommended queue wait 30 s and run limit 5 min. These are consumer choices. Constructors require all non-optional values explicitly.
* `plan` verifies authorization, scope, inputs, tool, workspace, policy, evidence, target and limits. Persist immutable decision and input manifest. Return denial without a usable grant on any failure. `ApprovalPort` is bound to a trusted policy provider. Only issue an approved plan after a positive decision for that exact digest and requested effects. Store plan, principal, policy, workspace generation, evidence, grant and expiry on the target. Approval expiry is the earliest of the decision, live evidence, workspace, authorization and host deadline. `submit` looks up the authoritative record and checks all fields, revocation and resources again. Never trust a constructed record or change target on failure. Before spawn revalidate live guarantees. An expired decision requires fresh approval, never silent relaxation.

### XA-A deterministic framing fixture

Use the WS-A workspace, execution `e9`, tool `echo` with digest 64 ASCII `2` characters, argv `["one","二"]`, cwd WORKSPACE root, empty environment refs, CLOSED stdin and absent script. Input map has one entry, WORKSPACE `["a.txt"]` mapped to `BlobRef("sha256", SHA256hex(UTF8("abc")), 3)`. All seven resource optionals are absent. Output is 8388608 bytes per channel with GAP. One required artifact `result` is ARTIFACTS `["reports","result.xml"]`, media type `application/xml` and maxBytes=1024. Mode SANDBOX_REQUIRED, queue 30000 ms and run 300000 ms. Map count precedes each encoded key and value in sequence, with no wrapper bytes. Encode single-component ExecutionId directly as its framed string. No extra lengths around records.

| Variant | Bytes | SHA-256 |
| --- | ---: | --- |
| As specified | 570 | `1a5bae8e934e47f19683a0900553cf0d6e2496d6464a9a4c88d9bc4d13e57e38` |
| Reverse only argv | 570 | `0e06a7c3699f17108a9d4e494b0aee5702b1ed1ca147685c29ad27ef226928ab` |

Mechanism verified with Python 3 on Linux x64 and the WS-A framing recipe. The fixture tests encoding, independent of tool registration.

### Coordinator and host SPI

All listed types are public interfaces unless marked record or factory. Methods without an asynchronous wrapper in this table are synchronous worker calls. Long waits and host callbacks never run on subscriber or transport threads.

| Member | Contract |
| --- | --- |
| `ExecutionRuntime.open(ExecutionBackend backend, HostServices host) → ExecutionRuntime` | Static factory. Runtime extends ExecutionService, OutputReader, AutoCloseable and offers `CompletionStage<Void> drain(Duration grace)` and `void close()`. Start recovery before admitting jobs. Drain seals admission, waits until grace then requests cancellation, persisting unresolved work. Close waits up to 30 s on a management thread. Idempotent, preserves injected service ownership. |
| `HostServices(AdmissionPolicy policy, ExecutionJournal journal, WorkspaceAccess workspaces, ArtifactStore artifacts, EvidenceStore evidence, ResourceObserver resources, Clock utc, LongSupplier tickerNanos, Executor io, ScheduledExecutorService timers, int queueLimit, int slots)` | Record. Queue size 1–4096, active slots 1–256. Example 64 and 4. Caller provides independent progress for both pipes per slot, writes and lifecycle control. Reserve pump capacity before launch. No unbounded executor handoff. |
| `AdmissionPolicy.evaluate(ExecutionSpec, CallContext) → PlanDecision`, `resolve(ApprovedPlan, CallContext) → ExecutionSpec`, `require(ExecutionId, String operation, CallContext) → void` | Persist evaluated plans, verify trusted host grants, authorize each observation, transfer and mutation. Reject stale target, epoch, scopes or approval. Expiry after launch revokes further effects according to host policy and requests stop. |
| `WorkspaceAccess.current(WorkspaceRef, CallContext) → WorkspaceLease`, `acquireSlot(ExecutionSpec, CallContext) → AutoCloseable` | Hold exclusive writer reservation through collection and cleanup. Stage digest-verified, immutable inputs before process creation. Caller owns underlying lease. Closing a slot after unverified cleanup quarantines it. |
| `ExecutionBackend.mode() → ExecutionMode`, `start(ExecutionSpec, WorkspaceLease, String intentId, CallContext) → CompletionStage<Running>`, `recover(String intentId) → CompletionStage<Recovery>` | Refuse mode mismatch at admission. No launch inside recover. `Recovery(Observation observation, Optional<Running> running, Optional<ExitFact> exit, Cleanup cleanup)` allows at most one of running/exit. Missing proof is UNKNOWN. |
| `Running.view() → ProcessView`, `stdin() → OutputStream`, `stdout() → InputStream`, `stderr() → InputStream`, `exit() → CompletionStage<ExitFact>`, `stop(Duration grace) → CompletionStage<Void>`, `finish() → CompletionStage<Cleanup>` | Exclusive borrowed streams. Stop requests termination, finish proves quiescence and releases backend resources. `ExitFact(OptionalInt exitCode, OptionalInt signal, boolean timedOut, boolean stopped, Instant endedAt)` distinguishes exit, signal and intervention. Neither code nor signal is invented on startup failure. |
| `ExecutionJournal.reserve(ExecutionSpec, ApprovedPlan, CallContext) → Reservation`, `load(ExecutionId) → ExecutionSnapshot`, `commit(long expectedRevision, RuntimeRow next, List<ExecutionEvent> events) → boolean`, `pending(int limit) → List<ExecutionSnapshot>` | `Reservation(ExecutionSnapshot snapshot, boolean created)`. Durable serializable transactions. Store consumed grant, full spec and scoped idempotency mappings together. A commit changes snapshot and event rows atomically. RECORDED also inserts a unique outbox row with the exact receipt. A false CAS means reread before any action. |
| `ExecutionJournal.events(ExecutionId, Cursor after, int limit, CallContext) → List<ExecutionEvent>`, `outbox(int limit) → List<ExecutionReceipt>`, `ack(String receiptId, long revision) → void` | Page up to 256 per call from a consistent prefix. Bind cursor to scope. Acknowledge a durable authenticated receipt only. Preserve unacknowledged bytes through restart. |
| `EvidenceStore.append(ExecutionId, Channel, long offset, byte[] bytes) → void`, `read(ExecutionId, Channel, long offset, int maxBytes, CallContext) → OutputChunk`, `freeze(ExecutionId, Channel) → ChannelEnd` | Protected bounded spool outside workspace. Append strictly at next offset. Retain prefix only, hash full observed bytes while draining. Freeze after EOF or recorded drain fault. Readers require fresh authorization. |
| `ResourceObserver.sample(ProcessView) → ResourceSample`, `summary(ExecutionId) → List<ResourceSample>` | A host may return all values missing. Every sample belongs to an identified scope and source. No fictitious measurements. |

Public `RuntimeRow(ExecutionSnapshot snapshot, ExecutionSpec spec, ApprovedPlan grant, String owner, long epoch, Instant leaseUntil, Instant queuedAt, Optional<Instant> startedAt, Instant jobDeadline, Optional<CancelRequest> stop, Optional<String> stopCause, Optional<String> creationFingerprint)` is the privileged recovery row. `ExecutionJournal.row(ExecutionId id) → RuntimeRow` loads it. `claim(ExecutionId id, long expectedRevision, String owner, Instant until) → Optional<RuntimeRow>` acquires or renews a 30-second ownership lease against store time. Same live owner can renew every 10 seconds. After expiry fence the old owner first and advance epoch. Every mutation including commit checks both epoch and revision. Never re-create a process from a row at or beyond STARTING. `ExecutionJournal.cursor(ExecutionId id, long seq, CallContext ctx) → Cursor` mints an authorized position, with seq=0 before first event. On delivery replace stored internal cursor placeholders with recipient-scoped tokens. Token bytes are outside event identity.

A production host supplies a durable journal. The minimal schema has execution primary key (target, ID), a separate unique key (subject, target, idempotency key), immutable spec bytes/digest, plan and grant reference, host owner epoch, revision, phase, intent, process fingerprint, deadline, stop reason and snapshot. Event key (target, ID, seq), unique event ID. Outbox key (receipt ID, revision). Use a CAS where current owner epoch and revision match. A transition to STARTING writes the intent `executionId.value()` scoped to this target in the same transaction. Capture workspace and group binding prior to backend dispatch. Hold each original deduplication row until the later of 7 days after settlement or the configured retry and reconciliation horizon. Never expire unconfirmed intent or unacknowledged receipts. Retain permanent ID tombstones to prevent later reuse. Do not store secret values or serialize open handles. Reject an ephemeral journal in production.

### Lifecycle and races

1. Resolve scope before revealing a duplicate. For a valid prior reservation return its authorized existing handle or receipt even if the original approval has since been consumed. Either identity mapping to another request, or a digest difference, yields IDEMPOTENCY_CONFLICT. A different principal cannot take over. The first successful reservation atomically consumes a live approval, allocates a bounded queue slot and commits QUEUED. No slot means BUSY with retryAfter 1 s and no effect. Queue order is oldest accepted first among eligible workspace and subject slots. A full subject or locked workspace never blocks an unrelated eligible job.
2. Transition QUEUED → STARTING only with a live approval, free active slot and workspace fence. Commit intent before starting. Recheck cancellation at the barrier. Allocate a new process at most once. Persist its immutable target-side identity before announcing RUNNING. A confirmed startup failure goes to FINALIZING with no exit code. A lost reply after potential launch changes observation to RECONCILING or UNKNOWN. Hold the reservation, reconcile by launch identity and group proof, and never automatically submit or start again. Queue expiry before intent records TIMED_OUT with no process. Distinguish retryable pre-effect failures from uncertain outcomes.
3. `cancel` authorizes against the current target, records a sanitized reason code and grace 0–30 s. A queued cancellation wins by CAS and proceeds to FINALIZING without launch. STARTING races seal admission and stop a late handle. RUNNING → STOPPING closes stdin or requests a cooperative stop, waits with a monotonic budget, then forces verified termination. REGISTERED means durable request, RECEIVED means the target accepted it, STOPPED requires proof. An exit already won returns ALREADY_FINISHED. Unknown delivery yields UNKNOWN. Absolute job deadline, lease and queue expiry use earlier bounds. The first effective timeout or cancellation is recorded under CAS. A natural exit before intervention retains its actual result.
4. RUNNING or STOPPING → FINALIZING only on evidence. Drain, obtain end facts, finish backend cleanup, verify quiescence, then collect frozen artifacts under the preserved workspace fence. If cleanup cannot be proven, withhold exports, quarantine the slot and retain CLEANUP_PENDING. Verified exit zero with all required products succeeds. Nonzero, confirmed start failure, required missing artifact, output limit or drain error fails. A proven stop due to cancellation or deadline maps to CANCELLED or TIMED_OUT. Cleanup is independent of the process outcome. Example exit 0 with no required export can be SUCCEEDED and CLEANUP_PENDING, never release-ready.
5. Commit RECORDED, terminal event and outbox together. Receipt revision begins at 1. A later reconciliation may only append a higher evidence/cleanup revision, never rewrite the original process result. Accept duplicates with identical bytes, quarantine conflicts. Acknowledge only after receiver commit. Retry delivery with capped exponential delays 1–60 s and jitter. No new process on receipt loss. `completion()` returns the initial durable terminal receipt or an explicit UNKNOWN problem if observation is irrecoverable. Reconcile by ID with fresh authority. Loss of observation never changes a target phase. A caller cannot resume an arbitrary process by attaching.

### Stream, measurement and file contracts

* Event schema 1, sequence from 1 per execution, opaque cursor after that event. Emit Changed, output ranges, gaps, samples, published manifests and faults as applicable. Recorded is terminal for that observation. Serialize signals per subscriber with positive demand. Nonpositive request terminates that subscription with `IllegalArgumentException`. Read up to 64 durable records per page per subscriber. One active subscription per returned publisher. A second receives onSubscribe then onError. On backlog beyond retention signal CURSOR_EXPIRED and require snapshot plus fresh cursor. Never drop durable state transitions. Attach fixes a minimum replay position. Cancelling a subscription or derived future never cancels a process.
* Drain stdout and stderr independently with 32 KiB buffers immediately on handoff. Read raw byte ranges `[from,through)` per channel. No cross-channel time order. Persist before announcing. Aggregate notifications to 64 KiB or 100 ms and flush final remainder. At cap GAP discards the suffix while continuing to hash and drain, with one explicit gap per contiguous omission. TERMINATE starts a stop with OUTPUT_LIMIT and continues draining. On spool failure fail closed and terminate. Use a 5 s post-exit drain deadline. Failure preserves retained bytes and an incomplete flag. Output offsets are nonnegative longs, read size 1–65536. Reading past a truncated prefix returns OUTPUT_GAP. At a retained live end return empty with eof=false. At exact natural end return empty with eof=true. Keep raw bytes protected and require explicit raw-read authority. Ordinary events expose ranges only. Render separately with incremental decoding and redaction, never confuse display offsets with raw bytes.
* CLOSED immediately closes stdin. STREAM permits the original authorized writer only. One pending write of 1–65536 bytes, sequence starting at 1. Flush before acknowledging cumulative byte offset. Ack means accepted into the pipe, no proof of child consumption. Same confirmed sequence and hash returns saved acknowledgement without another write. Changed bytes conflict. Future sequence gives INPUT_GAP. Interrupted or ambiguous flush seals stdin with INPUT_UNKNOWN and forbids retry. `closeInput` is idempotent, waits for an unambiguous current write then sends EOF. Inputs never enter event history or logs.
* Sample at one-second intervals plus final observation. Track cpuTimeNanos, rssBytes, peakBytes, ioRead, ioWrite, networkIn, networkOut, gpuTimeNanos and vramBytes. Sum deltas of monotone counters in one source and scope, separate reset intervals, take max of peaks and last RSS. Mark absent values and missing intervals. Negative or overflowed deltas cannot become usage. Never charge host totals to a single process.

| Public port | Signature and result |
| --- | --- |
| `TransferService` | `begin(TransferSpec, CallContext) → TransferState`, `putPart(String id, int index, byte[] bytes, String digest, CallContext) → TransferState`, `status(String id, CallContext) → TransferState`, `commit(String id, CallContext) → BlobRef`, `abort(String id, CallContext) → Void`. Wrap each result in CompletionStage. |
| Transfer values | `Direction { UPLOAD, DOWNLOAD }`, `TransferSpec(WorkspaceRef workspace, Direction direction, FileRef file, BlobRef blob, Instant expiresAt)`, `TransferState(String id, int partSize, Set<Integer> present, boolean committed, Instant expiresAt)`. Caller and target agree which side owns the receiving store. |
| `ArtifactStore` | `collect(ExecutionId, ArtifactSpec, WorkspaceLease, CallContext) → ArtifactManifest`, `list(ExecutionId, CallContext) → List<ArtifactManifest>`, `open(String id, long version, long offset, CallContext) → InputStream`, `export(String id, long version, FileRef to, CallContext) → BlobRef`, `expire(String id, long version, CallContext) → Void`. Wrap each result in CompletionStage. Caller closes each returned stream. |

Bind transfer ID to the authenticated receiver, immutable spec and lease generation. Max 1 TiB, expiry at most 24 h. Reserve quota first. Fixed 4 MiB zero-based parts, last exact remainder, zero parts for empty object. Verify part SHA-256 lowercase hex before CAS into protected staging. Same index and digest is idempotent, different bytes conflict. Whole commit requires all exact indexes, lengths and a full reread SHA-256, fresh permission and a single atomic visibility transition. Duplicate commit returns the same BlobRef. Abort seals an uncommitted ID, releases quota and cannot erase committed data. Expiry sweeps staging only. Cap outstanding transfers by host quota. Use [HTTP ranges and entity preconditions](https://www.rfc-editor.org/rfc/rfc9110.html) and [digest fields](https://www.rfc-editor.org/rfc/rfc9530.html) for adapters. Do not treat a multipart ETag as a content hash or repeatedly transmit a full file through event messages.

Export only explicitly declared regular files from a quiescent pinned workspace with EXPORT + READ. Reject aliases, changed identities, oversize, mismatched content and any implicit archive expansion. Stage a bounded copy, freeze checksum, publish a new immutable manifest version atomically, and recheck authorization when opening, exporting or expiring it. Version is positive, delivery uses opaque ID, current permission and exact version, expiry seals new reads. Revocation interrupts active delivery at the next bounded read. Protect durable copies independently of the job lifetime. No raw path in origin, receipt or diagnostics.

Errors use stable uppercase codes. ACCESS_DENIED, INVALID_SPEC, STALE_WORKSPACE, APPROVAL_EXPIRED, POLICY_CHANGED, IDEMPOTENCY_CONFLICT, ISOLATION_UNAVAILABLE, LIMIT_UNENFORCEABLE and malformed streams need changed conditions. Only BUSY and known pre-dispatch unavailability permit bounded same-key retry. UNKNOWN, INPUT_UNKNOWN and CLEANUP_PENDING require reconciliation. Every problem carries trace ID, a bounded safe message and allowlisted details. Reject incompatible mandatory revisions before effect. Extend receipt fields only through versioned migrations preserving old signed bytes and replay fixtures.

## execution-local

`io.github.izuloom.korda.execution.local.LocalExecution.open(HostServices host, LocalWorkspaceResolver resolver, TrustedCommands commands) → ExecutionRuntime` is the sole public static factory. Public `TrustedCommands.authorize(ExecutionSpec, CallContext, RootPin) → LocalBinding` and `recover(String intentId) → Recovery` form an explicit local-only trust boundary. `LocalBinding(Path executable, Path cwd, List<String> argv, Map<String,String> environment, String identityDigest)` is immutable and sensitive. Public dependencies workspace and execution-api. No sandbox, MXC, Spring, device, MCP or AI dependency.

Require LOCAL_TRUSTED and a live independent host trust decision. Reject required process isolation, networking restrictions or unenforceable hard quotas. Use pinned cwd, absolute verified executable, exact authorized tokens, fresh environment and separate pipes with [ProcessBuilder](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/ProcessBuilder.html). Reject unsupported platform quoting and script interpretation before start. Never search PATH or invoke an implicit shell. Release the launch pin only after binding. Validate identity, observe exit, request `destroy()` then `destroyForcibly()` on a matching live handle after grace. A [ProcessHandle](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/ProcessHandle.html) descendant snapshot cannot prove no orphan. `finish` requires independent host quiescence proof through recovery before returning CLEAN. Otherwise quarantine and keep evidence. This factory is never a fallback after isolation failure.

## execution-sandbox

`io.github.izuloom.korda.execution.sandbox.SandboxExecution.open(HostServices host, SandboxProvider provider, SandboxBindings bindings) → ExecutionRuntime` is the public static factory. Public `SandboxBindings.prepare(ExecutionSpec, WorkspaceLease, CallContext) → Binding`, `record(String intentId, String sandboxId) → void` and `recover(String intentId) → Recovery` are host ports. `Binding(SandboxSpec spec, Launch launch)` uses public sandbox types. Public dependencies workspace, execution-api and sandbox. A host separately injects its provider. No reference to MXC in this artifact.

Require SANDBOX_REQUIRED. Map tool, cwd, argv, exact script digest, versioned environment, timeout and workspace directly. Convert CPU, memory, pids, disk, GPU, VRAM and network to like-named requirements preserving required flags. Supply all mandatory baseline proofs, bind `SandboxDigests.launch` and fixed grants, validate spec/policy digests and use ONE_SHOT. Compare prepared values to approved inputs, disallow trusted-mode override. Evaluate again, compare evidence scope against approval, create, record the lease association durably before start, then start and execute. A fresh denial or mapping drift yields no user launch. Claim pipes before first exit observation. Bind processRef and stop intent. Wait for exit, drain, close process, stop and verify group, destroy and return cleanup status. The caller's workspace persists until collection. Any failure after create performs compensation. Reconcile through recorded lease and journal, never start on recovery. Separate host composition uses the published sandbox-mxc adapter.

Use [Flow demand semantics](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Flow.html) and explicit executors. Build JVM and Native Image consumers from the same artifact for all three entries. Initialize process, clock, randomness and host resources at runtime. Avoid reflective dispatch and serialized process handles. Source review informs this design. Product integration, process behavior and AOT parity remain acceptance work.
