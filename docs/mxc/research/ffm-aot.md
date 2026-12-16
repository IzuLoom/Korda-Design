# Java 25 FFM and Native Image research

## Question, scope, and conclusion

This research asks whether the pinned MXC C ABI can be consumed by one Java 25 implementation on both a normal JVM and GraalVM Native Image, without JNI, a C++ bridge, or a replacement execution engine. The scope is Linux. The upstream baseline is Microsoft MXC `v1.1.0`, commit `c66201839d63cae2239db5e92f1f1d6076cf5181`.

The local evidence establishes the binding and AOT mechanism on Linux x86_64. The actual unmodified Rust library was built, its Rust declarations generated a C header through cbindgen, jextract generated Java FFM declarations, and independent Java 25 and Native Image consumers resolved all 48 required Linux functions. Both consumers verified all five C layouts and 20 field offsets, real malformed-request errors and cleanup, native version, platform responses, and Linux telemetry behavior. A separate POSIX probe verified the selected nonblocking descriptor mechanism on JVM and Native Image.

These results do not establish successful sandboxed workload execution on the research host. The real Bubblewrap child exits with code 1 because creating a `NETLINK_ROUTE` socket is prohibited. Nor do they establish AArch64 execution, the oldest distribution image, the complete Java SDK, or every ABI behavior. Those remain explicit acceptance gates, not implied successes.

The normative decisions are [MXC-C02](../contracts/MXC-C02-abi-binding-loader.md), [MXC-C05](../contracts/MXC-C05-native-image.md), and [MXC-C06](../contracts/MXC-C06-maven-distribution.md). The [native ABI manifest](../manifests/native-abi.json) owns the exact public symbol inventory.

The later distribution revision places Stable/Dev code and both native runtime
trees in the one `io.github.izuloom.korda:mxc` JAR. It does not change the tested
C ABI, FFM descriptors, arena rules or explicit application native-access
permission. The new metadata location is
`META-INF/native-image/io.github.izuloom.korda/mxc/`; automatic resource metadata
includes both bundled Linux targets, with only the detected runtime extracted
and loaded. The historical probes below are unchanged evidence, not newly run
single-JAR product tests. See [the distribution audit](single-artifact-distribution.md)
for the current repository/Hello publication and revised packaging boundary.
The later [E-SINGLE-02 record](single-artifact-jvm-aot.md) owns the new Java 25
cold-cache Maven and real-MXC single-JAR JVM/Native Image observations. It does
not relabel the earlier generator, IO, callback or layout experiments below.


## Primary evidence and compared mechanisms

| Mechanism | Source-backed assessment | Decision |
| --- | --- | --- |
| Java 25 FFM | The standardized linker, layouts, arenas, symbol lookup, and upcalls cover the C ABI shapes. Native access is an explicit application permission. | Selected. Native types remain internal. |
| JNI / C++ bridge | Would add another ABI, allocator boundary, build chain, and AOT configuration without resolving an absent FFM mechanism. | Not selected. |
| Hand-maintained Java signatures | Small initially, but duplicates the Rust ABI and risks missing platform guards or fields. | Rejected as the maintained source of truth. |
| cbindgen plus jextract | Mature Rust-to-C and C-to-Java generators; the exact versions produced and compiled the real source ABI. | Selected, with narrow audited normalization and three-way conformance checks. |
| Opaque blocking writer | Its existence does not provide a separately interruptible stdin write or authorize concurrent free. | Bind internally; use transferred nonblocking fds for default high-level IO. |
| FFM plus POSIX nonblocking IO | Captured errno, variadic `fcntl`, `poll`, and thread-local signal handling were exercised on JVM and AOT. | Selected, under the owner/thread contract. |
| Native Image reflection/tracing discovery | Tracing only records exercised paths and cannot establish full ABI coverage. | Deterministic metadata generated from reviewed descriptors; tracing is supplementary. |

Primary references are the [Java 25 Linker](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/foreign/Linker.html), [Arena](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/foreign/Arena.html), [SymbolLookup](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/foreign/SymbolLookup.html), [restricted methods](https://docs.oracle.com/en/java/javase/25/core/restricted-methods.html), [cbindgen](https://github.com/mozilla/cbindgen/tree/v0.29.4), [OpenJDK jextract](https://github.com/openjdk/jextract), and [GraalVM 25.6 FFM](https://www.graalvm.org/jdk25.6/reference-manual/native-image/native-code-interoperability/ffm-api/). The current `ffm-api` page supersedes claims copied from the old `foreign-interface` page that describe an older experimental implementation.

## Experiment conditions

All observations below were made locally on 2026-12-03. Temporary source, generated bindings, native libraries, JARs, executables, tool archives, caches, and raw logs remained outside the Design and Plan repositories. They are not published artifacts.

| Component | Exact observed identity |
| --- | --- |
| Host | Debian GNU/Linux 13, kernel `6.18.64`, x86_64. |
| C compiler / libc | GCC `14.2.0`; glibc `2.41`. |
| Rust | `1.93.0`, matching the pinned upstream toolchain. |
| MXC build | `cargo +1.93.0 build --locked -p mxc_ffi --lib`, default features, no `test-support`. |
| Java / Native Image | GraalVM Community `25.6.5.1+2.1`, JDK `25.0.5.1+2-jvmci-25.6-b29`. |
| jextract | Official `25-jextract+2-4`, reporting JDK 25 and libclang 13.0.0. |
| cbindgen | `0.29.4`, installed from its locked source dependencies. |
| Compilation policy | Java release 25; `-Xlint:all -Werror`, with narrowly scoped restricted-method suppression on audited FFM code. |
| Native Image resources | `-J-Xmx2g --parallelism=2`; normal `-O2` unless explicitly stated otherwise. |

The GraalVM distribution is the Java 25 Innovation 6 line, not Java 26 and not an assertion about an Oracle LTS support entitlement. The x64 asset from the [official release](https://github.com/graalvm/graalvm-ce-builds/releases/tag/graal-25.6.5.1) was verified against SHA-256 `d792848db26f1602f0a5cf2cd9279d9a652d32ab450d891ce616c9ca67e359d0`. Its filename is `graalvm-community-jdk-25i6-25.0.5.1_linux-x64_bin.tar.gz`.

The [official jextract download](https://jdk.java.net/jextract/) was `openjdk-25-jextract+2-4_linux-x64_bin.tar.gz`, SHA-256 `d0cc481abc1adb16fb9514e1c5e0bfc08d38c29228bece667fb5054ceaffaa42`. This early-access generator is a pinned build tool, not a dependency that application users install. Downloading and executing the x64 tools does not validate an AArch64 toolchain.

## Experiment E-FFM-01: native memory and callback mechanism

Evidence: `mechanism_verified` on JVM and Native Image; a controlled C fixture, not MXC behavior.

The C fixture defined a 24-byte, 8-byte-aligned result structure, allocated and released result memory with a live-allocation counter, round-tripped arbitrary bytes, and invoked a callback both synchronously and from a native pthread. Java verified the independent C size/alignment/member offsets, byte preservation including NUL and invalid UTF-8, and a zero native allocation count after release. It received 64 callbacks from a native thread. A callback deliberately throwing a Java exception caught that exception at the upcall boundary and converted it to a fixed error value; it did not unwind through C.

The fixture also verified Java's confined-arena thread check, use-after-close rejection, and a shared-arena callback lifetime that outlived the initiating call until the native thread had joined. Those safety checks concern Java segment access. They cannot rescue a native pointer whose owner closes its arena before retained native uses finish.

Java 25 compiled and ran the fixture successfully. The wider shared-arena shape exposed a GraalVM compiler limitation described below. With the narrowly documented compiler retry option, its generated executable completed the same assertions. This fixture says nothing about sandbox policy, MXC stream cancellation, or Linux consent callbacks.

### Observed compiler failure

Normal Native Image `-O1` and `-O2` builds of the shared-arena fixture failed in `SubstrateOptimizeSharedArenaAccessPhase`. The diagnostic said that `SegmentFactories.allocateNativeInternal` had not been inlined and could access a session. The builder recommended `-H:+EnableFallbackCompilation`.

With `-H:+UnlockExperimentalVMOptions -H:+EnableFallbackCompilation -H:-UnlockExperimentalVMOptions`, the same fixture compiled and executed. This setting retries affected methods with fewer compiler optimizations. It does not produce a JVM fallback application. The distribution reports the old `--no-fallback` option as deprecated and ineffective; it is not part of the selected build command.

The product design uses owner/operation confined arenas and a process-lifetime library lookup. Experiments E-FFM-02 and E-FFM-03 succeeded at ordinary `-O2` without the compiler retry option. Consequently the option is retained only as a narrow research/toolchain limitation and is not a product default. No temporal-safety checks were disabled.

## Experiment E-FFM-02: complete generated ABI against real MXC

Evidence: `mechanism_verified` and real-engine ABI/error-path execution. Successful isolated execution is not asserted.

The upstream source has no committed public C header. cbindgen read the actual `mxc_ffi` crate and emitted the Rust C ABI, retaining platform/feature conditions. The intermediate header contained the 50 production exports and five test-only exports under guards. Explicit Linux preprocessing and jextract include selections yielded the 48 production Linux functions, five structures, 23 constants, and callback declaration. Eight generated Java top-level classes compiled successfully after the controlled lookup/visibility/tracing normalization in MXC-C02. No descriptor or layout was manually corrected to obtain a passing result.

An earlier manifest-derived header was useful as a generator probe, but it is not the final evidence for Rust-to-C generation. The accepted observation here used the cbindgen header from the pinned Rust crate. Independent Rust/C layout and ELF export checks are documented by the upstream audit; their results agreed with the Java checks.

The JVM and Native Image consumer performed the following identical assertions:

1. Resolve every one of the 48 required generated function handles from the explicitly loaded production library. This checks descriptor/linker availability, not all 48 functions' behavioral scenarios.
2. Check all five layout sizes and alignments and all 20 named field offsets against the native manifest.
3. Copy the static version string and require `1.1.0`, without freeing its native static storage.
4. Perform 256 malformed `{}` spawn requests. Require malformed-request status, a null sandbox output, and an owned error message. Free the error and verify its pointer fields are cleared before closing the Java arena.
5. Exercise malformed capture and state-aware requests and use their matching aggregate result destructors, without freeing their embedded strings separately.
6. Copy real backend/platform JSON, then free each owned native string exactly once.
7. Exercise Linux telemetry query results, zero prompt requirement, null-presenter rejection, and a valid non-null static consent upcall stub that is never invoked by Linux.

The last assertion corrected a material source-reading hazard. `mxc_telemetry_request_consent` checks a null presenter before its non-Windows applicability path. A null callback returns status 100. A valid stub returns the Linux `notApplicable` result without calling the presenter. A fake pointer is neither necessary nor safe. The callback's stub and context remain alive through the synchronous call. See [the pinned implementation](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/lib.rs).

The consumer JAR carried `native-image.properties` and `reachability-metadata.json` inside `META-INF/native-image/`. No external configuration directory or tracing-agent output was passed to the builder. The 48 functions deduplicated to 15 canonical metadata descriptors plus one direct upcall. Native Image reported 13 internal downcall registrations because it further canonicalized equivalent LP64 shapes; that count is not a substitute for the per-function conformance check. All 48 handles were actually created in the executable.

Both executions completed successfully at the exact pinned native version. The Native Image build used ordinary `-O2` and no shared-arena compiler workaround. The probe did not implement a Java SDK or validate every field/codec/model in the future product.

## Experiment E-FFM-03: nonblocking IO and real native-stdio transfer

Evidence: `mechanism_verified` on JVM and Native Image, plus the real MXC denial-path integration.

The POSIX probe used a C layout/constant check before Java execution. On this x86_64 glibc host, `pollfd` was size/alignment 8/4 with offsets 0, 4, and 6; `sigset_t` was 128/8; and `timespec` was 16/8. It measured the constants used by the Java probe rather than treating them as portable Java literals.

The probe created nonblocking close-on-exec OS pipes. It deliberately filled one before reading, observed captured `EAGAIN`, then transferred 262144 deterministically generated binary bytes without text conversion. The comparison covered every byte value, including embedded zero and invalid UTF-8. Both `F_GETFL` and `F_SETFL` used the tested three-argument `fcntl` descriptor with `firstVariadicArg(2)`.

A separate platform IO thread polled with a 20 ms maximum interval, noticed a Java cancellation flag, and closed its owned fd itself. No other thread freed an fd while the owner was inside a native call. The observed join completed within the probe's bound; this is mechanism evidence, not a general hard real-time guarantee.

The broken-pipe case blocked SIGPIPE on the calling thread, closed the read end, required `write` to return `EPIPE`, consumed the generated pending signal, and restored the previous mask. The host process survived. This narrow probe did not exhaust every application-owned pending-signal scenario; MXC-C03 requires the production owner to preserve those semantics rather than installing a process-wide handler.

The real-MXC part spawned the pinned Bubblewrap request, transferred its standard IO fds with `mxc_sandbox_take_native_stdio`, adopted output fds in nonblocking mode, read both outputs, polled process completion, finalized wait, and released all transferred endpoints and the sandbox handle. The actual child failed with the host-policy error described below. The transfer, reading, completion, and cleanup path worked in both JVM and Native Image.

The AOT metadata correctly represented `captureCallState: true` and `firstVariadicArg: 2`. The metadata contains the C parameter list, not the additional Java capture-buffer parameter. The executable used ordinary `-O2`, with no compiler fallback option. This directly supports the chosen owner-confined nonblocking mechanism.

## Real backend limitation

The unmodified upstream real streaming test and the real C/FFM observations agree: native spawn can return status 0 while the child subsequently exits with code 1. Its diagnostic is `bwrap: loopback: Failed to create NETLINK_ROUTE socket: Operation not permitted`. The timeout flag remains false. This is an observed host-policy failure, classified as `blocked_host` in planning; it is not a passed isolation test, a Java exception conversion bug, or permission to change containment.

The SDK must preserve the distinction between SDK/native invocation status and workload exit status. It must retain stderr and never switch to unisolated `ProcessBuilder` execution. Re-execution requires a Linux host where the requested backend's namespace/network capabilities are provisioned. Removing the requested isolation property to make this host return zero would not validate the intended behavior.

## Reproduction without retained temporary artifacts

Use a fresh scratch directory outside both documentation repositories. Set `MXC_SOURCE` to a clean checkout of the pinned commit; set `KORDA_DESIGN` to a checkout containing this report and the native ABI manifest. Set `JAVA_TOOLCHAIN`, `JEXTRACT_TOOLCHAIN`, and `CBINDGEN` to the exact tools above. Do not point generated output at a Design or Plan directory.

```bash
git clone https://github.com/microsoft/mxc "$MXC_SOURCE"
git -C "$MXC_SOURCE" checkout --detach c66201839d63cae2239db5e92f1f1d6076cf5181
cargo +1.93.0 build --manifest-path "$MXC_SOURCE/src/Cargo.toml" --locked -p mxc_ffi --lib
"$JAVA_TOOLCHAIN/bin/java" --version
"$JAVA_TOOLCHAIN/bin/native-image" --version
"$JEXTRACT_TOOLCHAIN/bin/jextract" --version
"$CBINDGEN" --version
```

Create the following short cbindgen configuration in scratch. It explains the exact conditional mapping needed by this source; it is not a checked-in generated header.

```toml
language = "C"
include_guard = "KORDA_MXC_FFI_H"
pragma_once = true
usize_is_size_t = true
[parse]
parse_deps = false
[defines]
"target_os = windows" = "MXC_WINDOWS"
"target_os = linux" = "__linux__"
"feature = test-support" = "MXC_TEST_SUPPORT"
"test" = "MXC_TEST"
```

```bash
"$CBINDGEN" --config "$RESEARCH_DIR/cbindgen.toml" --crate mxc_ffi \
  --only-target-dependencies --output "$RESEARCH_DIR/mxc.h" \
  "$MXC_SOURCE/src/ffi/mxc_ffi"
```

Generate the jextract argument list directly from `native-abi.json`: `kind=function` plus `required_in_linux_runtime=true` becomes `--include-function`; `repr_c_struct` becomes `--include-struct`; `constant` becomes `--include-constant`; and `callback` becomes `--include-typedef`. Each option receives the entry's `id`. Leave `MXC_WINDOWS`, `MXC_TEST`, and `MXC_TEST_SUPPORT` undefined. Select a temporary package, header class `MxcAbi`, and output directory under scratch. Apply the exact fail-on-drift normalization from MXC-C02. An opaque Rust handle must remain a pointer to a forward declaration, never a guessed Rust struct layout.

Regenerate the assertion consumer from the manifest rather than copying a previous output: call each required function's generated `$handle()` accessor; check each layout and field offset; and implement the seven assertion groups in E-FFM-02. The key lifetime sequence for every error-bearing operation is zero initialized out storage → native call → copy/inspect owned results → matching native destructor in `finally` → arena close. For malformed spawn, the literal request is `{}`, experimental flag is 0, and the expected status is the manifest's malformed-request constant.

Create automatic metadata by mapping pointers/callbacks to `void*`, `i32`/`u32` to `int`, `u16` to `short`, `usize` to `size_t`, and LP64 `isize` to `long`. Sort/deduplicate the complete return/argument/options tuple. Add the static consent trampoline as a direct upcall. Place metadata and the runtime-initialization/native-access properties inside the consumer JAR, then use:

```bash
"$JAVA_TOOLCHAIN/bin/javac" --release 25 -Xlint:all -Werror \
  -d "$RESEARCH_DIR/classes" @"$RESEARCH_DIR/java-sources.txt"
"$JAVA_TOOLCHAIN/bin/java" --enable-native-access=ALL-UNNAMED \
  -cp "$RESEARCH_DIR/classes" research.actual.MxcProbe "$MXC_LIBRARY"
"$JAVA_TOOLCHAIN/bin/jar" --create --file "$RESEARCH_DIR/mxc-probe.jar" \
  -C "$RESEARCH_DIR/classes" .
"$JAVA_TOOLCHAIN/bin/native-image" -O2 -J-Xmx2g --parallelism=2 \
  -cp "$RESEARCH_DIR/mxc-probe.jar" research.actual.MxcProbe "$RESEARCH_DIR/mxc-probe"
"$RESEARCH_DIR/mxc-probe" "$MXC_LIBRARY"
```

`MXC_LIBRARY` is the actual built `libmxc_ffi.so`. The consumer must use its absolute path for an owned global lookup, not a loader search path. The command shape is executable after locally regenerating the described temporary consumer; this repository intentionally contains neither that probe source nor a prebuilt JAR.

For E-FFM-03, regenerate a compact POSIX consumer from the function table in MXC-C02, first compiling a C program using `sizeof`, `_Alignof`, and `offsetof` for the three system structures and printing only the constants used by the probe. Use nonblocking pipes to reproduce the byte/backpressure, cancellation, and SIGPIPE cases above. Repeat the same Java and native-image command shape with the POSIX metadata, then run once with `MXC_LIBRARY` to reproduce the real transfer/refusal path. A changed host result requires inspecting the actual workload; do not weaken assertions to preserve the old diagnosis.

For E-FFM-01, regenerate the controlled C fixture with a native allocation counter, a 24-byte aligned result, binary echo, and a pthread callback join. Test the specified scope and exception boundaries. First attempt ordinary optimization; add the documented compiler retry option only if the recorded shared-arena compilation shape still fails. It is not required by E-FFM-02 or E-FFM-03.

## Evidence boundaries and remaining gates

| Item | Observed status | Remaining obligation |
| --- | --- | --- |
| Rust → cbindgen → jextract → Java 25 | `mechanism_verified` on Linux x86_64. | Deterministic production generator, negative drift tests, AArch64 conformance. |
| All 48 Linux descriptor handles | Executed on JVM and native executable. | Every function's behavior belongs to the full product scenario matrix. |
| Real version/errors/layouts/free paths | Executed against production `mxc_ffi`. | Broader error/lifecycle/security combinations and leak stress. |
| Static consent upcall | Valid stub allocated; Linux zero-invocation behavior verified. | Preserve this source contract on an upstream update. |
| Generic foreign-thread callback | Controlled fixture only. | Never report it as a Linux MXC callback observation. |
| POSIX nonblocking IO | JVM and default-`-O2` AOT mechanism passed. | Complete public stream/state machine and prior-pending-signal tests. |
| Positive isolated workload | `blocked_host`, exact denial preserved. | Provisioned backend host; real security and lifecycle tests. |
| AArch64 and minimum-distribution image | `not_run`. | Native execution on each declared release target. |
| Packaged/JPMS consumers | Historical separated-artifact probes in [Maven research](maven-ecosystem.md); current topology audit in [single-artifact research](single-artifact-distribution.md). | Complete single-product-JAR, both-runtime, module/codec/resource negative matrix. |

No benchmark conclusion is drawn from probe image size, one build duration, or a small byte transfer. Performance budgets require a separately specified workload, warmup, repetitions, memory accounting, and backend conditions. The measured probes resolve architecture mechanisms while leaving those product acceptance obligations explicit.
