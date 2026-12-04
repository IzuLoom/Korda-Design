# MXC-C05 — GraalVM Native Image and automatic FFM configuration

Revision: 4. Scope: Linux. Status: design candidate with executable mechanism and real-MXC ABI evidence; the complete product matrix remains a separate acceptance gate. Contract revision is independent of the future SDK release version.

## Runtime architecture

The same Java API, generated ABI declarations, static JSON codecs, owner state machines, and native engine serve HotSpot and Native Image. Do not introduce a JNI bridge or an AOT-only engine. A native executable still loads the verified `libmxc_ffi.so` distribution at application runtime. The initial product is a dynamically linked GNU/Linux executable; a fully static or musl executable requires a separate supported runtime bundle and is not inferred from successful GNU/Linux execution.

The Java language baseline is Java 25. The research distribution is GraalVM Community `25.6.5.1+2.1`, based on JDK `25.0.5.1+2-jvmci-25.6-b29`. Its upstream release is `graal-25.6.5.1`, published on 2026-11-24. The exact downloaded Linux x64 archive was verified against the official SHA-256. This is the GraalVM 25 Innovation 6 distribution on the Java 25 line; the `25.6` GraalVM version must not be confused with a Java language version or an Oracle support entitlement. [Official release](https://github.com/graalvm/graalvm-ce-builds/releases/tag/graal-25.6.5.1).

The current GraalVM `ffm-api` documentation says FFM is enabled by default and describes Linux x64/AArch64 downcalls and upcalls. The old `foreign-interface` URL still contains obsolete experimental/shared-arena restrictions. Use the versioned current page and actual binaries, not the obsolete page, when assessing support. The LLVM Native Image backend is not selected; current documentation excludes FFM there. [GraalVM 25.6 FFM documentation](https://www.graalvm.org/jdk25.6/reference-manual/native-image/native-code-interoperability/ffm-api/).

The product's portable consumer acceptance lane uses `-march=compatibility`. The tested tool's own help reports higher default CPU targets (`x86-64-v3` on AMD64 and `armv8.1-a` on AArch64), so a passing default-target executable is not evidence for an older CPU. An application may deliberately select a stronger CPU target for its deployment, but that choice is not hidden in SDK metadata. Rust runtime builds likewise do not inherit `target-cpu=native` from the build host. Each release records both CPU and libc floors and executes the required target-host gates.

An additional packaged x86_64 consumer was actually compiled with `-O2 -march=compatibility` and executed successfully with embedded native resources, the real version call, and streaming JSON assertions. This verifies the target option and current-host execution; it does not invent execution evidence on an older processor or AArch64.

## Metadata generation and placement

The sole `io.github.izuloom.korda:mxc` JAR contains both Stable/Dev code, both accepted Linux runtime trees, and this one metadata directory:

```text
META-INF/native-image/io.github.izuloom.korda/mxc/native-image.properties
META-INF/native-image/io.github.izuloom.korda/mxc/reachability-metadata.json
```

The metadata is generated from the reviewed native ABI and POSIX adapter signatures. At the MXC-only baseline, 48 Linux functions collapse to 15 distinct downcall descriptors. Counts alone do not prove coverage: the gate compares every function's canonical descriptor, options, and generated method type. POSIX descriptors extend this set; their `captureCallState` and variadic options are part of identity and cannot be dropped during deduplication.

Every downcall uses canonical C type names. Pointers are `void*`; `u16` uses the `short` carrier with unsigned range validation in Java; `usize` uses `size_t`; `isize` uses `long` on the accepted LP64 targets. Callback target layouts and pointer bounds must agree with the Java descriptor while preserving the ABI carrier.

The consent-request C ABI rejects a null presenter before applying its non-Windows result. Therefore the internal Linux path that calls this function allocates a valid static upcall trampoline, even though the upstream Linux implementation does not invoke it. Register that exact static method in `foreign.directUpcalls` with return `int` and parameters `void*`, `void*`. The stub and its context live through the synchronous native call. Every `Throwable` is caught at the trampoline and converted to `MXC_TELEMETRY_CONSENT_PRESENTER_ERROR`; none can unwind through C. A test checks both null-presenter rejection and zero invocations of a valid presenter on Linux.

Do not rely on jextract's instance-bound convenience callback allocator for this path. A single audited static trampoline makes callback metadata deterministic and prevents callback registration from depending on application lambdas or reflection discovery. A separate native-thread callback fixture tests the FFM mechanism; it is not evidence that the Linux MXC backend uses asynchronous callbacks.

## POSIX downcalls

The nonblocking fd adapter uses libc directly through FFM. It remains internal and is governed by the ownership contract. Include the exact descriptors for `poll`, `read`, `write`, `fcntl`, `sigemptyset`, `sigaddset`, `sigpending`, `sigismember`, `pthread_sigmask`, and `sigtimedwait` used by the implementation. Transferred descriptors are released exactly once through the existing `mxc_native_pipe_close` descriptor, not a competing product libc `close` path; a standalone research pipe fixture may bind libc close for its own non-MXC endpoints. The loader additionally uses `geteuid` to verify ownership before any MXC load. Its GNU C return is unsigned `uid_t`, carried as Java `int` with the same 32 bits; its Native Image metadata uses canonical `returnType: "int"`, an empty parameter list, and no errno capture. Do not put the noncanonical spelling `unsigned int` into foreign metadata. Resolve it from the platform default lookup only after checking native-access permission. Include any further helper only when its source contract and tests require it.

`fcntl` is variadic: the selected adapter consistently uses the three-`int` descriptor and `Linker.Option.firstVariadicArg(2)`, including a harmless third zero argument for `F_GETFL`. `F_SETFL` receives the updated flags as its third argument. A future two-argument form would be a separate descriptor with its own options; it cannot silently reuse the three-argument entry. Error-bearing libc calls use `Linker.Option.captureCallState("errno")`; immediately read the call's captured segment before another operation can overwrite the state. `pthread_sigmask` returns an error number directly and must not be treated as an errno-returning call.

The metadata spelling is `options.captureCallState: true` and `options.firstVariadicArg: 2`. The variable name `errno` belongs in Java's linker option; it is not a list in the JSON metadata. A function's descriptor lists the actual C arguments only, even though the resulting Java method handle also has the capture-buffer parameter. The current GraalVM FFM documentation specifies these option encodings.

`pollfd`, `sigset_t`, constants, and all relevant sizes/alignments are derived from pinned Linux system headers and verified by a C probe for each runtime target. Do not assume the glibc `sigset_t` layout applies to another libc. The adapter uses confined arenas on its owner thread and a bounded `poll` interval; it does not use shared arenas, expose OS fds publicly, or inject fds into private JDK classes.

## Initialization and native loading

Classes that retain symbol lookups, downcall handles, upcall stubs, native segments, native owners, or extraction state initialize at runtime. Scope the generated `--initialize-at-run-time` argument to the internal FFM, loader, and owner packages. Do not make all application classes initialize at runtime, and do not force a whole dependency graph to initialize at build time.

Pure DTOs, immutable Java constants, and codec tables may initialize at build time only when they do not transitively create a native address. Generated jextract descriptor accessors are not automatically pure: their nested holder can initialize a symbol and method handle at the same time. Metadata generation operates from the header/manifest, never by loading those holder classes in the image builder.

Runtime initialization chooses and verifies the platform runtime. Image building must not load a host MXC library, extract runtime resources, probe an isolation backend, mutate consent, or start a child process. A consumer image built without an available native library must still build successfully and later report a typed runtime-loading failure if its runtime bundle is missing.

## Native-access configuration

The library supplies its known FFM metadata and package initialization rules automatically. Ordinary consumers must not create a reflection configuration file, run a tracing agent, or enumerate MXC C functions.

A JVM launcher requires the Java platform's native-access permission, as specified in MXC-C02. The application also supplies that single permission when building its Native Image: `--enable-native-access=ALL-UNNAMED` for classpath packaging, or `--enable-native-access=io.github.izuloom.korda.mxc` for named-module packaging. The SDK dependency's properties deliberately omit this mode-specific permission. Maven consumer examples supply the appropriate build argument once; they do not enumerate native functions or handwrite reachability metadata.

This separation is an experimentally required choice. A dependency properties file naming both `ALL-UNNAMED` and the stable module failed the classpath Native Image build with a fatal unknown-module error on the tested GraalVM version. It is not a portable combined default. Do not introduce a private Graal feature or suppress a module-resolution failure to grant permission indirectly. This distribution also needs no public hosted Feature or additional GraalVM SDK dependency just to select resource files. The independent consumers verify `Module.isNativeAccessEnabled()` in the actual calling module, alongside successful real native calls. Permission remains explicit while foreign/resource/initialization configuration is automatic.

No blanket `--add-opens`, private-JDK reflection, or JNI configuration is required by the architecture. If a future third-party dependency needs metadata, its own contract and consumer tests must account for it. Do not silently expand reflection reachability to all classes in a package.

## Resources and JSON

The same main JAR contains `META-INF/korda-mxc/expected-runtimes.json` and
both `META-INF/korda-mxc/linux-x86_64/` and
`META-INF/korda-mxc/linux-aarch64/` runtime trees. Generate resource entries from
the final package inventory for their manifests, libraries, notices and any
declared helpers, plus the product's distribution notices. Do not use an
unrestricted classpath-resource glob. The metadata directory above is packaged
once; there are no independent SDK/runtime metadata JARs or consumer-selected
native classifiers.

The selected mechanism intentionally embeds all currently supported runtime
resources into a Native Image executable. At runtime the same internal
OS/architecture detector and verified extractor used by the JVM select exactly
one tree. The other target remains an unused embedded resource; it is neither
extracted, linked nor loaded. This increases executable/resource size, but keeps
the same one-dependency experience with deterministic automatic metadata in
classpath and JPMS modes. The jar size and per-target native byte totals are
reported by packaging/performance gates; do not claim target-only image pruning.

GraalVM's [versioned resource metadata specification](https://www.graalvm.org/jdk25.6/reference-manual/native-image/metadata/)
provides resource paths, an optional module name, and `typeReached` conditions;
it does not specify an OS/architecture selector in JSON. No invented metadata
field, application-supplied native resource flag, private API, hosted feature,
extra build-time SDK dependency, or runtime download is needed for the chosen
all-resources mechanism. Future target-only image pruning would be a separately
verified optimization, not a missing implementation decision or an acceptance
requirement for this revision.

Generate **two entries for every exact resource path**: one without a module
field for classpath consumption, and one naming `io.github.izuloom.korda.mxc`
for JPMS consumption. For example:

```json
{
  "resources": [
    {"glob": "META-INF/korda-mxc/linux-x86_64/runtime.json"},
    {"module": "io.github.izuloom.korda.mxc", "glob": "META-INF/korda-mxc/linux-x86_64/runtime.json"}
  ]
}
```

Apply that pair to every inventoried manifest, native library, helper and notice,
including both supported runtime families and the audit/distribution resources.
Deduplicate by `(module-or-unnamed, resource-path)`, never resource path alone.
Both entries live in the same product-owned metadata file; applications do not
choose configuration, add a resource JAR or declare another dependency. An
unmatched named-module entry does not require that module to exist in classpath
mode. This is separate from the mode-specific native-access argument, where an
unknown named module is an error. The fixed
[ResourcesFeature registry and scanner](https://github.com/oracle/graal/blob/db58d6521e3030e12eb3a26bfb1a92f0123c6de9/substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ResourcesFeature.java)
match resource globs by actual module without requiring an unmatched module.

Revision 3's unqualified-only rule was incorrect. In the fixed GraalVM build,
[GlobUtils.transformToTriePath](https://github.com/oracle/graal/blob/db58d6521e3030e12eb3a26bfb1a92f0123c6de9/substratevm/src/com.oracle.svm.util/src/com/oracle/svm/util/GlobUtils.java)
assigns an absent module to `ALL_UNNAMED`; it does not mean all modules. The
[E-SINGLE-02 experiment](../research/single-artifact-jvm-aot.md) records the
resulting named-module image that compiled but failed at runtime for its missing
manifest, and the paired-registration correction. Preserve this negative case
as a regression: compile and run both modes from the same candidate JAR, and
assert defining-module resource access plus verified native extraction in each.
A green image build alone cannot accept this mechanism.

Access resources through the defining SDK class/module and preserve that
identity in JPMS tests. Native Image resources are streams, not filesystem paths:
the loader validates and extracts the selected bytes using MXC-C02 before an
absolute-path FFM lookup. Applications that deliberately shade/repackage must
retain this metadata and resource inventory and their applicable notices; the
SDK itself uses ordinary JAR packaging without shading.

The JSON codec uses exact versioned model mappings and generated/static serialization entry points. It must not select classes by untrusted type names or perform runtime schema compilation. Verify all stable and Dev schema variants, optional/null distinctions, unsigned range handling, Unicode, unknown output enum values, and structured errors in the native executable. A successful trivial serialization example is not full schema coverage.

## Observed compiler limitation and disposition

The local fixture deliberately combines shared-arena allocations, repeated native-thread upcalls, scope checks, and multiple allocation shapes. GraalVM CE 25.6.5.1 failed to compile that fixture at both `-O1` and `-O2` in `SubstrateOptimizeSharedArenaAccessPhase`, reporting an uninlined `SegmentFactories.allocateNativeInternal` call. This is an observed compiler failure, not an inferred lack of all FFM support.

The builder's diagnostic recommends `-H:+EnableFallbackCompilation`. With that explicitly unlocked compiler option, the same fixture produced an ELF executable and completed all assertions. This option retries a failed method with fewer compiler optimizations. It is not a JVM fallback executable and must not be confused with the obsolete `--no-fallback` option, which this distribution reports as deprecated and ineffective.

The product owner model uses operation/owner-thread confined arenas and a process-lifetime library lookup. The real-MXC generated-binding consumer and the real POSIX adapter probe both compiled at default `-O2` without this workaround and executed successfully. The POSIX executable transferred 262144 binary bytes under backpressure, captured errno, invoked variadic `fcntl`, completed owner-thread cancellation/close, and survived broken-pipe `EPIPE` with its signal mask restored. Its real MXC native-stdio path preserved the host's backend denial. These observations support keeping the workaround out of product defaults. Preserve the shared-arena failure and its narrow workaround as a toolchain limitation; a future toolchain update must rerun that failing shape before removing the limitation. Never disable temporal-safety checks to obtain a passing build.

## Required verification matrix

| Gate | What it proves | What it does not prove |
| --- | --- | --- |
| FFM C fixture on JVM | Generated carriers, native memory, upcalls, scope rules, exception boundary. | MXC engine or isolation behavior. |
| Same fixture as Native Image | Executable FFM mechanisms and metadata under a recorded compiler configuration. | All product API or backend behavior. |
| Real MXC ABI smoke | Exact native version; every Linux descriptor resolves; all struct offsets; real errors/cleanup/platform responses. | Successful isolated workload execution on an unavailable backend. |
| Real POSIX fixture on JVM/AOT | Errno capture, variadic fcntl, poll/write backpressure, SIGPIPE handling, owner close. | Correct MXC handle/native-stdio transfer without the integration gate. |
| Independent packaged consumer | One product dependency and JAR with both runtime trees; automatic metadata in classpath/module path; both trees embedded in AOT, selected target alone extracted/loaded; no builder-local file dependency. | A different architecture or libc floor, or target-only image pruning. |
| Real backend consumer | Filesystem/network isolation, IO/PTY, lifecycle, cancellation/timeout, cleanup. | Another backend or platform not actually executed. |

Use a newly launched executable for each run. Inspect missing-native-library and missing-metadata negative cases; require failure rather than fallback. On Linux x86_64 and AArch64 separately, run the actual supported backend suite, not only compilation. Mark a required unavailable host capability as `blocked_host`, with its observed error and replay conditions, rather than `passed` or an unnoticed test skip.

The current environment's Bubblewrap workload attempt is blocked by a `NETLINK_ROUTE` permission error. The engine can report status success for launching a child that subsequently exits with code 1; preserve the distinction between an SDK invocation error and a failed workload. Do not weaken containment to make this host pass. The full execution gate remains open until run on a provisioned Linux host with the required capabilities.

## Future implementation acceptance

The future Maven product's Native Image lane is accepted only when the single published-layout product JAR builds and executes a one-dependency consumer without handwritten foreign/reflection configuration; both bundled runtime trees appear in the image resource inventory, only the detected target is extracted/loaded, and exact native identity checks work; all supported schema/API/IO/security scenarios pass; and both supported Linux architectures have execution evidence. Earlier multi-JAR experiments establish the recorded FFM/resource mechanisms, not a newly executed complete single-JAR product. The existence of this contract or a successful mechanism experiment does not authorize product implementation or publication.
