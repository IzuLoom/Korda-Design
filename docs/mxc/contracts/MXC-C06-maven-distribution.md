# MXC-C06 — Maven modules, runtime bundles, and release acceptance

Revision: 2. Scope: Linux. Status: design candidate. Product implementation and publication are not authorized by this research contract. The future Maven SDK release version is not this contract revision.

## Coordinates and module responsibilities

The Maven group is `io.github.izuloom`. Coordinate ownership must be verified before a future publication; this document does not claim that a Maven Central namespace has been provisioned.

| Future product path | Artifact | Java module | Responsibility |
| --- | --- | --- | --- |
| `modules/korda-mxc` | `korda-mxc` | `io.github.izuloom.korda.mxc` | Handwritten stable declarations fixed by the public catalog, generated private codecs/validators, FFM bindings, native loader, owners, and diagnostics. |
| `modules/korda-mxc-dev` | `korda-mxc-dev` | `io.github.izuloom.korda.mxc.dev` | Handwritten explicit Dev declarations and generated private exact-schema validation; delegates to the same engine. |
| `modules/korda-mxc-runtime` | `korda-mxc-runtime`, classified | Data-only runtime | Exact native library, runtime manifest, notices; no Linux CLI sidecar. |
| `modules/korda-mxc-bom` | `korda-mxc-bom` | Not applicable | An aligned SDK/Dev/runtime version set. |
| `eng/generate`, `eng/ci` | Not published | Not applicable | Binding/schema generation and build orchestration. |
| `tests/consumer`, `tests/integration` | Not published | Test applications | Separate JVM, Kotlin, module-path, and Native Image consumers. |

The only qualified export between product modules is the stable module's `internal.spi` to the Dev module. There is one native loader and one process/stream owner implementation. Do not publish a second native bridge or duplicate the FFM layer in Dev. Kotlin consumes the Java classes; a Kotlin runtime or coroutine library is not required by the core artifact.

The stable module depends on `tools.jackson.core:jackson-core:3.3.0` for streaming JSON parsing and writing. It does not depend on Jackson Databind, expose Jackson types, discover object models reflectively, or implement a replacement JSON tokenizer. Static versioned codec code owns field mapping, duplicate detection, size/depth limits, and schema semantics. Jackson Core's Apache-2.0 license belongs in the Java dependency/license inventory; its JAR is an ordinary Maven dependency rather than a native runtime file. The detailed codec contract is MXC-C04.

Both public modules use `org.jspecify:jspecify:1.0.0` at Maven compile scope and declare `requires static transitive org.jspecify`. Public packages are `@NullMarked`; intentional nullable values are explicit. The annotation dependency is available to consumers and Kotlin nullability analysis but is not an execution framework or a required runtime module. Its Apache-2.0 license is recorded with the Java dependencies. MXC-C01 and the API consumer gate define and verify the exact nullness behavior.

Publish runtime classifiers `linux-x86_64` and `linux-aarch64` only after their individual acceptance gates pass. Maven resolves explicit runtime dependencies. The SDK does not fetch native code on first use, and consumers do not install Rust, jextract, or a C compiler.

The data-only runtime JAR is an application runtime dependency. For a JPMS application it may remain on the classpath alongside named SDK/application modules, so resource discovery does not depend on implicit resolution of an architecture-specific automatic module. The documented modular launch command must be tested in an independent consumer. Do not silently require consumers to add a compiler plugin merely to detect their own operating system.

## Runtime manifest and paths

Each classifier JAR uses this logical structure:

```text
META-INF/korda-mxc/<classifier>/runtime.json
META-INF/korda-mxc/<classifier>/native/libmxc_ffi.so
META-INF/korda-mxc/<classifier>/bin/<required-helper>
META-INF/korda-mxc/<classifier>/licenses/<component-notice>
META-INF/native-image/io.github.izuloom/korda-mxc-runtime/reachability-metadata.json
```

`runtime.json` is UTF-8, has a versioned schema, and contains no absolute build paths. [The maintained format Schema](../../../schemas/runtime-manifest-v1.schema.json) defines its structural grammar. The authoritative field definitions and additional semantic checks are:

| Field | Type and constraint | Meaning |
| --- | --- | --- |
| `schemaVersion` | Integer, exactly `1` | Manifest grammar version. |
| `sdkVersion` | Exact Maven version string | Version of the compatible stable SDK. |
| `nativeVersion` | Exact MXC package version string | Expected `mxc_version()` response. |
| `upstreamCommit` | Forty lowercase hexadecimal digits | Source commit used to build the native engine. |
| `classifier` | `linux-x86_64` or `linux-aarch64` | Platform identity. |
| `targetTriple` | Exact Rust target triple | `x86_64-unknown-linux-gnu` or `aarch64-unknown-linux-gnu`. |
| `libc` | Object with `family` and `minimumVersion` | Measured and accepted runtime libc floor; it is not guessed from a build-host label. |
| `abiManifestSha256` | Sixty-four lowercase hexadecimal digits | Fingerprint of the canonical ABI manifest used for this binary. |
| `nativeFeatures` | Unique, sorted array of strings | Native Cargo features; production excludes `test-support` and unnecessary Windows features. |
| `files` | Nonempty array of file descriptors | Every bundled native file and required helper. |
| `systemDependencies` | Array of dependency descriptors | External packages/capabilities needed for each backend. |
| `licenses` | Nonempty array of notice descriptors | Distribution terms and required retained notices. |

A file descriptor contains `path`, `role`, `sha256`, and `executable`. `path` is relative to the classifier root, uses `/`, and rejects absolute paths, empty segments, `.` and `..`. Allowed roles are `shared-library`, `helper`, and `notice`. The native library has role `shared-library`; helpers have `executable: true`, while shared libraries and notices have `executable: false`. The flag controls the extracted file execute bit, not whether a shared object's code is mapped by the loader. Hashes identify the exact uncompressed bytes. A loader never executes a file whose hash has not been checked.

A system dependency descriptor contains `backend`, `component`, `requirement`, and `probe`. The backend is `runtime`, `bubblewrap`, or `lxc`; `probe` is a known internal probe ID, never a shell command obtained from an artifact. It describes an observable requirement such as an executable version, kernel feature, or configured service. It must distinguish unavailable, present but prohibited by host policy, and operational states. A notice descriptor contains `component`, `version`, `licenseExpression`, `noticePath`, and `sourceUrl`. SPDX expressions are used only when the actual dependency license has been verified.

The parser additionally rejects duplicate object keys, duplicate file paths, unsorted/repeated native features, unknown probe IDs, conflicting classifier/triple pairs, and notices whose `noticePath` is not a declared `notice` file. Require exactly one `native/libmxc_ffi.so` shared-library entry. Validate the accepted libc floor, exact identity pairing, and every referenced file hash. A JSON Schema pass cannot perform these archive/semantic checks and is not sufficient for loading. Unknown manifest fields are rejected at format revision 1; a format extension requires a reviewed compatible parser/version change.

The runtime resource metadata includes only the manifest, bundled native files, helper files, and notices for that classifier. It does not sweep every classpath resource into Native Image. The SDK metadata and runtime metadata compose through separate `META-INF/native-image/<group>/<artifact>` subdirectories, as recommended by [Native Image build configuration](https://www.graalvm.org/jdk25/reference-manual/native-image/overview/BuildConfiguration/).

### Main SDK trust catalog and generation order

The main SDK also contains `META-INF/korda-mxc/expected-runtimes.json`, with the grammar in [expected-runtimes-v1.schema.json](../../../schemas/expected-runtimes-v1.schema.json). It records `schemaVersion: 1`, the exact `sdkVersion`, `nativeVersion`, `upstreamCommit`, `abiManifestSha256`, and `runtimes`, whose two classifier keys each contain a `manifestSha256`. The digest covers the corresponding complete runtime manifest's original UTF-8 bytes, not a reserialized JSON value.

`abiManifestSha256` uses MXC-C02's fixed complete-manifest canonicalization: reject duplicate JSON keys, sort object keys, preserve array order, emit ASCII-escaped compact JSON via `json.dumps(..., sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)`, encode UTF-8 without BOM or final newline, and hash those bytes. No field is discarded. This normalized ABI identity and the exact-byte runtime-manifest digest are deliberately distinct calculations.

Generate a package-private `RuntimeExpectations` Java constant table from the same inputs. Its two expected manifest digests are the loader's trust anchor; the audit JSON resource is not an alternate authority that a same-path resource in another JAR can replace. Include the audit resource in automatic AOT resource metadata, but native-loading decisions use the compiled constants. Replacement of trusted SDK/application code is outside this artifact-integrity boundary.

The producer sequence is fixed: build/verify each native target; assemble its files and complete manifest; hash those final manifest bytes; generate the Java expectations and audit catalog; compile/package the SDK; then verify the SDK/BOM/runtime cohort from an independent consumer. Native files may be reused only through a verified cache keyed by source, lockfile, compiler/target/features and build-image identity. A Java-only change does not require recompiling unchanged Rust, but the exact release manifests/catalog must still be regenerated together. This order is implemented by `eng/native/` and `eng/generate/`; do not make core compilation race the runtime manifest writers or create a Maven dependency cycle.

`ClientOptions.runtimeDirectory` accepts only the already expanded classifier bundle described by MXC-C02 and is checked against this compiled trust table. It is not an unchecked native-library path and is not a configurable extraction root. The ordinary default is the private XDG cache location and exact permission/atomic-publish algorithm in MXC-C02.

## Native build and system dependency policy

The planned first-release distribution baseline is Ubuntu 24.04 LTS, GNU glibc 2.39 or newer, and OpenSSL 3, on x86_64 and AArch64. Build and execute each architecture natively on this baseline; do not use an x86_64 cross-compile as AArch64 execution evidence. This is a fixed target decision for implementation, not a claim that the research host ran that release image. The current Debian 13/glibc 2.41 x86_64 experiments leave both the minimum-image and AArch64 release gates open.

Ubuntu's [24.04 release notes](https://documentation.ubuntu.com/release-notes/24.04/) document glibc 2.39 and restricted unprivileged user namespaces under AppArmor; its [OpenSSL package notice](https://ubuntu.com/security/notices/USN-6663-3) documents the OpenSSL 3 line. Therefore an Ubuntu version match alone does not prove Bubblewrap is operational. A provisioned test/deployment host must have an appropriate backend security profile and namespace capabilities. The SDK reports the observed denial and never globally disables AppArmor or user-namespace restrictions to turn a probe green.

The classifier does not promise every Linux distribution. A different GNU/Linux distribution may be accepted when its ELF loader, libc floor, OpenSSL ABI, and backend requirements meet the exact runtime manifest and its integration suite passes. musl and other architectures are not covered by the initial GNU classifiers. The release build uses a digest-pinned Ubuntu 24.04 image; its actual digest is recorded when the product build image is produced, without following a mutable `latest` tag.

Build the upstream Rust engine from the exact commit using its locked dependencies and toolchain. Preserve its C ABI and behavior. Compile `mxc_ffi` without `test-support`. The selected Linux path calls the Rust backend in-process; `lxc-exec` is a CLI and is not a required SDK sidecar. Leave the optional helper section empty for this baseline. Do not introduce a replacement sandbox engine or a C++ shim.

For the first-release baseline, pass no additional `mxc_ffi` feature arguments and record `nativeFeatures: []`. This field records the direct FFI crate feature selection; the source/lockfile provenance and dependency inventory record its transitive resolved features. Do not enable `dotnetsdk`, `wslc`, `isolation_session`, or `test-support` in these Linux runtime builds.

Produce each runtime on a documented Linux build image. Inspect ELF machine, `DT_NEEDED`, symbol versions, RPATH/RUNPATH, required exports, and test-only exports. Runtime minimum glibc/other shared-library requirements are derived from the produced files and then verified on the oldest supported execution image. A locally produced Debian binary is not automatically portable to an older Ubuntu host. The libc floor remains unaccepted until this gate has run.

The runtime JAR supplies the MXC engine. The measured local debug build additionally resolves OpenSSL 3 (`libssl.so.3` and `libcrypto.so.3`), `libgcc_s.so.1`, libc, and the host OpenSSL's transitive zlib/zstd dependencies. These observations are not a portability floor; the release-build dependency inspection determines the exact supported distribution requirements. It does not install system packages or reconfigure the host. Bubblewrap, user namespaces, seccomp, networking helper programs, and the LXC service/privilege stack remain explicit backend requirements where upstream requires them. Backend initialization must preserve upstream denial and policy warnings. Unavailable isolation cannot turn into an ordinary `ProcessBuilder` execution of the workload.

Linux musl is not claimed by the GNU-target classifier. It is recorded as unsupported by the selected binary format until a distinct upstream-compatible build and complete JVM/AOT/backend acceptance exist. This is a distribution limit within Linux, not an assertion that FFM or Java intrinsically cannot work with musl.

## Maven build decisions

Use Maven 3.10.2, Java release 25, and Maven Wrapper 3.3.4 with the `only-script` distribution. Maven 4 remains a preview at this research checkpoint. Pin plugin versions in the parent; use toolchains to choose the exact JDK rather than the machine's incidental default. The research selected the Maven 3 plugin lines: compiler 3.16.0, JAR 3.5.1, install 3.2.0, and resources 3.5.0. Their Maven 4 beta successors are not interchangeable pins. [Apache's current download page](https://maven.apache.org/download.cgi) identifies the Maven release statuses.

The Foundation owner creates `mvnw` and `.mvn/wrapper/maven-wrapper.properties`
using `org.apache.maven.plugins:maven-wrapper-plugin:3.3.4:wrapper`,
`-Dmaven=3.10.2 -Dtype=only-script`. Set the distribution URL to the exact Maven
Central `org/apache/maven/apache-maven/3.10.2/apache-maven-3.10.2-bin.zip` artifact.
Verify that archive against Apache's published SHA-512, compute and commit its
`distributionSha256Sum` during scaffolding, and fail if either comparison changes.
Require `unzip` for this Linux build lane so the script cannot select different
tar.gz bytes with a zip checksum. These are mechanical verification steps over
fixed inputs, not permission to select a different Maven version. The official
[Wrapper goal](https://maven.apache.org/tools/wrapper/maven-wrapper-plugin/wrapper-mojo.html)
defines distribution/checksum options; its
[3.3.4 script](https://github.com/apache/maven-wrapper/blob/maven-wrapper-3.3.4/maven-wrapper-distribution/src/resources/only-mvnw)
shows the zip/tar selection. Wrapper scripts are future product infrastructure;
no wrapper binary or generated product files belong in Design or Plan.

Complete the release tool pins with Maven Source Plugin **3.4.0**
(`source:jar-no-fork`), Javadoc Plugin **3.12.0** (`javadoc:jar`), Toolchains Plugin
**3.3.0**, Clean Plugin **3.5.0**, and GPG Plugin **3.2.8** (`gpg:sign`). Use the
standard source/Javadoc attachments for the two Java modules and strict doclint;
do not fork duplicate compilation/generation phases to attach sources. The
[Apache plugin index](https://maven.apache.org/plugins/index.html),
[source goal](https://maven.apache.org/plugins/maven-source-plugin/jar-no-fork-mojo.html)
and [Javadoc goal](https://maven.apache.org/plugins/maven-javadoc-plugin/jar-mojo.html)
are the primary version/goal references. These ancillary release tools are
source-documented selections; this research did not execute a signed release.

Native Image consumers use `org.graalvm.buildtools:native-maven-plugin:1.1.20`. SDK-owned metadata travels inside the SDK JAR. The consumer plugin drives the application image build; it is not a transitive requirement for a JVM consumer. A tracing agent is a verification aid, not the source of completeness for Korda's ABI metadata. See [Native Build Tools](https://graalvm.github.io/native-build-tools/latest/maven-plugin.html).

Use standard compiler, JAR, source, Javadoc, Surefire/Failsafe, and artifact-attachment mechanisms. Keep runtime artifact creation separate from Java compilation. No custom Maven lifecycle or dependency resolver is needed. Classifier selection, BOM alignment, and publishing metadata must work from a separate consumer repository with an empty local artifact cache.

The runtime module has `packaging=pom`; the standard JAR plugin's `jar` goal is bound to `package` with classifier `linux-x86_64` or `linux-aarch64` and the staged runtime resource directory as `classesDirectory`. The install/deploy lifecycle carries the attached classifier JAR beside its POM. It does not require a meaningless unclassified runtime JAR. The BOM must manage both classified `type=jar` dependency identities explicitly; a version entry for an unclassified coordinate does not manage a classified dependency. The local research producer actually packaged and installed an attached x86_64 runtime JAR through this standard mechanism.

The independent research consumer imported that BOM, omitted its own SDK/runtime dependency versions, and built successfully. Both JVM and Native Image consumers then loaded the native bytes from the classified resource JAR in classpath and JPMS modes. These observations establish the standard packaging mechanism; full release manifests, both architectures, the minimum image, and product semantics retain separate gates. See [Maven and packaged-consumer evidence](../research/maven-ecosystem.md).

Set a deterministic `project.build.outputTimestamp`, deterministic archive entry ordering, stable generated-source ordering, and source-prefix remapping for native debug metadata. Run two builds from fresh directories and compare outputs; reproducible JAR output does not prove reproducible native binaries. [Maven reproducible-build guidance](https://maven.apache.org/guides/mini/guide-reproducible-builds.html) describes the standard artifact comparison approach.

## Licensing and provenance

MXC's repository uses the MIT license; retain its copyright and license notice in each runtime artifact. Audit the resolved Cargo dependency graph and every redistributed helper separately. A top-level repository license does not supersede dependency or bundled-program licenses. System packages that the user installs are recorded as dependencies rather than copied into the JAR by default.

The inspected Jackson Core 3.3.0 JAR also contains bundled/derived code notices. Retain `META-INF/LICENSE`, `META-INF/NOTICE`, `META-INF/FastDoubleParser-LICENSE`, `META-INF/FastDoubleParser-ThirdParty-LICENSE`, `META-INF/jsoniter-scala-LICENSE`, and `META-INF/xjb-LICENSE` when assembling a redistributed/shaded application. Their inventory includes Apache-2.0, MIT, BSL-1.0, and BSD-2-Clause notices; listing only Jackson's top-level Apache license would omit this material. Ordinary Maven consumption preserves the dependency JAR; a standalone AOT application distribution must carry the aggregated applicable notices alongside its executable. Do not assume unreachable or shaded code makes an omitted notice acceptable without checking the distributed content.

The JDK, GraalVM, jextract, cbindgen, Maven, and C compiler are build tooling. They are not bundled inside the SDK or native runtime JAR. A generated application binary has its own runtime/license obligations and must be tested with the chosen GraalVM distribution. Do not equate Oracle GraalVM distribution terms with Community Edition terms.

The future product release records source SHA, Cargo lockfile hash, generated ABI hash, artifact hashes, compiler versions, target image digest, system dependency floor, and licenses. Its SBOM format is **CycloneDX 1.6 JSON**; SPDX remains the license-expression syntax, not an undecided alternative BOM format. The release set contains a Maven reactor dependency BOM and one native dependency BOM per target, preserving target-specific dependency identity rather than flattening both native builds into an ambiguous graph.

Use `org.cyclonedx:cyclonedx-maven-plugin:2.9.3:makeAggregateBom` for
`target/release/sbom/maven-cohort.cdx.json`. Configure `schemaVersion=1.6`,
`outputFormat=json`, `outputReactorProjects=false`, `skipAttach=true`,
`skipNotDeployed=false` for the local cohort assembly,
`includeBomSerialNumber=false`, and explicit compile/provided/runtime inclusion
with test/system inclusion disabled. Reject system-scoped dependencies instead
of hiding them. Retain required JSpecify compile metadata and runtime Jackson
dependencies. The [official release](https://github.com/CycloneDX/cyclonedx-maven-plugin/releases/tag/cyclonedx-maven-plugin-2.9.3)
and [aggregate goal](https://cyclonedx.github.io/cyclonedx-maven-plugin/makeAggregateBom-mojo.html)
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
Maven product module. Native ELF system dependencies remain separately recorded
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
| Java API | Public Java/model/codec/parent changes | Java 25 compilation, Javadoc, independent Java/Kotlin consumer, compatibility comparison. |
| Generation / ABI | Rust pin, manifest, cbindgen/jextract config | Exact header/symbol/layout/descriptor reconciliation and drift negatives. |
| Native build | Upstream pin, target toolchain, features | Both accepted Linux target binaries, dependency/ELF/license inspection. |
| JVM unit | Owners, codec, loader, concurrency | Cleanup/error/cancellation state tests, without claiming backend execution. |
| JVM integration | ABI, runtime, engine, policy paths | Real production MXC behavior on provisioned backend hosts. |
| Native Image | API, FFM, codec, resources, loader, metadata | Fresh consumer executable with no JVM fallback and full scenario execution. |
| Linux security | Backend, policy, filesystem, network changes | Requested isolation and deny rules remain effective; no silent fallback. |
| Packaging | POMs, loader/runtime layout, classifiers | Fresh-cache resolution, BOM consistency, classpath/module path, tamper negatives. |
| Release | Release input changes | Full accepted matrix, exact versions, notices, signatures, reproducibility, unpublished bundle validation. |

Changed dependencies propagate to their consumers and deduplicate checks. Native and AOT lanes do not run for an unrelated prose correction. A PR that changes the native ABI cannot pass solely because a documentation schema and a Java unit test pass. Both Linux architectures require native execution rather than a cross-compile claim.

## Implementation deliverables

The corresponding Plan tasks must create the Maven parent/wrapper and four product modules; implement the versioned runtime manifest parser; implement a verified extractor and loader; configure deterministic native attachment; embed AOT metadata; create separate independent consumers; implement product CI classification; and define a local-only publication rehearsal. Every task remains `planned_candidate` with `implementation_authorized: false` in this research phase.
