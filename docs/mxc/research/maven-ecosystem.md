# Maven, JPMS, runtime packaging, and codec research

## Scope and decision

The selected distribution is now one product coordinate,
`io.github.izuloom.korda:mxc`, with one parent-free Java module POM at
`modules/mxc/pom.xml`. Stable/Dev packages, private native bindings, both
supported Linux runtime resources and automatic AOT metadata share its main
JAR. Consumers declare one ordinary dependency. The internal loader selects the
platform; no native classifier, separate Dev/runtime artifact or product BOM is
required. Standard third-party libraries remain normal Maven dependencies.

This is a deliberate revision of the earlier four-artifact candidate, following
the one-dependency requirement and inspection of the existing Korda repository,
Hello example and actual Maven publication. The immutable `0.1.0` publication is
a bootstrap example, not a completed MXC SDK. Its inspection and any new local
single-artifact mechanism observations are recorded in
[single-artifact distribution research](single-artifact-distribution.md).
The subsequent [Java 25 cold-cache and real-native retry](single-artifact-jvm-aot.md)
records new single-JAR evidence separately from E-PACK-01 through E-PACK-06 below.
The former DNS restriction is no longer an unresolved prerequisite for this
research host; the recorded per-process proxy/trust configuration preserves TLS.

[MXC-C06](../contracts/MXC-C06-maven-distribution.md) is the normative coordinate,
runtime-format, dependency, platform-floor, version and publication contract.
[MXC-C02](../contracts/MXC-C02-abi-binding-loader.md) owns automatic target
selection and exact native identity.
[MXC-C05](../contracts/MXC-C05-native-image.md) owns automatic metadata and the
explicit application native-access permission. No complete product
implementation or new publication is performed by this design revision.

## Compared packaging mechanisms

| Option | Assessment | Disposition |
| --- | --- | --- |
| One ordinary product JAR containing Java code and every supported native runtime | One dependency and version; same JPMS module; the loader chooses the internal runtimeId. Unused native bytes increase download/JAR/image size. | Selected; current Linux x86_64/AArch64, future supported OS additions keep the same coordinate. |
| Facade depending transitively on separate Korda SDK/Dev/runtime artifacts | Hides declarations but still publishes and resolves multiple Korda product artifacts. | Does not satisfy the one-product requirement. |
| Explicit native classifier or architecture-specific artifact | Standard Maven mechanisms, with per-target download size; the consumer selects another artifact identity. | Historical mechanism verified below; superseded as the product choice. |
| Separate public Dev module | Requires another product dependency and cross-module SPI without a needed isolation boundary. | Dev remains explicit in the same JAR/module; internal SPI is unexported. |
| Download on first native use | Adds runtime network, artifact identity, availability and deployment variability. | Prohibited by the loader contract. |
| External native directory only | Useful to managed installations, but insufficient as the ordinary consumption experience. | Optional administrator-provided directory with the same compiled identity/hash checks. |
| Resource-only automatic JPMS module | Adds resolution and resource placement work for the consumer. | Runtime resources live in the same named product module. |
| Shade/fat-JAR or custom Maven resolver | Unnecessary for Java classes and resource files that already belong to one project. | Ordinary JAR/resources plugins; no third-party shading or custom resolver. |
| Target-only Native Image resource pruning | JSON metadata has type-reachability conditions, not an OS/architecture predicate; additional hosted machinery would need independent verification. | Not required; include all bundled runtime resources and load only the detected target. |
| Jackson Databind with reflective models | More runtime discovery than the exact versioned protocol needs. | Jackson Core streaming only; static field mapping. |

Maven's [dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html)
and [JAR plugin](https://maven.apache.org/plugins/maven-jar-plugin/usage.html)
support the ordinary dependency and packaged resources.
[GraalVM's resource metadata](https://www.graalvm.org/jdk25.6/reference-manual/native-image/metadata/)
specifies automatic inclusion in an image. Maven does not itself extract or
load a shared library; MXC-C02's private runtime loader owns that operation.
Sources/Javadoc attachments at the same GAV serve tools and are not extra
product dependencies.

## Historical experiment boundary

E-PACK-01 through E-PACK-06 below are retained observations of the earlier
separate SDK/runtime/BOM probes. Their actual artifacts, commands and results
are not rewritten as evidence of a single-JAR product. They continue to support
FFM/resource access, explicit native permission, generated compiled trust and
classloader coordination mechanisms. The earlier classifier/BOM topology is no
longer an implementation instruction. The current one-JAR inventory, parent-free
POM, one-module Stable/Dev APIs and both-runtime/AOT acceptance follow the revised
contracts and their own independent consumer gates.

## Fixed tools and dependencies for the historical probes

The execution host and native library are those in [FFM research](ffm-aot.md): Debian 13, x86_64, glibc 2.41, real MXC v1.1.0 from the pinned full source SHA, GraalVM CE 25.6.5.1+2.1, and Java 25.0.5.1. The product's planned minimum target remains Ubuntu 24.04/glibc 2.39/OpenSSL 3 and requires its own release gate.

| Component | Selected / executed identity | Evidence boundary |
| --- | --- | --- |
| Maven | 3.10.2 | Actual producer and separate consumer builds. |
| Compiler plugin | 3.16.0 | Actual Java 25 named-module compilation. |
| JAR plugin | 3.5.1 | Actual SDK JAR and attached Linux runtime classifier. |
| Install plugin | 3.2.0 | Installed only into an isolated local scratch repository. |
| Resources plugin | 3.5.0 | Copied automatic metadata into the SDK artifact. |
| Surefire | 3.5.5 | Lifecycle loaded; no test execution was claimed from the empty probe module. |
| Jackson Core | `tools.jackson.core:jackson-core:3.3.0` | Actual streaming parse/write and JPMS consumption. |
| JSpecify | `org.jspecify:jspecify:1.0.0` | Actual named-module compile dependency with `requires static transitive`; full API Kotlin nullness is a separate consumer test. |
| Native Build Tools | `org.graalvm.buildtools:native-maven-plugin:1.1.20` | Official selected application build driver; these packaging probes invoked the same Native Image executable directly. |
| Central publishing plugin | 0.12.0 | Official selected future publishing mechanism; neither staging nor publishing ran. |

The Apache Maven archive was verified against SHA-512 `57d2db6b37e7582119137ade544557bba741b29e62109ef81539a2bdfd6d0e641fdd5d8edb014af1816d0510deac6fac8f347433b3a1aa36316ba85aa77b8119`. The asset was `apache-maven-3.10.2-bin.tar.gz` from [Apache's official downloads](https://maven.apache.org/download.cgi). Maven 4 and the 4.x beta plugin lines were not substituted for the selected Maven 3 line.

The local Maven launcher needed the execution environment's existing HTTP proxy and trusted system Java certificate store to access Maven Central. These were supplied in scratch-only settings and process arguments. TLS verification remained enabled; no network/security policy was changed. Such environment plumbing is not a dependency or setting to ship in the product.

## Experiment E-PACK-01: standard classifier and BOM

Evidence: `mechanism_verified`, actual Maven producer and independent consumer compilation; no remote artifact publication.

A temporary producer used group `research.mxc.scratch`, version `0.0.0-research`, and modules `probe-sdk`, `probe-runtime`, and `probe-bom`. The separate consumer used another group and had no parent relationship or reactor-source dependency on that producer. The local Maven repository started empty and received the research artifacts through ordinary `install`. Tools downloaded standard build dependencies, but no research artifact left the execution machine.

The runtime module used `packaging=pom`. Its standard JAR plugin execution was bound to `package`, with the staged resource directory as `classesDirectory` and classifier `linux-x86_64`. Maven attached and installed the native-resource JAR beside its POM. There was no unclassified runtime JAR and no custom packaging extension.

The BOM managed the SDK and both runtime `type=jar`/classifier identities separately. The consumer imported the BOM and omitted explicit versions from its SDK and x86_64 runtime dependencies. It resolved and packaged successfully. An unclassified dependency-management entry alone would not describe the classified identity in that historical probe; this observation does not require a classifier or BOM in the revised product.

The runtime carried the actual unmodified debug `libmxc_ffi.so`, a compact research identity/hash manifest, and its own Native Image resource metadata. The manifest was intentionally a narrow packaging fixture; it did not purport to be a complete accepted release manifest under the full format Schema. The product manifest's schema, notice references, dependency probes, exact compatibility pairing, and archive checks remain implementation acceptance work.

The temporary SDK's Java module name was the planned `io.github.izuloom.korda.mxc`. It required `tools.jackson.core` and `requires static transitive org.jspecify`. The public probe package was `@NullMarked`. The probe exposed an ordinary Java facade, not `MemorySegment` or native addresses.

## Experiment E-PACK-02: JVM classpath and named modules

Evidence: `mechanism_verified`, real native version call after embedded-resource extraction.

Two independent application launches used the same installed JAR bytes. In classpath mode, all Java and resource JARs were on the classpath. In named-module mode, the application, SDK, Jackson, and compile annotation dependencies were on the module path, while the data-only runtime JAR remained on the classpath.

The SDK's own class loader found exactly one runtime manifest and the native resource. The probe verified the native resource SHA-256, created a private temporary directory, extracted the library, loaded it by absolute path using a global arena, and required real native version `1.1.0`. It checked `Module.isNativeAccessEnabled()` inside the actual FFM-calling module. Both launch modes passed with the corresponding explicit Java native-access permission.

The following negative JVM observations also passed: omitting native-access permission failed before extraction/loading; omitting the runtime JAR failed because no manifest existed; and changing the manifest's expected hash caused rejection before native load. These are narrow packaging negatives. They do not establish the full production extractor's symlink/race/concurrent-cache/tamper suite.

The temporary extractor removed its files after loading because it was a single-process scratch probe. Production follows MXC-C02's verified immutable cache and process-lifetime library cohort; the probe is not an implementation template for all cache lifecycle behavior.

## Experiment E-PACK-03: automatic AOT resources and permission boundary

The SDK JAR carried a version-pointer downcall descriptor and runtime-initialization configuration under its own `META-INF/native-image/<group>/<artifact>/` directory. The runtime JAR carried only its classifier resource glob in a separate metadata directory. Image building did not execute the loader, extract a native library, or require a configured MXC library path.

An attempted combined automatic permission, `--enable-native-access=ALL-UNNAMED,io.github.izuloom.korda.mxc`, exposed a concrete failure: the classpath Native Image build rejected the absent named module with a fatal `FindException`. The named-module build with the module present succeeded, but that does not make the combined property portable to classpath consumers.

The final decision removes native-access permission from dependency properties. The application supplies one mode-specific permission argument; the dependency still supplies all foreign/resource/runtime-initialization metadata automatically. No tracing agent, hand-maintained ABI list, blanket reflection configuration, private Graal feature, or unknown-module suppression is required. This is the same explicit permission boundary the application already has on a Java 25 JVM.

After that correction, both final builds and both freshly launched executables passed at default `-O2`, without the shared-arena compiler workaround. Each checked its actual calling module's native-access state, located embedded resources, verified the native hash, extracted and loaded the real MXC library, required version `1.1.0`, and ran all Jackson assertions below. The classpath executable reported an unnamed calling module; the modular executable reported `io.github.izuloom.korda.mxc`. No native-library argument or external metadata directory was provided to either executable.

The tool's help reports default targets `x86-64-v3` and `armv8.1-a`, so one additional classpath build explicitly used `-march=compatibility`. The builder reported target machine `compatibility`, and the resulting executable passed the same embedded-resource, native version, permission, and Jackson assertions on this x86_64 host. This verifies generic-target generation and execution on the current CPU. No older CPU or AArch64 hardware was available, so execution on those machines remains unclaimed. The portable product CI lane fixes this compatibility target rather than inheriting a host-specific default.

## Experiment E-PACK-04: Jackson streaming in the packaged consumer

The probe used Jackson Core 3.3.0 directly with `ObjectReadContext.empty()` and `ObjectWriteContext.empty()`. The older convenience factory overloads and parser `getText()` are deprecated in this release; the Java 25 `-Werror` build caught that, and the final source used the current APIs instead of suppressing deprecation warnings.

A strict-duplicate factory with explicit nesting/string/number limits wrote and parsed an object containing Unicode, an escaped quote and newline, explicit null, and the exact unsigned 64-bit maximum `18446744073709551615` through `BigInteger`. Separate duplicate-key and excessive-nesting documents were rejected. These assertions passed in both packaging modes on JVM and Native Image. No Databind or reflection registration for a DTO was used.

This proves a practical AOT-compatible streaming codec mechanism. It does not prove that every stable/Dev schema field, omission/default, validation rule, discriminator, or output enum is already implemented correctly. MXC-C04 and the complete schema coverage matrix supply those future requirements. The SDK keeps Jackson types internal, so a parser dependency update does not change public Java signatures.

The separate [static schema validation experiment](schema-validation.md) subsequently generated predicates from all three pinned schemas and compared 191 cases with an independent Python Draft 7 validator on both JVM and Native Image. Its explicit coverage limits remain distinct from this packaged streaming-codec test.

Inspecting the actual dependency JAR also found its bundled FastDoubleParser, jsoniter-scala-derived, and xjb notices. Their retained license inventory is broader than Jackson's top-level Apache-2.0 license; MXC-C06 lists the exact notice resource paths. This is a distribution obligation, not a reason to add another parser dependency or to write a new JSON parser.

## Experiment E-PACK-05: trusted manifest identity

The initial hash check established byte consistency only. A manifest can be altered together with the native bytes it describes, so its own digest fields do not prove that an external bundle belongs to an approved SDK release. Source review identified this gap before product implementation.

The follow-up temporary SDK embedded the approved complete `runtime.json` byte digest as a Java constant. It verified this value before parsing the manifest, then verified the native file digest. A JSON resource at `META-INF/korda-mxc/expected-runtimes.json` provided audit information but was not the authority for that check. The unchanged resource bundle passed on the Java 25 JVM and in a freshly built Native Image executable using `-O2 -march=compatibility`. The executable loaded real MXC 1.1.0 from its embedded resource and passed the existing Jackson checks without a native-library path argument.

Three separate negative JVM launches rejected their inputs before a native load:

| Alteration | Observed rejection stage |
| --- | --- |
| Change the shared-library bytes, leave the manifest unchanged | File digest mismatch. |
| Change the library and update the manifest's self-reported file digest | Manifest digest differs from the compiled constant. |
| Make both alterations, add a forged same-path audit resource, and put that JAR first on the classpath | Compiled manifest expectation still rejects the altered manifest. |

No altered library was loaded. These negative launches ran on the JVM; the additional AOT experiment verified the approved bundle path, not three newly built tampered images. The complete production cache, full release-format parser, both native targets, and all hostile archive/path cases remain implementation acceptance gates. Replacing the trusted SDK's own bytecode is outside this mechanism's trust boundary.

## Experiment E-PACK-06: multiple defining class loaders

Two separate `URLClassLoader` instances defined the same temporary SDK class while sharing only the platform parent. Without a guard, both independently called `SymbolLookup.libraryLookup` on the same absolute real MXC library and obtained version 1.1.0. FFM therefore does not supply the desired one-SDK-definition policy automatically.

A second run installed a random per-definition owner UUID and exact cohort string in a reserved `System.getProperties()` entry, synchronizing on that shared Properties object. Reusing the first definition succeeded; the second definition failed before its native-load counter incremented. A third run released two platform threads concurrently against the two definitions: exactly one definition acquired the claim and performed one native load, while the other was rejected. No native pointer or ClassLoader was stored in the Properties map.

These JVM mechanism observations support MXC-C02's explicit single-defining-loader contract. Parent-delegated SDK classes remain usable by multiple plugins/clients. They do not establish arbitrary dynamic class loading in Native Image, protection against hostile code replacing system properties, or the full application's plugin lifecycle. The claim remains after an attempted native load; a failed or closed client never makes a different native cohort safe to load in the same process.

## Reproduction recipe for the historical probes

To reproduce the recorded historical experiment, regenerate the three small temporary producer modules and an independent consumer outside the formal repositories. Do not use that old module topology as the product scaffold; the current single-artifact recipe is in [single-artifact research](single-artifact-distribution.md). Use the exact tool/dependency versions above, Java release 25, and the real upstream library rebuilt as described in the FFM report. The essential standard attachment configuration is:

```xml
<packaging>pom</packaging>
<build><plugins><plugin>
  <groupId>org.apache.maven.plugins</groupId>
  <artifactId>maven-jar-plugin</artifactId>
  <version>3.5.1</version>
  <executions><execution>
    <id>attach-linux-runtime</id><phase>package</phase>
    <goals><goal>jar</goal></goals>
    <configuration>
      <classesDirectory>${project.basedir}/src/main/resources</classesDirectory>
      <classifier>linux-x86_64</classifier>
    </configuration>
  </execution></executions>
</plugin></plugins></build>
```

Keep runtime resources below `META-INF/korda-mxc/linux-x86_64/`. Compute the hash from the actual native bytes. The runtime metadata resource include is `META-INF/korda-mxc/linux-x86_64/**`; the SDK metadata has the one `void*()` descriptor for `mxc_version` and runtime initialization for its probe package. For the complete product, generate all descriptors from the formal ABI manifest rather than copying this one-function fixture.

In the BOM, manage the classified runtime using `groupId`, `artifactId`, `type=jar`, `classifier=linux-x86_64`, and the producer version. Add an AArch64 identity separately without fabricating its native artifact. Import the BOM from the unrelated consumer POM and leave the SDK/runtime dependency versions absent.

The facade should check its own module permission, parse the small manifest through Jackson, enumerate exactly one manifest resource, hash-check/extract/load the real library, and copy the version string without freeing native static storage. Add the four JSON cases and three negatives described above. This is sufficient to regenerate the packaging fixture without retaining its source or binary in either formal repository.

For E-PACK-05, calculate SHA-256 over the final manifest's original bytes and generate a Java string constant before compiling the SDK. Compare that constant with the located bytes before parsing. Build three separate altered runtime JARs using the mutation rows above; in the resource-shadow case, place the altered runtime JAR before the SDK JAR. Assert the exact rejection stage before any library lookup. Rebuild one approved consumer with `-march=compatibility` to check the same constant-based path in AOT; do not infer AOT tamper results from JVM execution.

For E-PACK-06, compile a tiny class whose static state is a UUID, a library lookup, and an attempted-load counter. Load it twice through isolated URL class loaders with the platform loader as parent. Invoke it without a shared guard, then in a fresh JVM with a synchronized shared String claim, then with two threads released by a latch in a fresh JVM. The expected load counts are respectively two, one, and one. The production property key and exact String encoding are fixed in MXC-C02; a research probe uses its own key so that it cannot affect a real SDK in the same process. Reflection used by the test driver to invoke two isolated class definitions is not a product loading dependency.

Use a private scratch local repository:

```bash
"$MAVEN_TOOLCHAIN/bin/mvn" -B -ntp -f "$RESEARCH_DIR/producer/pom.xml" \
  -Dmaven.repo.local="$RESEARCH_DIR/local-repo" install
"$MAVEN_TOOLCHAIN/bin/mvn" -B -ntp -f "$RESEARCH_DIR/consumer/pom.xml" \
  -Dmaven.repo.local="$RESEARCH_DIR/local-repo" package
```

Set `APPLICATION_CP` to the installed SDK/runtime/dependency JARs and consumer JAR. Set `APPLICATION_MP` to the application, SDK, Jackson, and annotation JARs only, and `RUNTIME_JAR` to the classified data JAR. The exact launch/build shapes are:

```bash
"$JAVA_TOOLCHAIN/bin/java" --enable-native-access=ALL-UNNAMED \
  -cp "$APPLICATION_CP" research.consumer.Main
"$JAVA_TOOLCHAIN/bin/java" --enable-native-access=io.github.izuloom.korda.mxc \
  --module-path "$APPLICATION_MP" -cp "$RUNTIME_JAR" \
  --module research.consumer/research.consumer.Main
"$JAVA_TOOLCHAIN/bin/native-image" -O2 -J-Xmx2g --parallelism=2 \
  --enable-native-access=ALL-UNNAMED -cp "$APPLICATION_CP" \
  research.consumer.Main "$RESEARCH_DIR/packaged-classpath"
"$JAVA_TOOLCHAIN/bin/native-image" -O2 -J-Xmx2g --parallelism=2 \
  --enable-native-access=io.github.izuloom.korda.mxc \
  --module-path "$APPLICATION_MP" -cp "$RUNTIME_JAR" \
  --module research.consumer/research.consumer.Main "$RESEARCH_DIR/packaged-modulepath"
"$RESEARCH_DIR/packaged-classpath"
"$RESEARCH_DIR/packaged-modulepath"
```

For the additional portability check, add `-march=compatibility` to the classpath build and use a distinct output filename. Keep the original default-target observation separate from that explicit target check. Future portable product consumer builds use the compatibility argument by default.

No native library command-line argument is passed to either final executable: its verified native bytes come from resources. Removing the corresponding runtime JAR at image-build time, altering a resource hash, or omitting the required application permission must be tested as a failure, not silently repaired through a system lookup.

## Product distribution and release limits

The selected initial baseline is fixed for implementation: Ubuntu 24.04 LTS, glibc at least 2.39, OpenSSL 3, and the two GNU Linux CPU targets. This choice is not an assertion that an arbitrary Linux installation supplies Bubblewrap/LXC capabilities or that the existing research debug library meets the oldest image's symbol floor. Inspect the release ELF and run the target suites before publication.

Publication remains unauthorized. The [Native Build Tools Maven driver](https://graalvm.github.io/native-build-tools/latest/maven-plugin.html) and [Central Portal plugin](https://central.sonatype.org/publish/publish-portal-maven/) are selected standard mechanisms. A future task must validate the application plugin, complete POM/source/Javadoc/license/signature bundle, ownership of the Maven namespace, deterministic assembly, and local-only publishing rehearsal. No staging credentials, repository upload, artifact replacement, or release claim was made here.

The historical research suite validates its recorded standard path from a multi-artifact Maven producer to an unrelated Java consumer and embedded-native AOT application. It is not an execution claim for the revised complete single-artifact SDK. Its fixtures do not establish the complete SDK API, every codec mapping, production extractor race safety, AArch64, minimum-image compatibility, or successful isolation on this restricted host. Those gates remain visible in the Plan handoff.
