# Current phase

**Batch:** Korda-Mxc-01

**State:** detailed design candidate; environment-dependent Linux execution
gates recorded for later validation

**Product implementation authorized:** false

**Maven publication authorized:** false

**Integration branch:** `mxc`

**Acceptance profiles:** Linux and local macOS arm64 qualification under
[C07](docs/mxc/contracts/MXC-C07-testing-product-ci.md#local-macos-arm64-qualification).

The selected source baseline is Microsoft MXC `v1.1.0`, commit
`c66201839d63cae2239db5e92f1f1d6076cf5181`. Stable JSON contract `1.0.0` and
development contract `1.1.0-alpha` are distinct surfaces. Source revision, SDK
release version, and JSON contract version are not interchangeable.

## Completed candidate design scope

The catalogs contain 2,496 tracked source paths, 88 ABI entries, 1,339 public
cross-language declarations and 785 Schema rows. Every one of the 2,212
API/ABI/Schema rows has an explicit Java/internal/unsupported/excluded disposition
and implementation/test ownership. The public catalog fixes 86 types and 763
declarations, including record/enum members and complete semantics/Javadoc.

Seven versioned candidate contracts specify architecture/API, generated ABI and
loading, ownership/async/IO, exact schemas and Linux security, Native Image,
Maven distribution, and testing/product CI. Core mechanisms and choices are
fixed. Remaining execution work is expressed as concrete gates, not an invitation
to redesign the architecture. No production SDK has been implemented here.

## Single-artifact amendment

The only product coordinate is now `io.github.izuloom.korda:mxc`. Its existing
`modules/mxc` parent-free POM is the basis for the planned one JAR/JPMS module
containing all public packages and accepted native targets. Linux OS/CPU selection is internal; no
product BOM, Dev artifact, native classifier or published reactor is required.
Future Windows resources retain the same coordinate after separate acceptance.
C01/C02/C04/C05/C06/C07 and the API catalog are revised consistently; C03 ownership
and cancellation semantics are unchanged. The generic AGENTS mechanisms are
unchanged by this product-specific amendment.

The [publication audit](docs/mxc/research/single-artifact-distribution.md) pins
the real Korda source and reads back Maven Central `0.1.0`. That release contains
only HelloWorld and no MXC native engine. It stays immutable; `0.2.0` is the
planned full SDK version, not a release performed or authorized here. Its explicit
bootstrap API removal and current declaration evidence boundary are documented.

The later [Java 25 retry](docs/mxc/research/single-artifact-jvm-aot.md) resolves
the transient Maven environment prerequisite using per-process proxy and system
CA configuration. It also exposed a real JPMS Native Image resource omission:
compilation succeeded but the executable could not read its bundled manifest.
C05 revision 4 corrects the metadata generator to emit both unnamed and named
module resource registrations in the same JAR. The exact original failure and
subsequent build/run outcomes are recorded separately in E-SINGLE-02.

## Actual evidence and its limits

| Evidence | Observed result |
| --- | --- |
| Locked unmodified Rust build | Succeeded; exactly 48 Linux production exports, five layouts and 20 field offsets verified |
| Upstream native/contract tests | 73 unit, 12 FFI integration and 970 exact-contract assertions passed; these are not all real isolation tests |
| Generated Rust/header/Java FFM | Actual MXC ABI calls and all required descriptor resolutions passed on JVM and default-O2 Native Image |
| Nonblocking POSIX IO | Binary data, backpressure, captured errno/variadic calls, cancellation and EPIPE mechanisms passed on JVM/AOT |
| Actual upstream PTY bridge | Six Rust/JVM/portable-O2 AOT comparisons reproduced premature-finalizer truncation and verified the drain-before-finalize order; this is transport-fixture evidence, not isolation |
| Historical independent Maven consumers | Former split-artifact classpath/JPMS native loading and automatic AOT metadata/resources passed on the recorded x86_64 host; this does not prove the revised single-JAR product |
| Current single-JAR retry | E-SINGLE-02 passed separate cold-cache Java 25 Maven producer/consumer builds and actual classpath/JPMS JVM plus default-O2 portable Native Image runs against the same JAR. C05 revision 4 fixes the observed named-module resource omission. One real x86_64 library and one AArch64 marker establish a bounded mechanism, not full two-native-target product acceptance. |
| Historical Java/Kotlin declarations | Fourteen consumer/Javadoc cases met expected outcomes, including five intentional compilation failures; the former two-module layout and `classifier()` digest predate the current amendment |
| Static Schema mechanism | Three actual schemas generated 1,108 predicates; 191 selected cases agreed with a draft-07 oracle on JVM/AOT; not every field/branch has product runtime acceptance |
| Documentation CI | Formal records, references and Git routing are checked locally/remotely; actual PR/run identities are in Plan's handoff |

The shared-arena stress fixture exposed a GraalVM compiler optimization defect.
Its narrow workaround is recorded, but chosen confined-owner paths and packaged
consumers passed without it. The product does not globally enable that workaround
or disable temporal-safety checks.

## Open research and release gates

The actual default strict Bubblewrap attempt returned native status 0 and
launcher exit 1 because the host refused a NETLINK_ROUTE socket during namespace
setup. The explicitly executed upstream real echo test failed similarly. This is
**not successful isolated execution**. No experiment removed network isolation
or used an unsandboxed fallback to obtain a passing result.

Positive Bubblewrap filesystem/network/IO/PTY behavior requires a provisioned
Linux host. Positive LXC, AArch64 execution, full future SDK runtime scenarios and product benchmarks remain
unaccepted. These experiments ran on Debian 13/glibc 2.41 x86_64 and do not prove
the other lanes or production readiness. Research must not be labeled fully
accepted while a required research gate remains blocked.

The current continuation instruction treats local sandbox permissions and
unavailable host profiles as record-and-defer limitations. The
[environment gate record](docs/mxc/research/environment-gates.md) fixes each
observed blocker, unchanged acceptance obligation and actual resumption condition.
Do not repeat an unchanged denied experiment or stop unrelated design/plan/CI
work for that reason. This disposition grants no additional implementation,
publication, host-configuration or remote-provisioning authority.

The internal runtime targets are GNU/Linux x86_64 and AArch64. The user clarified
on 2026-12-04 that Ubuntu is an example and any compatible Linux host is eligible.
C06 revision 4 and C07 revision 3 remove the distribution-name/minimum-image
gate. Exact dependency inspection and matching-CPU execution remain mandatory. Implementation tasks
remain `planned_candidate` and do not acquire authorization from research results.

The canonical, continuously maintained progress and next-action record belongs in
[Plan's handoff](https://github.com/IzuLoom/Korda-Plan/blob/mxc/ledger/evidence/batches/Korda-Mxc-01/handoff.md).
