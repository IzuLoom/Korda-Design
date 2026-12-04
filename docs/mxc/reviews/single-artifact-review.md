# Single-artifact distribution integration review

## Scope and result

This review covers the amendment from the four-artifact candidate to one
published product coordinate, `io.github.izuloom.korda:mxc`. It starts from
Design integration commit `3f58ad7c220e4bc40fb6712902ecf3e242c1541e` and the actual
product/release evidence in [the publication audit](../research/single-artifact-distribution.md).
The Microsoft MXC source baseline remains
`c66201839d63cae2239db5e92f1f1d6076cf5181`.

The amended contracts are C01 revision 2, C02 revision 3, C03 revision 1,
C04 revision 3, C05 revision 3, C06 revision 3 and C07 revision 2. C03 ownership,
cancellation and IO behavior is unchanged; the registry updates its dependency
revisions. Every contract remains a candidate and product implementation and
publication remain unauthorized. Generic repository mechanisms in AGENTS are
unchanged.

## Cross-contract checks and resolved findings

| Concern | Reviewed disposition |
| --- | --- |
| One actual product | The same ordinary unclassified JAR contains the Java implementation and both Linux runtimes. No extra Korda parent, BOM, Dev or runtime artifact is published or hidden behind transitive resolution. |
| Existing repository compatibility | Retain `modules/mxc`, its parent-free POM and the unpublished aggregate-only root. Preserve the verified wrapper and development `0-SNAPSHOT`; stamp a concrete candidate version before all native/Java trust generation. |
| Public module and Dev access | One module exports the root, config and Dev packages. The borrowed Dev gateway stays unexported in the same module, with no qualified export or independently versioned artifact negotiation. Class availability grants no experimental permission. |
| Runtime identity | Manifest field and public record component use `runtimeId`; the original raw-byte manifest trust anchor, file hashes, private cache and process claim remain intact. Format 1 is still unpublished and rejects the old `classifier` field. |
| Producer order | Both target bundles and final manifests precede compiled expectations, generated resources and Java compilation/packaging. Every identity uses the effective candidate POM version. |
| Native Image | The sole JAR supplies FFM/initialization/resource metadata, includes all supported bundles and loads only the selected target at runtime. No OS/CPU JSON condition, hosted feature or resource-pruning result is invented. |
| Cost and attachments | Packaging/performance gates report main-JAR, per-target, AOT and selected-cache size. Sources/Javadoc do not duplicate native bytes. All distributed native targets retain their notices and separate target provenance. |
| Consumer commands | Independent review found the guide's old second Dev `requires`, optional Dev JAR and separate `MXC_RUNTIME_JAR` launch instructions. All were removed; classpath and module-path examples now use one product JAR with ordinary Java dependencies. |
| Duplicate resources | Wording now distinguishes byte-identical classpath duplicates accepted by C02, conflicting resources rejected before load, and duplicate ZIP paths rejected during package inspection. |
| Actual publication | Central `0.1.0` is a Java 25 Hello bootstrap without native libraries. Its bytes are immutable. The planned `0.2.0` deliberately removes the greeting API with a documented pre-1.0 migration. |
| Existing CI migration | Existing Hello-dependent JAR execution, AOT selection, public readback, final gate and trusted-control paths are explicit C07/task inputs. The canonical implementation moves to `eng/ci`, with argument-compatible thin old entry points; no second planner/registry is introduced. |
| Linux scope and future OS support | Both Linux targets retain their host/CPU/floor gates. A future Windows addition uses the same coordinate after its own reviewed contracts and acceptance; no current Windows implementation or behavior is claimed. |
| Historical evidence | Old two-module declarations and classified-runtime/BOM Maven/AOT observations stay clearly historical. They are not relabeled as execution of the changed single-JAR SDK. |

A separate architecture/distribution work line reviewed the API, guide, metadata,
identity and ownership changes. It independently recomputed 86 public types and
763 declarations, with declaration SHA-256
`17aa1f6c4191d237b67a6669e843d0f7e22c6d0dcab8347708d314b7c380261e`.
Its reported launch-example and evidence-tense findings were corrected and
rechecked. A separate source/release reviewer checked the actual CI migration
and found a wrapper-URL attribution error: the existing property uses Apache's
closer endpoint, while the probe downloaded the same hash from Central. C06 now
states the actual source and future mechanical URL normalization separately. The source coverage inventory remains 2,212 rows with explicit
Java/internal/unsupported/excluded dispositions; this amendment changes no native
export, exact Schema source field or Linux backend capability.

## Verification evidence

The new E-SINGLE-01 probe passed independent classpath and single-module resource
consumption, Dev delegation, the `RuntimeInfo.runtimeId()` declaration delta, the
expected failure of the old accessor, and simulated unsupported/missing-resource
cases. It used Java 21 text markers and does not prove Java 25/Kotlin full-catalog,
FFM, Native Image, AArch64 or isolated workload behavior. The fresh-cache Maven
lifecycle failed at plugin resolution because the local JVM could not resolve
Maven Central; the observed restriction was recorded without repeated attempts.

Seven local Schema-only fixtures additionally checked both valid Linux runtime
identities, rejection of the old `classifier` field, a mismatched target triple,
an unaccepted platform ID, and complete/incomplete two-target audit inventories.
To reproduce, construct the minimal manifest fields from C06 with placeholder
64-digit hashes and a shared-library/notice descriptor, validate using
`jsonschema.Draft202012Validator`, and apply those exact identity/inventory
mutations. These fixtures establish grammar behavior only; placeholder hashes
never count as native-file integrity or loader execution evidence.

The standard local command `python3 eng/ci/run.py --all` passed all eight
registered checks, including 48 self-tests using real temporary Git repositories.
It validated the seven contracts, 2,212 coverage rows, 86 types/763 declarations
and both runtime format Schemas. `git diff --check` also passed. These are
documentation results, not native-product acceptance. Remote PR and merged-push run identities are recorded in
Plan's canonical handoff after they actually occur. No probe source, generated
class, downloaded artifact, raw log or binary is a repository deliverable.

## Remaining product acceptance

MXC-CONSUMERS regenerates and compiles the entire current catalog on Java 25 and
Kotlin with the one module. MXC-PACKAGING and MXC-AOT test the actual single JAR,
normal dependencies, compiled trust and both native target inventories. Genuine
Linux backend, AArch64 and release-floor gates remain unchanged. C07 and the Plan
assign those executable checks, including migration of the existing Hello-only
pipeline; documentation success cannot satisfy them.
