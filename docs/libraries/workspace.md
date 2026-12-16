# Workspace leases and content references

## workspace

Revision 2, candidate. Package `io.github.izuloom.korda.workspace`. JDK only. Public value types are suitable for adapters. The target service and local resolver run exclusively on the owner. A caller in another filesystem can describe an authorized logical reference but can never use a returned string as permission. No sandbox, process, database or serialization dependency.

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

## Implementation decisions

### One owner per base and one writer per slot

Create an administrative owner and no implicit service process. `LocalWorkspaces.open` validates the base, opens `control/owner.lck` with CREATE, WRITE and NOFOLLOW_LINKS, then calls tryLock once. Retain one dedicated channel. Close it exactly once after all slot actors finish. A null lock or OverlappingFileLockException is BUSY. On failure release all acquired handles in reverse order. Only bootstrap a previously empty host-provisioned private base. An existing nonempty base must have the expected registry and base identity. Missing or altered control data seals the base with STORE_UNAVAILABLE. The control owner must have a different effective security identity or an enforced isolation boundary from the workload.

Use a host lifecycle atom with NEW, RECOVERING, OPEN, CLOSING, CLOSED and SEALED. The first recover caller installs the one recovery future. Rebuild indexes from the committed logs before OPEN. Other callers receive dependent stages. Failed recovery seals the host, fails waiters and requires a new administrative open after repair. A successful second recover observes the original success without invalidating newly acquired leases. A close racing recovery wins against reopening. Mark CLOSING, reject submissions, invalidate and close pins, join outstanding work, release file lock and set CLOSED. Do not run close on a supplied I/O worker.

Under a short host mutex index the stable slot digest to its serial mailbox, lease token to slot, and scoped operation key to (slot, request digest, replay deadline, result). Keep one in-flight future per operation key. Bound to 64 queued operations per slot and 4096 per host. Full mailboxes return BUSY. Serialize each mailbox on the borrowed executor, one operation at a time. Complete user stages after releasing all locks. Reserve keys across slots under the host mutex. Two different workspace IDs using the same scoped operation key conflict, even on separate actors. Never invoke guards under this mutex. A blocking pin method acquires the slot's reentrant I/O lock, rechecks the live token and fence, performs one operation and unlocks. Release enters REVOKING before waiting for the pin count. Wait on a condition that drops the I/O lock and wakes on last pin close, host close or deadline. No mailbox waits for a queued mailbox operation to close a pin.

### Normalization and state transitions

Use UTF-8 decoders configured to REPORT both malformed and unmappable input. Validate scalar sequences before measuring UTF-8 lengths. Require NFC equality using Normalizer, preserve original scalars, use Locale.ROOT only for reserved-stem comparison. Match grants in a trie per area with edges indexed by exact segment. Search root then each segment, replacing the applicable grant whenever a deeper explicit grant exists. A missing right in the deepest grant denies. Sort grants and rights only for canonical bytes. User-supplied list iteration order does not affect digests.

The following is transaction ordering, with every named persistence point a successful complete write and force before the next line.

```text
acquire(request, call)
  validate shape, host target, deadline, live authority and permitted grants
  compute slot, operation key and request digest
  claim replay key or join the authorized same-digest operation
  in slot mailbox recheck authority, deadlines and generation high-water mark
  register slot if new and persist the request bytes
  force PREPARING with the new watermark and lease token
  create and anchor job root, then six area roots in declared order
  after each mkdir persist parent, attest identity and force MAKING with the new prefix
  recompute mapping digest and recheck policy and all recorded identities
  force ACTIVE together with acquire replay entry and effective expiry
  publish indexes, complete all joined observers, then process next mailbox entry
```

A parent creation failure prior to PREPARING records no lease. A subsequent failure consumes the generation. Retain the idempotency reservation until there is a verified disposition. Complete the affected observers exceptionally with the first actionable code. An ambiguous store write seals the slot before releasing its in-flight marker. No other operation may take that key until recovery. An actor checks in this order after validation and authorization, replay conflict, replay of live success, same-or-lower generation STALE_WORKSPACE, unverified predecessor BUSY, new reservation.

On renew compute the digest of framed `workspace/renew/1`, framed lease ID and signed 64-bit TTL milliseconds. Compute effective expiry as min(now+ttl, session deadline, call deadline) with overflow rejected. Set the monotonic bound from the remaining interval at that instant. On success write the updated lease and replay result in one ACTIVE frame. Old value objects remain immutable. A previous expiration on a stale lease snapshot cannot be used to extend authority. Describe returns the intersection of authorized grants and current lease grants. Reject scope expansion. At every call check the earlier of wall expiry and elapsed monotonic allowance using subtraction. No active clock budget survives restart. The host owning the workload supervises its running process and termination on expiry. Workspace itself fences I/O and reuse.

### Durable format and replay

Store the following under `control/`. Components generated by the owner are lowercase ASCII. Never interpolate a raw identifier. All structures use the WS-A framing rules. Times are signed epoch milliseconds, flags 0 or 1, digests mentioned as raw are 32 bytes, all other digests are framed hex. File headers are the four ASCII bytes KWR1 for the registry and KWS1 for slot files followed by framed base identity and target in declaration order. A slot header additionally ends with its raw slot digest. Registry and slot headers are checked against the host and path before reading any frame.

| Object | Field layout, in order |
| --- | --- |
| `registry.log` | Header then one frame per registered slot. Tag 1 with raw slot digest. Reject duplicate registration. Never drop a slot watermark. |
| `requests/<requestDigest>.bin` | Exact WS-A request bytes. Write to a fresh sibling, force data and metadata, verify digest, atomically install and persist directory before any frame references it. Deduplicate only on exact equality. Reject objects above 2 MiB. |
| `slots/<slot>.log` | Header then a complete snapshot per transition. Tags 16 PREPARING, 17 MAKING, 18 ACTIVE, 19 REVOKING, 20 CLEANUP_PENDING, 21 RELEASED. Never rely on enum ordinals. |
| Slot snapshot | Raw request digest, generation high-water mark, framed lease ID, subject, effective expiry, 0/1 explicit quarantine, identity count and framed identities (job then six areas), optional mapping digest with presence flag, signed 64-bit charged bytes, replay count and ordered replay entries. Derive the ref and grants from the verified request. Require matching target, slot and generation. |
| Replay entry | Raw key digest, raw operation digest, retained-until instant, framed lease ID and original expiry. Key hashes framed domain `workspace/key/1`, subject, target, idempotency key and operation `acquire` or `renew`. Sort by unsigned key digest. Never store the caller's credential or raw replay key. An entry referring to a retired generation can yield only conflict or STALE_WORKSPACE. |

A frame is big-endian u32 body-plus-trailer byte count, i64 sequence, raw prior full-frame SHA-256 (32 zeros for sequence 1), u8 tag, payload, raw SHA-256 from sequence through payload. Full-frame hash includes the u32 length and trailer. Bound the length after the prefix to 1 MiB. Store 1–256 bytes per identity, 0–7 identities in a snapshot and at most 4096 live replay entries per slot. At capacity prune only expired receipts beyond the 24 h replay horizon, otherwise return BUSY before mutation. Reject truncated reads, extra fields, noncanonical keys, integer overflow, impossible tag transitions, sequence gaps, invalid prior hashes and a watermark decrease. Force the file after a complete append. Metadata hashes detect accidental changes. Prevent malicious modification through owner isolation and access control.

Register an empty, forced slot file before writing its registry row, then force the registry. A crash can leave a header-only unregistered file. Verify header, owner and complete absence of frames before adopting it as an empty registration. Any other unregistered file or missing registered slot requires administrative review. Load each last verified complete row and reconstruct replay and lease lookup indexes. Any duplicate operation key across slots blocks admission to the base. Preserve a failed file byte-for-byte for controlled review. No automatic truncation of a damaged tail.

Compact a slot on reaching 16 MiB under exclusive mailbox ownership. Write an equivalent single snapshot with sequence 1 and reset prior hash to a fresh sibling, force, verify round-trip equality and atomic replace in the same directory, then persist the directory. A first frame with tag other than PREPARING is a snapshot checkpoint, validate its required identities and watermark directly. Do not compact the registry. Do not garbage collect request objects online. A separate offline maintenance pass may remove only unreferenced, digest-verified request objects after a verified backup. Reject unknown format headers at open. To migrate, close the owner, copy control and referenced bytes to a fresh protected base, verify every frame and preserve high-water marks and replay deadlines, perform a complete offline conversion on a copy, then select one base at startup. No dual writers. Rollback is safe only before any higher generation has been issued on the new store. Otherwise forward-convert the latest state.

### Target filesystem and crash boundaries

Build the top-level `jobs/<slot>` directory under host control before PREPARING. Under the mutation fence, allocate the generation and area directories individually with private owner-only permissions. Track each identity and persist each new entry's parent. For pinned reads, use directory-relative opens at each hop and NOFOLLOW_LINKS on the leaf. Validate real filesystem entry spelling against the requested scalar sequence and identity. For WRITE, use CREATE_NEW and exclusive ownership. If the platform lacks a secure relative operation, require an external fence that excludes every non-owner writer for the entire operation and revalidate the full chain immediately before and after. If that condition is absent, reject before touching the target. `directory` returns an absolute path valid only under its pin through launch binding. An open path string cannot carry the descriptor guarantee.

| Host adapter obligation | Concrete evidence for HostGuard |
| --- | --- |
| Linux x64 | Check device, inode, mount identity and link count under the fence. Require a regular leaf with one hard link. Compare mount IDs even where a bind mount reports the same device. Prefer SecureDirectoryStream and verify directory persistence on the actual filesystem. |
| macOS arm64 | Check volume and file identity, link count, ownership and actual directory entries. Do not equate canonically equivalent spelling or case-insensitive aliases without a unique proven target. Verify directory and file persistence through the provisioned host adapter, explicitly recording the durability level. |
| Windows x64 | Check opened-handle volume and file ID, link count and reparse attributes for every ancestor. Require a private DACL, reject junctions, alternate stream syntax and ambiguous short names. Require attested owner exclusivity when secure directory-relative NIO is unavailable. A successful file flush alone is insufficient evidence of directory persistence. |

For each managed write, with the pin and slot locked, compute end=position+remaining using checked addition. Charge max(0,end−previousLogicalHighWater) before I/O. If charge exceeds quota minus charged bytes, fail LIMIT_EXCEEDED with unchanged position and bytes. A partial or failed write retains its full reservation until release, including any hole. Track reservations per opened file identity until final pin close. Reopening an existing file for writing is forbidden. Persist the cumulative charge before the next externally visible lease transition. Recovery never resumes a live lease, so losing a noncommitted quota counter cannot grant another write. Untrusted job writes require independent OS controls.

Revoke admission and force REVOKING before cleanup. Confirm no pin and positive host quiescence. Walk leaf-first using validated identities. Reject crossed mounts, replaced roots, uncertain descendants and unverified links. The host never recursively deletes a tree identified only by name. Force parent after each owned root deletion. Force RELEASED only when the deletion sequence, host proof and absence checks agree. A crash following mkdir before identity registration, an unexplained missing owned root during cleanup or a lost deletion response is ambiguous. Record CLEANUP_PENDING and do not reclaim a successor slot. An explicit quarantine stays pending until audited offline repair. On restart a PREPARING or MAKING prefix permits cleanup only when all observed created roots match the complete recorded prefix and all unrecorded expected roots are absent. A live ACTIVE row is revoked, never restored. A terminal RELEASED row retains the watermark and replay tombstones.

### Reproduced mechanisms and source limits

On Linux x64, ext4, JVM `25.0.5.1+2-jvmci-25.6-b29`, a disposable non-product probe opened a SecureDirectoryStream on a directory containing `ABC`, atomically renamed the directory and recreated the original path containing `XYZ`. Reading relative to the original descriptor returned `ABC`. A normal reopen returned `XYZ`. Directory FileChannel.force(true) returned successfully and a repeated overlapping tryLock in the same VM threw OverlappingFileLockException. This demonstrates descriptor identity and API behavior on that host. It does not establish power-loss durability or a target guard implementation.

Use [FileChannel](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/channels/FileChannel.html), [FileLock](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/channels/FileLock.html), [Linux fsync](https://man7.org/linux/man-pages/man2/fsync.2.html), [Apple filesystem synchronization](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fsync.2.html) and [Windows FlushFileBuffers](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-flushfilebuffers) for their separate storage guarantees. A host incapable of the persistence contract must refuse this durable owner profile.
