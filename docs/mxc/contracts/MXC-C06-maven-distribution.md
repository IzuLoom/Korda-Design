# MXC-C06 — Single Maven artifact, embedded runtimes, and release acceptance

Revision: 6. Scope: Linux distribution and macOS arm64 qualification. Status: design candidate. Product implementation and publication are not authorized by this research contract. The future Maven SDK release version is not this contract revision.

## Coordinate and module responsibilities

The sole public product coordinate is **`io.github.izuloom.korda:mxc`**. An
application declares one dependency and one version. The main JAR contains the
Stable API, explicitly opted-in Dev API, private FFM/codec/owner implementation,
automatic Native Image metadata, and every supported native runtime. A facade
that transitively retrieves other Korda SDK/runtime artifacts does not satisfy
this contract. There is no public runtime artifact, Dev artifact, BOM, OS/CPU
classifier, or parent POM for this product.

The existing repository and immutable Maven Central `0.1.0` release already use
this coordinate for a small Hello example. They do not contain the researched
MXC engine or prove its runtime behavior. The first complete SDK version is
planned as `0.2.0`, subject to all implementation and release gates. Its explicit
pre-1.0 migration removes the bootstrap `HelloWorld` example as specified by
MXC-C01; it must not overwrite `0.1.0` or pretend that the bootstrap already
implemented this SDK. The read-only repository, published-POM/JAR, and example
inspection is recorded in [single-artifact research](../research/single-artifact-distribution.md).

| Product path | Published identity | Responsibility |
| --- | --- | --- |
| `modules/mxc/pom.xml` | `io.github.izuloom.korda:mxc`, packaging `jar` | Independent POM with its own version, dependencies, pinned plugins, and publication metadata; no project parent. |
| `modules/mxc/src/main/java/` | JPMS module `io.github.izuloom.korda.mxc` in that JAR | Stable and Dev declarations, private loader/owners/diagnostics, static codecs and FFM bindings. |
| `modules/mxc/target/native-runtime/<runtimeId>/` | Internal build output only | Verified native files and the complete per-target manifest before Java compilation. |
| `modules/mxc/target/generated-resources/runtime/` | Resources in the same main JAR | Both runtime trees and the trust audit catalog; copied without filtering. |
| Root `pom.xml` | Private reactor only | Aggregation and repository orchestration; installation and deployment skipped, not inherited by the product POM. |
| `eng/generate`, `eng/native`, `eng/ci` | Not published | Binding/schema generation, native builds and build orchestration. |
| `tests/consumer`, `tests/integration` | Not published | Independent JVM, Kotlin, module-path, and Native Image applications. |

The one JPMS descriptor exports the Stable and Dev public packages fixed by
MXC-C01. Dev remains an explicit authoring/entry-point choice; resolving the JAR
never enables Dev policy or changes default isolation. Internal SPI packages are
unexported and shared within this module. There is one native loader and one
process/stream owner implementation. Kotlin consumes these Java classes without
a Kotlin runtime or coroutine library requirement in the product.

The JAR depends on `tools.jackson.core:jackson-core:3.3.0` for streaming JSON
parsing and writing. It does not depend on Jackson Databind, expose Jackson types,
discover object models reflectively, or implement a replacement tokenizer.
Static codecs own field mapping, duplicate detection, limits and schema semantics
under MXC-C04. Jackson Core remains an ordinary transitive Maven dependency; one
Korda product dependency does not mean a shaded archive of every third-party
library. Its notices belong in the Java dependency/license inventory.

The module also uses `org.jspecify:jspecify:1.0.0` at Maven compile scope and
`requires static transitive org.jspecify`. Public packages are `@NullMarked`;
intentional nullable values are explicit. Consumers and Kotlin nullability
analysis receive the annotation metadata without requiring a JSpecify execution
framework. MXC-C01 owns the consumer/nullness gate.

Both `linux-x86_64` and `linux-aarch64` runtime resources belong in every complete
SDK JAR. Each target must pass its individual gates before release. These names
are internal `runtimeId` values, not Maven classifiers or user configuration.
The SDK detects the OS/architecture, checks the applicable libc/ELF/dependency
requirements, and extracts and loads only the matching runtime. An application
does not declare an OS profile, BOM import, platform detector plugin, native
package, Rust toolchain or C compiler. Maven resolves the one ordinary JAR; the
SDK performs platform selection at runtime.

A named-module application places the same JAR and its Java dependencies on the
module path. No data-only classpath JAR or second `requires` directive is needed.
A classpath application uses that same product JAR. Both modes retain the single
Java native-access permission described by MXC-C02. The optional administrator-
provided expanded runtime directory remains an advanced deployment mechanism
with the same compiled trust checks, not another Maven consumption requirement.

Future Windows support adds reviewed runtime identities, native files, platform
loading/security rules and acceptance gates inside the same coordinate and JPMS
module. It does not introduce another public artifact or consumer classifier.
This Linux contract rejects Windows, musl and unsupported architectures today;
no Windows implementation or behavior is authorized or implied by that extension
policy.

## Version and publication identity

One Maven version fixes the entire Java/native/schema cohort. Native-only,
metadata-only and Dev-only changes still require a new immutable product version.
Stable API compatibility and explicit Dev compatibility rules remain separate
contracts within that version; there is no independently resolvable Dev/runtime
version to align through a BOM. Existing cached libraries remain identified by
the exact version and manifest hash rather than a mutable “current” native file.

Retain the inspected root/product development POM value `0-SNAPSHOT`; it is not
a Central release. A disposable local candidate or separately authorized release
checkout uses the existing release-version materializer, migrated under C07's
single CI implementation, to stamp the chosen concrete candidate version first.
Only then generate native manifests, `RuntimeExpectations` and the final JAR.
Their `sdkVersion` comes from that same effective product POM version. Never
hardcode the proposed `0.2.0`, use the document's `0.2.0-design` API identity as a
Maven version, or generate trust values before the candidate version is fixed.
The root reactor remains `0-SNAPSHOT` and unpublished throughout.

The public release consists of the main JAR and its POM, standard `sources` and
`javadoc` attachments, signatures and checksums at the same GAV. These tooling
attachments are not additional product dependencies. Build-only projects,
private parent metadata, per-platform native JARs and BOM modules must not appear
in the release bundle or the product's dependency graph. A separate fresh-cache
consumer must resolve the published POM without the source checkout, root POM,
private repository or local reactor installed. The product POM therefore contains
concrete versions and complete dependency metadata, with no unresolved inherited
properties. Standard third-party dependencies are allowed and recorded.

## macOS arm64 qualification cohort

Use the same GAV and JPMS module for local qualification. The macOS bundle has
runtime ID `macos-aarch64`, target `aarch64-apple-darwin` and shared library
`native/libmxc_ffi.dylib`. Record `libSystem` in `libc.family` and the measured
Mach-O minimum deployment version in `libc.minimumVersion`. Apply the C02 trust
and extraction checks to this bundle. Generate the C05 named and unnamed
resource registrations for each runtime present in the candidate.

The local macOS-only candidate contains that one bundle. A combined candidate
contains the macOS bundle and both Linux bundles. In each case the compiled
trust table and audit catalog cover exactly the bundled runtimes. Distinguish
these local artifacts by digest and use separate local Maven repositories for
different artifacts with the same version. The existing Linux cohort contains
both Linux bundles. C07 defines matching-host execution for each profile.

## Runtime manifest and paths

The Linux cohort uses this layout for both accepted Linux runtimes:

```text
META-INF/korda-mxc/<runtimeId>/runtime.json
META-INF/korda-mxc/<runtimeId>/native/libmxc_ffi.so
META-INF/korda-mxc/<runtimeId>/bin/<required-helper>
META-INF/korda-mxc/<runtimeId>/licenses/<component-notice>
META-INF/korda-mxc/expected-runtimes.json
META-INF/native-image/io.github.izuloom.korda/mxc/native-image.properties
META-INF/native-image/io.github.izuloom.korda/mxc/reachability-metadata.json
```

`runtime.json` is UTF-8, has a versioned schema, and contains no absolute build paths. [The maintained format Schema](../../../schemas/runtime-manifest-v1.schema.json) defines its structural grammar. The authoritative field definitions and additional semantic checks are:

| Field | Type and constraint | Meaning |
| --- | --- | --- |
| `schemaVersion` | Integer, exactly `1` | Manifest grammar version. |
| `sdkVersion` | Exact Maven version string | Version of the complete single-artifact SDK. |
| `nativeVersion` | Exact MXC package version string | Expected `mxc_version()` response. |
| `upstreamCommit` | Forty lowercase hexadecimal digits | Source commit used to build the native engine. |
| `runtimeId` | `linux-x86_64`, `linux-aarch64` or `macos-aarch64` | Internal resource and target identity. |
| `targetTriple` | Exact Rust target triple | `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu` or `aarch64-apple-darwin`, matching the runtime ID. |
| `libc` | Object with `family` and `minimumVersion` | Measured and accepted runtime libc floor; it is not guessed from a build-host label. |
| `abiManifestSha256` | Sixty-four lowercase hexadecimal digits | Fingerprint of the canonical ABI manifest used for this binary. |
| `nativeFeatures` | Unique, sorted array of strings | Native Cargo features; production excludes `test-support` and unnecessary Windows features. |
| `files` | Nonempty array of file descriptors | Every bundled native file and required helper. |
| `systemDependencies` | Array of dependency descriptors | External packages/capabilities needed for each backend. |
| `licenses` | Nonempty array of notice descriptors | Distribution terms and required retained notices. |

A file descriptor contains `path`, `role`, `sha256`, and `executable`. `path` is relative to the runtime root, uses `/`, and rejects absolute paths, empty segments, `.` and `..`. Allowed roles are `shared-library`, `helper`, and `notice`. The native library has role `shared-library`; helpers have `executable: true`, while shared libraries and notices have `executable: false`. The flag controls the extracted file execute bit, not whether a shared object's code is mapped by the loader. Hashes identify the exact uncompressed bytes. A loader never executes a file whose hash has not been checked.

A system dependency descriptor contains `backend`, `component`, `requirement`, and `probe`. The backend is `runtime`, `bubblewrap`, or `lxc`; `probe` is a known internal probe ID, never a shell command obtained from an artifact. It describes an observable requirement such as an executable version, kernel feature, or configured service. It must distinguish unavailable, present but prohibited by host policy, and operational states. A notice descriptor contains `component`, `version`, `licenseExpression`, `noticePath`, and `sourceUrl`. SPDX expressions are used only when the actual dependency license has been verified.

The parser additionally rejects duplicate object keys, duplicate file paths, unsorted/repeated native features, unknown probe IDs, conflicting runtimeId/triple pairs, and notices whose `noticePath` is not a declared `notice` file. Require exactly one shared-library entry at the target path, `native/libmxc_ffi.so` on Linux or `native/libmxc_ffi.dylib` on macOS. Validate the accepted libc floor, exact identity pairing, and every referenced file hash. A JSON Schema pass cannot perform these archive/semantic checks and is not sufficient for loading. Unknown manifest fields are rejected at format revision 1; a format extension requires a reviewed compatible parser/version change.

The format remains version 1 because no production runtime manifest has been
released. This candidate revision replaces the old `classifier` field with
`runtimeId`; the old field is rejected, not silently accepted as an alias. A
later shipped-format change requires an explicit compatibility decision.

Automatic resource metadata in the same JAR includes the audit catalog and each
manifest/native/helper/notice resource in every bundled runtime tree. Generate
exact include entries from the final inventory, not an unrestricted classpath
wildcard. Native Image therefore contains all bundled runtimes under the same paths;
only the detected target is extracted or loaded. This intentional image-size
tradeoff avoids an extra application setting or private GraalVM feature. It is
not a claim of target-only image pruning. See MXC-C05 and the official
[Native Image build configuration](https://www.graalvm.org/jdk25.6/reference-manual/native-image/overview/BuildConfiguration/).

### Trust catalog and generation order

The same main JAR also contains `META-INF/korda-mxc/expected-runtimes.json`, with the grammar in [expected-runtimes-v1.schema.json](../../../schemas/expected-runtimes-v1.schema.json). It records `schemaVersion: 1`, the exact `sdkVersion`, `nativeVersion`, `upstreamCommit`, `abiManifestSha256`, and `runtimes`, whose keys match the bundled runtime IDs and each contain a `manifestSha256`. The digest covers the corresponding complete runtime manifest's original UTF-8 bytes, not a reserialized JSON value.

`abiManifestSha256` uses MXC-C02's fixed complete-manifest canonicalization: reject duplicate JSON keys, sort object keys, preserve array order, emit ASCII-escaped compact JSON via `json.dumps(..., sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)`, encode UTF-8 without BOM or final newline, and hash those bytes. No field is discarded. This normalized ABI identity and the exact-byte runtime-manifest digest are deliberately distinct calculations.

Generate a package-private `RuntimeExpectations` Java constant table from the same inputs. Its expected manifest digests are the loader's trust anchor; the audit JSON resource is not an alternate authority that a same-path resource in another JAR can replace. Include the audit resource in automatic AOT resource metadata, but native-loading decisions use the compiled constants. Replacement of trusted SDK/application code is outside this artifact-integrity boundary.

The producer sequence is fixed: build/verify each native target; assemble its files and complete manifest under `modules/mxc/target/native-runtime/<runtimeId>/`; hash those final manifest bytes; generate the Java expectations under `modules/mxc/target/generated-sources/runtime/` and copy the verified resource trees and the audit catalog under `modules/mxc/target/generated-resources/runtime/`; compile/package the one SDK JAR; then verify that exact artifact from an independent consumer. Native files may be reused only through a verified cache keyed by source, lockfile, compiler/target/features and build-image identity. A Java-only change does not require recompiling unchanged Rust, but the exact release manifests/catalog must still be regenerated together. This order is implemented by `eng/native/` and `eng/generate/`; do not make core compilation race the runtime manifest writers or create a Maven dependency cycle.

`ClientOptions.runtimeDirectory` accepts only the already expanded selected runtime bundle described by MXC-C02 and is checked against this compiled trust table. It is not an unchecked native-library path and is not a configurable extraction root. The ordinary default is the private XDG cache location and exact permission/atomic-publish algorithm in MXC-C02.

## Linux native build and system dependency policy

Ubuntu 24.04 is an example CI host, not a required distribution or an additional acceptance gate. GNU/Linux x86_64 and AArch64 form the Linux cohort. For release or promotion, build both targets, execute each on a matching CPU and record the actual distribution, kernel, CPU, libc and dynamic-library versions. A working Debian host is eligible for Linux evidence. Cross-compilation remains build evidence rather than matching-AArch64 execution evidence.

The current local integration on the `mxc` branch requires both real native
builds and both verified ELF and manifest inventories in the single candidate
JAR. Execute the host-matching library, ordinary JVM consumers and Native
Image consumers on the available Linux host. Use the same candidate JAR digest
for classpath and JPMS. Record both runtime digests and identify the one used
for execution. The other architecture can satisfy this integration stage
through cross-build and binary inspection. Matching-host execution for that
architecture remains part of release or promotion. The
[C07 local Linux profile](MXC-C07-testing-product-ci.md#current-local-linux-integration)
defines how to record backend capability and outstanding checks.

Ubuntu's [24.04 release notes](https://documentation.ubuntu.com/release-notes/24.04/) document glibc 2.39 and restricted unprivileged user namespaces under AppArmor; its [OpenSSL package notice](https://ubuntu.com/security/notices/USN-6663-3) documents the OpenSSL 3 line. Therefore an Ubuntu version match alone does not prove Bubblewrap is operational. A provisioned test/deployment host must have an appropriate backend security profile and namespace capabilities. The SDK reports the observed denial and never globally disables AppArmor or user-namespace restrictions to turn a probe green.

An internal Linux runtimeId selects a CPU-specific GNU binary. Compatibility is determined by that binary's measured ELF loader, libc symbol requirements, OpenSSL ABI and the actual backend prerequisites, rather than a distribution-name equality check. Record a reproducible build-image identity or the actual host/toolchain provenance. The manifest records the produced binary's real minimum libc requirement; no constant glibc 2.39 floor is inferred from an example host. A musl host cannot load an incompatible GNU binary and must receive an actionable unsupported-runtime diagnosis. This binary compatibility check does not reinstate a distribution gate.

Build the upstream Rust engine from the exact commit using its locked dependencies and toolchain. Preserve its C ABI and behavior. Compile `mxc_ffi` without `test-support`. The selected Linux path calls the Rust backend in-process; `lxc-exec` is a CLI and is not a required SDK sidecar. Leave the optional helper section empty for this baseline. Do not introduce a replacement sandbox engine or a C++ shim.

For the first-release baseline, pass no additional `mxc_ffi` feature arguments and record `nativeFeatures: []`. This field records the direct FFI crate feature selection; the source/lockfile provenance and dependency inventory record its transitive resolved features. Do not enable `dotnetsdk`, `wslc`, `isolation_session`, or `test-support` in these Linux runtime builds.

Produce each runtime on a documented Linux build image. Inspect ELF machine, `DT_NEEDED`, symbol versions, RPATH/RUNPATH, required exports, and test-only exports. Runtime minimum glibc/other shared-library requirements are derived from the produced files and checked against the actual Linux execution host. Do not claim execution on an older libc or another CPU that was not tested. A successful matching-CPU Linux execution counts without an additional Ubuntu or minimum-image test.

The main product JAR supplies the MXC engine for both supported targets. The measured local debug build additionally resolves OpenSSL 3 (`libssl.so.3` and `libcrypto.so.3`), `libgcc_s.so.1`, libc, and the host OpenSSL's transitive zlib/zstd dependencies. These observations are not a portability floor; the release-build dependency inspection determines the exact supported distribution requirements. It does not install system packages or reconfigure the host. Bubblewrap, user namespaces, seccomp, networking helper programs, and the LXC service/privilege stack remain explicit backend requirements where upstream requires them. Backend initialization must preserve upstream denial and policy warnings. Unavailable isolation cannot turn into an ordinary `ProcessBuilder` execution of the workload.

Linux musl is not claimed by the GNU-target runtime bundle. It is recorded as unsupported by the selected binary format until a distinct upstream-compatible build and complete JVM/AOT/backend acceptance exist. This is a distribution limit within Linux, not an assertion that FFM or Java intrinsically cannot work with musl.

## Maven build decisions

Use Maven 3.10.2, Java release 25, and Maven Wrapper 3.3.4 with the `only-script` distribution. Maven 4 remains a preview at this research checkpoint. Pin plugin versions in the independent product POM; use toolchains to choose the exact JDK rather than the machine's incidental default. The research selected the Maven 3 plugin lines: compiler 3.16.0, JAR 3.5.1, install 3.2.0, and resources 3.5.0. Their Maven 4 beta successors are not interchangeable pins. [Apache's current download page](https://maven.apache.org/download.cgi) identifies the Maven release statuses.

Retain and verify the existing `mvnw`, `mvnw.cmd` and
`.mvn/wrapper/maven-wrapper.properties` from the inspected product baseline.
The existing property uses Apache's closer URL for the fixed
`maven/maven-3/3.10.2/binaries/apache-maven-3.10.2-bin.zip`, with
`distributionSha256Sum=7d69999d218e025cf1c14691ba748a09706e47999bd505009403cef9d757c2df`.
Foundation mechanically normalizes only the distribution URL to
`https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.10.2/apache-maven-3.10.2-bin.zip`,
retaining the scripts and the same SHA-256. The
[publication audit](../research/single-artifact-distribution.md) independently
retrieved that Central archive and matched the existing checksum; it did not
claim the source wrapper already used that URL. Do not regenerate a working wrapper
merely because the task was originally written as a new-project scaffold.
If regeneration is necessary, use the fixed goal
`org.apache.maven.plugins:maven-wrapper-plugin:3.3.4:wrapper` with
`-Dmaven=3.10.2 -Dtype=only-script`, then verify the same URL and SHA-256 and the
published distribution checksum. Require `unzip` in this Linux build lane so
the wrapper cannot substitute tar.gz bytes for a ZIP checksum. The official
[Wrapper goal](https://maven.apache.org/tools/wrapper/maven-wrapper-plugin/wrapper-mojo.html)
and [3.3.4 script](https://github.com/apache/maven-wrapper/blob/maven-wrapper-3.3.4/maven-wrapper-distribution/src/resources/only-mvnw)
fix this mechanism. No wrapper binary or generated product file belongs in
Design or Plan.

Complete the release tool pins with Maven Source Plugin **3.4.0**
(`source:jar-no-fork`), Javadoc Plugin **3.12.0** (`javadoc:jar`), Toolchains Plugin
**3.3.0**, Clean Plugin **3.5.0**, and GPG Plugin **3.2.8** (`gpg:sign`). Use the
standard source/Javadoc attachments for the one Java module and strict doclint;
do not fork duplicate compilation/generation phases to attach sources. The Source
Plugin includes resources by default. Exclude `META-INF/korda-mxc/**` and
`META-INF/native-image/**` from its input filesets so native binaries, generated
runtime manifests and application-builder metadata do not duplicate into the
sources JAR. Preserve Java sources, POM metadata and the source attachment's own
applicable license notices. The Javadoc attachment contains documentation and its
notices, never native binaries. Verify the contents of all three JARs explicitly. The
[Apache plugin index](https://maven.apache.org/plugins/index.html),
[source goal](https://maven.apache.org/plugins/maven-source-plugin/jar-no-fork-mojo.html)
and [Javadoc goal](https://maven.apache.org/plugins/maven-javadoc-plugin/jar-mojo.html)
are the primary version/goal references. These ancillary release tools are
source-documented selections; this research did not execute a signed release.

Native Image consumers use `org.graalvm.buildtools:native-maven-plugin:1.1.20`. SDK-owned metadata travels inside the SDK JAR. The consumer plugin drives the application image build; it is not a transitive requirement for a JVM consumer. A tracing agent is a verification aid, not the source of completeness for Korda's ABI metadata. See [Native Build Tools](https://graalvm.github.io/native-build-tools/latest/maven-plugin.html).

Use standard compiler, resources, JAR, source, Javadoc and Surefire/Failsafe
plugins. Native staging and trust generation complete before Java compilation;
the resources phase copies the verified generated resource directory into the
same output tree as the compiled classes with `filtering=false`. The ordinary
JAR goal creates the one unclassified main JAR. Do not shade the Stable/Dev
classes or third-party libraries, attach architecture-specific runtime JARs,
create a custom Maven lifecycle, or add an OS-dependent dependency resolver.
Binary and manifest bytes must remain unchanged after hashing; Maven's
[resource filtering guidance](https://maven.apache.org/guides/mini/guide-filtering-resources.html)
explains why filtering is unsuitable here.

The root reactor is an aggregator with install/deploy skipped. Since
`modules/mxc/pom.xml` has no project parent, those skip flags and private build
properties cannot leak into its published dependency metadata. The consumer POM
contains one ordinary dependency with the sole coordinate above; no BOM import,
classifier or manually selected native dependency is accepted. Verify this from
an unrelated directory with an empty local repository, using only the locally
assembled public release set and ordinary third-party resolution.

The earlier separate SDK/runtime/BOM probe verified standard Maven attachment,
classloader/JPMS resource access, FFM and automatic metadata mechanisms. It did
not execute this revised one-JAR distribution. Preserve that evidence and its
boundaries in [historical Maven research](../research/maven-ecosystem.md); the
current repository/publication inspection and any new single-artifact probes
belong to [single-artifact research](../research/single-artifact-distribution.md).
A passing Hello consumer does not satisfy an engine, both-runtime or isolated
execution gate.

Set a deterministic `project.build.outputTimestamp`, deterministic archive entry ordering, stable generated-source ordering, and source-prefix remapping for native debug metadata. Run two builds from fresh directories and compare outputs; reproducible JAR output does not prove reproducible native binaries. [Maven reproducible-build guidance](https://maven.apache.org/guides/mini/guide-reproducible-builds.html) describes the standard artifact comparison approach.

## Licensing and provenance

MXC's repository uses the MIT license; retain its copyright and license notice in each embedded runtime tree and the main distribution notices. Audit the resolved Cargo dependency graph and every redistributed helper separately. A top-level repository license does not supersede dependency or bundled-program licenses. System packages that the user installs are recorded as dependencies rather than copied into the JAR by default.

The packaging owner maintains the product-level
`modules/mxc/src/main/resources/META-INF/LICENSE`, `META-INF/NOTICE` and
`META-INF/licenses/` content. The native-build owner produces each runtime's
target-specific notices with its native files under `target/native-runtime/`;
the trust-generation step copies that verified tree into generated resources.
Native binaries and generated release manifests never become maintained source
resources. Notice aggregation follows the complete distributed bytes: both
embedded native targets need their applicable notices even when the application
loads only one target. A standalone Native Image application has its own
distribution obligations for the resources it embeds.

The inspected Jackson Core 3.3.0 JAR also contains bundled/derived code notices. Retain `META-INF/LICENSE`, `META-INF/NOTICE`, `META-INF/FastDoubleParser-LICENSE`, `META-INF/FastDoubleParser-ThirdParty-LICENSE`, `META-INF/jsoniter-scala-LICENSE`, and `META-INF/xjb-LICENSE` when assembling a redistributed/shaded application. Their inventory includes Apache-2.0, MIT, BSL-1.0, and BSD-2-Clause notices; listing only Jackson's top-level Apache license would omit this material. Ordinary Maven consumption preserves the dependency JAR; a standalone AOT application distribution must carry the aggregated applicable notices alongside its executable. Do not assume unreachable or shaded code makes an omitted notice acceptable without checking the distributed content.

The JDK, GraalVM, jextract, cbindgen, Maven, and C compiler are build tooling. They are not bundled inside the product JAR. A generated application binary has its own runtime/license obligations and must be tested with the chosen GraalVM distribution. Do not equate Oracle GraalVM distribution terms with Community Edition terms.

The future product release records source SHA, Cargo lockfile hash, generated ABI hash, artifact hashes, compiler versions, target image digest, system dependency floor, and licenses. Its SBOM format is **CycloneDX 1.6 JSON**; SPDX remains the license-expression syntax, not an undecided alternative BOM format. The release set contains a Java dependency SBOM for the one public product and one native dependency SBOM per target, preserving target-specific dependency identity rather than flattening both native builds into an ambiguous graph.

Use `org.cyclonedx:cyclonedx-maven-plugin:2.9.3:makeBom` on `modules/mxc/pom.xml`
for `target/release/sbom/maven-product.cdx.json` in the release assembly. Configure
`schemaVersion=1.6`, `outputFormat=json`, `skipAttach=true`,
`skipNotDeployed=false` for the local assembly,
`includeBomSerialNumber=false`, and explicit compile/provided/runtime inclusion
with test/system inclusion disabled. Reject system-scoped dependencies instead
of hiding them. Retain required JSpecify compile metadata and runtime Jackson
dependencies. The [official release](https://github.com/CycloneDX/cyclonedx-maven-plugin/releases/tag/cyclonedx-maven-plugin-2.9.3)
and [per-module goal](https://cyclonedx.github.io/cyclonedx-maven-plugin/makeBom-mojo.html)
describe the standard mechanism; do not copy the current website's 1.7 default
into this pinned 1.6 configuration.

Use `cargo-cyclonedx` **0.5.10**, source commit
`769fa7dc5d23ac39d58b3c198421f7bd48d2ef5f`, against the same `mxc_ffi` manifest,
production features, lockfile and target as the native build. Its
[pinned CLI](https://github.com/CycloneDX/cyclonedx-rust-cargo/blob/769fa7dc5d23ac39d58b3c198421f7bd48d2ef5f/cargo-cyclonedx/src/cli.rs)
accepts `--describe binaries --format json --spec-version 1.6 --target <triple>`.
Select the `mxc_ffi` cdylib output and fail on a missing/duplicate subject; stage
it as `target/release/sbom/native-linux-x86_64.cdx.json` or
`native-linux-aarch64.cdx.json`. Use already resolved offline Cargo dependencies,
verify the lockfile before and after generation, and fail on mutation. Do not
use `--all-features`, include unrelated workspace tools, or count development
dependencies as shipped engine dependencies. The upstream README's older list
of schema versions is not authoritative over the verified 0.5.10 CLI enum.

Set timestamps from the fixed product commit's `SOURCE_DATE_EPOCH`; remove the
optional top-level native BOM `serialNumber` before deterministic serialization.
Keep all component/dependency identities, hashes and license fields intact.
Validate every staged document against the official fixed CycloneDX 1.6 JSON
Schema with locally pinned references and compare complete dependency sets to
resolved Maven/Cargo inputs. The release provenance records the three BOM hashes
and their exact artifact/target association; these sidecars do not become a new
Maven product module or a dependency-management BOM. The Java SBOM subject must be
`io.github.izuloom.korda:mxc` at the release version; reject private reactor/test
subjects and attach each native SBOM to its runtimeId and exact embedded file
hash in the release provenance. Native ELF system dependencies remain separately recorded
by the runtime manifest because a Cargo BOM does not discover every system DSO.
License completeness still requires notice review; a generator is not a license
approval service. These SBOM tools were source-reviewed, not run as a product
release in this research.

Current Design/Plan repositories retain only the release specification and
conclusions and never receive product binaries, SBOM build output, caches, or
Actions artifacts.

## Publication workflow and authorization

The future release process has these explicit stages: build and test; assemble artifacts locally; verify POM/source/Javadoc/license/signature content; test the unpublished bundle from an isolated repository; stage to the publishing service under separately granted release authorization; verify staging; publish under release authorization. Research completion does not authorize any of these external publication actions.

For future Maven Central publication use the Central Portal mechanism, with a pinned `central-publishing-maven-plugin` version. Version 0.12.0 is documented at this checkpoint. Use `skipUpload` for a local bundle check and keep automatic publishing disabled until the release workflow explicitly authorizes it. The plugin does not itself generate all required source/Javadoc/signature/POM prerequisites. [Sonatype's Maven publishing documentation](https://central.sonatype.org/publish/publish-portal-maven/) and [requirements](https://central.sonatype.org/publish/requirements/) are the authority.

The signing profile uses GPG Plugin 3.2.8's standard pure-Java `bc` signer with
`bestPractices=true` and `useAgent=false`. The future release environment supplies
`MAVEN_GPG_KEY`, `MAVEN_GPG_KEY_FINGERPRINT` and `MAVEN_GPG_PASSPHRASE` through its
authorized secret mechanism; never interpolate their values into command text,
POMs or logs. Sign the final POM/main/attached artifacts at `verify`, after their
bytes are fixed, and include detached signatures in the local release bundle.
An unsigned dry run verifies assembly only and cannot satisfy signature
acceptance. The [official signing goal](https://maven.apache.org/plugins/maven-gpg-plugin/sign-mojo.html)
defines the BC signer and environment inputs. No signing key or publishing
credential was created or used in this research.

No credentials belong in repository files. A product release CI secret store is a future implementation concern; this research neither provisions credentials nor sends anything to Maven Central. Published coordinates are immutable; a bad artifact requires a new version and a documented advisory, not replacement of existing bytes.

## Product CI lanes and acceptance

Document CI is separate and never substitutes for these future product lanes. Python owns path/dependency classification and check selection; workflow YAML supplies events, checkout, tool setup entry points, and the Python command.

| Lane | Triggered inputs | Required evidence |
| --- | --- | --- |
| Java API | Public Java/model/codec/product-POM changes | Java 25 compilation, Javadoc, independent Java/Kotlin consumer, compatibility comparison. |
| Generation / ABI | Rust pin, manifest, cbindgen/jextract config | Exact header/symbol/layout/descriptor reconciliation and drift negatives. |
| Native build | Upstream pin, target toolchain, features | Both accepted Linux target binaries, dependency/ELF/license inspection. |
| JVM unit | Owners, codec, loader, concurrency | Cleanup/error/cancellation state tests, without claiming backend execution. |
| JVM integration | ABI, runtime, engine, policy paths | Real production MXC behavior on provisioned backend hosts. |
| Native Image | API, FFM, codec, resources, loader, metadata | Fresh consumer executable with no JVM fallback and full scenario execution. |
| Linux security | Backend, policy, filesystem, network changes | Requested isolation and deny rules remain effective; no silent fallback. |
| Packaging | Product POM, loader, embedded-runtime layout, metadata | One product GAV, parent-free fresh-cache resolution, both runtime inventories, classpath/module path, automatic AOT resources, sources/Javadoc exclusions, tamper negatives. |
| Release | Release input changes | Full accepted matrix, exact versions, notices, signatures, reproducibility, unpublished bundle validation. |

Changed dependencies propagate to their consumers and deduplicate checks. Native and AOT lanes do not run for an unrelated prose correction. A PR that changes the native ABI cannot pass solely because a documentation schema and a Java unit test pass. Release and promotion require matching-CPU native execution on both supported architectures.

## Implementation deliverables

The corresponding Plan tasks must retain the private reactor/wrapper and one independent `modules/mxc` product; implement the versioned runtime manifest parser and automatic internal target selection; implement a verified extractor and loader; assemble both native trees inside the main JAR; embed AOT metadata; create separate independent one-dependency consumers; implement product CI classification; and define a local-only publication rehearsal that rejects extra Korda artifacts or an unresolved private parent. Every task remains `planned_candidate` with `implementation_authorized: false` in this research phase.
