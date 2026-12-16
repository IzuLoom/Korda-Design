# Execution from approval to durable receipt

## execution-api

Candidate revision 2. Package `io.github.izuloom.korda.execution`. Only public `workspace` plus JDK. The artifact contains the data model, service ports and a callable coordinator. Constructing a remote client requires none of the coordinator's host services. No provider scanning, scheduling singleton, product identities or transport dependency. No launch implementation in the API. Any operation with a possible external effect has a durable identity before the effect.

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

## Implementation decisions

### Runtime construction, trust domains and worker ownership

Instantiate one runtime per authenticated tenant, target tuple and backend mode. HostServices and every persistent port are partitioned by that tuple before injection. This is essential because several read methods take only ExecutionId. A missing partition or a spec with another target must be rejected before lookup. Policy.require checks the exact operation on that ID and caller before every public access. The only read contexts derived from a handle are its original attenuated context or a newly authorized attachment. Never reconstruct a privileged subject from serialized command data.

Build an admission mailbox per runtime, a serial actor for each live ID and an independent concurrent map from ID to observation state. Capacity is the host's explicit queueLimit for queued effects and slots for starting through finalizing effects. An actor reserves at most 32 ordinary pending calls. Reserve separate coalescing flags for stop, lease loss, expiry and cleanup. Merge output notifications into one pending byte interval per stream, carry the gap separately and flush before terminal publication. A saturated observation queue fails BUSY without losing a committed event. An actor owns its revision, epoch, monotonic budgets, cancellation decision, exposure status, pending effects and exactly one terminal promise. Data-plane tasks may only append channel bytes or post immutable messages to that actor. Complete observers outside locks.

The host I/O executor must allow **at least** three independently runnable blocking tasks per active slot for stdout, stderr and stdin plus two control workers independent of these pumps. Use a bounded semaphore for slots and a worker executor backed by independent platform or virtual threads whose blocking operations cannot starve controls. At startup issue a control barrier while both pump tasks and a writer are parked for every candidate slot. Refuse admission if the barrier cannot progress within 5 s. The borrowed scheduler only posts wakeups. It never performs file I/O, invokes subscribers or waits for a stage. Use a separate logical callback lane per Flow subscriber, with serial signals and no locks held while calling user methods. A blocking observer cannot own a pump permit. Return resources in reverse acquisition order on every failed setup path.

### Durable reference host and indexes

The public package has no JDBC dependency. Port implementations belong to the consumer. Use this local reference host for cross-port acceptance, including a production-like independent consumer. Use a local protected SQLite database per partition with user_version 1, foreign_keys ON, WAL, synchronous FULL, busy timeout 1000 ms, one serialized writer, short BEGIN IMMEDIATE transactions and a verified local filesystem. No database transaction may span a process, upload, workspace, timer or observer call. The host can substitute another store only after proving identical transactional behavior. Set up these logical tables and constraints in the reference fixture.

| Table | Required keys and fields |
| --- | --- |
| `plan` | planId primary key, subjectKey, effectKey, executionId, specBytes, specDigest, scopeDigest, mappingDigest, policyDigest, evidenceDigest, approvalRef unique when present, expiresMs, totalDeadlineMs, decision, revokedMs nullable, consumedBy nullable. Unique (subjectKey,effectKey) for the current decision. Preserve superseded decisions read-only. |
| `job` | executionId primary key, unique (subjectKey,effectKey), planId unique, revision, owner, epoch, leaseUntilMs, phase, observation, queuedMs, startedMs nullable, jobDeadlineMs, intentId nullable unique, creationFingerprint nullable, stopCause nullable, stopMs nullable, nextSeq, snapshotBytes, rowBytes, rowHash. Index (phase,queuedMs,executionId), (leaseUntilMs,executionId). |
| `slot` | workspaceDigest primary key, executionId unique, writerEpoch, disposition RESERVED or SEALED, acquiredMs. Blocking a sealed slot does not consume queue credit. Keep it unavailable until the host confirms safe release. |
| `event` | Primary key (executionId,seq), eventId unique, revision, occurredMs, kind, payloadBytes, payloadHash. Sequence starts at 1. Index (occurredMs,executionId). |
| `cursor` | Token hash primary key, executionId, subjectKey, scopeDigest, seq, retentionEpoch, expiresMs. Index (executionId,seq) and expiry. Store hashes only. |
| `receipt` | Primary key (receiptId,receiptRevision), unique (executionId,receiptRevision), outcome, cleanup, receiptBytes, payloadHash, acknowledgedMs nullable, nextSendMs, tries. Index unacknowledged rows by (nextSendMs,receiptId,receiptRevision). The unacknowledged projection is the outbox. |
| `output` | Primary key (executionId,channel), generation, committedLength, observedLength, segmentCount, retainedHash, observedHash nullable, eof, incomplete, frozen. Segment table key (executionId,channel,index), startOffset, length, digest and protected blob reference. |
| `artifact` | Primary key (artifactId,version), unique (executionId,logicalName,version), immutable source digest, size, protected blob key, grantRef, expiresMs, available, manifestBytes. |
| `transfer` | id primary key, unique (subjectKey,effectKey), revision, specBytes, specDigest, destinationDigest, reservedLength, expiresMs, committed, aborted. Index (expiresMs,id). `part` key (id,partIndex), digest, size and immutable blob key. |
| `retired` | executionId primary key, subjectKey, effectKey, specDigest, receiptId, finalRevision and retiredMs. Unique (subjectKey,effectKey). Remains after body retention expires. |

IDs and hex digests are case-sensitive TEXT with binary collation. Integers are signed 64-bit, booleans 0/1, instants UTC epoch milliseconds. Byte payloads are BLOB, immutable after insertion except the mutable current job projection. Reject null unless specified or represented as a tagged optional in the record. Every child references a valid parent with restricted deletion. Use host-keyed HMAC-SHA-256 over framed subject and effect key separately with distinct domain tags `execution/subject/1` and `execution/key/1`. The host holds a stable key outside the database, protects spool and state with authenticated storage and never stores raw bearer credentials. Rotate indexes in a drained transaction after checking collision-free equivalence. Loss of the key blocks new submissions. Never rebuild identity indexes from client assertions.

Persist each record using the canonical specification framing, with domain `execution/row/1` for RuntimeRow, `execution/snapshot/1` for snapshots, `execution/manifest/1` for artifact metadata and `execution/transfer/1` for TransferSpec. Record fields are flattened in declaration order. Encode counts and byte lengths as u32, all other integral values as signed i64, discriminators as framed UTF-8 names, byte arrays as a count then raw bytes. Optional fields have a 0/1 byte before any present value. Store a cursor as a framed empty string in internal events and snapshots. Hydrate the authorized cursor only for delivery. Use entry-count then key/value pairs for maps, sorting by unsigned encoded key bytes. Encode Detail as framed simple variant name followed by its record. Reject invalid names, duplicate fields, malformed strings, trailing bytes or nonmonotonic sequences. Compare row projections to decoded data and check payload SHA-256 before dispatch. Persisted field changes require a new framing domain and compatibility reader, never silent reinterpretation.

### Reservation through restart

The host binds ApprovalPort and AdmissionPolicy to the same decision store as the journal. Policy lookup is not grant consumption. A single transaction at reserve checks the policy stamp, revocation and registered proof before commit. Refresh approval only by an explicit host decision on a previously unconsumed plan. A user-provided object cannot move the effective expiry. Queue admission and execution eligibility are separate. Check new capacity under the reservation transaction, counting QUEUED rows against queueLimit. Resolve known duplicates before checking queue capacity.

```text
submit(plan, ctx)
  authorize subject and target, resolve immutable spec, verify digest and mode
  begin serializable reservation
    lookup active and retired IDs and scoped keys
    if either ID exists require both identities and digest match
      return existing read-only observation or a retired tombstone result
    require live unconsumed grant, exact policy proof and free queue capacity
    consume grant for this ID, insert revision 1 QUEUED, epoch 1
    append Changed(QUEUED) seq 1 and set nextSeq = 2
  commit, register observation, schedule dispatch, return original handle
dispatch(id)
  claim a live owner lease and reread the row
  acquire workspace writer slot and pump capacity, stage and verify every BlobRef
  recheck deadline, policy, target, mode, workspace and cancellation
  CAS QUEUED to STARTING with intentId, append event, commit
  if not sealed invoke backend.start once and retain its completion
  on verified process bind identity and pipes then CAS RUNNING or STOPPING
  on definitive start denial finalize with no process exit data
  on ambiguous effect keep intent, quarantine slot and reconcile the original ID
```

An exact duplicate of a retired execution with no remaining body produces NOT_FOUND under fresh authority and no re-creation. Different identity, same scoped key, or divergent digest produces IDEMPOTENCY_CONFLICT for an authorized subject. Persist all positive denials only as plan records. A denial has no execution reservation. Saturated or unavailable pre-effect systems use retryable BUSY or UNAVAILABLE with a bounded hint. An uncertain database commit is resolved by rereading identities, never blind retry of an external effect.

Dispatch oldest eligible by queuedMs then executionId. Skip fenced workspaces and saturated subjects. The reference quota is min(slots,2) active jobs per subject and a maximum of queueLimit waiting jobs in total. Reconsider waiting work on slot release, new admission and every 100 ms until the earliest deadline. Queue timeout starts at reservation. A 30 s owner lease is renewed every 10 s using store time. Stop dispatch immediately on loss of renewal. Another worker must fence the old host identity, CAS the current revision and advance epoch before any recovery. A post-intent owner must call backend.recover using the immutable intent. Only an unstarted QUEUED row with valid policy, refreshed authorization and verified staging can progress on takeover. A recovered process with incomplete output history never qualifies as success solely from exit zero.

Use short CAS transactions for every mutation. Compare ID, old revision, owner and epoch, and require next.revision=old+1. Insert contiguous event IDs in the same transaction as the snapshot and any receipt. A violated uniqueness constraint aborts the entire write. If the row changed independently, reload before a state transition. Do not repeat a start, stop, artifact write or signal simply because a row CAS lost. An epoch handoff invalidates old callbacks. Late immutable observations can be submitted separately for verified reconciliation, but cannot restore authority.

| Crash or race | Recovery operation | Forbidden inference |
| --- | --- | --- |
| Grant issued before reservation | Reauthorize and inspect the grant store. No intent exists. | Approval is proof of execution. |
| QUEUED before actor registration | Scan pending jobs and rebuild eligibility from committed state. | Missing local future means failure. |
| STARTING before or after OS creation | Resolve intent against trusted group and process fingerprint. If unavailable report UNKNOWN and retain the seal. | No cached PID permits a second start. |
| Exit before spool or receipt commit | Recover available segments, seal incomplete streams and reconcile verified exit and cleanup. | A borrowed launcher PID proves the entire group stopped. |
| Receipt transaction committed before acknowledgement | Return the committed receipt and retry the same bytes through the outbox. | Retry the underlying job. |
| Cancel and exit race | Compare the serialized first effective intervention and authoritative end evidence. Preserve a proven earlier natural result. If ordering remains unknowable, record disputed evidence and reconcile. | Observer timeout implies TIMED_OUT. |

### Flow, byte accounting and settlement

The bounded control lane allocates sequence numbers only when committing. One subscriber per returned publisher, positive demand tracked by saturating signed long arithmetic. Call onSubscribe exactly once. A second subscription receives an inert subscription followed by IllegalStateException. Reject nonpositive requests with one onError. Read up to min(64, outstanding demand) in ascending order and reauthorize before each page. If no record is ready wait for a notification or a 100 ms poll. Consume one demand unit only after successful delivery. Cancel detaches and releases buffers. A throwing callback terminates that subscriber and leaves the execution running. After delivering Recorded emit onComplete once. Do not emit a further terminal signal on cancellation.

Generate 32 random bytes per cursor, base64url without padding. Bind the hash to subject, scope and execution with expiry min(authority expiry, now+24 h). Reject another scope, cursor epoch mismatch or history truncation as CURSOR_EXPIRED. In attach choose the later of its immutable floor and the supplied position after validating both tokens. When a truncated stream expires return a fresh authorized snapshot and a current high-water cursor. Do not replay older ranges silently. Unacknowledged receipts and unresolved effects outrank ordinary 7-day settled-body retention.

Use 32768-byte read buffers and cap in-memory unsaved bytes at two buffers per channel. Write to a private segmented spool. Never let a subscriber own a data-plane buffer. For each read, check rawOffset+n with exact arithmetic, update the full SHA-256, copy only the remaining retained prefix, and append the exact offset through EvidenceStore. The host's EvidenceStore receives the entire read, applies its own configured prefix cap and updates the matching observed digest independently. For clarity, submit the whole read once and only retain a local prefix if needed to verify the committed offset. The host writes a private immutable segment, forces it and commits its offset and digest before exposing an OutputAvailable event. A crash after the file write but before commit leaves an unreferenced candidate segment. Collect unreferenced segments only after checking every live and retained reference. Spool failure seals output, requests an immediate stop and reports OUTPUT_INCOMPLETE.

A single gap starts at the cap and ends at final observed offset. TERMINATE requests stop at first excess and retains OUTPUT_LIMIT as a failure rather than converting it to cancellation. Incomplete drain sets eof=false and truncated=true even when all observed bytes fit. On restart a lost rolling digest of an omitted suffix cannot be recreated. Preserve the known verified prefix length and its digest, record the last verified observation, mark incomplete and retain the missing range in evidence. Never claim the known hash covers an unobserved suffix. A read exactly at a truncated boundary returns OUTPUT_GAP when a suffix exists. A read beginning inside the retained range returns available bytes through that boundary with truncated=true. No raw content enters Flow.

Accept a single in-flight input write. Keep a private per-live-writer (seq, SHA-256, cumulativeAck) ledger. Bound to 65536 entries. Reject excess before writing and close input with a recorded reason. On disconnect or owner loss seal the endpoint, discard the volatile writer ledger and report INPUT_UNKNOWN for unconfirmed delivery. Never replay an acknowledged byte through a replacement writer. For an abrupt exit unblock waiting writes with uncertainty. Apply deadlines to writes independently from normal output drain. For counters, treat a decrease as an interval boundary. Report the reset and exclude that interval. Keep samples separate by source and scope and retain one final observation. An overflow becomes missing with an evidence code.

After a verified stop or exit, finalize in this order, finish pending drain or record output faults, freeze both channels, obtain resource summary, close process and backend, establish group quiescence, collect authorized artifacts, close or quarantine the writer slot, then commit receipt and Recorded event atomically. Even a never-started job has two empty stream digests and no fabricated exit code. An effective run deadline or cancellation that caused termination determines TIMED_OUT or CANCELLED. An output-limit termination remains FAILED. Confirmed nonzero, start denial, incomplete drain or missing required export fail. Exact exit 0 plus all mandatory products and complete streams succeeds. Keep cleanup separately assessed in every case. An uncertain process never reaches a fabricated terminal outcome. A closed observer can return UNKNOWN while the durable target remains in reconciliation.

### Atomic transfers, export and operational recovery

For exact length L compute n=0 when L=0, otherwise 1+floor((L−1)/4194304). Reject L above 1099511627776. Require 0≤index<n. Expected length is min(4194304,L−index×4194304). Guard with checked arithmetic. At most four pending parts and 16 MiB staged in flight per transfer. Authorize receiver, generation, destination and quota before copying. A duplicate part rereads the immutable original for equality. Reject an altered digest or different bytes at the same position. A failed CAS reloads the transfer row and retries at most three times before a pre-effect BUSY or ambiguous UNKNOWN. Recheck the exact part count and source revision, stream parts in numeric order with 64 KiB buffers into a private immutable object and recompute the complete digest. Atomically commit that object reference and transfer committed flag only if revision, authority and expiry remain valid. Never rename a partially verified upload into a live user path.

Abort and commit compete on one revision. Abort releases private reservations and cannot remove a committed reference. Limit sweeps to 256 rows each minute and at startup. Deleting physical bytes requires no surviving protected reference. Publish artifact metadata and identity in one transaction after complete copy, not during traversal. Require an exact declared file under an active quiescent export pin. Use immutable versions and opaque references. A second attempt after lost publication reply must resolve by execution, name and version and compare digest before returning. Range reads check live authority at each 64 KiB boundary including resume. Apply If-Match on immutable version. Do not infer an object hash from its remote ETag.

Use a durable receiver acknowledgement to commit acknowledgedMs and never remove unacknowledged bytes. At retry n use min(60 s, 2^min(n,6) seconds) with a uniformly selected delay from half to full bound. Use a deterministic captured seed only for tests. On migration seal admission, drain, verify all remaining intent, spool and receipt references, snapshot using a consistent backup, then decode every retained payload with the old reader into a separate versioned store. Recompute indexes and hashes without changing historic signed receipt bytes. Check counts and per-execution high-water marks before selecting the new store. Roll back by switching back only before the first effect on the new store. After that point fence both hosts, preserve both stores and reconcile forward. Never reuse a retired identity.

### Concrete runner integration

**execution-local.** Resolve the live workspace and obtain a pin under the writer reservation. TrustedCommands.authorize must prove the immutable executable, exact argv, script authorization and fresh environment. Build the JDK command list with absolute executable first and every approved token as a separate list element. Clear the builder environment, then write the approved replacement map. Set the verified directory, keep all three PIPE endpoints and redirectErrorStream=false. On Windows accept only a verified parser and registered executable, reject shell or batch interpretation without separate policy. POSIX uses the same token list with no joining. After successful start bind target ID, intent ID, process identity and start instant before releasing the launch fence. Register readers and exit observation. Stop the matched process, then request force only if still live under the same identity. Use the host's independent quiescence evidence for descendants. The local adapter is stateless across boots. Reconstruct only through TrustedCommands.recover, not a bare PID or a new command.

**execution-sandbox.** Require fixed grants and a ONE_SHOT binding from the host. Compare all fields except for strictly reduced timeout due to elapsed time. Reject any unapproved resource changes or tool/environment drift. Before evaluation compare freshly calculated launch and spec fingerprints with the expected binding. Persist execution intent, then evaluate and create. Before start call SandboxBindings.record(intentId,sandboxId) exactly once for the association. If record fails, stop and destroy this reservation without executing. If crash interrupts association, the independently durable sandbox PLANNED record owns expiry recovery and the execution intent stays unconfirmed. After handoff join the process's close, group stop and final destroy in order. Treat intermediate group obligations as outstanding until final proof. Only then finalize exports. The runtime borrows the provider and underlying workspace, so closing the runtime must not close either. The adapter stores no duplicate journal or MXC type.

### Observed independent mechanisms

A Linux x64 Java 25 ProcessBuilder probe used an absolute Java executable with a cleared environment and five separate arguments, empty string, `two words`, `二`, `'q'` and `a&b`. The child wrote u32 UTF-8 length and bytes per argument to stdout, then alternated 64 writes of 32768 zero bytes to each channel, wrote ASCII `absent` to stderr for a removed parent marker and exited 7. Separate readers observed the exact lengths and SHA-256 values in XL-D. This is a JVM mechanism result only.

A separate Linux Python sqlite3 mechanism probe using SQLite 3.53.1, WAL and synchronous FULL began an immediate transaction, changed a synthetic job revision 1→2, inserted one event and one outbox row and committed. Fresh child processes exited immediately at each write boundary. The parent reopened the database after each exit. The first three cuts retained (1,0,0) for revision, event count and outbox count. The post-commit cut retained (2,1,1). This demonstrates the local transaction boundary, not hardware power-loss behavior or product integration. Review [SQLite atomicity](https://www.sqlite.org/atomiccommit.html), [transaction modes](https://www.sqlite.org/lang_transaction.html), [WAL](https://www.sqlite.org/wal.html), [JDK 25 Process](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Process.html) and [Flow.Subscription](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Flow.Subscription.html) with the pinned host requirements.
