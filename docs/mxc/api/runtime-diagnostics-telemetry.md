# Runtime, diagnostics, cleanup and telemetry

[API index and common rules](types-and-members.md) | [Exact catalog](public-api.json)

This member reference specifies the prospective Java API. Platform-dependent diagnostics describe the selected runtime and the applicable acceptance profile. Every declaration inherits its catalog semantic policy and exact per-symbol Javadoc. Records explicitly override value methods where defensive copies, array content equality or redaction require it.


### io.github.izuloom.korda.mxc.ErrorCode

```java
public enum ErrorCode
```

Stable native and Java-layer failure categories; workload nonzero exit and observer TimeoutException are separate.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final ErrorCode MALFORMED_REQUEST` | Native status 1. |
| `public static final ErrorCode UNSUPPORTED_CONTAINMENT` | Native status 2; requested backend has no usable SDK route. |
| `public static final ErrorCode UNSUPPORTED_PHASE` | Native status 3; notably Bubblewrap/LXC generic lifecycle. |
| `public static final ErrorCode BACKEND_UNAVAILABLE` | Native status 4. |
| `public static final ErrorCode MALFORMED_ID` | Native status 5. |
| `public static final ErrorCode STALE_ID` | Native status 6. |
| `public static final ErrorCode NOT_PROVISIONED` | Native status 7. |
| `public static final ErrorCode NOT_STARTED` | Native status 8. |
| `public static final ErrorCode ALREADY_STARTED` | Native status 9. |
| `public static final ErrorCode ALREADY_STOPPED` | Native status 10. |
| `public static final ErrorCode POLICY_VALIDATION` | Native status 11. |
| `public static final ErrorCode BACKEND_ERROR` | Native status 12. |
| `public static final ErrorCode NATIVE_NULL_ARGUMENT` | Native status 100; an adapter defect for valid Java inputs. |
| `public static final ErrorCode NATIVE_INVALID_UTF8` | Native status 101; an adapter defect for validated Java strings. |
| `public static final ErrorCode NATIVE_PANIC` | Native status 102. |
| `public static final ErrorCode CONSENT_PERSISTENCE` | Native status 103. |
| `public static final ErrorCode UNSUPPORTED_PLATFORM` | The selected runtime/operation is outside Linux support. |
| `public static final ErrorCode NATIVE_ACCESS_DENIED` | The calling Java module lacks native-access permission. |
| `public static final ErrorCode RUNTIME_NOT_FOUND` | No compatible verified runtime resource or override exists. |
| `public static final ErrorCode RUNTIME_MISMATCH` | ABI/version/runtimeId/checksum/ELF/dependency identity disagrees. |
| `public static final ErrorCode RESOURCE_LIMIT` | The bounded process/queue/allocation budget cannot admit this work. |
| `public static final ErrorCode CLOSED` | A client/process is closing or closed and rejects new work. |
| `public static final ErrorCode CANCELLED` | An owned or observer operation was cancelled according to its contract. |
| `public static final ErrorCode CAPTURE_LIMIT` | FAIL capture limit was exceeded; partial output is available. |
| `public static final ErrorCode DRAIN_TIMEOUT` | Post-exit output draining did not finish; partial output is available. |
| `public static final ErrorCode CLEANUP_TIMEOUT` | Synchronous close exhausted its observation budget; cleanup remains observable. |
| `public static final ErrorCode IO_ERROR` | A Java/native descriptor IO failure occurred. |
| `public static final ErrorCode INTERNAL_ERROR` | A violated private invariant or unknown native status failed closed. |
| `public static ErrorCode[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static ErrorCode valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |

### io.github.izuloom.korda.mxc.NativeErrorDetail

```java
public record NativeErrorDetail(int status, Optional<String> message, Optional<String> operation, Optional<String> nativeCode, Optional<String> remediation)
```

All C ABI diagnostic fields; there is deliberately no fabricated Rust details field.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public NativeErrorDetail(int status, Optional<String> message, Optional<String> operation, Optional<String> nativeCode, Optional<String> remediation)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public int status()` | Exact nonzero C ABI status. Returns the immutable component without native access. |
| `public Optional<String> message()` | Copied native message, preserving absent versus empty. Returns the immutable component without native access. |
| `public Optional<String> operation()` | Copied native operation, preserving absent versus empty. Returns the immutable component without native access. |
| `public Optional<String> nativeCode()` | Copied native status text, preserving absent versus empty. Returns the immutable component without native access. |
| `public Optional<String> remediation()` | Copied native remediation, preserving absent versus empty. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.CleanupFailure

```java
public record CleanupFailure(ErrorCode code, String message, Optional<NativeErrorDetail> nativeDetail)
```

One cleanup failure; successful native deallocation and backend cleanup warnings remain distinguishable.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public CleanupFailure(ErrorCode code, String message, Optional<NativeErrorDetail> nativeDetail)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public ErrorCode code()` | Stable cleanup failure category. Returns the immutable component without native access. |
| `public String message()` | Sanitized SDK explanation without request/environment content. Returns the immutable component without native access. |
| `public Optional<NativeErrorDetail> nativeDetail()` | Explicit copied native context, if available. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.CleanupReport

```java
public record CleanupReport(boolean nativeResourcesReleased, List<CleanupFailure> failures)
```

A resource cleanup observation. A pending cleanup stage is never completed merely because close timed out.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public CleanupReport(boolean nativeResourcesReleased, List<CleanupFailure> failures)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public boolean nativeResourcesReleased()` | True only when the operations owned by this report have no active native calls, sandbox/stream handles, transferred descriptors or borrowed native storage, including query leases. The deliberately process-wide verified library and loader-cohort caches are excluded. This does not promise removal of every backend host artifact. Returns the immutable component without native access. |
| `public List<CleanupFailure> failures()` | Immutable ordered cleanup failures or warnings requiring attention; this may be nonempty even when nativeResourcesReleased is true. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public boolean succeeded()` | Returns true exactly when nativeResourcesReleased is true and failures is empty. |

### io.github.izuloom.korda.mxc.ExecutionMetadata

```java
public record ExecutionMetadata(Optional<CaptureDenialsResult> captureDenials, Optional<CaptureDenialsError> captureDenialsError, Map<String, JsonValue> extensions)
```

Complete output metadata with typed known fields and explicit forward-compatible extensions; no security input uses this escape hatch.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public ExecutionMetadata(Optional<CaptureDenialsResult> captureDenials, Optional<CaptureDenialsError> captureDenialsError, Map<String, JsonValue> extensions)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public Optional<CaptureDenialsResult> captureDenials()` | Typed known denial-capture output; normally absent in this Linux baseline. Returns the immutable component without native access. |
| `public Optional<CaptureDenialsError> captureDenialsError()` | Typed known finalization failure; normally absent in this Linux baseline. Returns the immutable component without native access. |
| `public Map<String, JsonValue> extensions()` | Unknown output fields retained exactly as immutable JSON values; known-field collisions are rejected. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.CaptureDenialsResult

```java
public record CaptureDenialsResult(Path outputPath, int exitCode, BigInteger totalDenials, boolean deniedResourcesTruncated, Optional<Path> etlPath)
```

Readable cross-platform output metadata; retaining this shape does not claim Linux denial-capture support.

**Validation:** totalDenials must fit unsigned 64-bit. Preserve path text; ownership of an upstream-retained trace remains the caller's.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public CaptureDenialsResult(Path outputPath, int exitCode, BigInteger totalDenials, boolean deniedResourcesTruncated, Optional<Path> etlPath)` | Creates an immutable value. totalDenials must fit unsigned 64-bit. Preserve path text; ownership of an upstream-retained trace remains the caller's. |
| `public Path outputPath()` | Native-reported denials report path; the SDK neither reads nor deletes it implicitly. Returns the immutable component without native access. |
| `public int exitCode()` | Native workload exit code. Returns the immutable component without native access. |
| `public BigInteger totalDenials()` | Unsigned native usize count; exact range 0..18446744073709551615 on the selected LP64 targets. Returns the immutable component without native access. |
| `public boolean deniedResourcesTruncated()` | Native truncation marker. Returns the immutable component without native access. |
| `public Optional<Path> etlPath()` | Retained trace path, absent when not reported. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static final String TYPE` | Exact native output discriminator captureDenials; not an executable feature promise. |
| `public String type()` | Returns the fixed TYPE discriminator captureDenials without storing a mutable/redundant discriminator component. |

### io.github.izuloom.korda.mxc.CaptureDenialsError

```java
public record CaptureDenialsError(String message, Path etlPath)
```

Typed known denial-capture failure metadata, retained for complete output decoding.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public CaptureDenialsError(String message, Path etlPath)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public String message()` | Copied finalization explanation; inspect explicitly because it may contain sensitive paths. Returns the immutable component without native access. |
| `public Path etlPath()` | Retained trace file path; no automatic deletion is performed. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.MxcException

```java
public class MxcException extends RuntimeException
```

Unchecked SDK failure with a stable code, optional copied native detail and optional partial result; ordinary nonzero process exit is never translated to this type.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public MxcException(ErrorCode code, String message, Optional<NativeErrorDetail> nativeDetail, Optional<ExecutionResult> partialResult, Optional<Throwable> cause)` | Constructs a detached SDK exception; raw native messages are not interpolated into the default message. |
| `public ErrorCode code()` | Returns the stable SDK category. |
| `public Optional<NativeErrorDetail> nativeDetail()` | Returns explicitly inspectable copied C ABI detail. |
| `public Optional<ExecutionResult> partialResult()` | Returns retained partial capture when failure occurred after output began. |

### io.github.izuloom.korda.mxc.MxcCleanupException

```java
public final class MxcCleanupException extends MxcException
```

Synchronous cleanup timeout/failure with continued access to actual asynchronous cleanup completion.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public MxcCleanupException(String message, CompletionStage<CleanupReport> cleanup, Optional<NativeErrorDetail> nativeDetail)` | Constructs a CLEANUP_TIMEOUT exception without freeing still-live resources. |
| `public MxcCleanupException(ErrorCode code, String message, CompletionStage<CleanupReport> cleanup, Optional<NativeErrorDetail> nativeDetail, Optional<Throwable> cause)` | Constructs a typed cleanup-observation failure without changing native resource lifetime. The supplied cleanup stage remains observable independently. |
| `public CompletionStage<CleanupReport> cleanup()` | Returns the observer-only stage for the same actual cleanup; cancelling a derived future never cancels cleanup. |

### io.github.izuloom.korda.mxc.BackendId

```java
public record BackendId(String wireName)
```

Strongly typed exact backend identifier. Unknown output identifiers remain representable without claiming SDK execution support.

**Validation:** Nonempty well-formed Unicode without NUL; retain unknown names without coercion.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public BackendId(String wireName)` | Creates an immutable value. Nonempty well-formed Unicode without NUL; retain unknown names without coercion. |
| `public String wireName()` | Nonempty exact case-sensitive wire identifier. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static final BackendId BUBBLEWRAP` | Known wire identifier bubblewrap. |
| `public static final BackendId LXC` | Known wire identifier lxc. |
| `public static final BackendId HYPERLIGHT` | Known wire identifier hyperlight. |
| `public static final BackendId PROCESS_CONTAINER` | Known wire identifier processcontainer. |
| `public static final BackendId SEATBELT` | Known wire identifier seatbelt. |
| `public static final BackendId WSLC` | Known wire identifier wslc. |
| `public static final BackendId ISOLATION_SESSION` | Known wire identifier isolation_session. |
| `public static final BackendId WINDOWS_SANDBOX` | Known wire identifier windows_sandbox. |
| `public static final BackendId MICRO_VM` | Known wire identifier microvm. |
| `public static final BackendId W365_AGENTS` | Known wire identifier w365_agents. |
| `public static final BackendId VM` | Known wire identifier vm. |

### io.github.izuloom.korda.mxc.BackendCapability

```java
public record BackendCapability(String wireName)
```

Strongly typed exact native capability name; unknown names survive output decoding.

**Validation:** Nonempty well-formed Unicode without NUL; retain unknown names without coercion.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public BackendCapability(String wireName)` | Creates an immutable value. Nonempty well-formed Unicode without NUL; retain unknown names without coercion. |
| `public String wireName()` | Nonempty exact case-sensitive wire identifier. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static final BackendCapability CAPTURE_DENIALS` | Known wire identifier captureDenials. |
| `public static final BackendCapability FILESYSTEM_DENIED_PATHS` | Known wire identifier filesystemDeniedPaths. |
| `public static final BackendCapability FILESYSTEM_ENUMERATE_PATHS` | Known wire identifier filesystemEnumeratePaths. |
| `public static final BackendCapability INGRESS_HOST_LOOPBACK_ALLOW` | Known wire identifier ingressHostLoopbackAllow. |
| `public static final BackendCapability PROXY_ENFORCEMENT` | Known wire identifier proxyEnforcement. |
| `public static final BackendCapability IDENTITYLESS_LOOPBACK_PROXY` | Known wire identifier identitylessLoopbackProxy. |

### io.github.izuloom.korda.mxc.IsolationTier

```java
public record IsolationTier(String wireName)
```

Strongly typed exact native isolation-tier name; retaining legacy values does not promise a Linux tier ladder.

**Validation:** Nonempty well-formed Unicode without NUL; retain unknown names without coercion.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public IsolationTier(String wireName)` | Creates an immutable value. Nonempty well-formed Unicode without NUL; retain unknown names without coercion. |
| `public String wireName()` | Nonempty exact case-sensitive wire identifier. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static final IsolationTier BASE_CONTAINER` | Known wire identifier base-container. |
| `public static final IsolationTier APPCONTAINER_BFS` | Known wire identifier appcontainer-bfs. |
| `public static final IsolationTier APPCONTAINER_DACL` | Known wire identifier appcontainer-dacl. |

### io.github.izuloom.korda.mxc.AvailableBackend

```java
public record AvailableBackend(BackendId backend, Optional<IsolationTier> tier, List<BackendCapability> capabilities, List<String> warnings)
```

One native host-discovery row. Discovery is advisory and distinct from final launch permission.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public AvailableBackend(BackendId backend, Optional<IsolationTier> tier, List<BackendCapability> capabilities, List<String> warnings)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public BackendId backend()` | Exact host-discovered backend name; Hyperlight may be discoverable but not executable through this SDK. Returns the immutable component without native access. |
| `public Optional<IsolationTier> tier()` | Exact native tier when present. Returns the immutable component without native access. |
| `public List<BackendCapability> capabilities()` | Reported optional capabilities; absence is not evidence of every failure reason. Returns the immutable component without native access. |
| `public List<String> warnings()` | Copied native capability diagnostics. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.ProxyEnforcement

```java
public enum ProxyEnforcement
```

Native Bubblewrap proxy capability result; unknown values reject an incompatible runtime rather than implying support.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final ProxyEnforcement SUPPORTED` | Exact wire value: supported. |
| `public static final ProxyEnforcement UNSUPPORTED` | Exact wire value: unsupported. |
| `public static ProxyEnforcement[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static ProxyEnforcement valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |
| `public String wireName()` | Returns this constant's exact, case-sensitive wire spelling. This value is never inferred from enum.name(). |

### io.github.izuloom.korda.mxc.BubblewrapNetworkSupport

```java
public record BubblewrapNetworkSupport(ProxyEnforcement proxyEnforcement, List<String> warnings)
```

Advisory Bubblewrap private-network tooling capability; runtime namespace policy can still reject launch.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public BubblewrapNetworkSupport(ProxyEnforcement proxyEnforcement, List<String> warnings)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public ProxyEnforcement proxyEnforcement()` | Exact native proxy enforcement result. Returns the immutable component without native access. |
| `public List<String> warnings()` | Copied native missing-prerequisite reasons. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.PlatformSupport

```java
public record PlatformSupport(boolean supported, Optional<String> reason, List<BackendId> availableMethods, Optional<BubblewrapNetworkSupport> bubblewrapNetwork)
```

Exact fields of the local C ABI platform-support response.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public PlatformSupport(boolean supported, Optional<String> reason, List<BackendId> availableMethods, Optional<BubblewrapNetworkSupport> bubblewrapNetwork)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public boolean supported()` | Native current-host SDK tooling support, not a privilege guarantee. Returns the immutable component without native access. |
| `public Optional<String> reason()` | Native explanation when unsupported. Returns the immutable component without native access. |
| `public List<BackendId> availableMethods()` | SDK-launchable method names reported by the native function. Returns the immutable component without native access. |
| `public Optional<BubblewrapNetworkSupport> bubblewrapNetwork()` | Absent when Bubblewrap itself is unavailable; present unsupported differs from absent. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.RuntimeInfo

```java
public record RuntimeInfo(String sdkVersion, String nativeVersion, String upstreamCommit, String abiFingerprint, String runtimeId, String targetTriple, Path libraryPath, boolean nativeImage)
```

Detached verified runtime identity and loader diagnostics; reading it cannot switch the engine cohort.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public RuntimeInfo(String sdkVersion, String nativeVersion, String upstreamCommit, String abiFingerprint, String runtimeId, String targetTriple, Path libraryPath, boolean nativeImage)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public String sdkVersion()` | Exact Java SDK release version. Returns the immutable component without native access. |
| `public String nativeVersion()` | Native mxc_version package version, not ABI negotiation. Returns the immutable component without native access. |
| `public String upstreamCommit()` | Full upstream commit SHA from the verified runtime manifest. Returns the immutable component without native access. |
| `public String abiFingerprint()` | Verified normalized ABI identity. Returns the immutable component without native access. |
| `public String runtimeId()` | Selected internal platform identity, `linux-x86_64`, `macos-aarch64` or `windows-x86_64`. Returns the immutable component without native access. |
| `public String targetTriple()` | Exact Rust target triple for the selected runtime. Returns the immutable component without native access. |
| `public Path libraryPath()` | Verified absolute loaded native-library path; explicit diagnostics only. Returns the immutable component without native access. |
| `public boolean nativeImage()` | Whether this execution is the Native Image runtime. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.ConsentState

```java
public enum ConsentState
```

Stored/effective consent state; Linux returns NOT_APPLICABLE.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final ConsentState GRANTED` | Exact wire value: granted. |
| `public static final ConsentState DENIED` | Exact wire value: denied. |
| `public static final ConsentState UNDETERMINED` | Exact wire value: undetermined. |
| `public static final ConsentState NOT_APPLICABLE` | Exact wire value: not-applicable. |
| `public static ConsentState[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static ConsentState valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |
| `public String wireName()` | Returns this constant's exact, case-sensitive wire spelling. This value is never inferred from enum.name(). |
| `public boolean allowsCollection()` | Returns true only for GRANTED, mirroring optional-collection semantics; Required events are a separate upstream concept and no Linux collection is enabled. |
| `public boolean needsPrompt()` | Returns true only for UNDETERMINED before policy evaluation; the Linux NOT_APPLICABLE value returns false. |

### io.github.izuloom.korda.mxc.ConsentStatusReason

```java
public enum ConsentStatusReason
```

Exact native reason why stored consent is ineffective.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final ConsentStatusReason NO_RECORD` | Exact wire value: no-record. |
| `public static final ConsentStatusReason STORE_UNREADABLE` | Exact wire value: store-unreadable. |
| `public static final ConsentStatusReason STORE_MALFORMED` | Exact wire value: store-malformed. |
| `public static final ConsentStatusReason CONSENT_SCHEMA_UNSUPPORTED` | Exact wire value: consent-schema-unsupported. |
| `public static final ConsentStatusReason PROMPT_VERSION_MISSING` | Exact wire value: prompt-version-missing. |
| `public static final ConsentStatusReason PROMPT_VERSION_UNSUPPORTED` | Exact wire value: prompt-version-unsupported. |
| `public static final ConsentStatusReason NOT_APPLICABLE` | Exact wire value: not-applicable. |
| `public static ConsentStatusReason[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static ConsentStatusReason valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |
| `public String wireName()` | Returns this constant's exact, case-sensitive wire spelling. This value is never inferred from enum.name(). |

### io.github.izuloom.korda.mxc.ConsentDecision

```java
public enum ConsentDecision
```

Synchronous host-presenter choice; mapped internally to ABI 1, 0 and 2 respectively.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final ConsentDecision YES` | Exact wire value: yes. |
| `public static final ConsentDecision NO` | Exact wire value: no. |
| `public static final ConsentDecision DISMISSED` | Exact wire value: dismissed. |
| `public static ConsentDecision[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static ConsentDecision valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |
| `public String wireName()` | Returns this constant's exact, case-sensitive wire spelling. This value is never inferred from enum.name(). |

### io.github.izuloom.korda.mxc.ConsentActionResult

```java
public enum ConsentActionResult
```

Exact consent action result, preserving dismissal and policy-blocked distinctions.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final ConsentActionResult GRANTED` | Exact wire value: granted. |
| `public static final ConsentActionResult DENIED` | Exact wire value: denied. |
| `public static final ConsentActionResult DISMISSED` | Exact wire value: dismissed. |
| `public static final ConsentActionResult WITHDRAWN` | Exact wire value: withdrawn. |
| `public static final ConsentActionResult ALREADY_GRANTED` | Exact wire value: alreadyGranted. |
| `public static final ConsentActionResult POLICY_BLOCKED` | Exact wire value: policyBlocked. |
| `public static final ConsentActionResult NOT_APPLICABLE` | Exact wire value: notApplicable. |
| `public static ConsentActionResult[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static ConsentActionResult valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |
| `public String wireName()` | Returns this constant's exact, case-sensitive wire spelling. This value is never inferred from enum.name(). |

### io.github.izuloom.korda.mxc.TelemetryPolicy

```java
public enum TelemetryPolicy
```

Native administrative telemetry policy; Linux is NOT_APPLICABLE.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final TelemetryPolicy UNRESTRICTED` | Exact wire value: unrestricted. |
| `public static final TelemetryPolicy ALLOWED` | Exact wire value: allowed. |
| `public static final TelemetryPolicy BLOCKED` | Exact wire value: blocked. |
| `public static final TelemetryPolicy NOT_APPLICABLE` | Exact wire value: not-applicable. |
| `public static TelemetryPolicy[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static TelemetryPolicy valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |
| `public String wireName()` | Returns this constant's exact, case-sensitive wire spelling. This value is never inferred from enum.name(). |
| `public boolean allowsCollection()` | Mirrors the native policy predicate: true for UNRESTRICTED, ALLOWED and NOT_APPLICABLE; false only for BLOCKED. This policy predicate does not override consent or imply Linux telemetry collection. |

### io.github.izuloom.korda.mxc.ConsentMessage

```java
public record ConsentMessage(String id, String text)
```

Detached canonical consent message. It is output data, never UI authored by the SDK.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public ConsentMessage(String id, String text)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public String id()` | Canonical independently localizable message identifier. Returns the immutable component without native access. |
| `public String text()` | Canonical localized message text. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.ConsentPrompt

```java
public record ConsentPrompt(long resourceVersion, String locale, ConsentMessage title, ConsentMessage body, ConsentMessage affirmativeLabel, ConsentMessage negativeLabel, ConsentMessage learnMoreLabel, URI learnMoreUrl)
```

Complete canonical native consent resource, copied before callback lifetime ends.

**Validation:** resourceVersion must be 0..4294967295. URI and messages are immutable non-null values; no UI or browser action occurs.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public ConsentPrompt(long resourceVersion, String locale, ConsentMessage title, ConsentMessage body, ConsentMessage affirmativeLabel, ConsentMessage negativeLabel, ConsentMessage learnMoreLabel, URI learnMoreUrl)` | Creates an immutable value. resourceVersion must be 0..4294967295. URI and messages are immutable non-null values; no UI or browser action occurs. |
| `public long resourceVersion()` | Unsigned 32-bit canonical resource version. Returns the immutable component without native access. |
| `public String locale()` | Native canonical locale identifier. Returns the immutable component without native access. |
| `public ConsentMessage title()` | Canonical title message. Returns the immutable component without native access. |
| `public ConsentMessage body()` | Canonical body message. Returns the immutable component without native access. |
| `public ConsentMessage affirmativeLabel()` | Canonical yes label. Returns the immutable component without native access. |
| `public ConsentMessage negativeLabel()` | Canonical no label. Returns the immutable component without native access. |
| `public ConsentMessage learnMoreLabel()` | Canonical information link label. Returns the immutable component without native access. |
| `public URI learnMoreUrl()` | Canonical information URL; the SDK never opens it automatically. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.ConsentStatus

```java
public record ConsentStatus(ConsentState storedState, ConsentState effectiveState, Optional<ConsentStatusReason> reason, TelemetryPolicy policy)
```

Complete C ABI status response: separate stored/effective consent states, optional reason and co-observed policy.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public ConsentStatus(ConsentState storedState, ConsentState effectiveState, Optional<ConsentStatusReason> reason, TelemetryPolicy policy)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public ConsentState storedState()` | Stored native consent state. Returns the immutable component without native access. |
| `public ConsentState effectiveState()` | Effective state after native record/version checks. Returns the immutable component without native access. |
| `public Optional<ConsentStatusReason> reason()` | Absent when no ineffective-state reason is reported. Returns the immutable component without native access. |
| `public TelemetryPolicy policy()` | Administrative policy captured in the same native status response. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.ConsentActionOutcome

```java
public record ConsentActionOutcome(ConsentActionResult result, ConsentStatus status)
```

Complete request/withdraw action result; NOT_APPLICABLE is a successful Linux result.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public ConsentActionOutcome(ConsentActionResult result, ConsentStatus status)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public ConsentActionResult result()` | Exact action outcome. Returns the immutable component without native access. |
| `public ConsentStatus status()` | Complete resulting stored/effective states, reason and co-observed policy. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public TelemetryPolicy policy()` | Returns status().policy() from the same native action response without a second query. |

### io.github.izuloom.korda.mxc.ConsentPresenter

```java
public interface ConsentPresenter
```

Host presenter abstraction retained for cross-language API coverage. The Linux engine never invokes it.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public ConsentDecision present(ConsentPrompt prompt) throws Exception` | Returns a non-null explicit decision or throws Exception. The private trampoline catches every Throwable and converts failures to the native presenter-error sentinel; no exception crosses FFM. |

### io.github.izuloom.korda.mxc.Telemetry

```java
public final class Telemetry
```

Borrowed synchronous native telemetry facade with exact Linux not-applicable semantics. Calls execute on the calling thread with private confined native-call storage; they do not create a process owner or an asynchronous IO thread.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public ConsentState consent()` | Returns native effective consent; Linux returns NOT_APPLICABLE. |
| `public ConsentStatus consentStatus()` | Returns copied stored/effective consent and exact reason; Linux remains NOT_APPLICABLE. |
| `public boolean needsConsentPrompt()` | Returns native prompt-needed state; false on Linux. |
| `public TelemetryPolicy policy()` | Returns native administrative policy; Linux returns NOT_APPLICABLE. |
| `public ConsentActionOutcome withdrawConsent()` | Runs native withdrawal and returns its complete NOT_APPLICABLE Linux result. |
| `public boolean isBlockedByPolicy()` | Returns true exactly when policy() is BLOCKED. This is the Rust convenience predicate, not a seventh C ABI telemetry export. |
| `public ConsentActionOutcome requestConsent()` | Calls the native action using the valid internal non-null trampoline and no host presenter. Linux returns NOT_APPLICABLE with zero presenter invocations. |
| `public ConsentActionOutcome requestConsent(ConsentPresenter presenter)` | Calls the native consent action with unspecified locale. The valid internal trampoline exists even though Linux performs no user callback. |
| `public ConsentActionOutcome requestConsent(ConsentPresenter presenter, Optional<String> locale)` | Calls the native action with the exact optional locale; Linux returns NOT_APPLICABLE and invokes the presenter zero times. |
