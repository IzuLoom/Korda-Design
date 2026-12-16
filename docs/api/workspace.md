# workspace public Java declarations

Candidate API revision 1. Java 25, compiled with JDK 27. Each Java fence is one source unit for an isolated declaration check. Throwing bodies only make signatures compilable. They describe no runtime path. Implement only the public surface specified here and the corresponding behavior in the design contract.

The Workspace contract's Format and namespace and Lease protocol sections are normative. Every parameter and record component including collection entries is non-null. Null throws NullPointerException, malformed values IllegalArgumentException before I/O. Copy collections on entry, expose immutable views. Require 1–128 ASCII letters, digits, underscore or hyphen for IDs except LeaseId. Scope tokens are 1–256 UTF-8 bytes without controls, maximum 256 tokens. Require whole UTC milliseconds on durable timestamps. No default TTL, quota or permissions.

Use one bounded I/O executor for worker calls. Return thread-safe stages, never block the caller of an asynchronous method and never translate observer cancellation into release. Operational errors are WorkspaceException directly or via stage failure. Before successful recovery reject sessions and resolver with IllegalStateException. After closing, reject work with CLOSED. Serialize per slot and isolate unrelated slots. No global default host.

For each type, the text immediately below its heading is the Javadoc obligation and maps the named members and compiler-generated record or enum members to the indicated acceptance scenarios. A public record declares its public canonical constructor with exactly the component list, a public zero-argument accessor of the declared type for each component, and value equality, hash and string rendering. Compare binary components by contents. Render records as the simple type name plus `[redacted]`. Use normal enum `values()` and `valueOf(String)`. Persist exact names, never ordinals. No additional overloads, setters, builders or checked exceptions. Utility constructors are private.

## TargetRef

WS-A, WS-C. Identify one concrete device, application and instance. Validate each identifier independently. A reconnect cannot change this tuple.

```java
package io.github.izuloom.korda.workspace;

public record TargetRef(String deviceId, String applicationId, String instanceId) {}
```

## WorkspaceRef

WS-A, WS-C. Bind one target and workspace ID to a strictly positive generation. A different generation names a different workspace even if display paths match.

```java
package io.github.izuloom.korda.workspace;

public record WorkspaceRef(TargetRef target, String workspaceId, long generation) {}
```

## Area

WS-A, WS-E. The declaration order fixes the six mapping triples in the lease protocol. No aliasing between areas.

```java
package io.github.izuloom.korda.workspace;

public enum Area { WORKSPACE, HOME, TEMP, CACHE, LOGS, ARTIFACTS }
```

## FileRef

WS-A, WS-B, WS-E. A validated NFC segment list addresses one area. Empty means the directory itself. Never parse a display path or infer a grant. Reject any segment excluded by Format and namespace.

```java
package io.github.izuloom.korda.workspace;

import java.util.List;

public record FileRef(WorkspaceRef workspace, Area area, List<String> segments) {}
```

## BlobRef

WS-A. Address immutable bytes by algorithm `sha256`, lowercase digest and nonnegative byte length. Hash the original bytes before any decoding.

```java
package io.github.izuloom.korda.workspace;

public record BlobRef(String algorithm, String digest, long length) {}
```

## LeaseId

WS-C. An opaque lookup token, exactly 64 lowercase hex digits. Fresh randomness comes from the target at acquisition. Possession grants no rights.

```java
package io.github.izuloom.korda.workspace;

public record LeaseId(String value) {}
```

## Access

WS-B, WS-E. The only subtree rights. EXPORT is additional to READ. EXECUTE does not imply WRITE.

```java
package io.github.izuloom.korda.workspace;

public enum Access { READ, WRITE, EXECUTE, EXPORT }
```

## Grant

WS-B. Select by longest exact segment prefix in one area of the same workspace. Reject empty rights and export outside ARTIFACTS or without READ.

```java
package io.github.izuloom.korda.workspace;

import java.util.Set;

public record Grant(FileRef subtree, Set<Access> rights) {}
```

## CallContext

WS-B, WS-C. Trusted subject, bounded opaque scopes, correlation IDs, earliest UTC deadline and immutable replay key. An empty scope set confers no rights. These values are references and cannot themselves prove authority.

```java
package io.github.izuloom.korda.workspace;

import java.time.Instant;
import java.util.Set;

public record CallContext(String subject, Set<String> scopes, String traceId,
                   String requestId, Instant deadline, String idempotencyKey) {}
```

## WorkspaceRequest

WS-A through WS-D. Require 1–256 distinct grants, one positive quota, whole milliseconds in [1000,86400000] for TTL and an explicit policy digest. All subtrees share ref. No implicit home, cache or executable permissions.

```java
package io.github.izuloom.korda.workspace;

import java.time.Duration;
import java.util.List;

public record WorkspaceRequest(WorkspaceRef ref, List<Grant> grants, Duration ttl,
                        long quotaBytes, String policyDigest) {}
```

## WorkspaceLease

WS-A, WS-C. Snapshot the lease token, identity, approved mapping and effective UTC deadline. Renew yields a new value. Never update previously returned values.

```java
package io.github.izuloom.korda.workspace;

import java.time.Instant;

public record WorkspaceLease(LeaseId id, WorkspaceRef ref, String mappingDigest, Instant expiresAt) {}
```

## WorkspaceView

WS-A, WS-B. Report the authorized subset of effective grants and expiry with the current map fingerprint. Do not return a lease token or real paths.

```java
package io.github.izuloom.korda.workspace;

import java.time.Instant;
import java.util.List;

public record WorkspaceView(WorkspaceRef ref, List<Grant> grants, Instant expiresAt, String mappingDigest) {}
```

## ReleaseMode

WS-F. DISCARD requests removal after proof. QUARANTINE explicitly denies reuse and needs administrator clearance.

```java
package io.github.izuloom.korda.workspace;

public enum ReleaseMode { DISCARD, QUARANTINE }
```

## ReleaseResult

WS-D, WS-F. RELEASED requires identity-checked deletion and a durable terminal entry. Any open ownership question yields CLEANUP_PENDING.

```java
package io.github.izuloom.korda.workspace;

public enum ReleaseResult { RELEASED, CLEANUP_PENDING }
```

## Workspaces

`acquire` (WS-A/C/D) authorizes, reserves and journals before returning a lease. `describe` (WS-B/C) projects the current authorized mapping. `renew` (WS-C) updates the current active lease only, once per key, capped by authority. `release` (WS-D/F) uses the session's authority and joins previous disposition on retry. A new generation waits for confirmed cleanup.

```java
package io.github.izuloom.korda.workspace;

import java.time.Duration;
import java.util.concurrent.CompletionStage;

public interface Workspaces {
    public CompletionStage<WorkspaceLease> acquire(WorkspaceRequest request, CallContext ctx);
    public CompletionStage<WorkspaceView> describe(WorkspaceRef ref, CallContext ctx);
    public CompletionStage<WorkspaceLease> renew(LeaseId id, Duration ttl, CallContext ctx);
    public CompletionStage<ReleaseResult> release(LeaseId id, ReleaseMode mode);
}
```

## WorkspaceHost

`sessions` (WS-B/C) creates an authority-bound thread-safe facade after recovery. `resolver` (WS-E) lends the local resolver while the host is open. `recover` (WS-D/F) serializes startup recovery and seals unresolved slots. Concurrent callers share the first result. Repeated calls after success are no-ops. `close` (WS-D/F) is idempotent, seals issuance and waits on the management thread for I/O and pin release before unlocking.

```java
package io.github.izuloom.korda.workspace;

import java.util.concurrent.CompletionStage;

public interface WorkspaceHost extends AutoCloseable {
    public Workspaces sessions(CallContext authority);
    public LocalWorkspaceResolver resolver();
    public CompletionStage<Void> recover();
    public void close();
}
```

## LocalWorkspaceResolver

`pin` (WS-C/E) validates the live lease, scope, exclusive mutation fence and identities at the target before returning an owned pin. Reject stale mappings, concurrent writers and lost authority.

```java
package io.github.izuloom.korda.workspace;

import java.util.concurrent.CompletionStage;

public interface LocalWorkspaceResolver {
    public CompletionStage<RootPin> pin(WorkspaceLease lease, CallContext ctx);
}
```

## RootPin

`directory` (WS-B/E) returns an existing directory with the requested right while pinned. `read` (WS-E) accepts READ or EXPORT, returns an owned read-only channel at offset zero. `create` (WS-F) returns an owned write-only channel at offset zero for a fresh regular file with existing parent, and reserves high-water bytes before writes. `close` (WS-F) closes remaining channels, invalidates paths and releases the fence exactly once. Serialize all pin operations. After close operations throw IllegalStateException. Standard channel I/O errors remain IOException, including closed channels. Policy and quota faults remain typed workspace errors.

```java
package io.github.izuloom.korda.workspace;

import java.nio.channels.SeekableByteChannel;
import java.nio.file.Path;

public interface RootPin extends AutoCloseable {
    public Path directory(FileRef dir, Access access);
    public SeekableByteChannel read(FileRef file, Access access);
    public SeekableByteChannel create(FileRef file);
    public void close();
}
```

## HostGuard

`permits` (WS-B/C) compares session and current authority on every access. `identity` (WS-A/E) yields a stable filesystem plus object identity. `safe` (WS-E) validates each target component and action. `quiescent` (WS-C/F) confirms the external fence is held through use. `persist` (WS-D) forces directory metadata before recording success. Worker calls are synchronous. An exception during policy evaluation denies, missing filesystem proof is UNSAFE_PATH and failed persistence is STORE_UNAVAILABLE.

```java
package io.github.izuloom.korda.workspace;

import java.nio.file.Path;
import java.util.List;

public interface HostGuard {
    public boolean permits(CallContext authority, CallContext call, WorkspaceRef ref, List<Grant> grants);
    public String identity(Path path);
    public boolean safe(Path root, Path item, Access access);
    public boolean quiescent(WorkspaceRef ref);
    public void persist(Path directory);
}
```

## WorkspaceException

WS-A, WS-B, WS-D, WS-F. `of` accepts only the nine failure codes in the contract and a valid trace ID. `code` returns the stable message code. `traceId` returns only the validated correlation identifier. Never attach a raw path, caller payload or diagnostic cause.

```java
package io.github.izuloom.korda.workspace;

public final class WorkspaceException extends RuntimeException {
    WorkspaceException(String code, String traceId) { throw new UnsupportedOperationException(); }
    public static WorkspaceException of(String code, String traceId) { throw new UnsupportedOperationException(); }
    public String code() { throw new UnsupportedOperationException(); }
    public String traceId() { throw new UnsupportedOperationException(); }
}
```

## LocalWorkspaces

`open` (WS-C/D/E) must lock one private absolute base, reject missing host controls and return an unstarted host. Require explicit recover before session use. Fail opening on a nonexclusive lock or an unverified provider. Caller retains ownership of injected dependencies.

```java
package io.github.izuloom.korda.workspace;

import java.nio.file.Path;
import java.time.Clock;
import java.util.concurrent.Executor;
import java.util.function.LongSupplier;

public final class LocalWorkspaces {
    private LocalWorkspaces() { throw new UnsupportedOperationException(); }
    public static WorkspaceHost open(Path privateBase, TargetRef target, HostGuard guard,
                                      Clock utc, LongSupplier tickerNanos, Executor io) { throw new UnsupportedOperationException(); }
}
```
