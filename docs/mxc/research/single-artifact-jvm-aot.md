# Single-artifact Maven, JVM and Native Image retry

Recorded: 2026-12-04.

## Question and evidence boundary

Experiment **E-SINGLE-02** retries the cold-cache Maven prerequisite that failed
in [E-SINGLE-01](single-artifact-distribution.md#local-bounded-probe-e-single-01),
then tests a bounded Java 25 consumer with real MXC native bytes inside one JAR.
The earlier Java 21 marker result and JVM DNS failure remain historical facts.
This experiment does not implement or publish the production SDK.

There are two separate local fixtures. The prerequisite fixture uses
`research.local:single-bundle:1.0` and two text markers. The native fixture uses
`io.github.izuloom.korda:mxc:0.2.0-probe` in a local file repository only. Neither
coordinate was uploaded. The native fixture contains one real Linux x86_64
library and one explicitly labeled AArch64 marker; it is not a complete
two-runtime release bundle.

The fixtures' small `Probe`, `DevProbe` and diagnostic record are research
interfaces. In particular, the native fixture's four-component `RuntimeInfo`
record is not the eight-component public catalog declaration. No result here
replaces whole-catalog Java/Kotlin compilation or validates all 763 declarations.

## Fixed inputs and host conditions

| Input | Exact condition |
| --- | --- |
| Source authority | Microsoft MXC `v1.1.0`, commit `c66201839d63cae2239db5e92f1f1d6076cf5181`, tree `a9d1fec57cbd89ffdc4141460fd2c60b42f37de1`; working tree clean. |
| Cargo lock | `src/Cargo.lock` SHA-256 `7e07be332414a180903765d544a58e4e2dde41c93d8b8adbfe5ec9bb3b0ae9ff`. |
| Rust/Cargo | Rust `1.93.0`, commit `254b59607d4417e9dffbc307138ae5c86280fe4c`; Cargo `1.93.0`, commit `083ac5135`. Separate task-local toolchain, registry and target directories. |
| Native build | Unmodified `mxc_ffi`, normal dev profile and default features; `cargo +1.93.0 build --locked -p mxc_ffi --lib`, two build jobs, no `test-support`. |
| Host | Linux x86_64, kernel `6.18.64`, GNU libc `2.41`, GCC `14.2.0`, OpenSSL development package `3.5.9`. This is not the Ubuntu 24.04/glibc 2.39 release-floor gate. |
| Java/Native Image | GraalVM Community `25.6.5.1+2.1`, JDK `25.0.5.1+2-jvmci-25.6-b29`; compiler release `25`. |
| GraalVM archive | `graalvm-community-jdk-25i6-25.0.5.1_linux-x64_bin.tar.gz`, SHA-256 `d792848db26f1602f0a5cf2cd9279d9a652d32ab450d891ce616c9ca67e359d0`. |
| Maven | `3.10.2`; archive SHA-256 `7d69999d218e025cf1c14691ba748a09706e47999bd505009403cef9d757c2df`, matching the earlier verified download. |
| Probe build plugins | Resources `3.5.0`, Compiler `3.16.0`, Surefire `3.6.1`, JAR `3.5.1`; Native Build Tools Maven plugin `1.1.20` for the native consumer. These are experiment pins, not a change to C07's product test-plugin pins. |
| Native-fixture dependencies | Jackson Core `tools.jackson.core:jackson-core:3.3.0` and JSpecify `org.jspecify:jspecify:1.0.0`, supplied transitively by the fixture's POM. |

The pinned [Rust toolchain](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/rust-toolchain.toml),
[FFI crate](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/Cargo.toml)
and [C ABI implementation](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/lib.rs)
remain the source authority. The tool distribution and FFM mechanisms are
described in [the earlier Java 25 research](ffm-aot.md) and
[C05](../contracts/MXC-C05-native-image.md).

### Native binary identity

The actual rebuilt `libmxc_ffi.so` has **84,327,464 bytes** and SHA-256
`b84c167ba7898e1c3c08b0f81db74c0729065d1a57d4cf10bfc8fae5125a7c5e`.
It is a dynamically linked x86_64 ELF shared object with debug information,
not stripped. Its build ID is `4b96d3acb5acedfe896202b1aba025920e3253b7`.

All **48** `mxc_*` dynamic exports exactly match the
[`required_in_linux_runtime` function set](../manifests/native-abi.json); no
`mxc_test_` export is present. A local native version call returned `1.1.0`.
Direct ELF dependencies are `libssl.so.3`, `libcrypto.so.3`, `libgcc_s.so.1`,
`libc.so.6` and `ld-linux-x86-64.so.2`; all resolved on this host. These are
binary identity and loadability observations, not proof of isolated workloads,
an optimized release build or cross-host reproducibility of debug bytes.

## Maven prerequisite diagnosis and retry

The earlier failure occurred because the Maven JVM attempted direct hostname
resolution without using the execution environment's existing HTTP CONNECT
proxy. HTTP readback succeeding in another tool did not establish Maven success.
The retry translates the currently supplied `HTTPS_PROXY`/`HTTP_PROXY` and
`NO_PROXY` settings into a **new temporary Maven settings file for each Maven
invocation**, then passes it with `--settings`. The proxy endpoint is read
again for every invocation because the execution environment may replace it.
No fixed port, repository mirror, credential or local settings file becomes a
product input.

The downloaded GraalVM's default trust store then produced a PKIX trust failure
for the existing proxy path. The successful Java 25 Maven retry selected the
already installed Java CA store with
`-Djavax.net.ssl.trustStore=/etc/ssl/certs/java/cacerts` in that process's
`MAVEN_OPTS`. Certificate-chain and hostname verification remained enabled.
No certificate was imported, no CA store was edited, no insecure TLS option was
used, and no host resolver or security policy was changed.

The marker producer and independent marker consumer both completed Maven
`package` from separate initially empty local repositories. Their compiled
classfiles have major version **69**. The independent consumer passed both
classpath and JPMS launches with the one fixture dependency, both marker
resources and the Dev probe package present. The marker JAR SHA-256 is
`3279d1bd3276928baaf7f43118e71a56a0fc1563304c0b9f3dfd6e20f49e203c`.
This closes the bounded Maven/Java 25 prerequisite; those marker runs do not
establish FFM or Native Image behavior.

The first real-native producer attempt resolved dependencies but failed Java
compilation because the research source imported the Jackson factory from the
wrong package. The corrected fixture uses
`tools.jackson.core.json.JsonFactory`. Its corrected producer and independent
consumer each subsequently passed from a separate empty repository. This result
does not relabel the first failed compilation or a warm retry as a cold success.

## Native fixture and assertions

One parent-free producer POM builds a normal JAR named `mxc-0.2.0-probe.jar`.
Its JPMS module is `io.github.izuloom.korda.mxc`, requiring `tools.jackson.core`
and `requires static transitive org.jspecify`. It exports the probe's root and
Dev packages, while its `internal` package remains unexported. The independent
consumer has its own POM and module, and declares just that one direct fixture
dependency. There is no parent, BOM, Dev or platform artifact.

The producer packages these three explicitly enumerated resources:

| Path | Purpose |
| --- | --- |
| `META-INF/korda-mxc/linux-x86_64/native/libmxc_ffi.so` | The actual native binary identified above. |
| `META-INF/korda-mxc/linux-x86_64/probe-manifest.json` | Fixture-only manifest identifying source, version, resource, byte size and native digest. Its complete UTF-8 bytes are bound by a compiled digest. |
| `META-INF/korda-mxc/linux-aarch64/probe-target-marker.txt` | Text beginning `MARKER ONLY:`; proves presence of a second resource family, with no AArch64 native claim. |

The exact fixture manifest SHA-256 is
`fae934f95979b9e76b9adb3f60ac948453fabae2cb681503f9b2a8fb15457e85`.
This small manifest is deliberately not C06's complete production runtime
manifest or audit inventory.

The probe checks native-access permission in its defining module, rejects
image-build-time native loading, verifies the complete manifest digest and
native resource digest, and reads both resource families through the defining
class. For each run it creates only `linux-x86_64` below a new private extraction
directory, writes a new library file, verifies the extracted digest, and checks
that no AArch64 directory was created. It opens the absolute selected path
through `SymbolLookup.libraryLookup` with a process-lifetime arena. This is a
bounded extraction fixture, not C02's complete production cache, locking,
ownership, symlink, duplicate-runtime or classloader implementation.

The reviewed ABI manifest supplies all 48 binding declarations, which collapse
to 15 distinct downcall metadata descriptors on this target. Metadata also
declares one static direct upcall with signature `int(void*, void*)`. Both
`reachability-metadata.json` and `native-image.properties` reside in
`META-INF/native-image/io.github.izuloom.korda/mxc/`. The initial resource entries
named the three paths without a module qualifier, following C05 revision 3.
The properties contain only the fixture's internal package runtime-initialization
rule; native-access permission is supplied explicitly by the application. The
JPMS image result below exposes a flaw in that initial resource rule.

The executable assertions resolve all 48 native handles, then exercise only
the following bounded behavior:

- `mxc_version` returns `1.1.0` without freeing its borrowed string.
- Backend/platform JSON is read, parsed with Jackson and freed with
  `mxc_string_free`.
- Sixty-four malformed `mxc_spawn_json` calls return the expected error and no
  sandbox handle; every `mxc_error_detail_free` clears the four pointer slots.
- Linux consent and policy return raw `not-applicable` strings; consent status
  is JSON; no prompt is needed. A null presenter is rejected. A valid static
  presenter stub is accepted, the consent result contains `notApplicable`, and
  the presenter is never invoked on this Linux path.
- The defining module has native access; the selected runtime and version are
  returned to an independent consumer that also references the Dev probe.

Allocating an upcall stub is not native-thread callback delivery. Resolving 48
handles is not execution of 48 native behavioral scenarios. This fixture does
not regenerate jextract output or repeat all five layout/20 offset checks from
the earlier ABI experiment.

## Runtime results

The initial native fixture's main JAR has **20,662,835 bytes** and SHA-256
`524e04b9e28134e7961f756a44fad010e2c1a35a828b25bbfffcae626954d9e3`.
The independent consumer's resolved product JAR is byte-identical to the
producer output. There is no separately selected native artifact. Build times
and probe sizes are observation conditions, not product performance results.

Evidence for the successful rows is **mechanism_verified**; the independent
compilation additionally supplies a bounded **consumer_compiled** result.
The historical failed execution remains **failed**, with its verified
correction recorded separately.

### Initial JAR with three unqualified resource entries

| Run | Current result | Claim boundary |
| --- | --- | --- |
| Corrected real-native producer, empty Maven cache | Passed, exit 0; initial cache entry count 0. | Java 25 compilation and packaging of the fixture, without seeded plugins or dependencies. |
| Independent real-native consumer, separate empty Maven cache | Passed, exit 0; initial cache entry count 0. | The one declared product dependency resolves transitives from its POM; producer outputs enter only through the local file repository. |
| Real-native classpath JVM | Passed, exit 0. | All listed assertions, 48 handles/15 descriptors and 64 error cleanups; both resource families readable, only x86_64 extracted. |
| Real-native JPMS JVM | Passed, exit 0. | The same assertions in the named SDK module with explicit module permission. |
| Initial Maven Native Image build and fresh executable run | Passed, both exit 0. | Classpath image consumed automatic FFM/resources/runtime-init configuration and passed the same real-native/resource assertions. |
| Initial named-module Native Image build | Passed, exit 0; no native extraction during image building. | Compilation alone did not establish a usable native executable. |
| Initial named-module executable run | Failed, exit 1: the bundled probe manifest could not be found; extraction directory remained empty. | The unqualified-only resource rule did not preserve resources for access through the named SDK module. |

The image configuration was ordinary `-O2 -march=compatibility`, with
`-J-Xmx2g --parallelism=2`. The shared-arena compiler workaround from E-FFM-01 is
not part of this fixture. An image build alone never counts as a successful
executable run. These runs do not claim unexecuted tampering, missing-permission
or complete production-loader negative cases.

The JVM and image-executable runs used fresh private execution/extraction
directories and cleared `LD_LIBRARY_PATH` and `LD_PRELOAD` for that child
process. None received an external MXC library path. The JVM launch paths and
Native Image build paths included the resolved fixture JAR, Jackson JAR and
JSpecify JAR. Executable launches used the standalone ELF with no Java classpath;
it read its own embedded resources on the recorded host. This experiment did
not repeat the earlier optional-annotation-dependency absence case.

### Named-module resource failure and verified correction

The initial classpath image built through the Maven plugin and executed all
listed assertions successfully. The initial JPMS image compiled successfully
with automatic foreign metadata and runtime initialization, but its first
actual execution failed with
`MISSING_BUNDLED_RESOURCE:META-INF/korda-mxc/linux-x86_64/probe-manifest.json`.
No library was extracted or loaded. The image builder's resource report omitted
the native-sized resource payload. Both the failed run and the successful JVM
runs refer to the initial JAR digest above; a later corrected JAR cannot replace
this observation.

This directly refutes C05 revision 3's assumption that entries without a module
qualifier work for both packaging modes. The fixed GraalVM implementation's
[resource trie conversion](https://github.com/oracle/graal/blob/db58d6521e3030e12eb3a26bfb1a92f0123c6de9/substratevm/src/com.oracle.svm.util/src/com/oracle/svm/util/GlobUtils.java)
maps an absent module to `ALL_UNNAMED`, rather than all modules. This source
rule explains the observed split between the two execution modes.
A verified correction emits an unqualified entry and a module-qualified entry
for every exact resource
path in the same dependency's metadata. It retains one product JAR, standard
GraalVM resource metadata, application-owned native-access permission and runtime
selection. The same corrected JAR passed both image modes below. The resource
rule needs no hosted Feature, handwritten consumer metadata or platform artifact.

### Corrected JAR with paired resource entries

The corrected fixture JAR has **20,662,854 bytes** and SHA-256
`0e69e9af97fc0ae5ca9f7ef02171ba86c858fdc9b8aac7937cae023d2a1a5fc9`.
Its three resource paths now generate **six** metadata entries: for every path
`P`, one `{"glob": P}` entry and one
`{"module": "io.github.izuloom.korda.mxc", "glob": P}` entry. The native binary,
fixture manifest and resource-family boundaries remain unchanged. This local
candidate has its own cold-cache results; none is inferred from the earlier
JAR's successful builds. Resource-entry identity includes module and path;
deduplicating by path alone would discard the required pair.

An entry-by-entry ZIP comparison found that only
`META-INF/native-image/io.github.izuloom.korda/mxc/reachability-metadata.json`
changed between the two JARs. Class bytes, native bytes, fixture manifest and
initialization properties were identical. All fixture classfiles have major
version 69. This isolates the corrected registration rule without asserting a
full product build or universal compiler behavior.

| Run of corrected JAR | Current result | Claim boundary |
| --- | --- | --- |
| Producer with a new empty Maven repository | Passed, exit 0; initial entry count 0. | Actual corrected JAR built without seeded dependencies or plugins. |
| Independent consumer with another empty Maven repository | Passed, exit 0; initial entry count 0. | Resolved corrected main JAR is byte-identical to the new producer output; single direct product dependency. |
| Classpath JVM | Passed, exit 0. | All native assertions; both resource families readable and only x86_64 extracted. |
| JPMS JVM | Passed, exit 0. | The same assertions with the named SDK module. |
| Maven classpath Native Image build and executable | Passed, build and fresh run both exit 0. | Same native/resource assertions; the unmatched named-module entries do not break classpath consumption. |
| JPMS Native Image build and executable | Passed, build and fresh run both exit 0. | No build-time extraction; named-module resource access and all native assertions succeed, with only x86_64 extracted. |

Both corrected executables have **99,223,872 bytes**. The classpath executable
SHA-256 is `6b2cb7d5ec01765831fbf0f2f047680baf670fe83e1794008e74485361807dc9`;
the JPMS executable SHA-256 is
`6878d2038fc7cbbc5576a222b95d501c2b098da1d2095df7eacbdd40cb48adc0`.
They are distinct images built from the same corrected dependency JAR, each
executed separately. These sizes include a debug native library and are not a
production footprint estimate.

The producer and independent consumer packaging runs started with empty Maven
repositories. The later Maven Native Image goal used the already populated
consumer repository and downloaded its remaining build-tool dependencies;
its successful image build is not described as another cold-cache packaging
run. The direct JPMS image used that same consumer's resolved dependency bytes.

Both image build reports registered 13 internal downcalls and one upcall;
the actual executables still resolved all 48 manifest functions with the
fixture's 15 canonical descriptors. The builder's further descriptor
canonicalization is consistent with the [earlier ABI experiment](ffm-aot.md).
Its reported count is not a replacement for per-function descriptor coverage.

### Native Build Tools metadata boundary

The Maven plugin retains its normal automatic reachability-metadata repository
behavior. Its resolved repository ZIP is supplied through the `1.1.20` plugin
line and reports repository version `1.0.23`; it selects the
`tools.jackson.core/jackson-core/3.0.0` and `org.jspecify/jspecify/1.0.0`
configuration directories for the actual Jackson `3.3.0` and JSpecify `1.0.0`
dependencies. These are standard automatically resolved third-party metadata,
not an SDK entry or handwritten consumer configuration. The plugin does pass
these directories to Native Image. The SDK's FFM, resource and initialization
entries still come from the sole product JAR.

The separate direct JPMS image command supplies no
`ConfigurationFileDirectories` argument at all. Record these two builder paths
as they actually run; do not claim that this experiment disabled the Maven
plugin's metadata repository or that both builders received identical command
lines.

## Reconstructing the experiment locally

All work belongs in new scratch directories outside Design and Plan. Keep
experiment code, generated bindings, tool downloads, Maven repositories, native
outputs and logs local. The local generator is intentionally not a deliverable;
reconstruct the bounded fixture from the specification above and the maintained
ABI manifest. No publishing command, remote artifact store or release
credential is required.

1. Check out the full fixed upstream commit. Install Rust `1.93.0` and the exact
   verified Java/Maven distributions. Preserve an untouched upstream tree and
   separate `CARGO_HOME`, `RUSTUP_HOME` and `CARGO_TARGET_DIR`. From upstream
   `src/`, run the build below, then compare exports against every required
   Linux function in `native-abi.json`. Record the newly produced native digest;
   do not assume a separate debug build is byte-identical.

   ```bash
   CARGO_BUILD_JOBS=2 cargo +1.93.0 build --locked -p mxc_ffi --lib
   ```

2. Construct the two parent-free POMs and the module declarations specified
   above. Set `maven.compiler.release` to `25`, UTF-8 source encoding and
   `project.build.outputTimestamp` to `2026-12-04T00:00:00Z`. Pin the listed
   plugins and dependencies. The producer has no executable `Main-Class`.
   The consumer's module requires only `io.github.izuloom.korda.mxc`.

3. Copy the actual x86_64 library and add the explicit AArch64 marker. Serialize
   the fixture manifest once with the recorded identity fields; compile its
   exact digest and the native digest into the fixture. Implement the bounded
   loader and assertions above. Use the ABI manifest's parameter/return types
   to generate the 48 `FunctionDescriptor` declarations and matching foreign
   metadata; pointers map to `ADDRESS`/`void*`, 32-bit values to `JAVA_INT`/`int`,
   unsigned 16-bit values to `JAVA_SHORT`/`short`, LP64 `usize` to
   `JAVA_LONG`/`size_t`, and `isize` to `JAVA_LONG`/`long`. Verify the expected 15
   distinct descriptors. Add the static direct-upcall metadata and the three
   exact resource paths. Unqualified-only entries reproduce the initial JPMS
   failure; the verified correction pairs each with an entry qualified by
   `io.github.izuloom.korda.mxc`. Keep the two candidate JAR identities separate.
   Do not introduce private GraalVM features or external tracing-agent metadata.

4. Set `JAVA_HOME` and `GRAALVM_HOME` to the verified GraalVM installation. Set
   the process-local `MAVEN_OPTS` trust-store property only when the same
   environment trust-store prerequisite applies. For each invocation generate
   a new restrictive temporary settings file from the existing HTTP proxy and
   nonproxy environment values, use Maven `--settings`, then remove that file.
   Keep credentials out of logs and formal records. Do not copy a stale proxy
   port from this experiment.

5. Ensure two separate Maven cache directories do not exist or are empty.
   Run producer `package` with the first cache. Copy only its resulting POM and
   main JAR to the ordinary local repository path
   `io/github/izuloom/korda/mxc/0.2.0-probe/`, with locally calculated checksum
   sidecars. The consumer POM names that local file repository and its single
   dependency; it must not reference the producer source tree or target path.
   Run consumer `package` with the second cache. Inspect the resolved artifact
   and dependency graph and compare JAR hashes. The command form is:

   ```bash
   "$MXC_MAVEN/bin/mvn" --settings "$MXC_INVOCATION_SETTINGS" -B -ntp \
     -Dmaven.repo.local="$MXC_EMPTY_CACHE" -f "$MXC_PROJECT/pom.xml" package
   ```

6. Launch the independent consumer once on classpath with
   `--enable-native-access=ALL-UNNAMED`, and separately with `--module-path` and
   `--enable-native-access=io.github.izuloom.korda.mxc`. Use the resolved consumer,
   SDK, Jackson and JSpecify JARs, matching the actual run. Supply
   `-Dprobe.extract.dir` naming a new private
   directory for each run. Assert the native and resource results above, and
   inspect the extracted library hash and absence of an AArch64 directory.

7. Configure the independent consumer's Native Build Tools plugin with its
   application main class, image name, explicit classpath native permission,
   `-O2`, `-march=compatibility`, `-J-Xmx2g` and `--parallelism=2`. Invoke
   `org.graalvm.buildtools:native-maven-plugin:1.1.20:compile-no-fork` through the
   same per-invocation Maven setup. The dependency JAR supplies foreign,
   resource and initialization metadata automatically. Run the resulting
   executable from a separate directory with a new private extraction root.
   Record JVM startup, image build and executable results separately.

8. For the separate JPMS image case, invoke `native-image` with the resolved
   JAR module path and `--module research.independent.consumer/research.independent.Consumer`,
   granting native access to the named SDK module and retaining the same image
   options. Run the new executable independently. Do not infer this result
   from the Maven plugin's classpath executable.

Only these reconstruction conditions and concise outcomes belong in the formal
record. Product secure-cache, missing-resource/tampering, concurrency, complete
runtime inventories and real backend cases retain their separate C02/C07 gates.

## Contract impact and remaining acceptance

This retry tests the already selected one-artifact mechanism. It does not change
the sole external product coordinate, runtime IDs, manifest format, API
signatures, Schema/security semantics or explicit native-access boundary.
[C04 revision 3](../contracts/MXC-C04-schema-security-linux.md) and
[C07 revision 2](../contracts/MXC-C07-testing-product-ci.md) retain their current
semantics. [C05 revision 4](../contracts/MXC-C05-native-image.md) replaces the
incorrect revision 3 unqualified-only resource rule with the verified paired
registration. The regression gate must build and run both image modes from the
same candidate JAR, then check defining-module resource access and selected
native extraction; a passing image compilation alone is insufficient.

The complete single-JAR API/Kotlin consumer suite, production loader, every
schema/API/IO/security case, real AArch64 runtime, minimum distribution and CPU
floors, release-grade packaging and the positive isolated workloads remain
separate acceptance requirements. No positive isolation test was rerun here;
the earlier `NETLINK_ROUTE` host restriction remains recorded in the
[native experiment record](native-experiment-record.md). The new debug library
does not replace earlier source-suite, generated-binding or POSIX evidence.

Plan must pin the actual Design integration commit containing this record and
update its canonical handoff with actual PR/check identities. Product work
remains `planned_candidate` with `implementation_authorized: false`.
