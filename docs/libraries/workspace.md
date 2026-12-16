# Workspace leases and content references

## workspace

Revision 1, candidate. Package `io.github.izuloom.korda.workspace`. JDK only. Public value types are suitable for adapters. The target service and local resolver run exclusively on the owner. A caller in another filesystem can describe an authorized logical reference but can never use a returned string as permission. No sandbox, process, database or serialization dependency.

### Public surface

Each declaration denotes a separate public top-level type. Interface members are public. Records validate in their canonical constructors, including on decode. Reject nulls with `NullPointerException` and invalid shape or ranges with `IllegalArgumentException` before I/O. Preserve iteration order of copied lists, copy sets and maps defensively, reject null elements, redact subject, tokens, roots and context in diagnostics. No ambient authority in DTOs.

```java
record TargetRef(String deviceId, String applicationId, String instanceId) {}
record WorkspaceRef(TargetRef target, String workspaceId, long generation) {}
enum Area { WORKSPACE, HOME, TEMP, CACHE, LOGS, ARTIFACTS }
record FileRef(WorkspaceRef workspace, Area area, List<String> segments) {}
record BlobRef(String algorithm, String digest, long length) {}
record LeaseId(String value) {}
enum Access { READ, WRITE, EXECUTE, EXPORT }
record Grant(FileRef subtree, Set<Access> rights) {}
record CallContext(String subject, Set<String> scopes, String traceId,
                   String requestId, Instant deadline, String idempotencyKey) {}
record WorkspaceRequest(WorkspaceRef ref, List<Grant> grants, Duration ttl,
                        long quotaBytes, String policyDigest) {}
record WorkspaceLease(LeaseId id, WorkspaceRef ref, String mappingDigest, Instant expiresAt) {}
record WorkspaceView(WorkspaceRef ref, List<Grant> grants, Instant expiresAt, String mappingDigest) {}
enum ReleaseMode { DISCARD, QUARANTINE }
enum ReleaseResult { RELEASED, CLEANUP_PENDING }
interface Workspaces {
    CompletionStage<WorkspaceLease> acquire(WorkspaceRequest request, CallContext ctx);
    CompletionStage<WorkspaceView> describe(WorkspaceRef ref, CallContext ctx);
    CompletionStage<WorkspaceLease> renew(LeaseId id, Duration ttl, CallContext ctx);
    CompletionStage<ReleaseResult> release(LeaseId id, ReleaseMode mode);
}
interface WorkspaceHost extends AutoCloseable {
    Workspaces sessions(CallContext authority);
    LocalWorkspaceResolver resolver();
    CompletionStage<Void> recover();
    void close();
}
interface LocalWorkspaceResolver {
    CompletionStage<RootPin> pin(WorkspaceLease lease, CallContext ctx);
}
interface RootPin extends AutoCloseable {
    Path directory(FileRef dir, Access access);
    SeekableByteChannel read(FileRef file, Access access);
    SeekableByteChannel create(FileRef file);
    void close();
}
```

`WorkspaceException extends RuntimeException` exposes `String code()` and `String traceId()` only beyond standard exception members, package-private construction. Public static `WorkspaceException.of(String code, String traceId)` creates a safe exception for independent implementations. Accept only codes listed under failures and valid trace IDs. Use the code as the message, no raw cause, path or remote details. Entry factory `LocalWorkspaces.open(Path privateBase, TargetRef target, HostGuard guard, Clock utc, LongSupplier tickerNanos, Executor io) → WorkspaceHost` opens for one exclusive owner, synchronously on an administrative thread. `WorkspaceHost extends AutoCloseable` with `void close()`. Host owns base, guard, clocks and executor. The service retains an exclusive file lock for its lifetime and owns only the generated files, open handles and leases. Reject shared/network stores unless their lock, durability and identity semantics have separately been qualified.

`HostGuard` is a host-supplied public interface with synchronous methods on the bounded I/O executor. `boolean permits(CallContext authority, CallContext call, WorkspaceRef ref, List<Grant> grants)` revalidates live policy. `String identity(Path path)` returns a stable filesystem + object ID, never a path, or fails closed. `boolean safe(Path root, Path item, Access access)` verifies the target-specific constraints below. `boolean quiescent(WorkspaceRef ref)` attests that the host holds the exclusive mutation fence until releasing the pin or completing cleanup. `void persist(Path directory)` durably commits directory metadata on that filesystem. No permissive default. The host must hold the corresponding external lifecycle lock for the fence interval. Refuse deployment if another writer can bypass the lock. RootPin calls are blocking target-worker calls, unavailable to job code. Always close channels then the pin. Closing a pin closes its channels idempotently. Further operations throw `IllegalStateException`. Closing the host seals issuance, closes its pins, marks active leases for reconciliation and releases its lock only after outstanding I/O returns. It never recursively deletes a caller's base on close.

### Format and namespace

* Device, application, instance, workspace, request and trace IDs are 1–128 ASCII letters, digits, `_` or `-`. Subject and idempotency key are opaque nonempty UTF-8 up to 256 bytes without controls. Only the trusted host builds contexts, and calls must be attenuations of their session authority. Generation is a positive signed long. Never wrap or reuse. A lease ID is 32 bytes from `SecureRandom` rendered as 64 lowercase hex characters, generated at runtime. It is a lookup key, insufficient by itself for authorization. `BlobRef` requires `sha256`, 64 lowercase hex digits and length 0 through `Long.MAX_VALUE`. Digest raw bytes including line endings. An empty blob still has a digest. Digests in policies and mappings are bare lowercase SHA-256 hex.
* Each segment is one already decoded NFC Unicode scalar sequence, 1–255 UTF-8 bytes, at most 64 components and 4096 UTF-8 bytes including intervening slashes. Empty list is the area directory, invalid for a file operation. Reject malformed UTF-8, unpaired surrogates, controls, `.`, `..`, trailing space or dot, percent, `/ \ : * ? " < > |` and Windows reserved stems before the first dot after trimming trailing spaces, case insensitive, including CON, PRN, AUX, NUL, CONIN$, CONOUT$, COM/LPT with 1–9 or superscript ¹²³. No second URL decode. Enforce stricter host limits. Compare logical names exactly. Detect filesystem aliases, case and normalization collisions on the target using actual directory entries and identity checks. Fail on ambiguity, never silently choose a spelling.
* Authorization is an exact workspace and generation match plus a segment-prefix match in one area. Most specific grant wins, no inherited rights beyond that grant. Duplicate subtrees, empty rights, empty policy, grants on other workspaces and EXPORT outside ARTIFACTS are invalid. At most 256 grants. EXPORT also requires READ. Directory selection requires the requested right. Creation requires WRITE and always uses create-new. The host may further restrict any right. Recheck before every pin, channel acquisition, launch and export. A remote display hint never enters resolution.

### Lease protocol

1. `open` verifies private ownership, immutable ancestor chain, no symlinks, reparse points or cross-device mounts, owner-only control ACL and functioning lock and persistence. Never adopt arbitrary existing data. Use `privateBase/control` for durable state, `privateBase/jobs/<slot>/<generation>` for fresh job roots. Slot is SHA-256 of the framed target and workspace ID. Map areas in declaration order to `work/home/tmp/cache/logs/artifacts` as **six siblings**. Create individually without following links under prevalidated parents. Keep identity and permissions checks on every component including base. Nothing in control is mounted or writable by a child. Leave user originals and durable exports elsewhere. No inherited credentials. Seed cache from a verified read-only snapshot keyed by trust domain, platform, toolchain, lock and policy digests. Writes stay job-private. Promotion requires an external trusted verifier.
2. Format digests and journal rows using big-endian fixed signed 64-bit numbers and length-prefixed UTF-8 strings (32-bit byte length). Encode lists as 32-bit count followed by elements. Flatten records in declaration order, enums by exact name, segment lists as lists, durations as whole milliseconds. Sort grants by unsigned encoded subtree bytes and rights lexically. Hash the request with leading framed `workspace/request/1`. Hash the mapping with framed `workspace/map/1`, the request digest, base and job identities, then the six (area name, relative sibling name, identity) triples in declaration order. Never hash platform-default strings or raw host paths. Same live lease yields the same map. New identities invalidate old approvals.
3. Under a per-slot lock, authorize **before** revealing existence. Bound TTL to 1 second–24 hours at millisecond precision. Require positive quota, deadline in the future and live session. Use UTC for durable deadlines, monotonic time for local waits. Expire at the earlier observed bound, with no grace for a new operation. Renewal starts from now, capped by both authority and call deadline, only on a live ID. Replay by (subject, target, idempotency key, operation) compares request digest and returns the stored result, never extends TTL twice. If no longer valid, return `STALE_WORKSPACE`. Different input for that key returns `IDEMPOTENCY_CONFLICT`. On renewal include id and ttl in the operation digest. Keep tombstones for at least the maximum accepted replay window of 24 hours. Highest issued generation persists permanently.
4. Reserve a strictly newer generation only with no active or pending predecessor. Force PREPARING before any directory creation. Record each created identity, then ACTIVE with the digest before returning. Other requests for a busy slot get `BUSY`. Expired or lower generations get `STALE_WORKSPACE`. Any creation fault records REVOKING and compensates only recorded identities. Identity gaps require quarantine. Persist transitions as per-slot append-only frames (32-bit length, sequence starting at 1, prior frame SHA-256 or 32 zero bytes, transition and complete slot state, SHA-256 of sequence through state), bounded to 1 MiB each. State retains request, lease, subject, replay entries, ordered component identities and high-water mark. Force file data and metadata before visibility, persist containing directories after creation. Reject truncation, gaps, unknown versions, corruption or loss of previously registered slot files. Keep the slot registry outside job roots with the same durable framing, register slot before first reservation. On a full store seal affected slot and leave evidence. Compact under the exclusive lock by forcing a new complete snapshot and atomic replacement with directory persistence. Retain old state until successful replacement.
5. `pin` requires current authority and exclusive quiescence. Refuse concurrent mutators during traversal, launch preparation and export. Bind identity at pin and recheck before use. Never resolve a name by prefix string or normalize-then-open. Walk one component at a time with descriptor-relative no-follow operations where available. For a provider lacking these operations require target-enforced exclusive immutable ancestry for the entire operation including consumption of any returned directory. Use pinned directory paths only inside trusted launch preparation while the lock excludes mutations through backend binding. Release the pin before admitting another preparer. Running jobs have **no live pin API**. During execution, the host separately holds the job lifecycle reservation. Lease expiry requests termination and prevents another generation until the host proves quiescence. `read` permits READ or EXPORT only, verifies a regular single-link file on the expected volume, no device, pipe, junction, mount or alias. `create` reserves bytes before each write, including holes, under the slot lock. Cap cumulative logical high-water size across files, never refund truncation until release. This governs managed I/O only. A job requiring a hard disk limit also needs a verified backend. No arbitrary rename, archive expansion or implicit overwrite in this API.
6. `release` uses the bound session authority even without a second context argument. Persist REVOKING before denying new pins. DISCARD waits for pins and externally verified quiescence, checks identities again, removes only the owned tree leaf-first without traversing links and records RELEASED. QUARANTINE, a mismatched identity, unproved stop, an unexpected mount, an open pin at deadline or a failed delete yields CLEANUP_PENDING. Preserve the slot and require recovery. An authorized repeated release returns the known disposition. Recovery runs before new calls after restart, invalidates old active leases, and retries verified cleanup only. Never kill by PID, reuse ambiguous state, or expose a missing directory as proof of a clean job. A host security review is required to clear an explicit quarantine.

### WS-A deterministic framing fixture

Encode `pc-2`, `worker`, `i-4` and `w-8` as four consecutive framed strings without a domain or count for slot selection. Generation 12. Use two grants with empty segment lists, ARTIFACTS {EXPORT, READ, WRITE} and WORKSPACE {EXECUTE, READ}. For the request use TTL 600000 ms, quota 1048576, policy digest 64 ASCII `1` characters. For the map, use synthetic identities `base1`, `job1` then `id1` through `id6` in area order. Append the six triples directly without a count. All embedded digests are framed lowercase hex strings. Encode durations as 64-bit milliseconds. No outer record lengths.

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Slot | 32 | `8fb1a552a88da6347c5f8747207e00d104c4f2603900e95dcb972962df8e15e4` |
| Request | 319 | `88c27f5546a756bc8ea0d165ce085dbf25c06347ebe46f48462b52827277020b` |
| Mapping | 258 | `a35921c20a119923b44cc5bf6f3f5a20a39eff84ef5d04f8ed921c9c0bb31d93` |

Mechanism verified with Python 3 `struct.pack` formats `>I` for byte lengths and counts, `>q` for numbers and `hashlib.sha256` on Linux x64. These are protocol oracles for independent Java implementations.

### Failures, compatibility and evidence

Failure stages use `WorkspaceException` with `ACCESS_DENIED`, `STALE_WORKSPACE`, `IDEMPOTENCY_CONFLICT`, `BUSY`, `DEADLINE_EXCEEDED`, `UNSAFE_PATH`, `LIMIT_EXCEEDED`, `STORE_UNAVAILABLE` or `CLOSED`. Blocking pin methods raise the same exceptions directly. Retry BUSY with bounded jitter and the original key while live. On a lost completion, reconcile the original key. Cancelling a waiter does not release anything. Executor rejection yields BUSY before reservation or a durable compensating transition after it. A policy check exception denies access. Never put paths, credentials or native text in remote exceptions.

Keep generation, framing, area names, rights, case comparisons and resolution semantics stable. New mandatory rights and unknown journal versions fail closed. Migrations require an offline verified backup, complete reader tests and an atomic state replacement. Native Image initializes clocks, randomness, guards and paths at runtime. No reflection, service scanning, Java serialization or platform-specific startup cache.

Source review only. [JDK 25 SecureDirectoryStream](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/file/SecureDirectoryStream.html) defines relative handle operations. [Files](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/file/Files.html) delegates to the provider. Neither guarantees universal target support. [Windows file naming](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file) motivates portable rejection even when a caller runs on Unix. Real target guards, crash behavior, JVM and Native Image remain product gates.
