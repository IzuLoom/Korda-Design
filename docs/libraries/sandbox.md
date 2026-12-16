# Enforce policy before admitting a process

## sandbox

Candidate revision 3. Package `io.github.izuloom.korda.sandbox`. Public dependency `workspace`. A provider is bound to one authenticated host session. It authorizes requested isolation, creates a lease and reports cleanup. There is no generic execution queue or platform selection service in this artifact.

### Contracts

Public top-level declarations, public interface members, defensive copies and no nulls. Values crossing process boundaries contain references only. `SandboxException extends RuntimeException` carries `String code()` and `String traceId()`, internal constructor. Public static `SandboxException.of(String code, String traceId)` is available to adapters. Use a code-only message and reject invalid trace IDs or unregistered codes. Never include the provider's native cause. The closed v1 set is ISOLATION_UNAVAILABLE, LIMIT_UNENFORCEABLE, STALE_DECISION, INVALID_STATE, POLICY_REJECTED, ARGUMENTS_UNREPRESENTABLE, BUSY, OUTPUT_INCOMPLETE, CLEANUP_PENDING, UNKNOWN, CLOSED and ACCESS_DENIED. Synchronous validation uses `IllegalArgumentException` for invalid values and `NullPointerException` for nulls. I/O failures complete stages exceptionally with sanitized codes. Clocks, journal, authority, host controls and workspace resolver are injected and retained by the host. All callbacks execute outside state locks.

```java
enum Assurance { ENFORCED, OBSERVE_ONLY, UNSUPPORTED, UNKNOWN }
enum Feature { FILESYSTEM, TOOL_IDENTITY, EXEC_ALLOWLIST, ENVIRONMENT, NETWORK,
               CPU, MEMORY, PIDS, DISK, GPU, VRAM, WALL, PROCESS_TREE, REUSE }
enum Mode { ONE_SHOT, REUSABLE }
enum Phase { PLANNED, CREATED, READY, ACTIVE, STOPPING, STOPPED, DESTROYED }
enum Cleanup { CLEAN, CLEANUP_PENDING }
record Requirement(Feature feature, String value, boolean required) {}
record Evidence(Feature feature, String value, Assurance assurance, String source,
                String proofDigest, Instant observedAt, Instant expiresAt) {}
record CapabilityReport(TargetRef target, String backend, String hostBuild,
                        Instant observedAt, Instant expiresAt, List<Evidence> evidence) {}
record SandboxSpec(WorkspaceRef workspace, List<Grant> grants, String toolId, String toolDigest,
                   Set<String> environmentKeys, List<Requirement> requirements, Mode mode,
                   Duration ttl, String policyDigest, String launchDigest) {}
record PolicyDecision(String id, String specDigest, String mappingDigest, String policyDigest,
                      CapabilityReport report, List<Requirement> effective,
                      List<Feature> gaps, Optional<String> denial, Instant expiresAt) {}
record Launch(String toolId, String toolDigest, FileRef cwd, List<String> argv,
              Map<String,String> environmentRefs, Optional<BlobRef> script, Duration timeout) {}
record Exit(int value, String reason, boolean timedOut) {}
record Status(String sandboxId, Phase phase, WorkspaceRef workspace, Instant expiresAt,
              Optional<String> processRef, Optional<Exit> exit, List<String> warnings) {}
record CleanupReceipt(String sandboxId, long revision, Cleanup disposition,
                      Instant observedAt, List<String> outstanding, String evidenceDigest) {}
interface SandboxProvider extends AutoCloseable {
    CompletionStage<CapabilityReport> probe(TargetRef target);
    CompletionStage<PolicyDecision> evaluate(SandboxSpec spec, WorkspaceLease lease);
    CompletionStage<SandboxLease> create(SandboxSpec spec, PolicyDecision decision);
    CompletionStage<Void> closeAsync();
    void close();
}
interface SandboxLease {
    String id();
    CompletionStage<Void> start();
    CompletionStage<SandboxedProcess> execute(Launch launch);
    CompletionStage<Status> inspect();
    CompletionStage<Status> stop(Duration grace);
    CompletionStage<CleanupReceipt> destroy();
}
interface SandboxedProcess {
    String processRef();
    OutputStream stdin();
    InputStream stdout();
    InputStream stderr();
    CompletionStage<Exit> awaitExit();
    CompletionStage<Void> requestStop();
    CompletionStage<Void> forceStop();
    CompletionStage<CleanupReceipt> closeAsync();
}
```

`SandboxDigests.launch(Launch)`, `SandboxDigests.spec(SandboxSpec)` are public static functions returning lowercase SHA-256 hex. Use the Workspace length-prefixed record encoding with domain strings `sandbox/launch/1` and `sandbox/spec/1`. Sort sets and map keys by unsigned UTF-8 bytes, grants by encoded path, requirements by feature name. Preserve argv order. Encode optional presence and booleans as a single 0/1 byte. Stable reason, feature, mode and phase names form the compatibility surface. Reject unknown required semantics, no ordinal encoding. Digests cover immutable secret references with versions, never the secret bytes.

### Admission algorithm

1. Require an active matching workspace lease and policy epoch. Grants may only narrow current rights. Validate the tool against a trusted immutable installation and digest, cwd against the pinned grant and executable identity again at launch. No mutable search path. Environment keys match `[A-Za-z_][A-Za-z0-9_]{0,127}`, reject case aliases and host-managed keys. No inherited environment. Job HOME and temporary variables are computed from the six-area workspace mapping. Tie all grants, bindings, script content, target and expiry to the decision. Validate launch timeout and lease TTL as whole milliseconds from 1 ms to 24 h, always capped by workspace validity. A script is a separate grant for a fixed interpreter plus immutable bytes. Any substitution is a new request.
2. A requirement occurs at most once per feature. Canonical values use positive decimal integers without leading zeroes for MEMORY, DISK and VRAM bytes, PIDS count, WALL milliseconds and CPU quota micros `quota/period` with period 1,000–1,000,000 µs. GPU is a registered selector ID. NETWORK is `deny` or `profile/<sha256>` binding inbound, outbound, DNS, loopback and proxy policy. EXEC_ALLOWLIST is a manifest digest. FILESYSTEM is the mapping digest, TOOL_IDENTITY the tool digest, ENVIRONMENT the hash of framed sorted allowed keys. PROCESS_TREE and REUSE use `required`. Overflow and conflicting duplicates are invalid. Require FILESYSTEM, TOOL_IDENTITY, ENVIRONMENT, NETWORK, WALL and PROCESS_TREE. Fill missing baseline values from pins, deny networking, and cap WALL at TTL. Never let an optional flag weaken these. REUSABLE adds mandatory REUSE. Absence of a numeric bound means no requested bound and confers no enforcement claim.
3. Probe at the target using the actual execution identity. A report is keyed by target, host boot ID, build, architecture, identity, backend version, runtime cohort, workload class and policy epoch. `hostBuild` is a fingerprint of those host attributes. Store each proof with source and expiry, at most 60 seconds from observation. A missing, expired, changed, contradictory or inapplicable proof means UNKNOWN. A requested hard bound requires a same-scope, matching value ENFORCED proof. Exact match is deliberate. Do not infer policy dominance from two profile names. Map counters to OBSERVE_ONLY. Capacity reservation alone never implies isolation.
4. Collect all gaps in feature-name order. Any mandatory gap denies. Non-limit gaps yield `ISOLATION_UNAVAILABLE` first, missing numeric hard caps yield `LIMIT_UNENFORCEABLE`. Optional gaps remain visible. `effective` contains normalized requirements including their required flags. A denied result holds no live ticket. For a grant generate an opaque random 256-bit ID and record the complete immutable decision, lease ID and generation, target, policy, principal, host fingerprint and expiry in a trusted registry. Expiry is the earliest of the proof validity, active lease, auth deadline and now + 30 seconds. Recheck all before consuming the ID exactly once in create. Reject forged, mismatched or replayed values with `STALE_DECISION`. Recheck authority, backend, binding and evidence at start and execute. Require renewal of evidence for a long-running job and force stop on loss of a mandatory guarantee.
5. A public `Admission.decide(SandboxSpec spec, WorkspaceLease lease, CapabilityReport report, Instant now) → PolicyDecision` is a deterministic, unsigned diagnostic calculation. Use empty ID and effective expiry absent an auth deadline. It can never mint authority. `create` accepts only provider-issued registry entries.

### SB-B deterministic framing fixture

Use the exact WS-A Workspace reference, grants and policy digest. The tool ID is `echo` and tool digest is 64 ASCII `2` characters. Launch cwd is the WORKSPACE area root, argv `["one","二"]`, empty environment refs, absent script and 300000 ms timeout. The spec uses empty environment keys, exactly one requirement NETWORK=deny with required=true, ONE_SHOT, TTL 360000 ms and that launch digest as a framed hex string. Hash the requested spec before adding mandatory effective constraints.

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Launch | 184 | `bb654a824cf58e2f17e9c6af23965d108d388a297e682dc4ab05f77c0df0bb8e` |
| Spec | 490 | `9651251330ada3f365b2625d7a9e43619d38593f248e8446e6643a2e41365f54` |

Mechanism verified with Python 3 on Linux x64 using the WS-A framing recipe. These synthetic digests do not authorize launching any tool.

### Control and recovery ports

`LeaseEntry(String id, long revision, Status status, String hostBuild, String decisionDigest, String owner, String groupIdentity, String creationFingerprint, Optional<String> launchIntentDigest, Instant heartbeat, Optional<CleanupReceipt> receipt)` is an immutable public record. A reserved group identity and startup nonce exist before opening a process. `LeaseJournal` public synchronous methods `boolean record(long expectedRevision, LeaseEntry next)`, `Optional<LeaseEntry> get(String id)`, `List<LeaseEntry> listExpired(Instant now,int limit)` and `Optional<LeaseEntry> claimExpired(LeaseEntry observed,String newOwner,Instant now)`. The first durable CAS is 0 to 1. Subsequent revisions increase by one. Under a unique ID lock commit entry and cleanup evidence before returning. Reject stale owners and host epochs. Keep control data outside all job grants. Page due entries in next-check, expiry and ID order, limit 1–256, including overdue active and unfinished cleanup. Retry unchanged revision only after a read. No in-memory production acceptance.

`HostControls` is a trusted public synchronous SPI on the provider I/O executor.

| Member | Required behavior |
| --- | --- |
| `CapabilityReport verify(TargetRef target, Optional<SandboxSpec> spec)` | Probe host controls and validate actual policy. A generic query with empty spec is advisory. Include stable identity and exact constraints. |
| `String reserve(String id, SandboxSpec spec, Instant expiry)` | Reserve host-managed group and lifecycle fence by sandbox ID, durably recoverable by ID even after a lost response. Return its unique group identity. Refuse if policy or reservation cannot be established before launch. |
| `boolean authorize(SandboxSpec spec, WorkspaceLease lease)` | Recheck authority, mapping, grants, expiry, tool and live controls. Any exception denies. |
| `boolean empty(LeaseEntry entry)`, `void terminate(LeaseEntry entry)`, `void revoke(LeaseEntry entry)` | Query membership and launch identity, terminate only matched groups, revoke credentials and release the owned group idempotently. No bare PID signal. Missing identity is uncertainty. |
| `void quarantine(LeaseEntry entry, String reason)` | Isolate the reservation and keep it unavailable across restarts. Record externally if the primary journal is full. |

Public `Reaper(LeaseJournal journal, HostControls controls, Clock clock, Executor io)` offers `CompletionStage<CleanupReceipt> reconcile(String id)` and `CompletionStage<List<CleanupReceipt>> sweep(int limit)`. Heartbeat every min(effective initial lifetime/3, 5 s) with millisecond floor of one, never extend the absolute deadline. Two missed beats trigger an ownership recheck, not an automatic kill. Transfer by revision CAS after old owner fencing. Recover due entries on startup and every 5 s. Unknown group, partial record or unavailable authority goes to quarantine. Confirmed ownership permits stop, empty check, revoke, receipt CAS and release. Later evidence appends a new receipt revision and preserves the old one.

### Lifecycle and ownership

Serialized transitions per lease. PLANNED is journaled before reserve, CREATED before returning the lease, READY after policy preparation, ACTIVE after process confirmation. Record a creation fingerprint and launch intent before spawn. While intent is unresolved no second launch can begin. Race with stop seals admission and terminates even a late process. ONE_SHOT allows one attempt. A positively verified REUSABLE provider may return to READY only after the preceding process and its resources are fully closed, with unchanged policy, authority and workspace. Otherwise move through STOPPING and STOPPED. A stopped lease cannot restart. Any partial creation follows the same compensation path. Duplicate start in READY, stop and destroy are idempotent, concurrent terminal calls join the same result. Invalid transitions use `INVALID_STATE`. At TTL seal launches immediately.

`requestStop` initiates EOF or a verified cooperative signal. Grace is 0–30 s, default host policy 2 s, capped by remaining budget. `forceStop` requests backend termination. Neither stage proves exit. The consumer owns immediate parallel drain of the two distinct borrowed streams, one writer and eventual close. No concurrent capture. Observe exit separately, then drain to EOF or report drain failure. `closeAsync` closes process resources only. `stop` verifies the entire group empty. `destroy` waits for stop, process cleanup, revocation and durable evidence. Only then transition DESTROYED and return CLEAN. Uncertain termination, identity mismatch, lost proof, failed cleanup, a timeout or unconfirmed revocation returns CLEANUP_PENDING, seals the resource and keeps STOPPING or STOPPED for reconciliation. A caller freezes exports after proof of emptiness, before releasing the workspace. The sandbox never deletes an injected lease. Provider close seals admission, compensates in-flight operations, awaits leases and closes only owned clients. `close()` blocks only on an administrative thread. Cancelling a stage observer never performs lifecycle operations.

## sandbox-mxc

Public adapter factory `io.github.izuloom.korda.sandbox.mxc.MxcSandboxes.open(LocalWorkspaceResolver resolver, CallContext authority, LeaseJournal journal, HostControls controls, LaunchRegistry registry, Clock utc, LongSupplier tickerNanos, Executor io) → SandboxProvider`. CallContext is the workspace type. `LaunchRegistry` has `LaunchBinding bind(LeaseEntry reservation, SandboxSpec spec, Launch launch, RootPin pin)`. Public `LaunchBinding(String commandLine, Path cwd, List<Path> readOnly, List<Path> writable, List<Path> denied, Map<String,String> environment, String proofDigest)` is local and sensitive, overrides diagnostic rendering. `bind` is a trusted host function, never supplied over the wire. Reject missing proof of a lossless and approved mapping. The adapter imports public `sandbox`, `workspace` and `io.github.izuloom.korda:mxc:0.2.0`. Keep MXC implementation-scoped. No Dev package, FFM types, platform classifier or fallback engine.

### Pinned input and actual mapping

The project has tested the existing SDK on Linux x64, macOS arm64 and Windows x64. This work consumes that baseline. On 2026-12-16 a Linux download from [Central](https://repo.maven.apache.org/maven2/io/github/izuloom/korda/mxc/0.2.0/) matched the JAR SHA-256 sidecar `f49b639cda41d3bf7cc335a08733bd819bb72e0c8c37274c084b3aec7d34d6e7`. Read `META-INF/korda-mxc/expected-runtimes.json` with `unzip -p`. The JAR records engine 1.1.0 at [c6620183](https://github.com/microsoft/mxc/tree/c66201839d63cae2239db5e92f1f1d6076cf5181), SDK 0.2.0 and exactly `linux-x86_64`, `macos-aarch64` and `windows-x86_64`. POM dependencies are `tools.jackson.core:jackson-core:3.3.0` and `org.jspecify:jspecify:1.0.0`. Source JAR SHA-256 `c6d63ffce80306a9e9c806d0c6b7c23cef541d8422d3c392362e3fe9c80780b4`. Evidence is inspection of published bytes and [pinned Java sources](https://github.com/IzuLoom/Korda/tree/4f124b9ea4c0015abdfe4a4ec412b696699fccd1/modules/mxc/src/main/java/io/github/izuloom/korda/mxc). The new policy integration has not run.

| Adapter phase | Stable SDK call and rule |
| --- | --- |
| Discover | Create an owned `Mxc.create()` on the worker. Read `runtimeInfo()`, `platformSupport()` and `availableBackends()`. Verify SDK and native versions, runtime ID, upstream commit, supported method and real host evidence. Platform availability alone cannot establish any hard feature. One owned client per lease, temporary probes close their own clients. |
| Bind | `ContainerRequest.builder(commandLine)` accepts **one string**. Allow only exact entries keyed by digest of tool identity + argv + optional script + backend parser version in a host-maintained command catalog. An alternative fixed trusted launcher may read a read-only length-prefixed approved argv manifest inside the sandbox. Bind the manifest digest and launcher digest to the approval. No shell interpolation, joined command fragments, implicit interpreter or arbitrary untested quoting. Reject unsupported vectors with `ARGUMENTS_UNREPRESENTABLE`. |
| Constrain | Linux uses `Containment.bubblewrap()`. macOS and Windows use `Containment.process()` only with the matching Seatbelt or ProcessContainer evidence. Set `workingDirectory` from pinned cwd. Use `Environment.replace` with only verified resolved entries. Build `FilesystemPolicy` with narrow readonly, readwrite and supported denied paths. Bind actual ACLs and tool roots, never auto-add user profiles. Validate mount coverage against grants. Use an explicit positive `timeoutMillis` within the remaining budget. Omit no mandatory constraint. |
| Network | Construct `NetworkPolicy` from `NetworkEgress` and `NetworkIngress` with DENY default, no open exceptions and verified host-loopback denial. Only emit supported fields. A named profile requires an exact host-enforced policy and matching per-backend mapping before use. If a field must be omitted the policy still requires independent proof. Unsupported network, legacy DACL mutation, auto-downgrade or a requirement for a persistent container denies this adapter. Stable one-shot launches only. |
| Run | `spawnAsync(request, SpawnOptions.defaults())` uses pipes. Track `completion()` and `cleanup()` independently. Claim all three process endpoints **before** `waitForAsync()` or `terminate()`. Unclaimed streams can be discarded by first terminal observation. Map `WaitResult.exitCode()`, `reason().name()` and `timedOut()` separately. Cached `pid()` may name a launcher. Never substitute for a verified group identity. |
| Stop | Close input for cooperative EOF. Use `MxcProcess.terminate()` for native termination, then await result, operation cleanups, drained streams, process `closeAsync()`, client `closeAsync()` and independent group verification. Require every `CleanupReport.succeeded()`. `MxcOperation.cancel()` on a wait only detaches that waiter. If a spawn races cancellation, retain cleanup and capture any delivered process for termination. |

Linux delegated [cgroup v2](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html) and Windows [Job Objects](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects) are possible **host** controls. Demand proof that membership and limits apply before the first instruction and cover descendants, with no post-spawn attachment gap. Unverified macOS resource ceilings, GPU exclusivity and per-peer networking stay unknown. No default hard-limit support from a platform name. Deny unproved requirements before any user process.

Map SDK `UNSUPPORTED_PLATFORM`, `NATIVE_ACCESS_DENIED`, `RUNTIME_NOT_FOUND`, `RUNTIME_MISMATCH`, `BACKEND_UNAVAILABLE` and `UNSUPPORTED_CONTAINMENT` to ISOLATION_UNAVAILABLE. Map policy validation to POLICY_REJECTED, resource exhaustion to BUSY before spawn only, drain errors to OUTPUT_INCOMPLETE, cleanup errors to CLEANUP_PENDING. Other failures after intent require reconciliation as UNKNOWN until proven otherwise. Preserve native diagnostic codes privately. Classpath applications grant `--enable-native-access=ALL-UNNAMED`, named SDK module deployments grant `--enable-native-access=io.github.izuloom.korda.mxc`. Consume embedded metadata unmodified, create clients only at runtime, verify the external JVM and Native Image adapters against the same artifact bytes.

## Implementation decisions

### Separate the admission proof from the authority to launch

Keep the pure policy calculation inside sandbox. The caller supplies the workspace and report. Use a single EnumMap keyed by Feature for normalized requirements, a second for candidate proofs and an EnumSet of contradictory features. Sort outward lists by Feature.name(), not ordinal. Enforce canonical positive decimal forms, reject whitespace, '+' signs, leading zeros, duplicate requirements, reversed observation intervals and inconsistent supplied baseline values. Use checked long arithmetic and the Workspace framing bytes. The environment binding is SHA-256 of u32 key count then unsigned UTF-8 sorted, framed keys. Managed HOME and temporary roots are part of the verified workspace mapping. They do not become caller-controlled keys. The empty key-set digest is `df3f619804a92fdb4057192dc43dd748ea778adc52bc498ce80524c014b81119`.

```text
decide(spec, lease, report, now)
  require matching workspace ref, target and current lease
  normalize grants, explicit requirements and implicit mandatory guarantees
  reject incompatible FILESYSTEM, TOOL_IDENTITY, ENVIRONMENT or PROCESS_TREE values
  merge WALL as minimum of declared lifetime and requested wall milliseconds
  for each requested feature in name order
    filter proofs by exact host, target, policy epoch, feature and canonical value
    reject future observations and proofs lacking now in [observed, expiry)
    coalesce identical proofs, mark conflicting assertions UNKNOWN
    if no unambiguous ENFORCED proof remains, record the feature gap
  deny hard nonnumeric gaps first, otherwise hard numeric gaps
  return unsigned decision with empty ID, sorted gaps and earliest expiration
```

Use mandatory numeric group CPU, MEMORY, PIDS, DISK, VRAM and WALL. GPU selector and all authorization features are nonnumeric. Optional observations do not expire an otherwise valid decision sooner. For a missing, mismatched or expired report mark every hard feature unavailable, set denial ISOLATION_UNAVAILABLE and expiry now. A mismatched workspace lease is a stale authority and fails STALE_DECISION. A malformed value is rejected before policy computation. Normalize supplied NETWORK with required=false to a mandatory constraint. Absent network requests become deny. A named profile requires a registered digest and exact evidence. Decline a provided REUSE request that conflicts with ONE_SHOT. A pure positive calculation is still unsigned.

The sandbox-mxc provider has one in-memory ticket table per authenticated authority. Issue 32 fresh random bytes only after a positive decision, successful HostControls.authorize and a current target probe. Bind ticket to the exact immutable spec, decision, workspace lease, subject, authority deadline, provider nonce and host fingerprint. Limit 1024 live tickets per provider. Evict expired entries before checking capacity. Saturation returns BUSY, never discard a live grant. The ticket table is not persisted. Restart invalidates every unused grant. Compare all required fields before an atomic remove of the matching ticket. Any create failure consumes that ticket. Recovery locates the durable lease, not an earlier unconsumed grant.

Take the minimum of remaining lease, proof, authorization and 30-second issue window for the create ticket. At create select a separate hard expiry, the earliest of createdAt+ttl, workspace expiry and binding authority expiry. At execution revalidate authority, mapping, launch digest and fresh host guarantees. Refresh the report at half its remaining validity, at least 1 ms before expiry. An unsupported refresh or loss of authorizing proof seals new work and requests termination. A create ticket cannot extend the worker's runtime.

### Host journal profile and crash recovery

Neither artifact includes a database driver or a host-agent installer. LeaseJournal is the authority boundary for durability. To eliminate decisions from the implementation fixtures, use this exact host-owned reference profile in the independent integration consumer. Use a local private SQLite control database outside all mounted roots with user_version 1, foreign_keys ON, WAL, synchronous FULL, busy timeout 1000 ms, UTC epoch milliseconds and one serialized writer. Verify effective modes before admission. The host supplies the connection and published driver in its own consumer, with no edge in either product POM. Never share this database over a filesystem network mount. Alternative production hosts must preserve the same atomicity, fencing and recovery tests.

| Table | Columns and constraints |
| --- | --- |
| `sb_current` | id TEXT primary key, revision INTEGER positive, owner TEXT, ownerEpoch INTEGER positive, boot TEXT, hostBuild TEXT, groupIdentity TEXT, creationFingerprint TEXT, launchIntentDigest TEXT nullable, beatIntervalMs INTEGER positive, decisionDigest TEXT, phase TEXT, expiresMs INTEGER, beatMs INTEGER, nextCheckMs INTEGER, sealed INTEGER 0/1, payload BLOB, payloadHash TEXT. All other fields non-null. Index (nextCheckMs, expiresMs, id). |
| `sb_history` | id TEXT, revision INTEGER, transition TEXT, recordedMs INTEGER, previousHash TEXT, payload BLOB, payloadHash TEXT. Primary key (id, revision). Append with every successful CAS. Preserve history after destroy and reject payload hash mismatches. |
| `sb_cleanup` | id TEXT, receiptRevision INTEGER, disposition TEXT, evidenceDigest TEXT, receipt BLOB. Primary key (id, receiptRevision). Unique (id, evidenceDigest). A repeated identical receipt returns the committed value. |
| `sb_group` | id TEXT primary key, reservationKey TEXT unique, groupIdentity TEXT unique, ownerEpoch INTEGER, boot TEXT, workspaceDigest TEXT, denyReuse INTEGER 0/1, revokedMs INTEGER nullable. HostControls owns this mapping. Keep the original reservationKey even if the actual group identity differs. |

Serialize the complete LeaseEntry in declaration order, using framed domain `sandbox/lease/1` then fields, optional flags, exact enum names, lists with u32 counts, signed i64 numbers and timestamps per the earlier digest rules. Limit warnings and outstanding obligations to 64 stable codes of ≤64 bytes each. Payload maximum 64 KiB. No secret values, launch command, raw native text or filesystem paths. Hash the exact payload bytes. Encode cleanup in the same manner with domain `sandbox/cleanup/1`. History points to the preceding payload hash, 64 zeroes at revision one. On read verify hash, version, index projections and adjacent history. An invalid row fences the subject group. If identity cannot be trusted, fence the host.

For record(expected,next), use BEGIN IMMEDIATE. Validate expected current revision and owner proof, next.revision=expected+1, legal phase edge and a live epoch. Insert an absent ID only at revision 1. CAS updates compare id, revision, ownerEpoch and boot. Write current, append history, append any new receipt and update due index fields before one commit. A stale owner or zero-row update rolls back and returns false. A persistence fault before reserve may return BUSY. After a possible effect preserve uncertainty and quarantine. No process or network call executes inside the transaction. Checkpoint backups through the host backup API. Offline migration drains providers, fences old writers, snapshots a verified database, and migrates and checks foreign keys and every decoded payload in a fresh copy. Never discard unacknowledged rows or reset epochs. Rollback to an older copy only before the first new reservation. Otherwise reconcile all affected groups with the newest compatible reader.

The journal stores the initial heartbeat interval at first insert, computed as max(1,min(5000,floor((expiresMs−initialHeartbeatMs)/3))). The provider uses this same shortened effective lifetime. For revocation use nextCheckMs=min(expiry, heartbeat+2×beatInterval). For pending cleanup set nextCheckMs=lastAttempt+5000. A complete entry is ineligible. Fetch due entries ordered by nextCheckMs, expiry then ID, bounded by limit. A short-lived lease must still be stopped by the owner's deadline timer, independently of a five-second sweep. A competing Reaper can change owner only after the host confirms loss of the previous worker's authority, writes a higher ownerEpoch in the same fenced CAS and disables the previous execution identity. An unavailable liveness check requires quarantine. The owner string is a 128-bit random lowercase hex nonce per process, never a machine name.

### Concrete provider state machine and concurrency

A ProviderSession owns a closed flag, ticket map, at most 64 live lease controllers, a timer thread and only the native clients it creates. One scheduled executor with a single daemon timer schedules heartbeat, evidence refresh, escalation and expiry tasks. It never calls native code or waits on a future. Submit control work to the injected I/O executor. Reserve enough worker capacity for cancellation and cleanup independent of application stream readers. One serial control queue per lease, at most 32 ordinary commands. Stop, destroy and provider close coalesce into reserved terminal work independent of this capacity. Use atomic stopRequested and forceRequested flags. Do not invoke callbacks under locks. Await asynchronous results by posting continuations to the same control queue. A worker rejection before reservation fails BUSY. After reservation use the provider's dedicated single cleanup worker to seal the lease, attempt cleanup and quarantine uncertainty. Shut down owned executors only after draining cleanup. Never close the shared worker executor.

| Boundary | Required order and compensation |
| --- | --- |
| create | Consume verified ticket. Allocate ID, group reservation key and startup nonce. Persist PLANNED before HostControls.reserve. Host records the reservation keyed by ID before provisioning and confirms the actual binding. Persist CREATED with group identity before returning the lease. A lost reserve response reconciles by key. Never allocate a second group automatically. |
| start | Revalidate workspace, host build, tool and mode. Acquire an owned client, verify runtime identity and target capabilities. Commit READY. A load failure triggers stop and destruction even if the workload never started. |
| execute | Claim one-shot execution atomically. Obtain a fresh pin and verify the registered launch. Persist a READY revision setting launchIntentDigest with the unchanged creation fingerprint and internal history transition SPAWN_INTENT. A second READY revision is never authority for a second spawn. Record the dispatched bit in the actor before calling spawnAsync. |
| handoff | On delivery claim all three native pipes and store them before anyone waits. Recheck stopRequested. Transfer endpoint wrappers and awaitExit observer to the process owner only after committing ACTIVE. Resolve a lost handoff by terminating any late handle, joining cleanup and reporting UNKNOWN until reconciled. |
| stop | Seal launches first, persist STOPPING, close stdin for cooperative EOF and arm force escalation. Issue at most one native terminate request after grace. Await observed terminal result and check the independent group. Never declare STOPPED until no member can run and no unresolved dispatch remains. |
| destroy | Drain or mark incomplete, close native process and client, check operation cleanup stages, verify group empty, revoke authority, persist a CLEAN receipt and DESTROYED in one transaction. On any unproved step persist pending evidence and quarantine. Never delete the host's workspace. |

A process-level close receipt is separate from the final sandbox receipt. It reports outstanding `GROUP_PROOF` or `AUTHORITY_RELEASE` until those lease obligations complete. The durable final receipt uses its own next monotone lease revision. Do not mistake pending group work on an intermediate process receipt for a final failed join. For cleanup after stop use 5 s to drain streams and 30 s for the group/close join, measured monotonically. A join timeout returns CLEANUP_PENDING, leaves observers attached for late evidence and never permits reuse. A heartbeat tick racing a lifecycle transition must reread after CAS loss and may refresh only a matching live owner and state. Termination always wins over a queued heartbeat.

### Exact request construction and supported hosts

Use an immutable registry entry keyed by SHA-256 of framed `sandbox/catalog/1`, runtime ID, native engine version, tool ID, tool digest, u32 argv count, each framed argument and an optional flag followed by BlobRef fields for a script. The catalog entry holds a verified fixed command spelling and its proven parser round trip. The adapter rechecks `SandboxDigests.launch` against the approved spec. Registry proofDigest binds the catalog key and this reservation through the digest below. The catalog version, grant manifest, executable and immutable inputs must already be covered by the verified policy and launch. A registry change invalidates approval. A caller may select only a previously approved vector. For dynamic vectors the fixed launcher alternative accepts a length-prefixed read-only manifest in a separately pinned immutable input root, verifies the approved digest and passes a true argument array to its target. No variable argument is concatenated into commandLine. If the particular launcher and parser have not been qualified, use only exact catalog matches.

Bind cwd and all roots under the same workspace pin. Keep a trusted immutable ancestor or host mutation fence in effect until the backend has consumed and bound paths. The workspace pin prevents concurrent host preparers. A job that can alter its own writable children must never be able to replace an authorized parent or executable. Environment uses exact replacement. Order entries by uppercase ASCII key then original key and reject case collisions. Add the host's private HOME, TMPDIR, TEMP and TMP keys only when applicable. Remove the pin after the handoff or compensation, retaining the separate job reservation. Never call native wait from the thread draining the pipes.

* **Linux x64.** Require the runtime ID linux-x86_64, Bubblewrap availability and evidenced namespace operation under the workload identity. Use an externally provisioned dedicated worker in the controlled hierarchy when hard cgroup controls are required. Check enabled controllers and every requested value before launch, then prove no surviving workload members at teardown. A coordinator should remain outside the killable workload group. A worker that cannot establish the required membership before user code starts must decline the job.
* **macOS arm64.** Require macos-aarch64 and Seatbelt evidence for the particular file and network rules. Use an independent host supervisor and per-job identity for process-tree assurance. Without a verified supervisor decline PROCESS_TREE. Do not report per-process RSS as an enforced memory cap.
* **Windows x64.** Require windows-x86_64 and ProcessContainer under the intended identity. Disable legacy fallback. For hard Job Object requirements require evidence of pre-execution assignment and descendant containment. File grants bind verified volume identities. Reject unsupported nesting or absent ProcessContainer.

### Audited wire fixture and sources

On the Linux x64 VPS a disposable Java 25 probe constructed a stable typed ContainerRequest against the actual published mxc 0.2.0 and Jackson Core 3.3.0. It performed serialization only. With command `/probe/tool/fixture`, Bubblewrap, cwd `/probe/work`, timeout 30000, replacement environment HOME=/probe/work, readonlyPaths=[/probe/tool], readwritePaths=[/probe/work], no denied-path field, default deny egress without allow or deny arrays and deny ingress including hostLoopback, `toJson()` produced this single UTF-8 line, with no final newline in the hashed bytes.

```json
{"version":"1.0.0","containment":"bubblewrap","process":{"commandLine":"/probe/tool/fixture","cwd":"/probe/work","timeout":30000,"env":["HOME=/probe/work"],"inheritDefaultEnv":false},"filesystem":{"readonlyPaths":["/probe/tool"],"readwritePaths":["/probe/work"]},"network":{"egress":{"default":"deny"},"ingress":{"default":"deny","hostLoopback":"deny"}}}
```

The observed length is 354 and SHA-256 is `d60f420e5223bdf45cd616bb0696963e64b9fc3ef6c9b6fb10b78fef63619710`. Keep this synthetic mapper test separate from a production workspace layout. It proves no isolation capability. See [ContainerRequest](https://github.com/IzuLoom/Korda/blob/4f124b9ea4c0015abdfe4a4ec412b696699fccd1/modules/mxc/src/main/java/io/github/izuloom/korda/mxc/config/ContainerRequest.java), [MxcProcess](https://github.com/IzuLoom/Korda/blob/4f124b9ea4c0015abdfe4a4ec412b696699fccd1/modules/mxc/src/main/java/io/github/izuloom/korda/mxc/MxcProcess.java), [MxcOperation](https://github.com/IzuLoom/Korda/blob/4f124b9ea4c0015abdfe4a4ec412b696699fccd1/modules/mxc/src/main/java/io/github/izuloom/korda/mxc/MxcOperation.java), [SQLite immediate transactions](https://www.sqlite.org/lang_transaction.html), [synchronous and integrity settings](https://www.sqlite.org/pragma.html#pragma_synchronous), [WAL](https://www.sqlite.org/wal.html) and [online backup](https://www.sqlite.org/backup.html).


## Rehearsal decisions

### Reproducible proof reduction

Admission.decide has no host epoch or policy port. It checks only the supplied values. The provider verifies hostBuild and the policy epoch independently and must never authorize by calling decide alone. In a syntactically valid report ignore an unrelated feature. For a requested feature, collapse byte-identical Evidence values. Every remaining assertion on that feature must have the exact requested value, positive current validity and ENFORCED assurance. Distinct trusted sources agreeing on the same value may coexist. Use the earliest qualifying expiration. A stale, conflicting, future or differently valued assertion on that feature makes the entire feature UNKNOWN even if another proof is valid. Optional gaps never change denial priority. Do not compare a report's different target by treating it as an authorized proof. Denied diagnostics always expire at now. A structurally valid but already expired lease fails STALE_DECISION even with an invalid report. Sort gaps and effective requirements by exact ASCII feature names. All signed integer bounds must be checked before multiplication or conversion.

### Separate reservation, binding and dispatch

Write D(domain, fields...) for SHA-256 of the framed ASCII domain followed by each argument as a WS-A framed UTF-8 string, including hex digests. Encode a positive issued decision with framed `sandbox/decision/1` and PolicyDecision fields in declaration order. Sort its normalized report evidence by unsigned bytewise comparison of the complete encoded Evidence records and collapse exact duplicates. Preserve the actual report observation, expiration and proof dates. Use a u32 count per list, presence bytes for optionals, signed i64 UTC milliseconds for Instants, u8 booleans and framed enums. Hash those bytes as decisionDigest. A ticket table match is still required. A digest is never a transferable grant.

Allocate a fresh 16-byte random nonce rendered as 32 lowercase hexadecimal digits per creation. Store creationFingerprint=D(sandbox/create/1, id, decisionDigest, nonce), never replace it. Use the stable sandbox ID as the pre-reserve reservation key. Journal PLANNED with no intent, carry the exact group from HostControls.reserve into CREATED and require the same group through cleanup. While holding the trusted mutation fence pass the actual READY LeaseEntry to LaunchRegistry.bind. Reject a stale owner, phase, prior launch intent, mismatched group, changed policy, unrecognized catalog or missing pre-execution containment proof. Require proofDigest=D(sandbox/bind/1, decisionDigest, id, groupIdentity, catalogKey, toolDigest, mappingDigest). Recompute this value independently from approved data. Validate returned paths, environment, cwd and tool under the pinned registry policy. The registry must attest that the actual command will enter the reserved group before any workload instruction. If the adapter cannot prove that association, deny the launch. No thread-local selection by template or last reservation.

Write launchIntentDigest=D(sandbox/intent/1, creationFingerprint, proofDigest, launchDigest) once by READY revision CAS. An ordinary heartbeat keeps the same optional value. Before calling spawnAsync require the fence and committed intent, no stop or revocation and an unexpired authorization. Losing a heartbeat CAS before committing intent permits a fresh read and revalidation only if intent remains absent. Losing the intent result requires inspection, never resubmission. Reaper never invokes launch. The separate reusable test provider may clear intent only on a committed ACTIVE to READY transition with verified prior process cleanup and a new attempt identity. sandbox-mxc never supports this path.

### Recover a stalled or lost owner

A due scan captures one database time. Consult at most limit candidates sorted by (nextCheckMs,expiresMs,id), with binary lexical ID order. Skip terminal CLEAN. Defer a still-live missed-heartbeat candidate by 5000 ms using a metadata-only revision-guarded due update on the authority host. Leave its lease and heartbeat unchanged. Ordinary record never changes owner. For each unresolved due entry use the following procedure.

1. Bind the authenticated reaper to a fresh owner nonce. The host's claimExpired checks the stored revision, boot and owner, verifies the due predicate in the authority store, and verifies a positive revocation fence excluding further execution under the previous owner. An observation timeout, failed host check or missing identity cannot prove this fence. Preflight any external revocation outside SQL and verify its guarded completion in the transaction. Unproved ownership quarantines the exact reservation, defers reconsideration and fails CLEANUP_PENDING, with zero process signals.
2. A PLANNED row may have lost the reply from reserve. Retrieve the exact sb_group row by sandbox ID and reservation key. Accept only an authenticated complete binding. An absent or partial record remains quarantined. Never create a replacement group. Atomically disable the prior writer, advance ownerEpoch and revision once, bind the recovered group, seal launch, set STOPPING unless already STOPPED, set nextCheckMs to now+5000 and append a history row. A competing CAS loser returns empty and must not signal. The caller receiving the new entry is the sole owner. If that caller dies, a later claim must fence it in turn.
3. Use the claimed entry for matched termination, positive group-empty proof and grant revocation. Only after independent process-cleanup proof can a CLEAN receipt become durable. A missing proof writes a pending receipt with an explicit outstanding code and schedules another check at now+5000. Terminal equality returns the stored receipt. reconcile on a live non-due nonterminal owner fails BUSY. An unknown ID fails INVALID_STATE. A sweep omits unchanged live owners and losing claims. Process remaining eligible candidates after an individual fault, retaining all committed results. If any fault lacks a durable disposition fail the outer stage with CLEANUP_PENDING. The next sweep rereads the journal, it never treats a failed page as fully delivered.
