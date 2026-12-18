# SignalR-Java-01

The current deliverable is a candidate [Java server design](docs/signalr/README.md)
for ASP.NET Core SignalR interoperability, including ordinary Spring MVC
integration and a Boot adapter. Target **`SignalR`** for this batch. The
[Plan handoff](https://github.com/IzuLoom/Korda-Plan/blob/SignalR/ledger/evidence/batches/SignalR-Java-01/handoff.md)
owns execution status. Product implementation and release are outside this
documentation change. Qualify only on JDK 27, the latest GA Java release.
Spring AOT on the JVM and Native Image are optional, independent results.

All material below preserves the earlier MXC decisions, targets and evidence.
Its branch instructions and approvals apply only to that historical batch.

## MXC historical phase record

**Batch:** Korda-Mxc-01

**State:** detailed design candidate with matching-host qualification gates

**Product implementation authorized:** false

**Maven publication authorized:** false

**Integration branch:** `mxc`

**Acceptance profiles:** GNU/Linux x86_64, macOS arm64 and Windows x64 under
[C07](docs/mxc/contracts/MXC-C07-testing-product-ci.md).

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
containing all public packages and accepted native targets. OS/CPU selection is internal; no
product BOM, Dev artifact, native classifier or published reactor is required.
Local Windows x64 qualification uses the same coordinate and JPMS module. The
Windows profile defines required evidence. Consult the canonical handoff for
actual executions and pending host prerequisites.
The contract index and the API catalog record the platform and runtime identity
used by each qualification profile.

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
Linux host. The historical experiments recorded here did not qualify positive
LXC, the former Linux AArch64 target, full runtime scenarios or product
benchmarks. They ran on Debian 13/glibc 2.41 x86_64. Consult the Plan handoff
for subsequent host and product evidence. Research must not be labeled fully
accepted while a required research gate remains blocked.

The current continuation instruction treats local sandbox permissions and
unavailable host profiles as record-and-defer limitations. The
[environment gate record](docs/mxc/research/environment-gates.md) fixes each
observed blocker, unchanged acceptance obligation and actual resumption condition.
Do not repeat an unchanged denied experiment or stop unrelated design/plan/CI
work for that reason. This disposition grants no additional implementation,
publication, host-configuration or remote-provisioning authority.

The active internal runtime targets are `linux-x86_64`, `macos-aarch64` and
`windows-x86_64`. Linux AArch64 is retired from the active build, packaging and
acceptance matrix. Any Linux x86_64 host that satisfies the produced binary's
requirements is eligible. Exact dependency inspection and matching-host
execution are required.

The canonical, continuously maintained progress and next-action record belongs in
[Plan's handoff](https://github.com/IzuLoom/Korda-Plan/blob/SignalR/ledger/evidence/batches/Korda-Mxc-01/handoff.md).
