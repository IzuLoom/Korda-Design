# Native C ABI research

## Binding authority and version coupling

MXC states that its C surface is an internal, generated ABI rather than a stable external ABI. The Java binding must be regenerated and checked against the exact bundled native release; checking only the major version is insufficient. The upstream build generates C# directly from five Rust files using `csbindgen` and does not publish a committed C header. The complete binding inputs are listed in [the native manifest](../manifests/native-abi.json). Authorities: [ABI contract](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/lib.rs), [binding build script](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/build.rs).

The default Linux build exports exactly **48 `mxc_*` symbols**. `mxc_probe_request_json` and `mxc_probe_request_json_with_error` exist only on Windows. The five `mxc_test_fake_*` functions require `test-support` and must be absent from a production runtime. Resolve the required Linux set before accepting the loaded runtime; do not perform optional lookup of missing required functions and continue with weaker behavior.

## Function families and Java disposition

| Native family | Source count | Disposition |
|---|---:|---|
| Run/capture, release, discovery, version, runtime registration, consent, Windows probes | 15 | Keep complete internal declarations; avoid lossy capture for byte-oriented Java results; omit Windows symbol lookup |
| Structured error release | 1 | Always release populated native detail, including failure paths |
| PTY spawn and resize | 2 | Explicit PTY facade; rows/columns are unsigned 16-bit values |
| Lifecycle and existing-container execution | 8 | Preserve ABI/error coverage; Linux-local Bubblewrap/LXC do not implement the lifecycle |
| Streaming, ownership, control, metadata and native stdio | 24 | Safe private binding under explicit control/stream serialization |

The totals describe source declarations, including the two excluded Windows probes. Each individual signature, parameter carrier, source location, serialization domain and Linux disposition is in the manifest.

## Exact LP64 layouts

These layouts were checked against the **actual upstream Rust types** in a separately compiled local probe using `size_of`, `align_of` and `offset_of`. The experiment passed on Linux x86-64. AArch64 has the same expected LP64 scalar/pointer widths, but this is not a claim of an executed AArch64 verification.

| Struct | Size | Alignment | Field offsets |
|---|---:|---:|---|
| `MxcErrorDetail` | 32 | 8 | `message_utf8=0`, `operation_utf8=8`, `native_code_utf8=16`, `remediation_utf8=24` |
| `MxcRunResult` | 80 | 8 | `status=0`, `exit_code=4`, `timed_out=8`, `stdout_utf8=16`, `stderr_utf8=24`, `error=32`, `output_metadata_json_utf8=64`, `warnings_json_utf8=72` |
| `MxcStateAwareResult` | 48 | 8 | `status=0`, `response_json_utf8=8`, `error=16` |
| `MxcNativeStdio` | 24 | 8 | `stdin_handle=0`, `stdout_handle=8`, `stderr_handle=16` |
| `MxcExecOutcome` | 8 | 4 | `timed_out=0`, `exit_code=4` |

Use C/Rust `i32` as a 32-bit signed carrier; `u32` needs Java range validation and widening when exposed as a number; `u16` needs unsigned Java conversion; `usize`/`isize` use the target pointer-size carrier. Pointer-valued fields are addresses, not inline strings. Preserve the four padding bytes before `MxcRunResult.stdout_utf8` and `MxcStateAwareResult.response_json_utf8`. The opaque `MxcSandbox`, `MxcReadStream`, `MxcWriteStream` and `MxcStreamCloser` must never have their Rust object layouts generated or inspected.

## Ownership rules

Input JSON is a valid UTF-8, NUL-terminated borrowed string that survives the native call. Java must reject malformed UTF-16 rather than silently replacing an unpaired surrogate in security-sensitive request data. JSON escaping can represent a U+0000 character, but a literal NUL inside the ABI input buffer would terminate the document and must never be emitted.

Caller-allocated output structs remain caller-owned. `mxc_run_result_free`, `mxc_state_aware_result_free` and `mxc_error_detail_free` free their owned fields, not the struct storage. They null released fields. A separately returned string is freed with `mxc_string_free`; `mxc_version` returns a static string and is never freed. Handle destructors are exactly-once operations; their null tolerance does not make double destruction of a non-null stale handle safe. Sources: [error detail](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/error_detail.rs), [run result](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/lib.rs), [stream handles](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/streaming.rs).

Taking stdin/stdout/stderr transfers independently owned handles once. Taking native stdio is mutually exclusive with taking opaque streams. Unix native descriptors use `-1` for absence, and descriptor zero is a valid descriptor. The Java public API must not expose these ownership distinctions as pointers. `mxc_native_pipe_close` owns only a successfully transferred endpoint; it must not close a Java- or native-owned descriptor accidentally.

## Concurrency and blocking

All calls on the **same sandbox handle** must be serialized, including getters, stream accessors, `try_wait`, `kill`, PTY resize and `free`. Calling blocking `mxc_sandbox_wait` on one thread and `kill` on another aliases a Rust mutable reference and is undefined behavior. Native documentation explicitly recommends serial polling with `mxc_sandbox_try_wait` for cancellable waits. `kill` requests tree termination; a later wait/try-wait or destruction still owes reaping. `kill_for_timeout` permanently marks later terminal observation as timeout and must be used only after the deadline actually expires. Source: [streaming concurrency contract and control functions](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/streaming.rs).

Each read/write/flush stream is also exclusive to one active native call. Independent streams may run concurrently. A separate output closer can wake a blocked read without terminating the process. A stream can be freed only after its in-flight call returns. Neither a Java future's cancellation flag nor interruption of a Java thread is evidence that a native blocking operation has stopped. Java must own the process-control state machine, IO pump lifetime and close ordering explicitly.

## Data and error fidelity

The direct `mxc_run_json` and `mxc_run_state_aware_exec_json` result strings are **lossy text**: invalid UTF-8 is replaced and embedded NUL bytes become U+FFFD. Byte-preserving Java capture therefore uses live streams and concurrent stdout/stderr drains. This is a designed Java difference from the .NET and Node text result, not a claim that the direct native result is byte-preserving. Source: [`alloc_cstring`](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/lib.rs).

Statuses 0 through 12 cover success and the native SDK's semantic errors; 100 through 103 cover null arguments, invalid UTF-8, contained panic and consent persistence failure. A workload exit code is separate from ABI status. `MxcErrorDetail` preserves message, operation, native status text and remediation, with null distinct from empty. Rust `Error.details` is **not in this ABI struct**; Java must not claim to receive its arbitrary structured contents. Callback and output-buffer errors must not erase the original failure.

Every production extern contains Rust panics at the boundary, but this does not protect against caller memory unsafety or a Java exception escaping an upcall. `MxcTelemetryConsentPresenter` is synchronous and borrows its prompt only for the callback. On Linux the consent operation is not applicable and does not call the presenter, but `mxc_telemetry_request_consent` checks for a non-null presenter first and returns status 100 for null. Invoking that native action therefore still requires a valid internal static callback. The callback must catch every Java exception and return `MXC_TELEMETRY_CONSENT_PRESENTER_ERROR=-1` if it is exercised.

## Concrete verification and remaining acceptance

The real Linux library matched the required 48-symbol set with no extra `mxc_*` exports. The separately built Rust layout probe matched five structs and 20 field offsets. Upstream native FFI tests passed 73 unit tests and 12 integration tests; the default-ignored real echo test was then run explicitly and failed because this host could not open `NETLINK_ROUTE` during Bubblewrap network-namespace initialization. These findings distinguish ABI correctness from successful isolated execution. Full JVM/AOT and Linux host acceptance are tracked in the experiment and handoff documents, not inferred from the symbol or layout checks.
