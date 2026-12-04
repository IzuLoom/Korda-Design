# Restricted-environment research disposition

## Authority and evidence boundary

The continuation instruction is to record local sandbox permissions and missing
host prerequisites, continue all unaffected research/design/planning, and avoid
repeating an unchanged blocked attempt. This record applies to the fixed MXC
`v1.1.0` source `c66201839d63cae2239db5e92f1f1d6076cf5181` and the existing
Linux research evidence. It does not waive a future product or release gate.

The prior experiments used Debian 13/glibc 2.41 on x86_64. Their detailed
conditions and observed failures remain in [the native experiment
record](native-experiment-record.md), [FFM/AOT research](ffm-aot.md) and
[packaged-consumer research](maven-ecosystem.md). The continuation reviewed those
committed conclusions; it did not claim a new successful execution or repeat
the same permission-denied experiment.

Core architecture and API choices remain fixed by C01-C07. A recorded host
limitation does not require the next executor to redesign the API, replace FFM,
weaken isolation or select another native engine. Plan owns implementation
status and the sole handoff; this document owns the research limitation and its
evidence boundary.

## Linux host clarification (2026-12-04)

The user clarified that Ubuntu is an example and Linux is the required platform.
C06 revision 4 and C07 revision 3 supersede the earlier distribution-floor
requirement. Debian/glibc 2.41 is an eligible Linux execution host; its actual
versions remain evidence context. E04 below is historical and is no longer an
independent required gate. Actual binary dependency checks, matching CPUs and
backend capability tests remain required.

## Outstanding environment-dependent evidence

| Gate | Actual observation or missing condition | Current disposition | Exact resumption condition and required evidence |
| --- | --- | --- | --- |
| E01 — Bubblewrap positive execution | The explicitly executed upstream real echo failed; the real C ABI diagnostic returned API status 0 but launcher exit 1 because `NETLINK_ROUTE` socket creation was forbidden. | Observed execution failure caused by the host; successful isolation/security/IO/PTY remain unverified. | A local Linux host with the unchanged default user/network-namespace prerequisites. Run the exact real-echo and diagnostic recipe in the native record, then C07's paired allow/deny and real IO/PTY cases on JVM/AOT. |
| E02 — LXC profiles | Dispatch/error tests ran; no suitable positive LXC host profile was exercised. | `not_run` for real unprivileged no-network and privileged network profiles, lifecycle, streams/PTY and teardown. | An authorized local host with the explicit C04/LXC prerequisites and independently identified profiles. Preserve the documented root/init, DHCP, IPv6, inherited-stdio and generic-phase limits. |
| E03 — Matching AArch64 execution | The research execution evidence is x86_64; no matching AArch64 machine was available. | `not_run` for that CPU's native layout/runtime and JVM/AOT execution. | A matching AArch64 Linux host. Build the fixed source/cohort, verify layouts/exports and execute the packaged JVM and Native Image mechanisms. A cross-build or emulated guest does not satisfy the matching-CPU gate. |
| E04 — Historical minimum distribution floor | Earlier research selected Ubuntu 24.04/glibc 2.39; the user clarified this was an example. | Superseded as an acceptance gate by C06 revision 4/C07 revision 3. | Record actual Linux host and ELF/libc dependencies; execute on matching CPUs. No extra Ubuntu or minimum-image run is required. |
| E05 — Genuine sandbox resource/performance baseline | Successful strict launches are a prerequisite and E01/E02 are unresolved here. | No accepted sandbox throughput, latency or resource measurements. | Usable genuine backends under identical policies. Apply C07's fixed correctness-first workloads and separate observation latency from physical cleanup. Full SDK measurements also require authorized product implementation. |

The inspected local VM alternative stopped before boot because its emulator,
kernel/root filesystem and acquisition/build prerequisites were unavailable.
This is an environment-setup observation, not a guest sandbox result. It is not
a separate reason to repeat package downloads or seek broader privileges in an
unchanged restricted session. The [existing feasibility
record](native-experiment-record.md#local-vm-feasibility-follow-up) describes the
conditions under which that route could be considered later.

## Work that can continue now

Review and maintain exact source/ABI/API/Schema coverage, technical contracts,
consumer declarations, reproducible experiment specifications, detailed task
packets, real-Git documentation CI, immutable Design/Plan bindings and the
remote `mxc` integration record. Reuse still-valid mechanism and consumer
evidence. Correct an actual inconsistency without rerunning unrelated native
experiments. New local evidence may be added when it answers a distinct design
question within the available permissions.

No automatic retry, privilege escalation, remote machine provisioning, security
policy change or unsandboxed fallback is part of this continuation. An affected
gate can resume after its actual authorized prerequisites change. A future
required product lane that remains blocked or skipped cannot pass release
acceptance; [C07](../contracts/MXC-C07-testing-product-ci.md) remains authoritative.

## Separate future product acceptance

Complete production SDK behavior, exhaustive generated-code diagnostics, all
extractor/cache/tamper/race cases, both native distribution bundles, target-specific
SBOM/signing rehearsal and a local release candidate have not been implemented
or accepted in this research. They are the explicit future tasks in Plan, not
additional failed host experiments. All product tasks stay `planned_candidate`
and `implementation_authorized` stays `false`; Maven publication is unauthorized.

Formal delivery may state that the candidate design and implementation plan are
integrated and independently reviewed. It must also state the environment gates
above and must not describe all Linux execution acceptance as passed.
