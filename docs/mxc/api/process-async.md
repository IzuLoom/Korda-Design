# Client, process, capture and asynchronous operations

[API index and common rules](types-and-members.md) | [Exact catalog](public-api.json)

This prospective Linux-only member reference is a design, not implemented product source. Every declaration inherits its catalog semantic policy and exact per-symbol Javadoc. Records explicitly override value methods where defensive copies, array content equality or redaction require it.


### io.github.izuloom.korda.mxc.ClientOptions

```java
public record ClientOptions(int maxActiveProcesses, int streamBufferBytes, Duration drainTimeout, Duration closeTimeout, Optional<Path> runtimeDirectory)
```

Client resource budgets and runtime selection; these are design limits, not measured throughput claims.

**Validation:** Reject out-of-range counts/capacities, zero/negative durations, duration overflow beyond signed nanoseconds, nonabsolute explicit runtime paths, NUL or malformed UTF-16.

**Defaults:** 64 shared process/lifecycle slots; 262144 bytes per endpoint; drain PT2S; close PT5S; runtime directory omitted.

| Public member | Required behavior |
| --- | --- |
| `public ClientOptions(int maxActiveProcesses, int streamBufferBytes, Duration drainTimeout, Duration closeTimeout, Optional<Path> runtimeDirectory)` | Creates an immutable value. Reject out-of-range counts/capacities, zero/negative durations, duration overflow beyond signed nanoseconds, nonabsolute explicit runtime paths, NUL or malformed UTF-16. |
| `public int maxActiveProcesses()` | Maximum shared process/lifecycle admission slots, including pending starts, live children, cleanup-retained work and envelope-only lifecycle calls; default 64, range 1..4096. Native-query leases use a separate count. Returns the immutable component without native access. |
| `public int streamBufferBytes()` | Per-endpoint bounded Java queue capacity; default 262144 bytes, range 4096..16777216. Returns the immutable component without native access. |
| `public Duration drainTimeout()` | Default post-exit output drain limit; default two seconds, positive and finite. Returns the immutable component without native access. |
| `public Duration closeTimeout()` | Synchronous close observation budget; default five seconds, positive and finite. Returns the immutable component without native access. |
| `public Optional<Path> runtimeDirectory()` | Explicit verified runtime-directory override, otherwise the packaged runtime selection policy. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static ClientOptions defaults()` | Returns the documented resource defaults; no native load occurs. |
| `public static ClientOptions.Builder builder()` | Returns a builder initialized to ClientOptions.defaults(). |

### io.github.izuloom.korda.mxc.ClientOptions.Builder

```java
public final class Builder
```

Mutable builder for explicitly bounded client options.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public ClientOptions.Builder maxActiveProcesses(int maxActiveProcesses)` | Sets maxActiveProcesses. Maximum shared process/lifecycle admission slots, including pending starts, live children, cleanup-retained work and envelope-only lifecycle calls; default 64, range 1..4096. Native-query leases use a separate count. |
| `public ClientOptions.Builder streamBufferBytes(int streamBufferBytes)` | Sets streamBufferBytes. Per-endpoint bounded Java queue capacity; default 262144 bytes, range 4096..16777216. |
| `public ClientOptions.Builder drainTimeout(Duration drainTimeout)` | Sets drainTimeout. Default post-exit output drain limit; default two seconds, positive and finite. |
| `public ClientOptions.Builder closeTimeout(Duration closeTimeout)` | Sets closeTimeout. Synchronous close observation budget; default five seconds, positive and finite. |
| `public ClientOptions.Builder runtimeDirectory(Path runtimeDirectory)` | Sets runtimeDirectory. Explicit verified runtime-directory override, otherwise the packaged runtime selection policy. |
| `public ClientOptions.Builder packagedRuntime()` | Clears the explicit runtime directory and selects the verified packaged runtime policy. |
| `public ClientOptions build()` | Returns an immutable options value after validating all resource ranges. |

### io.github.izuloom.korda.mxc.CaptureOverflow

```java
public enum CaptureOverflow
```

Explicit capture overflow policy; neither choice silently loses the truncation observation.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final CaptureOverflow FAIL` | Terminate the owned workload on the first over-limit byte and complete exceptionally with retained partial bytes. |
| `public static final CaptureOverflow TRUNCATE` | Keep the prefix, mark truncation, and continue draining/discarding overflow until completion. |
| `public static CaptureOverflow[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static CaptureOverflow valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |

### io.github.izuloom.korda.mxc.CaptureOptions

```java
public record CaptureOptions(int maxStdoutBytes, int maxStderrBytes, CaptureOverflow overflow, Duration drainTimeout, byte[] input)
```

Owned bounded capture configuration. byte[] accessors return fresh copies; equality/hash use byte content and toString never prints input.

**Validation:** Output limits are 0..2147483639; input length <=16777216; drainTimeout is positive and fits signed nanoseconds. Reject null. Zero output capacity is meaningful: FAIL on any byte or explicit TRUNCATE/discard.

**Defaults:** 16777216 bytes per output stream; FAIL; PT2S; empty input.

| Public member | Required behavior |
| --- | --- |
| `public CaptureOptions(int maxStdoutBytes, int maxStderrBytes, CaptureOverflow overflow, Duration drainTimeout, byte[] input)` | Creates an immutable value. Output limits are 0..2147483639; input length <=16777216; drainTimeout is positive and fits signed nanoseconds. Reject null. Zero output capacity is meaningful: FAIL on any byte or explicit TRUNCATE/discard. |
| `public int maxStdoutBytes()` | Retained stdout-byte limit in 0..2147483639; default 16777216. Returns the immutable component without native access. |
| `public int maxStderrBytes()` | Retained stderr-byte limit in 0..2147483639; default 16777216. Returns the immutable component without native access. |
| `public CaptureOverflow overflow()` | Default FAIL; TRUNCATE is explicit. Returns the immutable component without native access. |
| `public Duration drainTimeout()` | Positive post-exit drain deadline; default PT2S. Returns the immutable component without native access. |
| `public byte[] input()` | Defensively copied finite stdin payload, at most 16777216 bytes; default empty closes stdin immediately. Returns a fresh defensive array copy. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static CaptureOptions defaults()` | Returns the documented capture budget with empty input. Mxc.run(request) uses client drainTimeout when constructing its effective default options. |
| `public CaptureOptions withInput(byte[] input)` | Replaces the copied stdin payload; the caller may mutate its original array afterward. Returns a new immutable value. |
| `public CaptureOptions withMaxStdoutBytes(int maxStdoutBytes)` | Replaces only the stdout retained-byte limit. Returns a new immutable value. |
| `public CaptureOptions withMaxStderrBytes(int maxStderrBytes)` | Replaces only the stderr retained-byte limit. Returns a new immutable value. |
| `public CaptureOptions withOverflow(CaptureOverflow overflow)` | Replaces only overflow behavior. Returns a new immutable value. |
| `public CaptureOptions withDrainTimeout(Duration drainTimeout)` | Replaces only the post-exit drain deadline. Returns a new immutable value. |

### io.github.izuloom.korda.mxc.StdioMode

```java
public enum StdioMode
```

Explicit process stdio selection; PTY is a separate operation.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final StdioMode PIPE` | Create independently owned pipe endpoints managed by the bounded pump. |
| `public static final StdioMode INHERIT` | Inherit host stdio; Bubblewrap supports this, while the pinned LXC route rejects it. |
| `public static StdioMode[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static StdioMode valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |

### io.github.izuloom.korda.mxc.SpawnOptions

```java
public record SpawnOptions(StdioMode stdio)
```

Spawn-only IO configuration.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** StdioMode.PIPE.

| Public member | Required behavior |
| --- | --- |
| `public SpawnOptions(StdioMode stdio)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public StdioMode stdio()` | PIPE by default, or explicit INHERIT. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static SpawnOptions defaults()` | Returns PIPE stdio. |
| `public static SpawnOptions inherited()` | Returns explicit INHERIT stdio; this does not bypass backend validation. |

### io.github.izuloom.korda.mxc.PtySize

```java
public record PtySize(int columns, int rows)
```

Native terminal dimensions, named in columns/rows order; the ABI carrier is u16 but the native semantic ceiling is 32767.

**Validation:** Both dimensions must be 1..32767; reject invalid values before any native resize.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public PtySize(int columns, int rows)` | Creates an immutable value. Both dimensions must be 1..32767; reject invalid values before any native resize. |
| `public int columns()` | Terminal columns, inclusive range 1..32767. Returns the immutable component without native access. |
| `public int rows()` | Terminal rows, inclusive range 1..32767. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static PtySize defaults()` | Returns 80 columns by 24 rows. |

### io.github.izuloom.korda.mxc.CancellationDisposition

```java
public enum CancellationDisposition
```

Outcome of requesting operation cancellation; acceptance never claims that a blocked native call was preempted or execution has stopped.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final CancellationDisposition ACCEPTED` | This call linearized the cancellation request; the observer completes with CancellationException while actual cleanup may remain in progress. |
| `public static final CancellationDisposition ALREADY_REQUESTED` | The same cancellation request already exists. |
| `public static final CancellationDisposition ALREADY_COMPLETED` | The operation result was already terminal before the request. |
| `public static CancellationDisposition[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static CancellationDisposition valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |

### io.github.izuloom.korda.mxc.TerminationReason

```java
public enum TerminationReason
```

Java terminal-cause observation accompanying the native exit code and timeout bit. Later drain timeout is a separate failure and never rewrites this published outcome.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final TerminationReason EXITED` | Observed native termination before an owner-issued kill, including nonzero exit or backend signal encoding. |
| `public static final TerminationReason EXECUTION_TIMEOUT` | The native timeout marker is true; this reason takes precedence over competing Java kill requests. |
| `public static final TerminationReason CANCELLED` | Owned run/capture cancellation was the first cause for which the control owner successfully issued kill. |
| `public static final TerminationReason TERMINATED` | Explicit termination was the first cause for which the control owner successfully issued kill. |
| `public static final TerminationReason CLIENT_CLOSED` | Client/process close was the first cause for which the control owner successfully issued kill. |
| `public static final TerminationReason CAPTURE_LIMIT` | FAIL capture overflow was the first cause for which the control owner successfully issued kill. |
| `public static TerminationReason[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static TerminationReason valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |

### io.github.izuloom.korda.mxc.WaitResult

```java
public record WaitResult(int exitCode, boolean timedOut, TerminationReason reason)
```

Terminal observation. A nonzero code is data, not an SDK exception.

**Validation:** Retain the supplied fields without inferring native timeout from a Java reason or inventing a POSIX signal number. SDK publication follows the explicit native-timeout-first terminal-cause rule; standalone value construction does not execute that state machine.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public WaitResult(int exitCode, boolean timedOut, TerminationReason reason)` | Creates an immutable value. Retain the supplied fields without inferring native timeout from a Java reason or inventing a POSIX signal number. SDK publication follows the explicit native-timeout-first terminal-cause rule; standalone value construction does not execute that state machine. |
| `public int exitCode()` | Exact signed native exit value, including native timeout/signal encoding; never invent an exit success. Returns the immutable component without native access. |
| `public boolean timedOut()` | Exact native timeout flag; an observer timeout never sets it. Returns the immutable component without native access. |
| `public TerminationReason reason()` | For SDK-produced results: EXECUTION_TIMEOUT when the native flag is true; otherwise the first successfully issued owner-kill cause, or EXITED when native termination was observed first. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public boolean succeeded()` | Returns true only when exitCode is zero, timedOut is false and reason is EXITED. This does not certify isolation beyond the executed backend outcome or complete delivery through the upstream PTY bridge. |

### io.github.izuloom.korda.mxc.ExecutionResult

```java
public final class ExecutionResult
```

Immutable snapshot of bytes delivered to and retained by the SDK. Constructor and byte accessors clone arrays; equality/hash use byte content. toString reports only counts, flags and outcome. PTY capture preserves bytes received from the upstream bridge, whose unreported internal IO failures cannot be detected or reconstructed through this ABI.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public ExecutionResult(WaitResult outcome, byte[] stdout, byte[] stderr, List<String> warnings, Optional<ExecutionMetadata> outputMetadata, boolean stdoutTruncated, boolean stderrTruncated)` | Constructs a detached immutable result, defensively copying all arrays and collections. |
| `public WaitResult outcome()` | Native terminal observation plus Java cause. |
| `public byte[] stdout()` | Exact retained stdout bytes. Returns a fresh defensive copy. |
| `public byte[] stderr()` | Exact retained stderr bytes; empty for merged PTY output. Returns a fresh defensive copy. |
| `public List<String> warnings()` | Exact copied native warning strings; no structured warning taxonomy is invented. |
| `public Optional<ExecutionMetadata> outputMetadata()` | Typed optional native output metadata. |
| `public boolean stdoutTruncated()` | True when the SDK knowingly omitted observed stdout bytes from the retained prefix. False does not certify terminal transport completeness; the upstream PTY bridge does not report every internal IO failure. |
| `public boolean stderrTruncated()` | True when the SDK knowingly omitted observed stderr bytes from the retained prefix. The flag does not claim detection of unreported native transport loss. |
| `public String stdoutText(Charset charset) throws CharacterCodingException` | Decodes retained stdout bytes with malformed/unmappable input action REPORT; it never silently replaces bytes. |
| `public String stderrText(Charset charset) throws CharacterCodingException` | Decodes retained stderr bytes with malformed/unmappable input action REPORT; it never silently replaces bytes. |
| `public String stdoutUtf8() throws CharacterCodingException` | Strictly decodes retained stdout as UTF-8 with REPORT behavior. |
| `public String stderrUtf8() throws CharacterCodingException` | Strictly decodes retained stderr as UTF-8 with REPORT behavior. |

### io.github.izuloom.korda.mxc.MxcOperation

```java
public interface MxcOperation<T>
```

Explicit result, cancellation and resource-cleanup protocol.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public CompletionStage<T> completion()` | Returns a read-only observation stage. toCompletableFuture returns a detached observation; cancelling/completing it cannot mutate this operation. |
| `public CancellationDisposition cancel()` | Requests contract-specific cancellation. Owned run/capture requests termination; wait observations only detach. Queued resize is removed without execution; a dispatched resize only cancels observation and never kills the process. The result is not proof of native quiescence. |
| `public T await() throws InterruptedException` | Waits for result publication. Interruption affects this observer only and throws InterruptedException; it does not implicitly request native termination. Operation cancellation throws CancellationException; an SDK failure is rethrown as its typed MxcException rather than wrapped in ExecutionException. |
| `public T await(Duration timeout) throws InterruptedException, TimeoutException` | Waits up to the monotonic observer budget. TimeoutException does not modify execution deadline or cancel native work. Operation cancellation throws CancellationException and an SDK failure is rethrown as its typed MxcException. |
| `public CompletionStage<CleanupReport> cleanup()` | Returns independent read-only actual-cleanup completion. Result completion and resource quiescence are distinct; cleanup never reports success before native safety obligations end. |

### io.github.izuloom.korda.mxc.MxcProcess

```java
public interface MxcProcess extends AutoCloseable
```

Owned live process with bounded full-duplex Java streams and serialized native control.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public long pid()` | Returns the cached unsigned 32-bit native process identifier widened to long; it is not a native pointer and may identify a launcher as documented by the backend. |
| `public Optional<WaitResult> poll()` | Reads only the cached authoritative terminal result, published after serialized native wait finalization. Before then returns Optional.empty even if try_wait has observed an exit. PTY finalization first waits for natural bridge-output EOF or an explicitly recorded drain/forced-close outcome, so publication can follow the configured post-terminal drain interval. It claims/discards no endpoint, registers no observer and performs no native call; terminal observation does not imply physical IO cleanup. |
| `public Optional<OutputStream> stdin()` | Obtains the same borrowed stdin wrapper and claims this endpoint for manual use. Absent for inherited stdio. Writes use the bounded queue; flush acknowledges delivery to the owned OS pipe, not terminal processing or workload receipt. Closing flushes accepted bytes within closeTimeout and closes that pipe, reporting incomplete delivery as IOException. For PTY this requests the upstream bridge canonical-mode VEOF behavior; raw-mode applications require their own completion protocol and are not promised terminal EOF. The returned wrapper serializes concurrent calls. Queue write/flush interruption throws InterruptedIOException with bytesTransferred where applicable and restores interrupt status. Endpoint close alone does not request process termination. |
| `public Optional<InputStream> stdout()` | Obtains the same borrowed stdout wrapper and claims manual consumption. Absent for inherited stdio. User code must drain claimed output concurrently with a wait. PTY output arrives through an ordinary upstream bridge pipe; an EIO on the transferred pipe is IO_ERROR (IOException for direct reads), never successful EOF. The returned wrapper serializes concurrent calls. Queue read interruption throws InterruptedIOException and restores interrupt status. Stream close discards its buffered remainder, observes owner-side closure within client closeTimeout and reports overdue closure as IOException; it does not request process termination. |
| `public Optional<InputStream> stderr()` | Obtains the same borrowed stderr wrapper and claims manual consumption. Absent for inherited stdio and for merged PTY output. The returned wrapper serializes concurrent calls. Queue read interruption throws InterruptedIOException and restores interrupt status. Stream close discards its buffered remainder, observes owner-side closure within client closeTimeout and reports overdue closure as IOException; it does not request process termination. |
| `public WaitResult waitFor() throws InterruptedException` | Observes the authoritative terminal result after serialized native wait finalization. The first wait switches unclaimed outputs to discard and closes unclaimed stdin; claimed outputs remain the caller's responsibility. For PTY, normal finalization waits for natural bridge-output EOF, or records drain timeout/explicit forced closure before calling native wait; this avoids the native finalizer's one-second bridge cutoff. Native exit alone can therefore precede completion of this observation. Interruption affects observation only. |
| `public WaitResult waitFor(Duration timeout) throws InterruptedException, TimeoutException` | Same ownership and PTY finalization ordering as waitFor(); throws TimeoutException on observer deadline without killing the process or setting its native timeout bit. A timeout may occur after native exit while output draining or native finalization remains pending. |
| `public MxcOperation<WaitResult> waitForAsync()` | Creates a cancellation-independent wait observer, applying the same unclaimed-stdio transition and PTY drain-before-finalization ordering as waitFor. Cancelling it never terminates the shared process and removes its registry entry in O(1). At most 1024 live wait registrations are permitted per process; additional registrations fail RESOURCE_LIMIT. |
| `public CompletionStage<WaitResult> terminate()` | Idempotently requests native tree termination under the control owner and observes the eventual authoritative terminal result, including PTY drain-before-finalization ordering. As a public terminal observation it applies the same first-wait transition: discard unclaimed outputs and close unclaimed stdin; directly claimed and capture-owned endpoints retain their owners. Internal cancellation/termination flags do not apply this public transition or steal capture ownership. The stage is read-only and termination still owes reaping and stream cleanup. |
| `public MxcOperation<ExecutionResult> capture(CaptureOptions options)` | Atomically claims all available untouched endpoints; rejects any previous direct stream claim, wait/discard transition, concurrent capture or inherited stdio with IllegalStateException. Feeds bounded input then closes its pipe, drains outputs concurrently, and cancellation owns termination. PTY input closure requests canonical-mode VEOF but does not end a raw-mode application. On native terminal observation, start the configured drain deadline and obtain natural bridge-output EOF before native wait; an expired deadline is DRAIN_TIMEOUT with available partial output, never successful capture. Upstream bridge errors that become EOF without ABI diagnostics cannot be inferred or assigned a synthetic truncation flag. |
| `public List<String> warnings()` | Returns the latest immutable cached native warning snapshot; it does not race a Rust handle getter. The final snapshot is refreshed after serialized native wait finalization and before terminal-result publication; PTY bridge failures that upstream does not report are not invented as warnings. |
| `public Optional<ExecutionMetadata> outputMetadata()` | Returns the latest detached metadata snapshot; the final snapshot is refreshed after serialized native wait finalization and before terminal-result publication. |
| `public CompletionStage<CleanupReport> closeAsync()` | Idempotently rejects new operations, requests termination if needed, wakes endpoint users and starts safe cleanup. Explicit close may force endpoint closure and discard unread data; it never turns incomplete capture into a successful result. Returns the same semantic read-only cleanup result; no premature free occurs, including while native PTY bridge threads are being joined. |
| `public void close()` | Initiates closeAsync and observes cleanup up to the owning client closeTimeout. Throws MxcCleanupException with CLEANUP_TIMEOUT on budget exhaustion; interruption restores the thread interrupt flag and throws that exception with CANCELLED and InterruptedException cause; completed cleanup failures use the first failure code. The exception preserves actual cleanup, which may remain pending. Idempotent and safe under concurrent calls. |

### io.github.izuloom.korda.mxc.MxcPtyProcess

```java
public interface MxcPtyProcess extends MxcProcess
```

Explicit PTY process. stdout is merged terminal output and stderr is always Optional.empty. The pinned engine transfers ordinary pipes serviced by two native bridge threads, not the terminal master. Native terminal-master EIO handling belongs to Rust; EIO on a transferred pipe remains an IO failure. Normal finalization drains bridge output to natural EOF or records the configured drain failure before native wait/free can stop the bridge. Closing input requests canonical VEOF; raw-mode completion remains application-defined. Upstream bridge reader/sink failures may close the pipe without ABI diagnostics, so a complete-looking stream cannot certify every terminal byte was delivered.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public void resize(PtySize size) throws InterruptedException` | Waits for serialized native resize completion without a hidden hard deadline. Interruption applies resize cancellation: remove a queued command in O(1), or detach observation after dispatch without killing the process. Cached size updates only after actual native success. Closing rejects queued commands with CLOSED. |
| `public MxcOperation<PtySize> resizeAsync(PtySize size)` | Queues within the fixed 64-entry resize capacity or fails RESOURCE_LIMIT, and returns an operation yielding the applied size after native success. Cancelling an undispatched command removes it in O(1) without native execution; after dispatch it cancels observation only, leaves the process running and keeps cleanup pending until the call ends. Cached size follows the actual native result even after observation cancellation. Use await(Duration) for an observer budget; closing rejects queued commands with CLOSED. |
| `public PtySize size()` | Returns the last successful cached size, starting with the explicit spawn size; this does not query the terminal concurrently. |

### io.github.izuloom.korda.mxc.Mxc

```java
public final class Mxc implements AutoCloseable
```

Thread-safe Linux SDK client owning admitted operations and live process resources.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static Mxc create()` | Creates a client with ClientOptions.defaults(), validates native access and loads one verified exact runtime cohort. Fails before accepting work when loading cannot meet the contract. |
| `public static Mxc create(ClientOptions options)` | Creates a client using the supplied immutable options; native library lifetime remains process-wide. |
| `public RuntimeInfo runtimeInfo()` | Returns the verified immutable runtime identity snapshot without a native call or query lease; it remains readable after client close. |
| `public PlatformSupport platformSupport()` | Runs fresh native tooling discovery synchronously on the calling thread; host probing may block. Acquires a counted open-client query lease atomically with the close gate, frees all native return storage before releasing it, and fails CLOSED if admission has closed. Client close waits for an existing query lease; this lease does not consume a process/lifecycle admission slot. The result is advisory and does not authorize weaker fallback. |
| `public List<AvailableBackend> availableBackends()` | Returns fresh native host discovery synchronously on the calling thread; host probing may block. Acquires a counted open-client query lease atomically with the close gate and releases it only after all native return storage is freed. New calls after admission closes fail CLOSED; close waits for existing query leases, which do not consume process/lifecycle slots. A reported Hyperlight backend is still unavailable through the pinned SDK streaming dispatch. |
| `public Telemetry telemetry()` | Returns the same borrowed telemetry view after checking that the client is open; retrieval after close fails CLOSED. The cached view does not itself hold a query lease. Each native method on it acquires its own counted open-client query lease. |
| `public ExecutionResult run(ContainerRequest request) throws InterruptedException` | Runs owned byte-preserving capture and releases its process resources; nonzero exit remains result data. Uses default capture limits with this client drainTimeout. On InterruptedException, the synchronous convenience requests cancellation of its still-owned operation before returning; the client retains cleanup tracking. The pinned Bubblewrap/LXC engine accepts and ignores a supplied ui block (models.rs ui_specified documentation). Java deliberately rejects every present ui object, including {}, with POLICY_VALIDATION and nativeDetail empty before native entry. Structural authoring/ExactRequest may retain the field; invocation cannot pretend it is enforced. |
| `public MxcOperation<ExecutionResult> runAsync(ContainerRequest request)` | Admits a bounded asynchronous run operation. Cancellation before publication prevents ownership transfer; cancellation after terminal publication returns ALREADY_COMPLETED. Uses default capture limits with this client drainTimeout. The pinned Bubblewrap/LXC engine accepts and ignores a supplied ui block (models.rs ui_specified documentation). Java deliberately rejects every present ui object, including {}, with POLICY_VALIDATION and nativeDetail empty before native entry. Structural authoring/ExactRequest may retain the field; invocation cannot pretend it is enforced. |
| `public ExecutionResult run(ContainerRequest request, CaptureOptions options) throws InterruptedException` | Runs owned byte-preserving capture and releases its process resources; nonzero exit remains result data. On InterruptedException, the synchronous convenience requests cancellation of its still-owned operation before returning; the client retains cleanup tracking. The pinned Bubblewrap/LXC engine accepts and ignores a supplied ui block (models.rs ui_specified documentation). Java deliberately rejects every present ui object, including {}, with POLICY_VALIDATION and nativeDetail empty before native entry. Structural authoring/ExactRequest may retain the field; invocation cannot pretend it is enforced. |
| `public MxcOperation<ExecutionResult> runAsync(ContainerRequest request, CaptureOptions options)` | Admits a bounded asynchronous run operation. Cancellation before publication prevents ownership transfer; cancellation after terminal publication returns ALREADY_COMPLETED. Uses explicit options. The pinned Bubblewrap/LXC engine accepts and ignores a supplied ui block (models.rs ui_specified documentation). Java deliberately rejects every present ui object, including {}, with POLICY_VALIDATION and nativeDetail empty before native entry. Structural authoring/ExactRequest may retain the field; invocation cannot pretend it is enforced. |
| `public MxcProcess spawn(ContainerRequest request) throws InterruptedException` | Spawns a caller-owned process; successful native spawn may still be followed by launcher failure and does not certify initialized isolation. Uses PIPE stdio. On InterruptedException, the synchronous convenience requests cancellation of its still-owned operation before returning; the client retains cleanup tracking. The pinned Bubblewrap/LXC engine accepts and ignores a supplied ui block (models.rs ui_specified documentation). Java deliberately rejects every present ui object, including {}, with POLICY_VALIDATION and nativeDetail empty before native entry. Structural authoring/ExactRequest may retain the field; invocation cannot pretend it is enforced. |
| `public MxcOperation<MxcProcess> spawnAsync(ContainerRequest request)` | Admits a bounded asynchronous spawn operation. Cancellation before publication prevents ownership transfer; cancellation after terminal publication returns ALREADY_COMPLETED. Uses PIPE stdio. The pinned Bubblewrap/LXC engine accepts and ignores a supplied ui block (models.rs ui_specified documentation). Java deliberately rejects every present ui object, including {}, with POLICY_VALIDATION and nativeDetail empty before native entry. Structural authoring/ExactRequest may retain the field; invocation cannot pretend it is enforced. |
| `public MxcProcess spawn(ContainerRequest request, SpawnOptions options) throws InterruptedException` | Spawns a caller-owned process; successful native spawn may still be followed by launcher failure and does not certify initialized isolation. On InterruptedException, the synchronous convenience requests cancellation of its still-owned operation before returning; the client retains cleanup tracking. The pinned Bubblewrap/LXC engine accepts and ignores a supplied ui block (models.rs ui_specified documentation). Java deliberately rejects every present ui object, including {}, with POLICY_VALIDATION and nativeDetail empty before native entry. Structural authoring/ExactRequest may retain the field; invocation cannot pretend it is enforced. |
| `public MxcOperation<MxcProcess> spawnAsync(ContainerRequest request, SpawnOptions options)` | Admits a bounded asynchronous spawn operation. Cancellation before publication prevents ownership transfer; cancellation after terminal publication returns ALREADY_COMPLETED. Uses explicit options. The pinned Bubblewrap/LXC engine accepts and ignores a supplied ui block (models.rs ui_specified documentation). Java deliberately rejects every present ui object, including {}, with POLICY_VALIDATION and nativeDetail empty before native entry. Structural authoring/ExactRequest may retain the field; invocation cannot pretend it is enforced. |
| `public MxcPtyProcess spawnPty(ContainerRequest request, PtySize size) throws InterruptedException` | Spawns an explicit caller-owned merged-output PTY without an implicit terminal for ordinary spawn. Cancellation before successful publication owns cleanup; the synchronous form requests cancellation on interruption. The pinned Bubblewrap/LXC engine accepts and ignores a supplied ui block (models.rs ui_specified documentation). Java deliberately rejects every present ui object, including {}, with POLICY_VALIDATION and nativeDetail empty before native entry. Structural authoring/ExactRequest may retain the field; invocation cannot pretend it is enforced. |
| `public MxcOperation<MxcPtyProcess> spawnPtyAsync(ContainerRequest request, PtySize size)` | Spawns an explicit caller-owned merged-output PTY without an implicit terminal for ordinary spawn. Cancellation before successful publication owns cleanup; the synchronous form requests cancellation on interruption. The pinned Bubblewrap/LXC engine accepts and ignores a supplied ui block (models.rs ui_specified documentation). Java deliberately rejects every present ui object, including {}, with POLICY_VALIDATION and nativeDetail empty before native entry. Structural authoring/ExactRequest may retain the field; invocation cannot pretend it is enforced. |
| `public CompletionStage<CleanupReport> closeAsync()` | Atomically closes admission, requests closure of owned pending/live resources, and completes only at actual safe cleanup. Calls are idempotent and expose one semantic read-only completion. |
| `public void close()` | Initiates asynchronous close and observes it for ClientOptions.closeTimeout. Deadline expiry throws MxcCleanupException with CLEANUP_TIMEOUT. Interruption restores the current thread interrupt flag and throws MxcCleanupException with CANCELLED and InterruptedException cause. Completed cleanup failures throw with the first failure code. Every case retains actual cleanup observation and never frees resources still accessible by native work. |
