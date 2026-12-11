# MXC-C02 — Native ABI, generated bindings, and library loading

Revision: 4. Scope: Linux x86_64 ABI and macOS arm64 and Windows x64 qualification. Status: design candidate. [FFM and AOT research](../research/ffm-aot.md) records the historical Linux experiments. C07 requires matching-host execution for current qualification. Contract revision, upstream package version, JSON schema version, and the future Maven release version are independent identities.

## Inputs and authority

The native implementation is Microsoft MXC v1.1.0, commit `c66201839d63cae2239db5e92f1f1d6076cf5181`. The authoritative declarations are the five production files under `src/ffi/mxc_ffi/src/`: `lib.rs`, `error_detail.rs`, `streaming.rs`, `pty.rs`, and `state_aware.rs`. [The native manifest](../manifests/native-abi.json) lists every exported function, layout, constant, opaque handle, and callback, including the platform exclusions. Rust implementation types behind an opaque pointer are never part of the Java layout contract.

This baseline has 48 common production exports and two Windows-only exports, `mxc_probe_request_json` and `mxc_probe_request_json_with_error`. The five additional fake-sandbox functions belong to the upstream `test-support` feature and must be absent from shipped runtime libraries. There are five `repr(C)` layouts, four opaque handle types, 23 constants, and one declared callback. Header generation, native binary inspection, Java bindings, and Native Image metadata must reconcile against the same manifest.

Upstream generates its .NET declarations with `csbindgen`; it does not commit a public C header. The Java build therefore needs an explicit Rust-to-header step. The source of truth remains the Rust declarations, rather than manually maintained Java signatures. See [upstream build.rs](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/build.rs).

## Generation pipeline

The selected pipeline is pinned `cbindgen` → C header → pinned OpenJDK `jextract` → internal Java FFM declarations. `cbindgen` 0.29.4 and the official `25-jextract+2-4` Linux distribution are the research tool versions. They are build tools and are not consumer dependencies. Generated Java bindings belong in `modules/mxc/target/generated-sources/mxc-ffi/`; headers and ABI generation intermediates belong in `target/generated-native/mxc-ffi/`. Stable and Dev schema codecs use separate `target/generated-sources/mxc-schema/` and `target/generated-sources/mxc-schema-dev/` trees in that same module and runtime trust constants use `target/generated-sources/runtime/`. These are future product build outputs, never files stored in Design or Plan.

The generator owner implements these steps in `eng/generate/` in the future product:

1. Verify the checkout commit, Cargo lockfile, target triple, and features. Exclude `dotnetsdk` and `test-support` from production.
2. Generate the C header without dependency traversal, map Windows and test-support conditions to explicit preprocessor symbols, and preserve opaque forward declarations. `cbindgen`'s `export.include` adds otherwise-unused items; it is not an allowlist. Enforce the reviewed allowlist through the post-generation declaration comparison and the jextract include list.
3. Apply the target's preprocessor definitions and leave test-support unset. The intermediate header may contain guarded declarations for all 55 source exports. Generate the target's 48 common declarations or 50 Windows declarations. Reject unexpected functions, fields, constants, or conditional declarations.
4. Invoke jextract with explicit function, struct, constant, and callback include lists, the fixed target package `io.github.izuloom.korda.mxc.internal.ffi.generated`, and header class `MxcAbi`.
5. Apply only the narrowly specified generator normalization below. The normalization must fail if its exact expected input shape or replacement count changes.
6. Produce a normalized ABI manifest, a native-image foreign descriptor set, and the Java files from the same header. Sort and deduplicate metadata by the canonical C return type, parameter list, and complete linker options. A change to any output requires review of all three outputs.
7. Independently compare the header with Rust declarations and the compiled binary's exports. Run Rust/C/Java size, alignment, and member-offset checks on the target host.

OpenJDK documents jextract as a mechanical C-header binding generator using libclang and FFM. Its distribution remains an early-access build tool, so the exact archive hash is pinned; updating it is an explicit regeneration and comparison operation. See [jextract](https://github.com/openjdk/jextract) and [official builds](https://jdk.java.net/jextract/).

### Controlled normalization

The inspected jextract 25 output initializes a header-wide symbol lookup from `loaderLookup().or(defaultLookup())`. It also initializes each function's descriptor, symbol address, and method handle in the same nested class. Therefore accessing a generated descriptor can itself trigger native symbol resolution. Do not inspect these accessors during image building or before loader initialization.

Replace the generated header's single lookup initializer with a call to the Korda-owned verified library lookup. Remove its unused automatic library arena. No system-wide fallback lookup is permitted for MXC symbols. Make generated top-level classes package-private, keeping a Korda-owned internal gateway in the same generated package for calls from the remainder of the implementation. Suppress `restricted` compiler warnings only on the generated or audited FFM classes; retain ordinary lint failures elsewhere. The generated declarations are never exported from the Java module.

Do not use jextract's downcall trace option in the product: argument tracing can expose native addresses or request data. Replace its trace switch with a constant `false`; diagnostics come from the audited Java layer. Do not alter descriptors, argument order, sizes, calling conventions, or ownership in this normalization. A generator snapshot test verifies every allowed transformation and rejects any other edit.

The consent callback's generated convenience allocator binds an instance method and is not the production callback path. Linux does not invoke the consent presenter. The C ABI nevertheless rejects a null presenter before choosing the Linux result. Supply a valid static upcall trampoline for the synchronous request and verify that it is not invoked. A separate native-thread callback fixture tests the wider mechanism but must not claim that MXC issued a callback on Linux.

## Linux layouts and carriers

The GNU/Linux x86_64 profile targets little-endian LP64. The macOS and Windows
profiles require their own C layout probes with the target toolchain. Windows
x64 uses LLP64, with 32-bit C `long` and 64-bit pointers, `size_t` and
`ptrdiff_t`. Verify all five structures and 20 offsets with independently
compiled Windows C and Rust probes. Use the target-width carrier for Rust
`isize` in the Windows ABI, including transferred native pipe values.

| ABI value | Java FFM carrier | Interpretation |
| --- | --- | --- |
| `i32`, `u32` | `int` | Unsigned values are range-checked and widened in the public facade when needed. |
| `u16` | `short` | Public PTY dimensions follow MXC-C01/C03's `1..32767` policy; the generated ABI preserves the full native unsigned 16-bit carrier. |
| `usize` | `long` using canonical `size_t` | Lengths must fit the actual Java buffer and the native target. |
| `isize` | `long` on these LP64 targets | A Linux native stdio value is an fd; `-1` means absent. |
| Pointer / function pointer | `MemorySegment` | Internal only. No pointer is exposed as an application-level value. |
| `void` | no return layout | Native `void` does not imply successful cleanup or a hard time bound. |

| Layout | Size | Alignment | Member offsets |
| --- | ---: | ---: | --- |
| `MxcErrorDetail` | 32 | 8 | Four pointer fields at 0, 8, 16, 24. |
| `MxcRunResult` | 80 | 8 | Status 0; exit 4; timeout 8; stdout 16; stderr 24; error 32; metadata 64; warnings 72. |
| `MxcStateAwareResult` | 48 | 8 | Status 0; response 8; error 16. |
| `MxcNativeStdio` | 24 | 8 | Stdin 0; stdout 8; stderr 16. |
| `MxcExecOutcome` | 8 | 4 | Timeout 0; exit 4. |

Use the generated padding and the platform canonical layouts; do not infer a native struct by summing Java field sizes. FFM does not add C struct padding automatically. [Java 25 Linker](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/foreign/Linker.html) defines the carrier and layout rules.

PTY validation rejects 32768 and 65535 even though both fit the native unsigned carrier. The upstream FFI and SDK enforce the smaller positive terminal-dimension range; a correct carrier width does not enlarge the accepted public value domain.

## Ownership and conversion

| Native object | Storage owner | Required release |
| --- | --- | --- |
| Request UTF-8 and out-parameter storage | A Java operation's arena | Close after the last native use and after copying returned data. |
| Standalone owned native string | Rust allocator | `mxc_string_free` exactly once, in a `finally` path. |
| `mxc_version` pointer | Native static storage | Never free; copy while the library is loaded. |
| `MxcErrorDetail` | Java owns the struct; Rust owns non-null strings | `mxc_error_detail_free` before closing the struct arena. |
| `MxcRunResult` | Java owns the struct; Rust owns embedded strings | `mxc_run_result_free`; never separately free its embedded error or strings. |
| `MxcStateAwareResult` | Java owns the struct; Rust owns embedded strings | `mxc_state_aware_result_free`; do not free its members again. |
| Sandbox / stream / closer handle | The corresponding Java owner | Matching native handle destructor after all native uses have ended. |
| Native stdio fd transferred to Java internals | Java owns the fd | `mxc_native_pipe_close` once; no fabricated `FileDescriptor` or reflective JDK access. |

Initialize out-parameters to zero, and release every owned result on both success and failure. A nonzero outer status and an embedded status are preserved for diagnostics; an unexpected discrepancy is an ABI/protocol failure, not permission to ignore an error. Do not attempt to free a pointer through Java's allocator or libc.

Input C strings reject embedded NUL and invalid UTF-16 before UTF-8 encoding. Java string encoding must report malformed input rather than silently replace unpaired surrogates. Decode native JSON and error strings before native release. Preserve absent pointers as absence rather than conflating them with empty strings. The exact-version JSON codec controls schema defaults and unknown-field handling.

Request and per-stream buffers normally use confined arenas allocated on the thread that performs the native call. An arena created by a caller cannot be passed to another executor thread. Shared arenas are allowed only when the actual callback or buffer lifetime requires cross-thread access, and closure must wait for the last native user. Java's arena checks cannot protect an address that native code has retained after an incorrectly ordered close. [Java 25 Arena](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/foreign/Arena.html) supplies the memory-scope rules; the handle serialization contract supplies native ownership safety.

## POSIX adapter for transferred standard IO

The high-level Linux process implementation uses `mxc_sandbox_take_native_stdio`, not the opaque stream writer, as its default IO transport. The transfer is exclusive: after successful adoption, no opaque `take_stdin`/`take_stdout`/`take_stderr` path may also own those endpoints. Validate each transferred value as either `-1` or an fd in `0..Integer.MAX_VALUE`. A transfer/adoption failure closes every already-transferred endpoint exactly once. The upstream implementation returns owned raw fds and initializes absent values to `-1`; see [streaming.rs](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/streaming.rs).

Opaque stream functions remain generated and covered by the ABI manifest. Their existence does not make a blocking `mxc_stream_write` interruptible. The fd path permits bounded polling and owner-driven shutdown without concurrently freeing a native stream pointer. MXC-C03 defines the public stream, queue, deadline, and process state machines.

In PTY mode these transferred fds are ordinary bridge pipes, not the PTY master.
The engine adds two bridge threads. The IO owner treats pipe `EIO` as an error;
terminal EIO handling happens inside Rust. Before normal PTY `wait` or handle
destruction, MXC-C03's output-drain barrier must complete or explicitly record
incomplete output, because native bridge finalization silently cancels after a
one-second grace period. Do not infer complete PTY output from spawn/exit status.

The adapter has one dedicated platform IO owner per process. That owner creates its confined arena, sets `O_NONBLOCK` while preserving other fd flags, polls the active descriptors with an interval no greater than 20 ms, and performs all reads, writes, and endpoint closes. Native control calls use the separate serialized owner defined in MXC-C03. Java cancellation sets an owner-visible state; it does not close an fd concurrently with a native call or reuse an arena from another thread.

| Function shape | FFM descriptor and options | Required interpretation |
| --- | --- | --- |
| `read` / `write` | `long(int, void*, size_t)`; captured errno | Preserve partial progress. `EAGAIN` returns to polling; `EINTR` retries within the deadline; bytes are never converted through text. |
| `poll` | `int(void*, unsigned long, int)` on accepted GNU LP64; captured errno | Clear `revents` before each call. Interpret readiness, hangup, error, and invalid-fd bits; do not equate hangup with having drained the final bytes. |
| `fcntl` | `int(int, int, int)`; captured errno; first variadic argument index 2 | Use the same tested descriptor for `F_GETFL` with third argument zero and `F_SETFL` with updated flags. |
| `sigemptyset`, `sigaddset` | `int(void*)`, `int(void*, int)` | Construct the platform-defined signal set without assuming its bytes. |
| `sigpending`, `sigismember` | `int(void*)`, `int(void*, int)`; captured errno where the return convention requires it | Record whether SIGPIPE was already pending and preserve that application's signal rather than consuming it as an owned write result. |
| `pthread_sigmask` | `int(int, void*, void*)` | Returns its error code directly; save and restore the owner thread's previous mask. |
| `sigtimedwait` | `int(void*, void*, void*)`; captured errno | Consume only a SIGPIPE generated by owned writes, following MXC-C03's pre-existing-signal rules. |
| `geteuid` | `unsigned int()`; Java `int` bit carrier; no errno capture | Identify the effective process UID for loader file-ownership checks; do not infer it from `user.name`. |
| `mxc_native_pipe_close` | `void(long)` | Transfer the owned endpoint back for release exactly once. No retry after close; another thread may immediately reuse that fd number. |

Resolve POSIX symbols through `Linker.nativeLinker().defaultLookup()`. This does not authorize a default lookup fallback for MXC's own symbols. Use canonical target layouts for `size_t`, `ssize_t`, and `nfds_t`; the table describes the measured GNU LP64 case. Derive constant values and opaque system structures from the pinned target headers, with an independently compiled C layout probe for each applicable POSIX target. The observed x86_64 glibc layout is `pollfd` size/alignment 8/4 with offsets 0/4/6, `sigset_t` 128/8, and `timespec` 16/8.

`Linker.Option.captureCallState("errno")` supplies a leading capture-buffer parameter to the Java method handle. Allocate that buffer from `captureStateLayout()` on the owner thread and read the named `errno` field immediately after a failed call. That Java-only parameter does not appear in the C signature or Native Image metadata. Do not read errno through a second arbitrary downcall. Capture and variadic options are part of the automatic AOT descriptor identity.

Before a potentially broken-pipe write, the owner blocks SIGPIPE on its own thread. It must preserve the application's previous mask and pre-existing pending-signal semantics; changing the process-wide SIGPIPE handler is prohibited. An `EPIPE` closes the Java stdin side with its documented exception/result while leaving the host alive. Drain the signal produced by the owned write before restoring an unblocked mask. Full details and ordering belong to MXC-C03, including repeated writes, prior pending signals, and shutdown while output is backpressured.

The local JVM and Native Image probes verified nonblocking transfer of 262144 binary bytes, partial-write/backpressure handling, captured `EAGAIN`, variadic `fcntl`, bounded polling cancellation and owner close, and `EPIPE` with the signal mask restored. A real MXC stdio transfer also completed and preserved the host's `NETLINK_ROUTE` refusal. This proves those mechanisms and the observed refusal path; it does not prove a successful isolated workload on this host.

## Native access and initialization

The public JPMS module is `io.github.izuloom.korda.mxc`. The internal FFM and loader packages are not exported. The developer opts into native access once:

```text
java --enable-native-access=io.github.izuloom.korda.mxc --module-path ... --module application/module.Main
java --enable-native-access=ALL-UNNAMED -cp ... application.Main
```

Before creating a linker or loading a library, check the module's native-access permission and produce an actionable configuration error when missing. A library cannot silently grant itself this permission. Executable-JAR manifest support is an application packaging choice, not a permission that a dependency JAR can impose. This is a Java platform requirement described in [restricted methods](https://docs.oracle.com/en/java/javase/25/core/restricted-methods.html).

Library loading and all classes retaining native addresses initialize at runtime in Native Image. Pure ABI constants may initialize earlier only after a test proves that no linker lookup, upcall allocation, or native segment enters the image heap.

## Loading and compatibility algorithm

The embedded runtime format in the one main product JAR is defined in [MXC-C06](MXC-C06-maven-distribution.md). Loading is lazy and thread-safe; loading a class or constructing a pure configuration object does not start a sandbox or extract native files.

1. Normalize `amd64`/`x86_64` on Linux and Windows and `arm64`/`aarch64` on macOS to the corresponding C06 runtime ID. Check that profile's compatibility requirements and reject other OS/CPU pairs with a platform diagnostic. Platform selection is internal.
2. Check the calling module's native-access permission before extraction or any restricted operation. Locate `META-INF/korda-mxc/<runtimeId>/runtime.json` in the defining SDK's resources, preserving named-module resource access, or use the explicitly supplied external bundle. Select only the matching runtime when the JAR includes multiple bundles. Enumerate exact-path duplicates visible to that SDK definition; identical duplicates are accepted only when their raw bytes and complete identities agree, and conflicts fail before loading. A separately defined copy of the SDK still fails the process claim below.
3. Read at most 64 KiB of manifest bytes. Compare SHA-256 of the exact raw bytes against the selected runtimeId's digest compiled into the main SDK's `RuntimeExpectations` class before interpreting the manifest. Only then parse it and require the exact SDK/native pairing, full upstream SHA, ABI manifest fingerprint, runtimeId, feature selection, and every file digest. `mxc_version()` is not an ABI negotiation protocol. A digest merely supplied by the same untrusted manifest is not a trust anchor.
4. Resolve the verified bundle in the private cache or validate the explicit external bundle in place, according to the rules below. An external runtime directory is not an extraction-directory override. A partial extraction is never complete.
5. Claim the process's SDK definition/cohort immediately before the first MXC native-library load attempt. The claim follows the standard Java Properties algorithm below. Missing permission, missing/mismatched manifests, and pre-load file verification failures occur before this claim.
6. Load the C06 platform library by its verified absolute path using `SymbolLookup.libraryLookup(path, Arena.global())`. Keep the lookup and addresses for the process lifetime. Do not unload the library while cleaners, owner threads, or other class loaders could retain native handles.
7. Require the target's production exports, reject `mxc_test_` exports in the packaging gate, and compare the returned version with the runtime identity. Before these checks pass, only symbol resolution and the static version query are allowed; no request, handle, or callback-bearing operation is issued.
8. Probe the system backend dependencies. The Java SDK invokes the Rust engine in-process and does not need an `lxc-exec` sidecar in the selected Linux runtime. `mxc_register_runtime_directory` registers optional NVX runtimes and is not the Linux shared-library loader.
9. Return a typed loader/platform failure when any step fails. Never download a library at runtime, search the current working directory, relax the requested backend, or execute the workload without isolation.

Native sidecars and system packages have distinct identities in the manifest. A missing system dependency is reported with the missing component and backend, not interpreted as permission to switch to another isolation level.

### Trusted runtime identity

`RuntimeExpectations` is generated into the main module's `target/generated-sources/runtime/` before Java packaging. Its package-private Java constants contain the exact SDK/native/upstream/ABI identities and an internal runtimeId-to-runtime-manifest-SHA-256 map. The main JAR also contains `META-INF/korda-mxc/expected-runtimes.json` for auditability. The loader's authority is the compiled constant map, not a classpath lookup of that audit resource: a resource with the same path from another JAR must not replace the trusted expectation.

The ABI fingerprint covers the complete reviewed `native-abi.json`, without filtering research or annotation fields. Parse RFC 8259 JSON while rejecting duplicate object keys and non-JSON numeric values. Serialize with Python `json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)`, preserve array order, encode UTF-8 with no BOM or trailing newline, and calculate SHA-256. This is the project's explicit canonicalization recipe, not a claim of conformance to a different JSON canonicalization standard. A change to any manifest value requires a newly reviewed cohort. Runtime-manifest digests instead cover their original bytes and do not use this normalization.

Build order is selected native runtime trees under `modules/mxc/target/native-runtime/<runtimeId>/` → complete runtime manifests → their exact byte digests → generated main-module constants, runtime resource trees and audit catalog → the one SDK JAR. The SDK version, upstream pin, schema fingerprints, and binding fingerprint are fixed inputs, so this is not a dependency cycle. The final copied native resources and manifest bytes are verified again in the main JAR, with resource filtering disabled. No hand-edited expected digest is accepted as a production build input. The main SDK/application code and its build provenance are the trust boundary; an adversary able to replace that trusted code or execute arbitrary native code in the same JVM is outside this integrity guarantee.

### Cache and external bundle paths

The following cache permission and UID rules describe the Linux profile. On
Windows, apply the same trusted manifest and hashed-file verification, private
staging, exclusive entry locking and final path validation using the Windows
filesystem provider. Check Windows ownership and writable access with the
Windows ACL model. Require qualified path and ACL checks for any permitted
explicit DLL directory. See C07 for the platform-specific acceptance evidence.

The cache root is an absolute, nonempty `XDG_CACHE_HOME` when present; otherwise it is the absolute `user.home` plus `.cache`. A relative XDG value is ignored under the [XDG Base Directory convention](https://specifications.freedesktop.org/basedir/latest/). An unusable/missing absolute fallback produces a configuration/IO failure, not a current-directory fallback. The SDK namespace is `izuloom/korda-mxc/v1`; the final entry is `<sdkVersion>/<runtimeId>/<runtimeManifestSha256>` beneath it. Components derived from a version are validated as safe single path segments, never interpolated unchecked.

The SDK-managed namespace and directories use mode 0700. Reject symlinks, unexpected owners, non-directory path components, and group/other-accessible existing SDK-managed directories. Use a per-entry lock file under the private namespace with mode 0600, `FileChannel` locking, a private staging directory with mode 0700, and `CREATE_NEW`/no-follow file creation. Staged files begin at 0600. After hashing, shared libraries, manifests, and notices use 0400; executable helpers use 0500. A shared library does not need a file execute bit for `dlopen`; mount/security policy may still prohibit executable mappings. Publish the verified directory by an atomic rename while holding the lock. Re-open/hash the immutable final entry before loading; an existing file with the correct name alone is not sufficient. Do not delete a cache entry while a live process may have loaded it.

Use the Linux NIO `unix:uid` attribute with `NOFOLLOW_LINKS` and the FFM `geteuid()` result to check ownership. Managed cache directories and files must belong to the effective UID. An explicitly configured external bundle may belong to that UID or UID 0 for administrator-provisioned deployments. All external bundle files and path components must lack group/other write permission; directories need the caller's traversal permission. An unsupported attribute provider produces a platform/IO failure, not an unchecked load. These are public APIs: [Java Files attributes](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/file/Files.html) and [Linux effective user ID](https://man7.org/linux/man-pages/man2/getuid.2.html).

`ClientOptions.runtimeDirectory` denotes an already expanded selected runtime bundle root containing `runtime.json`, the C06 platform library, and declared relative files. Require an absolute real directory, reject symlinked files/path components, verify the applicable ownership and write restrictions, and apply the same compiled manifest/file checks. Validate and load directly; do not treat this path as a cache root or copy a different bundle over it. A second client in the same SDK definition may reuse the already loaded cohort only after its explicit runtime selection is consistent with that cohort.

The ordinary application user and its same-UID code remain trusted. These permission and no-follow rules protect the managed cache boundary; they do not claim to prevent a process with the same privileges from deliberately changing its own executable files or class loaders.

### One defining SDK class loader

This revision supports one defining class loader for the main SDK in a process. Applications with plugin class loaders must delegate the SDK classes to that shared parent definition. Multiple clients and Dev views using that same definition are supported. A separately defined copy fails `RUNTIME_MISMATCH`, even if its artifact version is equal; do not share native owners through foreign class definitions or rely on the VM to reject a duplicate FFM lookup.

The loader creates a runtime-only random owner UUID per defining SDK class and uses the reserved key `io.github.izuloom.korda.mxc.loader.claim.v1` in `System.getProperties()`. Synchronize on that shared Properties object for read/check/install. Store only a string with exact format `v1:<ownerUUID>:<runtimeId>:<runtimeManifestSha256>`, using the UUID's standard lowercase textual representation. The approved manifest digest commits to the complete SDK/native/upstream/ABI identity. Absence permits one atomic claim; the same owner/cohort permits reuse; a different owner, different cohort, malformed encoding, or non-string pre-existing value fails before native load. Never store a Class, ClassLoader, callback, native pointer, or private object in the global Properties map.

Once any MXC native-load attempt begins, retain the claim until process exit. Cache either the initialized lookup or the first load failure for that defining loader. Do not remove a failed claim to try another engine/cohort, and do not remove a successful claim from a client close or cleaner. Applications must not clear/replace the reserved claim or replace the global Properties object after initialization. This standard-public-API coordination is a correctness/diagnostic boundary, not protection against hostile code running with the same JVM authority.

The local two-URLClassLoader experiment confirmed that unguarded FFM can load the same absolute MXC library from two distinct SDK definitions. With the string claim, same-definition reuse succeeded, the second definition was rejected before its native load, and a concurrent two-definition race admitted exactly one native load. The experiment does not assert that Native Image supports arbitrary runtime class loading.

## Required negative and concurrency tests

The product gate covers a missing manifest; missing selected-target resources in the main JAR; conflicting same-path runtime resources; an altered library; a wrong ELF machine; a missing required export; an unexpected test export; wrong native version; missing native-access permission; a read-only extraction root; a no-exec mount; symlink substitution; interrupted extraction; and concurrent first load from multiple threads/processes. Tests assert that no workload starts on failure.

ABI tests exercise every return shape, every pointer/out-pointer combination, all five struct layouts, null and empty strings, invalid UTF-8/NUL input, error-result cleanup, repeated descriptor resolution, and a freshly launched Native Image executable. Instrumentation must distinguish a Java fixture, an MXC test-support library, and the production native library.

## Acceptance boundary

Run JVM and Native Image calls against the pinned production library and verify
source-to-header conformance on each qualified host in C07. Record execution
limitations and platform-specific backend behavior in the Plan handoff.
