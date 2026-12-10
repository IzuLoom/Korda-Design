# Korda.Mxc core technical decisions

These revision-1 decisions fix implementation direction without authorizing
production coding or claiming a blocked acceptance gate passed. Their fixed
engine is MXC v1.1.0 at `c66201839d63cae2239db5e92f1f1d6076cf5181`.

| ID | Selected mechanism | Compared alternative and reason | Contract / evidence |
| --- | --- | --- | --- |
| D01 | Java 25 core/API with Kotlin interoperability | A Kotlin core/DSL adds a consumer runtime and is outside this product scope | C01; independently compiled Java/Kotlin consumers |
| D02 | Existing Rust engine through FFM | JNI/C++/CLI bridges add ABI/process/ownership boundaries without solving an absent mechanism; rewriting isolation would abandon upstream semantics | C02/C05; generated JVM/AOT calls |
| D03 | cbindgen then pinned jextract | Handwritten declarations risk drift; unreviewed generated defaults do not supply verified symbol loading or ownership | C02; Rust/C/Java layouts and ELF reconciliation |
| D04 | Exact runtime cohort with compiled manifest-digest anchors | A version string or self-declared hash cannot authenticate an approved native bundle; first-use downloads add another supply-chain path | C02/C06; packaged and tamper experiments |
| D05 | Separate bounded platform control and IO owners | Concurrent blocking wait/kill violates native serialization; CompletableFuture alone cannot cancel a foreign call; a global control loop can stall unrelated children | C03; source audit and POSIX mechanisms |
| D06 | Transferred descriptors, nonblocking poll and bounded Java queues | Opaque stdin writes lack an independent closer; cross-thread descriptor close/reuse is unsafe; JDK-private fd injection adds unsupported access | C02/C03; binary, errno, cancellation and EPIPE JVM/AOT probes |
| D07 | Explicit operation cancellation and minimal completion views | CompletableFuture cancellation changes an observer without proving native termination; execution and observation deadlines must remain separate | C03; independently reviewed races and test gates |
| D08 | Immutable typed stable authoring plus exact Dev JSON | Untyped maps weaken normal use; exposing Windows fields as Linux features invents support; dropping exact compatibility loses explicit source disposition | C01/C04; complete public and source catalogs |
| D09 | Jackson Core with static generated exact validation | Databind adds reflection/reachability work; a new tokenizer repeats mature parsing functionality; a general runtime Schema compiler is unnecessary for three fixed contracts | C04; actual Jackson and validator JVM/AOT probes |
| D10 | Automatic metadata with explicit application native permission | A combined classpath/module permission in dependency properties caused an actual AOT unknown-module failure; a private Graal feature is unnecessary | C05; independent classpath/JPMS consumers |
| D11 | Confined owner arenas and process-lifetime library lookup | Shared-arena stress exposed an optimizer defect; product paths do not require a global compiler workaround or disabled lifetime checks | C03/C05; failed stress shape versus passing actual owner paths |
| D12 | One product GAV `io.github.izuloom.korda:mxc`, with all native runtimes selected internally | Matches the existing parent-free `modules/mxc` publication and one-dependency requirement; Stable/Dev packages and Linux resource bundles share one JAR/JPMS module; no runtime resolver or extra product dependencies | C01/C02/C05/C06; [actual publication and amended packaging evidence](../research/single-artifact-distribution.md); earlier classified/BOM experiments are historical |
| D13 | Explicit Linux scope guard and UI refusal | Linux source can route W365 remotely, and local UI is accepted but ignored; forwarding would exceed scope or imply unenforced security | C04; pinned dispatcher/model source and independent review |
| D14 | Python dependency-aware scheduling with separate document/product gates | YAML path logic duplicates local behavior; all-product checks on prose waste work; valid documents do not establish native security | C07; real temporary-Git tests in both repositories |
| D15 | Linux runtime build and execution evidence | The local `mxc` milestone inspects both runtime resources and executes the host-matching resource on one available Linux host. Release and promotion require matching execution on both supported CPUs. | C06 revision 5 and C07 revision 5 define qualifying local execution and the evidence required for permission-limited GitHub-hosted cases. |

Official Java/GraalVM/Maven documentation and exact source comparisons are linked
from the individual contracts and research records. Standard generators,
parsers, Maven lifecycles and JDK concurrency primitives do the general work;
custom logic is limited to exact SDK mapping, ownership, cohort verification and
dependency-aware engineering rules.

## Remaining limits are concrete gates

This host's NETLINK_ROUTE restriction prevents successful default isolated
Bubblewrap execution. LXC, AArch64, future SDK stress and
security tests, and meaningful benchmarks remain open. Their environments,
commands and assertions are fixed by C07 and Plan. A weaker request, mock,
source observation or compilation result cannot fill missing execution evidence.
No result here authorizes production implementation or external publication.

The single-artifact amendment supersedes D12's former four-artifact choice.
D04's compiled trust anchor and D10's explicit native permission remain unchanged.
AOT includes all bundled runtime resources automatically; it does not introduce a
GraalVM Feature solely to reduce image size. The immutable `0.1.0` Hello release
is a bootstrap predecessor; C01 fixes its explicit pre-1.0 migration to the
planned `0.2.0` SDK without preserving an unrelated greeting API.
