# Single-artifact distribution and published bootstrap audit

Recorded: 2026-12-04. Scope: a distribution-design correction, read-only inspection
of the existing product and public repository, and a bounded local packaging
probe. This work authorizes no product change or publication. MXC-C06 is the
normative distribution contract; this document records its evidence and the
limits of that evidence.

## Decision

The sole public product coordinate is **`io.github.izuloom.korda:mxc`**. An
application declares one dependency on its chosen version. The main JAR contains
the stable API, the explicit Dev API packages, private implementation and FFM
code, and all accepted native runtime bundles for that release. The one Java
module remains `io.github.izuloom.korda.mxc`. Internal source organization does
not create additional published product artifacts.

The proposed first complete SDK version is **0.2.0**. This is a planning baseline,
not a published release or permission to publish. Version 0.1.0 already exists
and remains immutable. The future consumer declaration is:

```xml
<dependency>
  <groupId>io.github.izuloom.korda</groupId>
  <artifactId>mxc</artifactId>
  <version>0.2.0</version>
</dependency>
```

Do not publish or transitively require separate Korda stable, Dev, native-runtime,
or BOM products behind that declaration. Jackson Core and JSpecify remain
ordinary third-party dependencies with the scopes defined by MXC-C06. One Korda
product dependency does not mean that third-party libraries must be shaded into
the main JAR or reimplemented.

The initial native resource identities are `linux-x86_64` and `linux-aarch64`.
They identify directories and verified runtime manifests inside the main JAR;
consumers do not select Maven classifiers. The loader detects the execution
platform and selects, verifies and extracts the matching bundle. Unsupported
platforms and missing or invalid matching resources fail before native loading.
They do not cause a download, selection of another platform's library, or
unisolated workload execution.

Future Windows support will add reviewed and accepted Windows resources to the
same coordinate. No Windows runtime, ABI, extraction behavior or execution
support is accepted by this Linux-only revision. The current Linux manifest
grammar is not a claim that a Windows library can be added without the required
contract and implementation changes.

## Actual product and release inspected

The inspection used a clean, read-only clone of
[IzuLoom/Korda](https://github.com/IzuLoom/Korda). The relevant product files are
identical between the released commit and the inspected integration tip; their
only intervening diff is `AGENTS.md`.

| Identity | Observed value |
| --- | --- |
| Inspected product integration tip | `e2887051fd9aa4bf1f2c2ae31f67d41ce84a9150` |
| Released tag | `mxc/v0.1.0` |
| Annotated tag object | `1f9c2201bc158f7a0c5ad5a0ff3e7a06568bc773` |
| Tag's complete source commit | `26191a0c92f611b55055d427abee7ccc61aa5a7e` |
| Public release coordinate | `io.github.izuloom.korda:mxc:0.1.0` |
| Central metadata versions | Only `0.1.0`; `latest` and `release` are `0.1.0` |
| Central metadata `lastUpdated` | `20261203182811` |
| Release workflow run | [47172259086](https://github.com/IzuLoom/Korda/actions/runs/47172259086), completed successfully |
| GitHub release | [mxc 0.1.0](https://github.com/IzuLoom/Korda/releases/tag/mxc/v0.1.0), published 2026-12-03T18:28:34Z |

The source audit is pinned to the released commit, with the following Git blob
identities. These are source object IDs, distinct from downloaded-file SHA-256.

| Source path | Git blob |
| --- | --- |
| `pom.xml` | `071d2c29baa5950e60aca26f2b4c2ce63d9e6a72` |
| `modules/mxc/pom.xml` | `6cfa4cc53ddcfd3084e57d168b5979d26919ea1d` |
| `modules/mxc/src/main/java/module-info.java` | `806c4aeb4f3401a2d68b63984c775da22d49eb7f` |
| `modules/mxc/src/main/java/io/github/izuloom/korda/mxc/HelloWorld.java` | `d51dc8e1c097284d19a6c1169b9df04f08850348` |
| `products.json` | `dd708300122777671c5867b1b6939e12f1d9abb7` |
| `.github/workflows/release.yml` | `001e4f0c821c2cd3d23546b7885fec92148789f6` |
| `scripts/ci/check_release_pom.py` | `03f8b2d82fa4eeaeb60c5bd5eb1fc5ccf17d64ae` |
| `scripts/ci/product_release.py` | `02416e4e67fb3b3d083826431e0877a5223018c5` |

The root POM is an aggregate-only
`io.github.izuloom.korda:korda-reactor:0-SNAPSHOT` with `packaging=pom`, one
`modules/mxc` entry, and `maven.install.skip` / `maven.deploy.skip` enabled. The
product POM declares its own group, artifact and version and has **no parent**.
It targets Java 25 and already uses the final Java module name. The source POM's
development version is `0-SNAPSHOT`; `check_release_pom.py` materializes the
tagged release version before packaging. The downloaded public POM contains
`0.1.0` and does not require the unpublished reactor.

`products.json` assigns the product exactly `packages: ["mxc"]`. The release
workflow validates its product tag and source, runs the product build and security
checks, compares the candidate with public coordinates, signs a locally assembled
bundle, publishes through the Central Portal API, reads back the public files,
and runs the registered example. The observed publish job
[144490589054](https://github.com/IzuLoom/Korda/actions/runs/47172259086/job/144490589054)
reports success for both signing/publication and public readback/example steps.
This is evidence about an existing workflow, not authorization to run it or a
model to copy into documentation CI. No workflow was dispatched by this audit.

### Real Maven Central bytes

The files below were actually retrieved from the official
[version directory](https://repo.maven.apache.org/maven2/io/github/izuloom/korda/mxc/0.1.0/).
The metadata was read from
[maven-metadata.xml](https://repo.maven.apache.org/maven2/io/github/izuloom/korda/mxc/maven-metadata.xml).

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `mxc-0.1.0.pom` | 5,414 | `0bd9bd7728c3a757867e0e90100fcf97bd49e79ecbf5cd312d64475a2a9bb212` |
| `mxc-0.1.0.jar` | 5,110 | `1c83aa274059d5c5a279c2da51de174a9475794d4a5691c8aae7c2e9cfaafeba` |
| `mxc-0.1.0-sources.jar` | 4,714 | `38ecc35e061e8549020cdb88988c8576edfdd9a4a5fa3a2fe4acb59fc057d1ba` |
| `mxc-0.1.0-javadoc.jar` | 108,351 | `877273b1082427118a58ffb3cf9a422593e4f7436a141fcd47fd7637f8049e80` |

The public POM has no parent and its only dependency is test-scoped JUnit. The
main JAR's class files are `HelloWorld.class`, `package-info.class` and
`module-info.class`. Its manifest identifies Java 25 and names `HelloWorld` as
the executable main class. None of these downloaded JARs contains a `.so`,
`.dll` or `.dylib`. The main JAR, sources and Javadoc contain 16, 16 and 52 archive
entries respectively, including directory entries. Reading these bytes and the
successful release run proves the published bootstrap's existence and shape; it
does not validate the future native SDK, its FFM configuration or its security.
This audit did not independently verify the release's OpenPGP signatures.

### Hello bootstrap disposition

The published class is
`public final io.github.izuloom.korda.mxc.HelloWorld`, with a private constructor
and exactly these declared public methods:

```java
public static String greeting();
public static void main(String[] args);
```

`greeting()` returns `Hello, World!`; `main` ignores arguments and prints that
greeting followed by a line ending. This is a release/bootstrap smoke example,
not an MXC operation. The current SDK catalog's 86 types do not acquire a greeting
API. The planned 0.2.0 SDK explicitly removes `HelloWorld` in a documented pre-1.0
breaking change, replacing the bootstrap usage with the real client example in
the consumer guide. Existing users needing the bootstrap retain version 0.1.0;
its public bytes are not replaced. The SDK compatibility gate must account for
this intentional removal rather than declaring compatibility with every 0.1.0
public symbol.

## Why standard Maven supports this design

Maven's [resource packaging convention](https://maven.apache.org/guides/getting-started/index.html#how-do-i-add-resources-to-my-jar)
puts resources into a normal JAR while retaining their paths. A native shared
library can therefore travel as a resource beside Java classes. The SDK loader,
specified by MXC-C02, supplies platform selection, verification, filesystem
extraction and FFM loading. Maven resolves the product artifact; it does not
automatically implement these runtime operations.

Maven's [dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html)
resolves declared transitive dependencies. The published product POM must retain
the required third-party declarations. OS profiles, a consumer platform-detection
plugin, a classifier declaration, a BOM import, and additional Korda dependencies
are unnecessary for the selected single-JAR layout.

The official [POM guide](https://maven.apache.org/guides/introduction/introduction-to-the-pom.html#project-inheritance-vs-project-aggregation)
distinguishes aggregation from inheritance. Retain the existing standalone
`modules/mxc/pom.xml` and unpublished aggregate-only root: the consumer POM does
not require a new public parent coordinate or a POM-flattening extension.

Maven's [POM reference](https://maven.apache.org/pom.html#dependencies) explains
classified attachments. The standard [source goal](https://maven.apache.org/plugins/maven-source-plugin/jar-no-fork-mojo.html)
and [Javadoc goal](https://maven.apache.org/plugins/maven-javadoc-plugin/jar-mojo.html)
attach documentation to the same project. The POM, main JAR, source JAR, Javadoc
JAR, signatures and checksums are companion publication files, not four product
dependencies. [Central's requirements](https://central.sonatype.org/publish/requirements/)
still apply to those files; a single product does not eliminate its metadata or
documentation attachments.

### Consequences that implementation must preserve

| Area | Required consequence |
| --- | --- |
| Public Java and Dev API | One named module; Dev packages remain explicit; private implementation packages are not exported through a former inter-module SPI. |
| Runtime identity | `RuntimeInfo.runtimeId()` and manifest `runtimeId` describe an internal platform identity, not a Maven classifier selection. |
| Native producer order | Build and accept each target, complete each runtime manifest, hash its final bytes, generate compiled expectations, then package one main JAR. |
| Resource processing | Copy native bytes with filtering disabled; fail on unexpected or duplicate archive entries. |
| Integrity and ownership | Keep compiled manifest digests, validated extraction, cache ownership, and one defining-loader policy from MXC-C02. Co-location alone is not an integrity check. |
| Native Image | Embed automatic metadata and all accepted runtime resources in the same artifact; retain runtime initialization and runtime platform selection. No private Graal feature or new platform-selection plugin is introduced. |
| Size | The main JAR and the initial automatic Native Image resource set carry both accepted Linux bundles. This is an explicit distribution cost, not a claim of target-specific image pruning. |
| Source attachment | Source Plugin defaults to including resources. Exclude native/runtime metadata resource trees from the source attachment while retaining source and required source notices; avoid duplicating the native payload into documentation attachments. |
| Release acceptance | Resolve one public Korda GAV with a self-contained POM; verify both internal Linux bundles, no extra Korda product artifacts, one module, standard attachments, and unchanged security failure behavior. |
| Future platforms | Extend the same GAV only after platform-specific contracts and native execution acceptance; no current Windows support claim. |

Previous classifier/BOM experiments remain valid historical mechanism evidence.
Their separate-artifact topology is superseded by this decision. Their successful
Java 25/Native Image native calls must not be relabeled as a new all-resources,
single-artifact release test.

## Existing CI migration

The released source also contains concrete Hello assumptions outside its Java
class. They must be migrated together; deleting only the class and clearing the
smoke registration would silently remove the existing Native Image check.
These observations use the same complete source commit recorded above.

| Actual source and behavior | Required migration for the complete SDK |
| --- | --- |
| `products.json` maps `smoke.mxc` to `Hello, World!`; `scripts/ci/products.py` accepts only `packages` and optional single-line `smoke` declarations. | Retain this file as the sole product/package ownership source with `mxc` owning exactly `mxc`. Remove the SDK greeting smoke entry; the canonical check registry selects real independent consumers. |
| `modules/mxc/pom.xml` puts `HelloWorld` in the main JAR's `Main-Class` manifest entry. | Remove that entry with the bootstrap class. The SDK is a library; executable JVM/AOT mains belong to independent consumer projects. |
| `modules/mxc/src/main/java/io/github/izuloom/korda/mxc/HelloWorld.java` and its same-package `src/test/java/.../HelloWorldTest.java` contain only the greeting; `package-info.java` and `src/main/java/module-info.java` describe that example. | Foundation removes the bootstrap class/test, replaces the package/module documentation and establishes the full SDK exports. Keep the valid SDK package; do not preserve the greeting as an uncataloged public API. |
| `.github/workflows/build.yml` installs GraalVM only when `smoke` is nonempty, then runs `java -jar` and `native-image --no-fallback -jar` on the product JAR and compares stdout. | Select AOT through the canonical dependency/check plan, independent of legacy smoke registration. Python runs independent consumers using the one SDK artifact and its dependencies; success requires the specified native assertions. |
| `scripts/ci/product_release.py::verify_public` compares the four public files with the candidate, then executes each smoke JAR directly. | Keep exact-byte public readback. The new SDK verifier consumes those downloaded bytes and their POM from an isolated consumer repository; it does not attempt to execute the SDK JAR or substitute a rebuilt JAR. |
| `scripts/ci/plan.py` emits `modules`, `versions`, `products`, `smoke`; `scripts/ci/verification.py` recognizes the old Build/Rehearse/security job set. | Migrate selection and final verification to the one canonical lane plan; require every selected native/JVM/AOT/package result and reject missing, skipped or conflicting results. Preserve the public `CI / Verification` job name while updating its actual acceptance logic. |
| `build.yml` and `release.yml` use a `release-control` worktree from the triggering revision; `ci.yml`'s gate checks out only `scripts/ci`. | Include `eng/ci` in trusted-control and sparse-checkout paths. Compatibility wrappers locate canonical code beside their own trusted checkout, never an alternative implementation in the tested tag checkout. |
| `scripts/ci/check_release_pom.py` stamps the standalone product version; `scripts/ci/set-release-version.sh` forwards to it. | Keep one materializer and its existing entry points; stamp the effective candidate version before generating runtime manifests, compiled trust constants or packaged resources. Extend checks for a parent-free POM and the one-product publication boundary. |

The canonical implementations live in `eng/ci`, including `registry.py`,
`checks.py`, `run.py` and the migrated `products`, `plan`, `verification`,
`check_release_pom`, `product_release`, `release_tag`, `release_notes` and
`sync_product_choices` modules. The existing corresponding `scripts/ci/*.py`
paths are thin argument-preserving adapters. They must not retain a second path
classifier, registry, publication validator or final gate. Move the existing
temporary-Git and release-control tests from `scripts/ci/test_*.py` into
`eng/ci/tests` and extend them for the new lanes. Existing workflow filenames
remain `ci.yml`, `build.yml`, `release.yml`, `release-tag.yml` and `security.yml`;
YAML invokes the canonical Python orchestration rather than owning consumer
commands or check selection.

The legacy greeting verifier is restricted to read-only historical replay of
`io.github.izuloom.korda:mxc:0.1.0` at source commit
`26191a0c92f611b55055d427abee7ccc61aa5a7e`, with the audited fingerprints above.
An arbitrary tag's `smoke` field, an unknown version, or a missing SDK check may
not select this legacy path or bypass current SDK acceptance. This exception
preserves the meaning of the old publication and does not authorize a release.

### Version materialization

Keep the existing committed `0-SNAPSHOT` development POM values, including the
unpublished reactor. They are development inputs, not Central releases. The
documentation's `0.2.0-design` API version is distinct from the effective Maven
version. The proposed first complete SDK release is `0.2.0`; no tag is created
and no release is run by this research.

In a future authorized candidate or local rehearsal checkout, the single version
materializer first writes the selected `MAJOR.MINOR.PATCH` product POM version.
The current workflow's `0.0.<run>` rehearsal value is a temporary local/CI
candidate identity, not a published SDK version. Native staging manifests'
`sdkVersion`, generated expectations and JAR/POM coordinates must all derive
from the same effective product version after this step; none may hardcode
`0.2.0` or consume `api_version`. An ordinary development build similarly uses
its effective development version consistently and is never publication-eligible.
The root reactor remains unpublished and never becomes a consumer parent.

For source-only reproduction, inspect the pinned `products.json`,
`modules/mxc/pom.xml`, `scripts/ci/{products,plan,verification,product_release,check_release_pom}.py`
and `.github/workflows/{ci,build,release}.yml` with `git show <source-commit>:<path>`.
No release CLI, tag preparation command, workflow dispatch or publishing endpoint
is needed to confirm these coupling points.

## Local bounded probe: E-SINGLE-01

The local host supplied OpenJDK **21.0.13.1**, Linux x86_64. Its compiler and JAR
tool modules were invoked through `java -m` because separate tool launchers were
absent. The installed runtime lacked `ct.sym`; compilation used that compiler's
current Java 21 system modules/default target, not a claimed `--release 25` run.

A temporary fixture combined two ordinary text payloads at
`META-INF/korda-mxc/<runtimeId>/native/marker.txt`, stable/Dev probe packages, and
the exact updated `RuntimeInfo` record declaration in one JAR. Its module name
was `io.github.izuloom.korda.mxc`. An unrelated consumer compiled against that
JAR, with real `org.jspecify:jspecify:1.0.0` available at compile time through
`requires static transitive org.jspecify`. This probe did not create a native
library or implement the product loader.

| Observation | Result and boundary |
| --- | --- |
| Classpath launch | Selected the x86_64 marker; both marker resources were present; Dev used the same probe implementation; `RuntimeInfo.runtimeId()` succeeded. |
| Single-module launch | The same packaged bytes and consumer passed with the named SDK module; no separate native-resource module or classpath resource JAR was required. |
| Synthetic Windows/riscv64 properties | Both rejected by the fixture's platform selector; this is a simulated rejection test, not Windows or RISC-V execution. |
| Selected x86_64 marker removed | Failed for the missing selected resource despite the other architecture's marker remaining present. |
| Old `RuntimeInfo.classifier()` consumer | Independent compilation failed with the expected missing-symbol error. |
| JSpecify runtime | Both launches succeeded without adding the annotation JAR to the runtime path; this is the standard static module requirement behavior. |
| Fresh-cache Maven lifecycle | Not passed: JVM DNS resolution of `repo.maven.apache.org` failed while resolving the Resources Plugin before compilation. |
| Native behavior | Not tested: no FFM call, MXC operation, native extraction, Native Image build, Kotlin consumer, AArch64 execution or sandbox acceptance was performed by E-SINGLE-01. |

Maven **3.10.2** was downloaded from its official Central distribution and its ZIP
matched the existing product wrapper's SHA-256
`7d69999d218e025cf1c14691ba748a09706e47999bd505009403cef9d757c2df`.
At the E-SINGLE-01 stage, the isolated producer build failed with `Temporary
failure in name resolution` for Maven Central and was not retried. The separate
HTTP readback did not turn that failed JVM resolver into a pass. The later
user-requested retry is recorded as [E-SINGLE-02](single-artifact-jvm-aot.md):
explicit per-invocation Maven proxy settings and the existing system Java trust
store resolve the environment problem while preserving TLS verification. Its
new cold-cache, real-native and executable results retain their own scope; the
historical E-SINGLE-01 outcome above is unchanged.

The exact record shape came from `public-api.json`:

```java
public record RuntimeInfo(String sdkVersion, String nativeVersion,
        String upstreamCommit, String abiFingerprint, String runtimeId,
        String targetTriple, java.nio.file.Path libraryPath, boolean nativeImage) {}
```

Only its declaration and generated accessor were checked here; its production
argument validation and lifecycle semantics were not implemented. Historical
whole-catalog Java 25/Kotlin compilation remains historical evidence. The changed
catalog and final product still require their full Java 25/Kotlin, fresh-cache
Maven, JVM and Native Image acceptance lanes.

## Reproduction without retained experiment files

All following work belongs in a newly created local temporary directory outside
Design and Plan. Do not commit the fixture sources, downloaded JARs, caches,
archives or output. No release credentials or upload commands are needed.

### Audit the published files

Use the source commit and tag above with `git show`, `git rev-parse` and
`git ls-tree`. Read back Central independently, compute the listed fingerprints,
and inspect the POM and ZIP directory:

```python
import hashlib, io, urllib.request, zipfile
base = "https://repo.maven.apache.org/maven2/io/github/izuloom/korda/mxc/0.1.0/"
for suffix in (".pom", ".jar", "-sources.jar", "-javadoc.jar"):
    name = "mxc-0.1.0" + suffix
    data = urllib.request.urlopen(base + name, timeout=30).read()
    print(name, len(data), hashlib.sha256(data).hexdigest())
    if suffix == ".pom":
        print(data.decode("utf-8"))
    else:
        print(zipfile.ZipFile(io.BytesIO(data)).namelist())
```

Re-run the bootstrap itself only with Java 25 or newer, using the downloaded
0.1.0 main JAR and `java -jar mxc-0.1.0.jar`. Its expected single greeting is not
an MXC behavioral test. The audit above did not rerun that Java 25 executable;
the actual release workflow's successful smoke step is separately identified.

### Recreate the single-module resource fixture

Create `producer/src/main/java` and `producer/src/main/resources` plus an
independent `consumer/src/main/java`. Use the record above at
`io/github/izuloom/korda/mxc/RuntimeInfo.java`. The fixture module descriptor is:

```java
module io.github.izuloom.korda.mxc {
    requires static transitive org.jspecify;
    exports io.github.izuloom.korda.mxc;
    exports research.bundle;
    exports research.bundle.dev;
}
```

Place this small mechanism example at `research/bundle/Resources.java`:

```java
package research.bundle;
@org.jspecify.annotations.NullMarked
public final class Resources {
    private Resources() {}
    public static String selected() throws java.io.IOException {
        if (!System.getProperty("os.name").equals("Linux"))
            throw new UnsupportedOperationException("Unsupported OS");
        String id = switch (System.getProperty("os.arch")) {
            case "amd64", "x86_64" -> "linux-x86_64";
            case "aarch64", "arm64" -> "linux-aarch64";
            default -> throw new UnsupportedOperationException("Unsupported architecture");
        };
        return id + ":" + read(id);
    }
    public static String read(String id) throws java.io.IOException {
        String path = "META-INF/korda-mxc/" + id + "/native/marker.txt";
        try (var in = Resources.class.getModule().getResourceAsStream(path)) {
            if (in == null) throw new IllegalStateException("Missing platform resource: " + id);
            return new String(in.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8).trim();
        }
    }
}
```

Add `research.bundle.dev.DevResources.selected()` as a static delegating method
to `Resources.selected()`. Write `X86` and `ARM` text markers into the respective
resource paths. The unrelated consumer's descriptor contains only
`module research.consumer { requires io.github.izuloom.korda.mxc; }`; its
`research.consumer.Main` uses `@NullMarked` and checks these expressions:

```java
var info = new io.github.izuloom.korda.mxc.RuntimeInfo(
    "0.2.0", "1.1.0", "c66201839d63cae2239db5e92f1f1d6076cf5181",
    "0".repeat(64), "linux-x86_64", "x86_64-unknown-linux-gnu",
    java.nio.file.Path.of("/tmp/probe-lib.so"), false);
assert info.runtimeId().equals("linux-x86_64");
assert research.bundle.Resources.selected().equals("linux-x86_64:X86");
assert research.bundle.Resources.read("linux-aarch64").equals("ARM");
assert research.bundle.dev.DevResources.selected().equals(research.bundle.Resources.selected());
```

`/tmp/probe-lib.so` is only a value for the declaration probe; no such library is
created or loaded. Download the ordinary JSpecify 1.0.0 JAR from Central into
the temporary root; its observed SHA-256 is
`1fad6e6be7557781e4d33729d49ae1cdc8fdda6fe477bb0cc68ce351eafdfbab`.
From that root, create the two classes directories and run:

```sh
java -m jdk.compiler/com.sun.tools.javac.Main --module-path jspecify-1.0.0.jar \
  -d producer/classes $(rg --files producer/src/main/java -g '*.java')
java -m jdk.jartool/sun.tools.jar.Main --create --file single-bundle.jar \
  -C producer/classes . -C producer/src/main/resources .
java -m jdk.compiler/com.sun.tools.javac.Main \
  --module-path single-bundle.jar:jspecify-1.0.0.jar \
  -d consumer/classes $(rg --files consumer/src/main/java -g '*.java')
java -m jdk.jartool/sun.tools.jar.Main --create --file consumer.jar -C consumer/classes .
java -ea -cp consumer.jar:single-bundle.jar research.consumer.Main
java -ea --module-path consumer.jar:single-bundle.jar \
  --module research.consumer/research.consumer.Main
```

Repeat the classpath launch with `-Dos.name=Windows` and with
`-Dos.arch=riscv64`; each must fail with the selector's unsupported-platform
exception. Create a local copy of the JAR omitting only the x86_64 marker and
require failure for that missing resource. Compile a separate consumer method
`String old(RuntimeInfo info) { return info.classifier(); }` against the fixture;
require a missing-symbol compilation error. These synthetic resources are never
substituted for real architecture or native acceptance.

The following is the historical E-SINGLE-01 reconstruction recipe; use
[E-SINGLE-02](single-artifact-jvm-aot.md) for the actual Java 25 retry and native
packaging continuation. To recreate the original Maven lane, create a
parent-free `research.local:single-bundle:1.0` producer POM with compiler release
21, the JSpecify 1.0.0 compile dependency and pinned Resources 3.5.0, Compiler
3.16.0, Surefire 3.6.1 and JAR 3.5.1 plugins. Run Maven 3.10.2 `package` with an
empty task-local `-Dmaven.repo.local`. Then place its main JAR and POM in a local
file repository and build an unrelated consumer with exactly that one direct
fixture dependency and another empty local repository. Verify the real resolved
transitive dependency graph. This final consumer step was not reached during
E-SINGLE-01. E-SINGLE-02 separately records the later successful cold-cache
producer and independent consumer, without rewriting this earlier attempt.
