# MXC-C07 — Test evidence, product CI and release acceptance

Revision: 7. Status: candidate. This contract defines the product gates.
Design and Plan document CI validate the supporting records. Product CI and
matching-host execution establish the outcome of the product checks.

## Evidence classes and test tools

Every result is labeled `source_audited`, `mechanism_verified`,
`consumer_compiled`, `integration_verified` or `not_run`. A rejected/blocked
required test remains blocked; a skipped test is not a pass. Records include
the complete source/cohort pin, tool versions, host CPU/libc/backend prerequisites,
command, asserted behavior, outcome and limitations. Formal Design/Plan records
retain concise conclusions and reproducible commands; experiment sources, raw
logs, generated files, binaries and samples stay local and are never uploaded as
Actions artifacts or transferred to another remote store.

Use JUnit Jupiter with `org.junit:junit-bom:6.1.3`, test-scoped Jupiter and platform
launcher, and Maven Surefire/Failsafe 3.5.4 for product JVM suites. These pins use
the standard JUnit Platform integration; no custom test framework or mocking
framework is required. The official [JUnit 6.1.3 guide](https://docs.junit.org/6.1.3/_exports/junit-user-guide-6.1.3.html)
requires Java 17 or newer and Surefire/Failsafe 3.0.0 or newer; the selected
[Failsafe 3.5.4](https://maven.apache.org/surefire-archives/surefire-3.5.4/maven-failsafe-plugin/plugin-info.html)
is a fixed compatible plugin line. Java 25 and Kotlin 2.5.0 independent consumer
compilation remain separate from JUnit execution. Native Image acceptance uses
small executable consumer mains with deterministic assertions and exit codes;
it does not require reflective discovery of the full JUnit engine in an image.

Pure unit tests can use a narrow injected native-gateway seam and deterministic
owner scheduler for state/error paths. Native mechanism tests use labeled local
C/Rust fixtures to assert actual ABI calls, callback containment and allocation
counts. Real engine integration always links the production-feature MXC binary,
checks the runtime identity and exercises the genuine backend. A fixture cannot
satisfy a security, native dispatch, packaging or Linux compatibility claim.

## Required test families

Each row names a required family owned by the corresponding Plan task. Its
individual cases carry stable IDs in the future product test registry, and the
source-to-symbol/task/test mapping must account for every cataloged source row.

| Family / task | Required positive assertions | Required negative/race assertions |
| --- | --- | --- |
| Foundation / MXC-FOUNDATION | One publishable `modules/mxc` JAR, parent-free POM, unpublished root reactor, Java 25 toolchains, three named exports and dependency scopes | Wrong JDK, duplicate native implementations, private package access, additional Korda product artifacts or leaked root reactor POM |
| Generator / MXC-ABI-GENERATOR | Exact target export set, 23 constants, five struct layouts/20 offsets, four opaque types, callback and complete descriptors | Missing/extra/signature-drift export, platform or test-support leak, wrong layout/target, nondeterministic regeneration |
| Native / MXC-NATIVE-BUILD | Locked real source build for each selected target, with matching-host execution as required by the integration or release profile | Dirty/wrong source, unexpected features, forbidden host CPU codegen, unrecorded or unsatisfied native dependency, unsafe library search path |
| Loader / MXC-LOADER | Internally selected verified runtime resources, unique cohort, secure extraction, repeat/concurrent load | Missing native-access permission, missing/conflicting duplicate runtime, wrong CPU/libc/hash/version, malicious paths/symlinks, writable override, partial extraction, multi-classloader conflict |
| Schema / MXC-SCHEMA | All 785 source rows mapped; exact version/presence/typed roundtrips; structural validation agrees with fixed draft-07 corpus | Unknown key/version, duplicate key, Unicode/NUL rules, integer/port boundaries, null/absence confusion, size/depth/number limits, regex/conditional branches |
| API / MXC-API | Complete declaration/Javadoc catalog and immutable values | Extra public constructor/member, forbidden FFM/Jackson exposure, accidental record component change, mutable list/byte-array leak |
| Errors / MXC-ERRORS | Every native status and all four optional detail strings, original failure plus cleanup information | Unknown status, null/empty distinction, partial errors, destructor failure paths, raw request/secret in automatic logging |
| Lifetime / MXC-OWNERSHIP | Each allocation released once, client retains starts/children/overdue cleanup | Partial construction at every step, concurrent close/kill/poll/resize, free during call, fallback Cleaner misuse |
| Process / MXC-PROCESS | Fast exit, nonzero exit, setup failure, native request timeout, repeated cached waits | Poll/control failure, kill error, no-handle cancellation, process exit/cancel race, stale cached metadata |
| IO / MXC-STREAMS | All byte values, simultaneous output/input, partial IO, EOF, backpressure, explicit truncate | Capture limit, unclaimed drain, conflicting claims, EPIPE/SIGPIPE, EINTR/EAGAIN, full stdin close deadline, descendant-held pipe, direct reader drain error |
| Async / MXC-ASYNC | Distinct ownership/observer cancellation, progress of independent processes, eventual cleanup | Blocking spawn/try-wait beyond caller deadline, cancelled waiter removal, 10,000 repeated timed waits, 1,024-observer limit, aggregate close budget, callback reentrancy |
| PTY / MXC-PTY | Real terminal detection, 24x80 default, valid resize, merged bytes, natural bridge EOF before native finalization | 0/32768 bounds, stderr absence, concurrent resize/close, delayed reader beyond native one-second grace, explicit drain timeout, bridge-pipe EIO, canonical VEOF versus raw-mode protocol, unsupported inherited mode |
| Platform / MXC-PLATFORM | Fresh native discovery and actual SDK-route intersection | Cached false availability, discovered CLI-only Hyperlight, absent tool, prohibited namespace/AppArmor, non-Linux host and unsupported CPU/libc |
| Container / MXC-CONTAINER | Real one-shot LXC name claim, persistence choices and teardown where supported | All unsupported local phase routes, stale/malformed IDs, duplicate name claim, fake success-shaped lifecycle |
| Policy / MXC-POLICY | Exact files/network/environment mappings and helper parity | Unsafe grant normalization, merged ambient env, dropped deny, UI accept-and-ignore disguised as enforcement, silent fallback |
| Telemetry / MXC-TELEMETRY | Six Linux not-applicable native controls and valid unused consent trampoline | Null presenter status 100, false Linux callback/collection claim, wrong not-applicable spelling/predicate, escaping Throwable in a separate callback fixture |
| Dev / MXC-DEV | Exact three-version validation, typed Dev common/test field, explicit permission | Phase mismatch, implicit experimental permission, unsupported or remote route execution, implicit permission from bundled Dev classes or stale generated cohort identity |
| JVM / MXC-JVM-TESTS | Genuine engine consumer execution with packaged resources in classpath and JPMS | Runtime/permission/tamper errors and all relevant process/security failures |
| AOT / MXC-AOT | Fresh image build and execution with embedded complete metadata/resources, portable CPU target | Missing descriptor, accidental build-time native state, external metadata/agent dependence, mock-only success, missing permission |
| Consumers / MXC-CONSUMERS | Independent Java and Kotlin idiomatic/full-shape consumers | Null argument/element, wrong typed containment, illegal sealed implementation, internal package access |
| Packaging / MXC-PACKAGING | Isolated Maven cache with one `io.github.izuloom.korda:mxc` coordinate, selected runtime bundles inside its main JAR, independent parent-free POM, source/Javadoc/notices | Extra product/parent/BOM/native dependency, missing or duplicate ZIP runtime entries, native bytes in sources/Javadoc, filtered binary, undeclared native dependency, incomplete notices |
| Compatibility / MXC-COMPATIBILITY | Fixed ABI/Schema/public API/native cohort comparisons | Unreviewed default or wire change, broad semver runtime acceptance, stale generation, accidental claim of compatibility with the removed bootstrap HelloWorld API |
| Documentation / MXC-CONSUMER-DOCS | Every executable example compiles, applicable examples run genuinely | False phase/GUI/network guarantee, uncaught cleanup ownership, insecure example fallback |
| Release / MXC-RELEASE-ACCEPTANCE | All required matrix gates, reproducibility, reviewed local publish bundle | Skipped required lane, artifact drift after review, credentials/publication attempted without authorization |

## Current local Linux integration

For the current local `mxc` milestone, execute the product on a compatible
GNU/Linux x86_64 host. This profile governs the matching-host clauses of C02, C05
and C06 and the matrix below for this milestone. Record distribution, kernel,
CPU, libc, dynamic dependencies, actual backend configuration and execution
identity. Build and inspect the pinned Linux x86_64 native resource, including
its ELF machine, dependencies, exports and manifest hash. Record the
single candidate JAR SHA-256 used by ordinary JVM and Native Image consumers
in classpath and JPMS modes, and the native resource hash each mode loaded.

Run each applicable positive, negative, concurrency and resource assertion
on the current host. A behavior that needs isolation requires a successful
real backend launch. A policy denial requires an allowed control with the
same backend, identity and relevant policy conditions. Execute each available
requested backend profile. Keep Bubblewrap, unprivileged LXC and privileged
LXC results distinct. If a particular profile or assertion lacks a kernel,
tool or privilege prerequisite, record the attempted check or prerequisite
observation, the affected behavior and the condition for retesting. Continue
independent checks. An actual failure on a runnable profile remains a failure,
including a Java/upstream parity mismatch.

A component passes this local milestone when its required outcomes have actual
evidence on the applicable host profile. A missing prerequisite for a required
outcome leaves that outcome pending. Report deferred profile-specific cases
individually and retain their original release requirements. Promotion and
release require the complete matrix below and their separate authorization.

An ordinary `mxc` GitHub-hosted package job runs every selected check and
every case available on its runner. An independent control must demonstrate
the specific runner permission that prevents a backend case from starting.
Record the profile, observation and unexecuted assertions. Continue compiling
and running the remaining JVM, Native Image, packaging and backend cases,
including backend-independent cases when every backend is unavailable.
Build both cohorts from the same immutable reviewed product source and record
each build's own JAR and loaded-library digests. Host-specific native linking
can produce different bytes. Qualify each permission-limited case by exercising
the exact local JAR on the local Linux host, reusing its digest for local JVM
and Native Image runs. Attribute observations only to the bytes tested. Without
that local evidence the affected outcome remains pending. An incorrect result
on a runnable case, failed preparation or missing prerequisite still requires
its own failure or blocked disposition. Explicit full checks retain their
complete registered scope.

## Local macOS arm64 qualification

Use a native Apple Silicon macOS host for the Darwin C ABI, Seatbelt and JVM/AOT
execution. Linux containers on the same machine can qualify Linux userspace
cases when their documented kernel and privilege prerequisites hold. Record the
guest OS and CPU separately. Use the pinned upstream source for both the C
reference and the SDK candidate. [Upstream Seatbelt contract](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/backends/seatbelt/seatbelt-backend.md)

* Inspect the arm64 Mach-O dylib's architecture, deployment target, linked
  libraries and production exports. Check C layouts and offsets on the target.
  Record the macOS build, architecture, toolchains and dylib digest.
* Compare direct C calls with the SDK on the same input. Check version, platform
  and backend discovery, a successful Seatbelt launch with observable output,
  and the returned status/detail for invalid requests. Release every owned result.
  Exercise Darwin descriptor handling on the JVM and in Native Image, including
  nonblocking I/O, polling and writes to closed pipes. Record each unsupported
  operation and each missing prerequisite separately.
* Resolve the sole Maven product dependency from an isolated local repository.
  Run ordinary JVM consumers and build and execute Native Image consumers on
  both classpath and module path. Bind every result to the candidate JAR and
  the extracted dylib SHA-256. Record the exact runtime set in that JAR.

## Local Windows x64 qualification

Run Windows C ABI and consumer execution on native Windows x64. A Linux
container or WSL environment can supply evidence for the separate Linux profile.
Record the execution OS and CPU, Windows build, MSVC and SDK versions, Rust,
JDK and GraalVM versions and actual backend availability.

* Inspect the pinned upstream reference and product DLLs as PE x64 files.
  Record source or distribution provenance, hashes, imports and the full 50-name
  production export set. Verify the five layouts and 20 offsets using the target
  toolchain and check target-specific FFM descriptors. Keep the official binary,
  the unmodified source build and the SDK candidate separately identifiable
  whenever more than one is tested.
* Compare equivalent direct C and SDK operations on real ProcessContainer
  requests. Check native version and platform/backend discovery, canonical
  `processcontainer` and `process` alias behavior, structured failures and
  correct release of owned results. Include a successful spawn, binary stdio
  and exit status, bounded wait/termination and failed request cases. For
  transferred native stdio, verify exclusive adoption and closure of the
  Windows handles.
* Verify the pinned backend's scope. ProcessContainer supports separate pipes.
  Expect a structured unsupported result for ProcessContainer PTY and check
  that the SDK reports the same limit. Qualify optional Windows backends only
  with their own available host prerequisites and successful real controls.
  Compare the DLL feature inventories before attributing IsolationSession or
  ConPTY observations from an upstream distribution to a Korda candidate.
  Record the concrete reason and affected cases for each expected refusal or
  missing prerequisite. Generic ProcessContainer success covers that backend.
* Stage the publish-layout JAR and its POM and standard attachments locally.
  Resolve `io.github.izuloom.korda:mxc` with an isolated Maven repository in a
  separate consumer and execute JVM and freshly built Native Image programs on
  classpath and module path. Exercise a supported real launch, version,
  discovery and structured failure and inspect `RuntimeInfo`. Record the
  candidate JAR SHA-256, manifest/native SHA-256, paths loaded and actual
  execution outcome. Run the same classes on the baseline and candidate only
  where the entry point exists. Record gaps in the baseline as observations.

## Real Linux security and functional matrix

For release and promotion, the Linux lane is GNU/Linux x86_64 with JVM and
Native Image execution.
Ubuntu 24.04 is an example runner; any Linux distribution satisfying the produced
binary and backend prerequisites is eligible. Record actual distribution, kernel,
CPU, libc and OpenSSL versions. Do not require a distribution-name match or
an additional Ubuntu/minimum-image execution gate. Bubblewrap and LXC
are tested separately; unprivileged and privileged LXC configurations are not
interchangeable evidence. Provision host capability profiles explicitly and
record bwrap/LXC/network helper/kernel/AppArmor versions and state. The SDK never
changes host security settings to pass the test. Cross-compilation is build
evidence, not matching-CPU execution evidence.

The dedicated real security fixtures create disposable roots, files and local
listener endpoints under an isolated test namespace. They must assert both that
an allowed operation works and that a matching denied operation fails; a failure
of every operation due to a broken host cannot prove a deny rule. Include:

1. Read-only content readable but not writable, writable paths writable, denied
   paths inaccessible, sibling ungranted user paths hidden, and missing denied
   targets below read-only paths on the required overlay-capable host.
2. Symlink/mount traversal, path spelling and concurrent path replacement cases;
   preserve actual upstream behavior and document any native boundary instead
   of adding a different Java path policy.
3. Default denied IP egress with a usable positive control on an explicitly
   permitted local endpoint; deny-over-allow precedence, CIDR exclusions, TCP/UDP
   and port range boundaries, ingress and host-loopback disposition.
4. DNS governed by explicit IP/port rules, permitted proxy path, forbidden direct
   bypass, invalid mixed proxy/direct settings and provider-exit failure.
5. Filesystem exposure of a host Unix socket as a documented limitation distinct
   from IP firewall enforcement; it must not be presented as a passed IP-deny escape
   prevention feature.
6. LXC root/init subtree limitation, teardown/container-stop semantics, expected
   bridge DHCP and IPv6 limitations; demonstrate the documented boundary rather
   than claiming it matches Bubblewrap's isolation model.
7. Present `ui` policy refused by Java before native execution, with a separate
   source/native compatibility test recording upstream's accept-and-ignore
   behavior. Absent UI must not imply a promised GUI/clipboard control.
8. Deliberately missing backend/tool, rejected namespace, unavailable firewall
   and unsupported policy. A host-side sentinel file/command must remain absent
   to prove Java did not retry unsandboxed or weaken the requested isolation.

Long-running descendants, process trees, timeouts, cancel-before-spawn-return,
full-duplex binary pressure and real terminal resize belong in both JVM/AOT
functional suites. Runtime-only malformed JSON/ABI negatives on a restricted
host cannot replace any of these positive controls.

## Performance and resource-cost protocol

The research has **no accepted sandbox performance benchmark** because the host
cannot perform the default strict launch. Do not report build time, a single
pipe cancellation observation or mock call throughput as product performance.
The implementation performance task uses this fixed protocol:

| Experiment | Fixed workload and reporting |
| --- | --- |
| Distribution footprint | Record the exact main/sources/Javadoc JAR byte sizes, each internal runtime tree's compressed/uncompressed native bytes, automatic AOT embedded resource totals and executable size, and cold/warm extraction cache usage. All candidate runtime trees stay packaged and only the selected tree is extracted. |
| Native/JVM/AOT startup | Same pinned engine, backend and policy; empty command then 4 KiB output; 10 discarded warmups and 50 measured runs per mode; separate cold image/JVM startup from warmed client launch |
| Binary throughput | Deterministic 1 MiB and 64 MiB sequences cycling all 256 bytes; stdout alone, stderr alone and concurrent streams; explicit truncate/drain or streaming when capture budget is smaller; 10 warmups and 30 measured runs |
| Interactive input/output | 64 KiB ping-pong and continuous 16 MiB stdin with simultaneous 16 MiB on each output; verify checksums and no starvation before timing |
| Concurrency | 1, 8, 32 and 64 children; identical 1 MiB output and bounded work duration; report throughput, per-child p50/p95/p99 and peak resources |
| Cancellation/close | Blocked input, blocked output, descendants holding endpoints, blocking native fixture; 100 iterations per race placement; report request-to-observation and request-to-physical-cleanup separately |
| Steady-state resources | 10,000 short native-fixture lifecycles and 1,000 genuine supported launches; count SDK live handles, `/proc/self/fd`, owner threads, heap retention and process RSS after quiescence |

Use `System.nanoTime` and monotonic native timestamps for intervals, JDK management
APIs for JVM allocation/threads and Linux `/proc`/`time` for process resource
snapshots. Preserve local samples during analysis; formal reports retain fixture
parameters, distributions, conditions and conclusions, not raw sample files.
Keep CPU governor/load, image/toolchain/heap settings and backend configuration
constant when comparing. Do not average JVM startup into per-operation steady
state, omit failed runs from the denominator or compare different security rules.

Acceptance first requires byte correctness, bounded queues, no SDK-owned handle,
descriptor or owner-thread retention after quiescence, and no deadlock/starvation.
No throughput target is fabricated before the first production baseline exists.
Freeze that baseline by full product commit, then investigate a reproducible
greater-than-20% p95/throughput regression on the same host across three runs;
never trade isolation or correctness for that performance threshold. Native
teardown may exceed a caller close budget; that is reported as overdue cleanup,
not counted as a successful bounded physical shutdown.

The default admission/queue caps are finite but not a low-RSS guarantee. At 64
children, three 256 KiB queues each permit 48 MiB of Java queued data. Two retained
16 MiB captures per child add up to 2 GiB; maximum 16 MiB preloaded input per child
can add another 1 GiB. Default input is empty, so that last GiB is explicitly
requested load. Defensive result/input copies, decoded text, Jackson objects,
native engine memory, 128 Java platform-owner thread stacks and consumer-held
completed results are additional. Each PTY adds two native bridge threads, so
64 PTY children can add another 128 native thread stacks, before other backend
monitor/helper threads. Allocate queues/captures incrementally, test memory
pressure with constrained heaps and recommend tuning admission/capture limits
for workload budgets. Closing a client cannot reclaim values retained by its
caller. No measured “bytes per process” is asserted by this design arithmetic.

## Product CI routing and executable gates

The future product runner keeps the established Python registry/checker/runner
split. YAML supplies checkout, event entry and one Python invocation; Python
resolves event bounds, path/type classification, real dependency propagation,
environment setup and selected check execution. The Plan's product-ci-plan maps
every `mxc-<task>` check to its exact owned Python handler. Handlers run the
appropriate Maven profile/native command and return nonzero on missing required
prerequisites. A summary records blocked versus failed without converting either
to passed. Product checks are never added to Design/Plan documentation workflows.

Schedule independent checks inside a Maven package concurrently, including tests
that read the same completed artifact. Start independent OS lanes concurrently.
A check that reads generated files, native bundles or a candidate JAR waits for
the producing checks to succeed. Give concurrent checks separate writable paths.
The final verification gate requires success from each selected lane.

Selection rules are additive and deduplicated. Plain prose may select zero
checks. Public API edits select signatures/consumers and their behavior owners;
codec/schema edits select wire/policy/Dev/JVM/AOT consumers; ABI, native pin or
loader changes select every actual native consumer and packaging; ownership/IO
changes select concurrency, real functional and relevant security lanes; Dev-only
authoring changes do not rebuild unrelated native Rust sources. The product POM, aggregate reactor and
toolchain changes propagate to the affected checks and packaging. A change to
a bundled native target, its manifest or trust digest selects the one-JAR
assembly, candidate inventory verification and downstream JVM/AOT consumers. A new check
adds a registry entry, handler and real tests without rewriting the scheduler or
YAML. Dependency deletion/rename cannot make a surviving consumer disappear.

PR diff uses the merge base with the actual authorized base and actual head;
push diff spans the event's real before/after commits, including merged batches.
First pushes, deletions, both rename paths, shallow history and multi-commit
events have temporary-Git self-tests. Validate the checkout head and target ref;
these Design/Plan repositories permit only `mxc` for PR/push integration. Future
product repository/ref authorization is a separate setup input, never an inferred
permission to touch either design repository's `main`.

Cache keys include upstream/lock/toolchain/target CPU/libc, generator and schema
hashes, FFM descriptors, compile flags and source inputs. A cache hit may avoid
rebuilding identical inputs but never bypass required execution or substitute a
binary from another CPU/image. Native Image defaults use `-march=compatibility`
for the portable acceptance lane; application-specific CPU optimization is an
explicit deployment choice. No globally enabled shared-arena compiler workaround
is part of the product build.

## Migration from the existing product verification

The [actual publication audit](../research/single-artifact-distribution.md)
fixes the inspected Korda source and existing release workflow. Its successful
Hello-only `0.1.0` release is useful publication evidence, but its current smoke
shape cannot verify the future SDK. This migration is part of the planned
product implementation; no product file, workflow, tag or release is changed by
this research.

| Existing surface | Required implementation result |
| --- | --- |
| `products.json` | Remains the sole product-to-package ownership catalog, with `mxc` owning exactly `["mxc"]`. Remove its Hello `smoke` expectation for the complete SDK. A missing smoke string never disables SDK verification. |
| `modules/mxc/pom.xml` | Keeps its independent POM and development version scheme; removes the bootstrap `HelloWorld` `Main-Class`. This is a library JAR, with application entry points in independent consumer projects. |
| `eng/ci/registry.py`, `checks.py`, `run.py` | Own all path, dependency, product-check selection and execution once. The `mxc` check family mandates its JVM/AOT/native/resource gates without inspecting whether a greeting string exists. |
| Existing `scripts/ci` entry points | Migrate their implementation and tests to `eng/ci` and `eng/ci/tests`; keep only thin argument-compatible adapters for `plan`, `products`, `verification`, `product_release`, `check_release_pom`, `release_tag`, `release_notes` and `sync_product_choices`. Adapters locate the canonical implementation in their own checkout; they contain no second planner, registry, gate or release policy. |
| Product `build.yml`, `ci.yml` and `release.yml` | Replace inline `jq`/shell scheduling, SDK `java -jar` and SDK `native-image -jar` with the canonical Python entry points. YAML wires checkout/events/matrices/permissions; Python owns selection and execution. |
| `tests/consumer` entry points | Build applications against the sole product dependency; applications own `main` and run actual version/FFM/typed-negative checks and the required separate positive backend/security scenarios. Do not add a CLI solely to preserve the greeting smoke. |
| Release-version materializer | Retains `0-SNAPSHOT` in source. Stamps the disposable candidate product POM before native manifest and trust generation; all identities derive from its effective version. |
| Public artifact verification | Read back the main JAR, POM, sources and Javadoc and compare their exact bytes with the accepted candidate, then use the downloaded main JAR and its resolved normal dependencies in the independent consumer. Never attempt to execute the library JAR as an application. |
| Existing `docs/releasing.md`, product overview and module/package documentation | Replace current Hello executable instructions and descriptions with the independent SDK consumer and readback process; retain the immutable 0.1.0 historical boundary and separate release authorization. |
| Existing `CI / Verification` gate | Preserve the required gate identity while deriving required lane IDs/results from the single canonical plan. Missing/failed/skipped required lanes fail; the old Build/Rehearse/CodeQL name list cannot silently omit new native/AOT lanes. |
| Release-control and sparse checkout | Include `eng/ci` as well as necessary adapters. Gate/release orchestration uses the trusted trigger's control code; checked-out product/tag bytes are data under test and cannot supply an alternate verification implementation. |

A read-only replay of the already audited bootstrap may use its historical Hello
checker only for `mxc:0.1.0` at source commit
`26191a0c92f611b55055d427abee7ccc61aa5a7e`. It neither publishes nor changes those
immutable bytes. An arbitrary tag's `smoke` field, absent profile, unexpected
version or skipped job cannot select that legacy path for the new SDK. Test both
trusted-control separation and attempted downgrade locally with controlled
fixtures. Keep the existing tag/namespace/signing/readback protections when
migrating their implementation, without acquiring permission to run publication
or modify the product's protected release branches.

The new task graph assigns one owner to the shared product metadata, descriptor,
POM, workflow and canonical CI files. Domain tasks request changes through that
owner instead of creating a second per-feature pipeline. Historical source facts
above do not override the current Design/Plan branch restriction or authorize
any operation on `main`.

## Release and independent review gates

Before a release candidate can be called implementation-complete, independently
verify C01–C07 agree, all public declarations and source dispositions have an
implementation and executed case, and the Plan points to the exact accepted
Design commit. Run full JVM/AOT/backend/CPU and actual binary-compatibility gates against the same artifact
cohort that is inspected and signed; do not swap a post-test rebuild into the
bundle. Preserve MIT and transitive native/Java notices, source/Javadoc artifacts,
POM metadata, SBOM/provenance, deterministic build inputs and exact file hashes.
The namespace and immutable Hello-only `0.1.0` publication are evidenced by the
[publication audit](../research/single-artifact-distribution.md); the planned
complete SDK `0.2.0` is not published by this task. External staging/publication
requires separate authorization. All local candidate checks run with upload disabled. The reviewed local release
bundle contains one product GAV and its standard metadata/attachments, never a
second Korda parent, BOM, Dev or platform artifact. Release CI verifies the same
main-JAR digest across Linux x86_64, macOS arm64 and Windows x64 and runs each
profile's required execution gate on the matching OS and CPU.

Research completion, consumer compilation, default-O2 AOT mechanism success,
documentation CI and a merged planning PR each prove their own narrow claim.
They do not authorize product implementation or fill an unexecuted host gate.
The canonical Plan handoff keeps open work and actual PR/CI status recoverable
from the remote `mxc` branches, without relying on current local probe files.
