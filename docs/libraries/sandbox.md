# Enforce policy before admitting a process

## sandbox

Candidate revision 1. Package `io.github.izuloom.korda.sandbox`. Public dependency `workspace`. A provider is bound to one authenticated host session. It authorizes requested isolation, creates a lease and reports cleanup. There is no generic execution queue or platform selection service in this artifact.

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

`LeaseEntry(String id, long revision, Status status, String hostBuild, String decisionDigest, String owner, String groupIdentity, String creationFingerprint, Instant heartbeat, Optional<CleanupReceipt> receipt)` is an immutable public record. A reserved group identity and startup nonce exist before opening a process. `LeaseJournal` public synchronous methods `boolean record(long expectedRevision, LeaseEntry next)`, `Optional<LeaseEntry> get(String id)`, `List<LeaseEntry> listExpired(Instant now,int limit)`. The first durable CAS is 0 to 1. Subsequent revisions increase by one. Under a unique ID lock commit entry and cleanup evidence before returning. Reject stale owners and host epochs. Keep control data outside all job grants. Page expired entries in expiry/ID order, limit 1–256, including overdue active and unfinished cleanup. Retry unchanged revision only after a read. No in-memory production acceptance.

`HostControls` is a trusted public synchronous SPI on the provider I/O executor.

| Member | Required behavior |
| --- | --- |
| `CapabilityReport verify(TargetRef target, Optional<SandboxSpec> spec)` | Probe host controls and validate actual policy. A generic query with empty spec is advisory. Include stable identity and exact constraints. |
| `String reserve(String id, SandboxSpec spec, Instant expiry)` | Reserve host-managed group and lifecycle fence by sandbox ID, durably recoverable by ID even after a lost response. Return its unique group identity. Refuse if policy or reservation cannot be established before launch. |
| `boolean authorize(SandboxSpec spec, WorkspaceLease lease)` | Recheck authority, mapping, grants, expiry, tool and live controls. Any exception denies. |
| `boolean empty(LeaseEntry entry)`, `void terminate(LeaseEntry entry)`, `void revoke(LeaseEntry entry)` | Query membership and launch identity, terminate only matched groups, revoke credentials and release the owned group idempotently. No bare PID signal. Missing identity is uncertainty. |
| `void quarantine(LeaseEntry entry, String reason)` | Isolate the reservation and keep it unavailable across restarts. Record externally if the primary journal is full. |

Public `Reaper(LeaseJournal journal, HostControls controls, Clock clock, Executor io)` offers `CompletionStage<CleanupReceipt> reconcile(String id)` and `CompletionStage<List<CleanupReceipt>> sweep(int limit)`. Heartbeat every min(TTL/3, 5 s) with millisecond floor of one, never extend the absolute deadline. Two missed beats trigger an ownership recheck, not an automatic kill. Transfer by revision CAS after old owner fencing. Recover due entries on startup and every 5 s. Unknown group, partial record or unavailable authority goes to quarantine. Confirmed ownership permits stop, empty check, revoke, receipt CAS and release. Later evidence appends a new receipt revision and preserves the old one.

### Lifecycle and ownership

Serialized transitions per lease. PLANNED is journaled before reserve, CREATED before returning the lease, READY after policy preparation, ACTIVE after process confirmation. Record a creation fingerprint and launch intent before spawn. While intent is unresolved no second launch can begin. Race with stop seals admission and terminates even a late process. ONE_SHOT allows one attempt. A positively verified REUSABLE provider may return to READY only after the preceding process and its resources are fully closed, with unchanged policy, authority and workspace. Otherwise move through STOPPING and STOPPED. A stopped lease cannot restart. Any partial creation follows the same compensation path. Duplicate start in READY, stop and destroy are idempotent, concurrent terminal calls join the same result. Invalid transitions use `INVALID_STATE`. At TTL seal launches immediately.

`requestStop` initiates EOF or a verified cooperative signal. Grace is 0–30 s, default host policy 2 s, capped by remaining budget. `forceStop` requests backend termination. Neither stage proves exit. The consumer owns immediate parallel drain of the two distinct borrowed streams, one writer and eventual close. No concurrent capture. Observe exit separately, then drain to EOF or report drain failure. `closeAsync` closes process resources only. `stop` verifies the entire group empty. `destroy` waits for stop, process cleanup, revocation and durable evidence. Only then transition DESTROYED and return CLEAN. Uncertain termination, identity mismatch, lost proof, failed cleanup, a timeout or unconfirmed revocation returns CLEANUP_PENDING, seals the resource and keeps STOPPING or STOPPED for reconciliation. A caller freezes exports after proof of emptiness, before releasing the workspace. The sandbox never deletes an injected lease. Provider close seals admission, compensates in-flight operations, awaits leases and closes only owned clients. `close()` blocks only on an administrative thread. Cancelling a stage observer never performs lifecycle operations.

## sandbox-mxc

Public adapter factory `io.github.izuloom.korda.sandbox.mxc.MxcSandboxes.open(LocalWorkspaceResolver resolver, CallContext authority, LeaseJournal journal, HostControls controls, LaunchRegistry registry, Clock utc, LongSupplier tickerNanos, Executor io) → SandboxProvider`. CallContext is the workspace type. `LaunchRegistry` has `LaunchBinding bind(SandboxSpec spec, Launch launch, RootPin pin)`. Public `LaunchBinding(String commandLine, Path cwd, List<Path> readOnly, List<Path> writable, List<Path> denied, Map<String,String> environment, String proofDigest)` is local and sensitive, overrides diagnostic rendering. `bind` is a trusted host function, never supplied over the wire. Reject missing proof of a lossless and approved mapping. The adapter imports public `sandbox`, `workspace` and `io.github.izuloom.korda:mxc:0.2.0`. Keep MXC implementation-scoped. No Dev package, FFM types, platform classifier or fallback engine.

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
