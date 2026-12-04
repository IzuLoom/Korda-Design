# Independent architecture and task-alignment review

> Historical review: this record predates the single-artifact amendment. Its
> split-module/classified-runtime/BOM conclusions are superseded by current
> C01/C02/C05/C06 and the [single-artifact review](single-artifact-review.md).
> Original observations remain evidence only for their stated conditions.

## Scope and verdict

The Plan/CI workstream independently reviewed revision 1 of
[MXC-C01](../contracts/MXC-C01-architecture-api.md),
[MXC-C03](../contracts/MXC-C03-ownership-async-io.md),
[MXC-C04](../contracts/MXC-C04-schema-security-linux.md) and
[MXC-C07](../contracts/MXC-C07-testing-product-ci.md), the exact public
declaration/coverage catalogs, and their alignment with the 29 planned
implementation tasks. Cross-contract spot checks covered C02's PTY/FFM and
native ownership rules and C05/C06's packaged AOT/Maven decisions. This review
does not replace the separate source, FFM/AOT or consumer-compilation evidence.

**Verdict: approved for Design contract integration after the corrections below.**
No unresolved blocking architecture choice was found in this review scope.
This verdict does not authorize product implementation or publication, accept a
blocked security/backend test, or assert that all native function behaviors
have been executed. Every product task remains `planned_candidate` with
`implementation_authorized: false`.

The source basis is MXC `v1.1.0`, commit
`c66201839d63cae2239db5e92f1f1d6076cf5181`. The Plan integrator must subsequently
bind the actual merged Design `mxc` SHA; an unmerged working tree or the earlier
foundation-only pin is not a complete implementation input.

## Findings and incorporated corrections

| Finding | Required correction and reviewed disposition |
| --- | --- |
| Native PTY carrier width could be confused with the accepted public range | C02/C03 and `PtySize` use 1..32767, default columns 80/rows 24, while preserving the native unsigned-16-bit carrier. 0, 32768 and 65535 are explicit negative cases. |
| Cancelled waiters could remain as dependent future nodes on a long-lived process | C03 uses an explicit observer registry with one registration/cancel/publication lock and O(1) removal tokens; 1024 live observers is the fixed bound. |
| Repeated synchronous timed waits could leak unreachable private observers | `MxcProcess.waitFor` removes its private registration on timeout/interruption, or waits directly on the cached-state condition. Explicit caller-owned `MxcOperation.await` timeout retains that operation. |
| Java stream signatures cannot propagate checked `InterruptedException` | Queue waits throw `InterruptedIOException`, report transferred/accepted bytes where applicable and restore interruption. Native ownership remains intact. |
| Client close could multiply the budget by the child count | One monotonic total deadline signals every child before aggregate waiting. Overdue cleanup retains every owner and is exposed through the cleanup exception. |
| A full stdin queue could make stream close block indefinitely | C03 bounds flush/close by the close budget, reports incomplete delivery, discards unsent bytes on expiry and requests owner-side endpoint release. |
| SIGPIPE handling could consume a signal that predated the write | The dedicated IO owner blocks first, snapshots pending state before each write, drains only a new signal after EPIPE and restores its original mask. The preexisting-pending case remains an explicit future test. |
| Synchronous PTY resize lacked interruption and queue-race semantics | The catalog and C03 add `resizeAsync(PtySize): MxcOperation<PtySize>` and checked interruption on synchronous resize. Undispatched cancellation removes the queue entry; dispatched cancellation cannot undo native work or kill the process. |
| A zero-timeout wait is not a side-effect-free poll | `MxcProcess.poll()` reads the finalized cached optional result without native access, waiting or stdio claim/discard. First-wait behavior remains separate. |
| Termination reason and post-terminal drain failure could race with immutable result publication | Native timed-out takes precedence, otherwise the first successful actual termination request determines the reason; exit observed before such a request is EXITED. Later DRAIN_TIMEOUT is an error/partial-result condition and cannot mutate a delivered WaitResult. |
| Synchronous close interruption/failure needed an exact public outcome | Interrupted close restores interruption and throws `MxcCleanupException` with CANCELLED and the same eventual cleanup stage. Deadline and completed-cleanup failures have distinct codes/reports. |
| A writable completion future could forge success or cancellation | C01/C03 require private CompletableFuture state and `minimalCompletionStage()` observation views; ownership cancellation stays in the explicit operation protocol. |
| C04's fail-unknown Schema assertion list omitted `pattern` despite requiring pattern compilation | `pattern` is now explicit. An independent recursive inspection of the fixed stable/Dev schemas found their used assertion keywords covered by the stated subset. |
| Mutable arrays and sensitive record output could undermine value semantics | C01 and the declaration catalog explicitly require defensive byte-array construction/access, content equality and redacted summaries rather than relying on record defaults. |
| Schema authoring could imply enforcement of upstream-ignored UI controls | C04/C07 preserve structural UI representation but require an explicit POLICY_VALIDATION execution refusal for any present Linux UI block. The error identifies Java preflight and upstream accept-and-ignore behavior accurately. |
| A Linux native process could still dispatch state-aware W365 requests to a remote Windows service | C01/C04 now preflight excluded containment values and the exact `iso`, `microvm`, `wsb`, `wslc`, `w365` sandbox-ID prefixes, including dry-run. They return UNSUPPORTED_CONTAINMENT with absent native detail and zero native calls. The reviewer independently checked the fixed `state_aware_dispatch` prefix table and the ungated W365 engine routes. Unknown/malformed prefixes retain native errors without parsing the opaque suffix. |
| A valid local containment could be mixed with an inapplicable backend policy block | C04's scope gate rejects each present excluded top-level backend block even when containment is Bubblewrap/LXC. Tests cover the complete fixed block set and structural/phase, scope, then UI validation order, with zero native dispatch. |
| JSON string allocation limits could confuse UTF-16 units with encoded bytes | C04 specifies the decoded string limit as 1 MiB of UTF-8 bytes, separate from Jackson token limits and cumulative envelope limits. |

The reviewed solution uses existing standard mechanisms: direct Rust C ABI,
Java FFM, cbindgen/jextract, confined owner arenas, POSIX nonblocking descriptors,
Jackson Core streaming, JDK minimal completion views, standard Maven classified
artifacts and embedded Native Image metadata. The review found no reason to
introduce JNI, a C++ shim, a replacement engine, a general future framework or
a reflective serializer.

## Plan and coverage alignment

The Plan has 29 independently scoped tasks, with separate start/acceptance
dependencies and one owner for shared files. All observed source/API coverage
task IDs and test-family IDs resolve to those tasks. The 2212 source rows have
unique coverage entries, and source-to-Java links agree with the reciprocal
symbol-origin references. This verifies design traceability, not implementation.
The catalog is the declaration/count authority; the Plan binding will record
the actual immutable contents after Design merge.

Public facade files and the qualified main-module `internal.spi` seam belong to
MXC-API; config declaration files belong to MXC-SCHEMA; Dev declarations/adapters
belong to MXC-DEV. A declaration's multiple behavior owners do not grant multiple
tasks permission to edit its public file. In particular, filesystem helper
declarations remain SCHEMA-owned while POLICY implements their private behavior.

The single SCHEMA generator emits stable codecs/validators into the main
module's target directory and three-version exact validators into the Dev
module's target directory. DEV consumes that generator. The arrangement retains
the one-way main-to-Dev qualified SPI boundary without exposing general internal
JSON facilities or introducing a stable dependency on Dev.

Foundation acceptance uses the bootstrap `eng/build/check.py` before MXC-CI
exists; the unified registry is exercised after CI integration. This avoids an
implicit acceptance cycle. Container tasks preserve actual unsupported generic
phase outcomes on Bubblewrap/LXC rather than promising persistent lifecycle
operations absent from the fixed SDK.

## Evidence limits retained by this review

Real MXC symbol resolution, layouts, selected error/telemetry paths, native stdio
transfer on the failing launcher, POSIX byte/backpressure/SIGPIPE mechanics and
packaged JVM/AOT consumers support the chosen mechanisms under their documented
conditions. Resolving all 48 function handles does not prove all 48 behavioral
scenarios. Declaration-only Java/Kotlin compilation proves typing, not product
ownership, sandbox execution or policy enforcement.

The current host's NETLINK_ROUTE refusal prevents a positive strict Bubblewrap
isolation claim. Real successful process/IO/PTY and paired security positive
controls, LXC host profiles, Ubuntu 24.04/glibc 2.39 release-floor execution and
AArch64 execution remain required gates. The Debian 13/glibc 2.41 x86_64 results
cannot substitute for them. C07 correctly records no accepted real sandbox
performance baseline and separates arithmetic resource budgets from measurement.

The shared-arena optimizer workaround belongs only to its labeled research
fixture; the selected confined-owner JVM/AOT path succeeded without that flag.
The application-specific native-access option remains explicit because a
dependency cannot safely grant both classpath and absent-module permissions.
No source-ignored policy, missing host prerequisite or native launcher error
authorizes weaker isolation or unsandboxed fallback.
The remote W365 route is refused before native dispatch; no remote Windows probe
was performed or is authorized as a substitute Linux capability test.

## Integration conditions

Before merging the accompanying Design task, run the actual documentation checks,
complete the independent catalog/consumer checks, inspect repository-purpose
boundaries, and confirm the PR base is `mxc`. After the actual Design merge,
advance all Plan pins together, generate its six-input hash/count/symbol binding,
run the immutable Git-object and ancestry checks, and independently review the
Plan increment. Keep actual PR, merge and CI observations in the canonical Plan
handoff. None of these documentation gates replaces the open product gates.

## Independent coverage-CI review

The reviewer read `eng/ci/coverage.py`, both precise API/coverage schemas,
the dynamic reference registrations and `eng/ci/tests/test_coverage.py`.
The required-document registry prevents deletion of the complete catalog from
returning to bootstrap. Coverage checks reject missing/duplicate/foreign source
IDs, wrong baselines, nonexistent Java targets, incorrect declaring types,
nonreciprocal origins and unauthorized implementation claims. Changed source
manifests and schemas select the actual coverage consumer, with additive
deduplication; unrelated ordinary Markdown still selects zero checks. Plan
independently validates exact task/gate existence at the pinned Design commit.

The targeted command
`python3 -m unittest discover -s eng/ci/tests -p test_coverage.py -v`
actually passed all 12 tests against temporary Git repositories. It includes
whole-catalog deletion, source rename with a surviving reference, multi-source
deduplication and reverse-reference drift. The test module imports `test_ci` as
a module, so its fixture TestCase is not rediscovered as a duplicate suite.
No blocking defect was found in this incremental CI review; product tests and
the remaining runtime-schema integration are outside these 12 checks.

## Final PTY source and executable review

An independent final review found a material ordering defect in the earlier C03
candidate: PTY native stdio is a pair of bridge pipes, and native wait finalizes
the bridge with a one-second output grace. Immediate wait/free after terminal
poll could therefore discard a backpressured tail before Java's drain deadline,
then expose an apparently successful pipe EOF. The earlier terminal-master EIO
handling and unconditional stdin-EOF language also did not describe that ABI
transport accurately.

The reviewer checked unmodified `LivePty`, Bubblewrap/LXC wait and termination,
the Rust PTY facade, and the FFI adaptation at the fixed source commit. A new
local experiment exercised the actual upstream bridge with bounded pipe
backpressure on Rust, Java FFM and portable default-O2 Native Image. All three
reproduced the incomplete early-finalization result and preserved all 16,401
expected bytes with drain-before-finalization. The source reasoning, conditions,
limits and reproducible protocol are in
[the PTY bridge research record](../research/pty-bridge-drain.md).

The integration correction is a terminal PTY drain barrier before both native
wait and handle free, or an explicit recorded Java drain failure/abandonment.
All handle calls remain serialized; IO remains bounded and owner-controlled.
Transferred-pipe EIO is an error. Stdin close requests canonical-mode EOF through
the native bridge; raw programs need their own completion protocol, and flush
acknowledges only delivery into the bridge pipe. Resource estimates include two
native bridge threads in addition to two Java owners. No public signature change
is required. The reviewer subsequently checked the incorporated C02/C03/C07
corrections, exact public API semantics and consumer guide against this source
finding and the executed mechanism cases. The Plan workstream also incorporated
the corresponding test and owner-order requirements.

The C ABI still cannot expose every native bridge error or discarded-byte event;
the public contract must state this upstream limit rather than synthesize a
truncation indicator. The fixture is explicitly a PTY mechanism test with a
host child, not a replacement for the blocked strict sandbox test. This finding
is resolved for candidate integration; the broader positive isolation, AArch64
and release-floor gates remain open.

A final concurrency clarification also fixes handle-free Dev lifecycle calls:
they reserve the same bounded admission slot, retain a single platform control
owner and confined result storage through native return, and cannot promise
rollback on observer cancellation. Client close includes these retained
invocations. C05's product POSIX descriptor list now uses the already mandated
MXC fd destructor rather than introducing an unused competing libc-close path.

A narrow release-engineering review checked C06 against the pinned Maven Wrapper
3.3.4 script, CycloneDX Maven Plugin 2.9.3 sources, cargo-cyclonedx 0.5.10 source
commit `769fa7dc5d23ac39d58b3c198421f7bd48d2ef5f`, and the official GPG 3.2.8
signing goal. The selected mechanisms and parameters are consistent: the wrapper
requires `unzip` to preserve the checksummed ZIP choice; Cargo's binary mode
includes cdylibs, follows transitive dependencies and removes development-only
edges; Maven aggregation supports the specified scopes and local-cohort flags;
and the BC signer accepts the specified secret environment inputs. No blocking
implementation contradiction was found. This is source review of the fixed
release recipe, not evidence that SBOM generation, signing or publication has
executed; their product acceptance gates remain required.
