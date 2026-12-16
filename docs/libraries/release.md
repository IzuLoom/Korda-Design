# Release verification and promotion

**REL-1 · revision 2 · candidate.** The unit of approval is a specific set of bytes under one protected policy. This contract covers consumption by an ordinary Java application, Jupiter extension discovery and Gradle orchestration. The host owns signing, publication, identities and storage. No dashboard, benchmark engine, CI scheduler or runtime dependency from production applications is needed.

## release-verification

Public package `io.github.izuloom.korda.release`, Java 21 class files. Use JDK time, concurrency, cryptography and XML APIs, with `tools.jackson.core:jackson-core:3.3.0` internally for streaming JSON only. No Korda prerequisite. No reflection for payload mapping. Constructors reject nulls and invalid ranges synchronously with `IllegalArgumentException` (null with `NullPointerException`). Records have public canonical constructors and accessors, immutable snapshots of collections, no mutable byte arrays. Extra duplicate IDs, duplicate JSON keys, unsupported versions and unknown control fields fail closed. Public record shapes and enumerations are fixed for v1.

### REL-1.1 · scenario and gate surface

The following is declaration notation. All types are public, operations are public instance methods unless static is indicated. Records with additional operations list them under their name. Signed numbers are Java primitives, times use UTC and ages use a trusted clock.

```text
enum Level { VERY_LOW, LOW, NORMAL, HIGH, VERY_HIGH }
enum Mode { ONCE, COUNT, DURATION, BOTH }
enum Verdict { PASS, FAIL, INCOMPLETE }
record ScenarioKey(String id, String target)
record Settings(Mode mode, Level level, OptionalLong iterations, Optional<Duration> duration,
                int parallelism, OptionalInt ratePerSecond, int tolerancePpm, Duration opTimeout,
                Duration deadline, long seed, Set<String> resources)
record Policy(String digest, Set<ScenarioKey> required, Map<ScenarioKey,Settings> floors,
              Set<String> requiredProducers, Duration maxAge, int maxWorkers)
record Resolved(ScenarioKey key, Settings effective, Map<String,String> origins)
record ReleasePlan(List<Resolved> scenarios, String policyDigest, String planDigest)
  static ReleasePlan resolve(Policy policy, Settings defaults,
       Map<ScenarioKey,Map<String,String>> annotations,
       Map<ScenarioKey,Map<String,String>> profile,
       Map<ScenarioKey,Map<String,String>> overrides)
record Operation(long index, long seed, Instant deadline, Optional<String> fixtureRef)
interface Check { void run(Operation operation) throws Exception; }
record Replay(long index, String fixtureRef, String fixtureHash, Duration offset)
interface ReleaseContext extends AutoCloseable
  void verifyEach(Check check)
  void replay(List<Replay> inputs, Check check)
  void observe(String metric, long value, String unit)
  void attachEvidence(String name, Path file)
  void fail(String code, String detail)
  void close()
record FileEntry(String path, String gav, String classifier, long size, String sha256)
record CandidateSet(String releaseId, String commit, List<FileEntry> entries, String digest)
  static CandidateSet manifest(String releaseId, String commit, Path root, List<FileEntry> expected)
record Identity(String releaseId, String commit, String tag, String pipeline, String job,
                int attempt, String candidateDigest, String policyDigest, String planDigest)
record Bucket(int second, long due, long started, long completed, long late, long maxJitterNanos)
record Counts(long scheduled, long started, long succeeded, long failed, long cancelled,
              long skipped, long retried, long warmup, long activeNanos, List<Bucket> buckets)
record Finding(String code, String expected, String actual, OptionalLong index)
record Evidence(Identity identity, ScenarioKey key, String producer, String toolVersion,
                Instant start, Instant end, int exit, Verdict verdict, Counts counts,
                String rawSha256, String environmentDigest, String cleanupRef, List<Finding> findings)
interface ArtifactVerifier { Evidence verify(CandidateSet set, Identity id, ScenarioKey key) throws IOException; }
interface EvidenceReader { Evidence read(Path file, Identity expected, String producer, String schema) throws IOException; }
interface EvidenceSink { void accept(Evidence item) throws IOException; }
interface ScenarioRunner extends AutoCloseable
  static ScenarioRunner create(Policy policy, ReleasePlan plan, Identity id, EvidenceSink sink)
  ReleaseContext open(ScenarioKey key)
  void close()
record Decision(Verdict verdict, List<Finding> findings, String evidenceDigest)
final class ReleaseGate
  static Decision evaluate(Policy policy, ReleasePlan plan, CandidateSet set,
       Set<Identity> expected, List<Evidence> evidence, Instant now)
interface ReportWriter
  static ReportWriter standard()
  void writeJson(Path output, Decision result, List<Evidence> records) throws IOException
  void writeJUnitXml(Path output, Decision result, List<Evidence> records) throws IOException
  void writeSummary(Path output, Decision result, List<Evidence> records) throws IOException
```

`ReleaseGate` is non-instantiable. `expected` is the nonempty protected job roster, bound by the verifier to a single release, commit, tag, pipeline, plan and candidate. The trusted host validates producer, key, target and cleanup ownership for each job before admitting a record. Require exactly one final item per required (key, producer) pair across the roster, with all declared previous attempts separately retained as history. For heterogeneous producer sets use separate matrices and require every matrix to pass. No passing synthetic evidence for an omitted matrix. Records emitted by `ScenarioRunner` use producer `scenario` and bind the actual execution trace digest. External reports use a different producer. `cleanupRef` at the source may be a pending correlation ID, which must resolve to a verified terminal receipt before evaluation.

Each setting map uses exact component names, uppercase enum values, decimal integers, ISO durations and comma-separated distinct resource IDs. Parse using the root locale. Use per-field precedence defaults, annotation, profile, then override. A layer changing mode discards inherited mode-specific fields incompatible with that mode. Reject contradictory values in that layer. Record origin of every field, including the effective iteration count. Normalize all layers before checking protected floors. Require the same mode, seed, resources and timing profile as the policy except for explicitly permitted increases in count or duration. Cap worker concurrency at both policy and target limits. Disable overrides entirely for official runs. No caller can remove a required scenario. Require a nonempty plan, nonempty required producer set, one floor per required key and identifiers matching `[a-zA-Z0-9][a-zA-Z0-9._-]{0,127}`.

### REL-1.2 · execution model

- Level counts in declaration order are 5,000 / 10,000 / 50,000 / 100,000 / 1,000,000. COUNT uses explicit iterations first, then level. ONCE requires one invocation, one worker and no rate. DURATION requires a positive duration, no iteration target and at least one success. BOTH requires a positive count and duration and keeps scheduling beyond the minimum count if needed. No mode silently uses a zero threshold. Explicit warmup uses a separate run identity excluded from official counters.
- Default NORMAL, COUNT, one worker, no rate, zero tolerance, 30 s per operation, 30 min total, seed 0, empty resources. Restrict iterations to 1..1,000,000,000, rate to 1..1,000,000 operations/s, parallelism to 1..256, tolerance to 0..100,000 ppm, total deadline to 1 ms..24 h, positive operation timeout at most deadline. Without a rate, tolerance must be zero. Preflight requires at least `max(duration, ceil(count * 1e9 / rate))` ns when applicable. Use checked integer arithmetic.
- One coordinator owns counters per key. Concurrent contexts within one runner share worker permits and resource locks acquired in lexical order, released on all exits. The enclosing runner controls its own bounded executors, the caller retains the sink. Across JVMs the host reserves disjoint resource leases first. The deadline includes queueing and setup, effective run time excludes setup, warmups and pauses. Official runs disallow pauses. A context accepts exactly one synchronous `verifyEach` or `replay` call from its owning thread. All callbacks may record observations concurrently. Reject late use with `IllegalStateException`. Close is idempotent, waits within the deadline, fails for unused or multiply used contexts and persists failures even when user code catches the thrown assertion. Runner close seals all outstanding contexts. Sink I/O failure becomes `UncheckedIOException` and blocks the gate.
- Number logical operations globally from zero per key. For count mode reserve each slot exactly once across all workers. Never allocate count-sized task lists. Use the first 8 bytes of SHA-256 over UTF-8 `id LF target LF signedDecimalSeed LF decimalIndex` as a signed big-endian seed. Replay uses sorted, strictly increasing original indices and nondecreasing offsets, rechecks each host-provided immutable fixture hash, records original order and launch offset, and fails on missing input. Diagnostic subset replay cannot satisfy a full run. No retry or resubmission can subtract earlier failures.
- For rate R, assign slot k at `t0 + floor(k * 1e9 / R)` with monotonic time. Missed start by a full slot, or lack of permit by the next slot, consumes that slot as missed. Never catch up in bursts. COUNT and BOTH may need extra slots to reach the required completions, subject to deadline. Each one-second half-open bucket counts starts and successful completions by actual timestamp. Include zero buckets. The last partial bucket uses the slots actually due up to the cutoff, capped by remaining planned starts for COUNT. At each bucket require `completed >= ceil(due * (1,000,000 - tolerancePpm) / 1,000,000)` and no excess launches. Record completion spillover separately in the following bucket. For DURATION, stop launching at the duration, drain within deadline, and exclude completions after cutoff from duration-rate credit. Record late starts and worst jitter separately. Counts still report all drained outcomes. Rate tolerances never waive a count threshold.
- On assertion, explicit failure, timeout, cancellation or interrupt, stop admitting work, interrupt owned tasks and wait up to the lesser of 5 s and remaining budget. Do not terminate shared threads. A worker surviving cancellation must be reaped by the host's fork supervisor. Deny promotion until cleanup is confirmed. Each started operation has exactly one terminal status. A timeout is failure even if it later returns. `scheduled = started + skipped` and `started = succeeded + failed + cancelled` at drain. Record bounded first 100 discrepancies, including operation index, oracle and actual, plus totals. One million operations require O(workers + seconds + findings) space, excluding bounded streaming traces.

### REL-1.3 · evidence, integrity and policy

The authoritative v1 JSON report has fields `schemaVersion=1, decision, records`, using the record field names above. A separate signed manifest references immutable raw reports and includes effective plan, input hashes, target OS/build/arch/JDK, command ID and version, provenance, resource peak values with units and sampled/missing state, raw report references, cleanup receipts and release identity. Store digest values as lowercase SHA-256 hex, instants as UTC ISO-8601, optionals omitted, counts as integers. Canonical Korda digest inputs use UTF-8 compact JSON, fixed declaration order, sorted keys for maps, sorted sets and identifier-sorted records, no BOM or trailing newline. Sort by unsigned UTF-8 bytes, escape quotes and backslash, encode controls as lowercase `\u00xx`, leave other scalar values intact. Reject invalid Unicode and duplicate keys. Exclude the object's own digest. Hash raw external reports as bytes without normalization. Bind plan digest to policy digest and resolved settings including provenance. Candidate digest covers release ID, full commit and all sorted entries, paths relative POSIX, classifier empty when absent. Include attached metadata and hashes of dependency locks in the trusted manifest. Bind decision digest to the validated ordered evidence. Protected signing covers these digests together, never just PASS.

Snapshot files through secure no-follow reads in a trusted immutable root. Refuse traversal, symlinks, hard-link aliases, reparse points, duplicates, case collisions, substitutions during read, unexpected files and size or digest changes. Require explicit manifest limits, default 10,000 files / 4 GiB total, 32 MiB per report, depth 64, 64 KiB per scalar and 16 MiB per attachment. Refuse oversized values before allocation. Disable DTDs, entities and external resolution in XML. Stream JUnit XML test cases including skipped, failures and errors, cross-check totals, actual process status and expected test IDs. JMH JSON needs explicit benchmark, parameter set, unit, finite result, baseline and direction before judgment. An opaque unsupported format supplies no successful evidence. Custom adapters must supply actual exit, immutable report hash, schema, provenance and explicit oracle. Never trust a report's own permission or environment claims.

Decision order is FAIL for identity/digest conflict, duplicate final item, failed assertion, terminal error, timeout, count/rate violation, nonzero exit, confirmed failed cleanup or recorded failed attempt. Otherwise INCOMPLETE for missing, expired, unreadable, unsupported, skipped, cancelled or unconfirmed evidence. Only an exact complete match is PASS. Reject end before start or after trusted now, unknown identity, expired maxAge and records spanning a policy change. The host must issue an INCOMPLETE result for reader exceptions, transport loss or lost runner, even when the normal task never reaches the gate. Never upgrade a failing matrix due to a later diagnostic replay. Write reports through fresh same-filesystem private temp files and atomic rename. Emit one escaped XML case per key and producer with explicit failure for blocked promotion, include a synthetic gate case for missing records. Emit a bounded human summary with key, target, expected, observed and minimal reproduction selectors. Redact inputs by allowlist before serialization, with no raw environment, tokens or arbitrary exception text. Keep public decisions and restricted diagnostics separate, default restricted diagnostic TTL 7 days, protected manifest and signed history 365 days or longer when host policy requires it.

## release-verification-junit

Package `io.github.izuloom.korda.release.junit`, Java 21. Public dependencies are a released `release-verification`, Jupiter API and Platform Launcher at JUnit 6.1.3. Use Jupiter engine at test runtime, with no engine embedded. The contract uses the [Launcher](https://github.com/junit-team/junit-framework/blob/f59f60d2cebdf2224235d81f781b1f310cbc8138/junit-platform-launcher/src/main/java/org/junit/platform/launcher/Launcher.java), [composed test](https://github.com/junit-team/junit-framework/blob/f59f60d2cebdf2224235d81f781b1f310cbc8138/junit-jupiter-api/src/main/java/org/junit/jupiter/api/Test.java) and [parameter resolution](https://github.com/junit-team/junit-framework/blob/f59f60d2cebdf2224235d81f781b1f310cbc8138/junit-jupiter-api/src/main/java/org/junit/jupiter/api/extension/ParameterResolver.java) APIs.

`@ReleaseScenario` has METHOD target and RUNTIME retention, meta-annotated `@Test @Tag("release") @ExtendWith(ReleaseExtension.class)`. Members are required `String id()`, `Level level() default NORMAL`, `Mode mode() default COUNT`, `long iterations() default -1`, `long durationSeconds() default -1`, `int parallelism() default 1`, `int ratePerSecond() default -1`. Translate only these -1 sentinels to absent before resolution. Require a nonstatic, nonprivate, void test with exactly one ReleaseContext parameter. Example body for `@ReleaseScenario(id="bytes.roundtrip", iterations=8)` is `ctx.verifyEach(op -> assertEquals(op.seed(), Long.parseLong(Long.toString(op.seed()))))`. The runner owns invocation and records a failing callback even if the method catches the error.

Public `record ScenarioManifest(Map<String,String> methodsById, Set<String> requiredIds)` maps to fully qualified class, method and parameter descriptor. `ScenarioDiscovery.discover(Launcher launcher, LauncherDiscoveryRequest request, Set<String> requiredIds)` is static. Traverse Jupiter test leaves tagged release using MethodSource, select exact annotated methods, fail duplicate IDs or unsupported dynamic, template, inherited ambiguity and non-method sources. Compare the protected ID set against discovery, execution starts, completions and sealed evidence. A disabled, aborted, filtered-out or late registered required ID is never silently successful.

Public no-arg `ReleaseExtension` implements `BeforeEachCallback`, `ParameterResolver` and `AfterEachCallback`. Bind a shared runner in the root ExtensionContext store keyed by launch identity and a per-method context by unique ID. Load read-only plan and identity files from host-set `korda.release.plan` and `korda.release.identity` paths and write isolated results under `korda.release.output`. Missing inputs abort as configuration failure. Resolve only the annotated test method's ReleaseContext parameter. On teardown mark method failure before close, preserve suppressed errors, release permits. A host TestExecutionListener must compare expected leaves with final outcomes including other callbacks and container failures. JUnit schedules one method per scenario. No repeated invocation interceptor, million-node tree or repeated method setup. Native Image requires selected-method discovery in the build JVM, then real native Jupiter execution with the same manifest and extension. Register exact reflected application test methods in the fixture, keep extension metadata in the JAR. No dynamic classpath scan at native runtime.

## release-gradle-plugin

Java 21 package `io.github.izuloom.korda.release.gradle`. Apply `java-gradle-plugin` with `maven-publish` to the plugin project. Publish plugin ID `io.github.izuloom.korda.release-verification`, implementation `io.github.izuloom.korda:release-gradle-plugin:V`, marker `io.github.izuloom.korda.release-verification:io.github.izuloom.korda.release-verification.gradle.plugin:V`. Marker packaging is POM, with one exact dependency on the implementation, both in the same release candidate and approved bundle. Check namespace authority for both. Gradle APIs are supplied by Gradle, the implementation depends on published `release-verification` alone. Consumers resolve the released Jupiter extension on the test worker classpath independently. No plugin classpath injection in external resolution tests.

`public final class ReleaseVerificationPlugin implements Plugin<Project>` has a public no-arg constructor and `void apply(Project project)`. Register project-local extension `releaseVerification` of interface `ReleaseVerificationExtension` with these public managed getters. Configure through Providers, defer reads to task execution, finalize values on read. Do not touch signing keys, contact repositories or read the user home during configuration.

| Getter | Type and value |
| --- | --- |
| `getCandidates()`, `getRequiredScenarios()` | `SetProperty<String>` of publication names and scenario IDs. Empty is invalid for formal verification, except an explicit artifact-only policy that still requires artifact checks. |
| `getStagingRepository()`, `getReportsDirectory()` | `DirectoryProperty`. Separate fresh roots under build/release/`runId`/stage and reports. No shared writable parent with a job input. |
| `getProfiles()`, `getArtifactsToVerify()` | `MapProperty<String,String>` of scenario ID to profile name and candidate to verifier ID. Verifiers are from a protected allowlist. |
| `getProtectedPublications()`, `getReleaseTasks()` | `SetProperty<String>` of formal repository names and absolute task paths. Block unclassified remote targets. |
| `getRetentionPolicy()`, `getPolicyFile()` | `Property<String>` of approved retention profile and `RegularFileProperty` of policy. Require proven matching policy hash for promotion. |
| `evidenceFrom(String producer, TaskProvider<? extends Task> task, Provider<RegularFile> report)` | `void`. One producer per report. Declare the file and producer task explicitly. |

A host sets `korda.release.runId` to a unique ID, supplies the policy document and defines `releaseTest` dependencies explicitly. For Java projects register a separate source set and Test task `releaseScenarios`, include only release-tagged Jupiter tests and exclude those tags from ordinary test. Use fresh fork-local outputs with a single scenario coordinator per fork. Only the staged artifact and its resolved dependencies enter the consumer classpath. No project main outputs. Artifact-only plans map each verifier to a required key `artifact.<id>` and bypass the scenario worker entirely. A clean consumer configures `pluginManagement.repositories` with explicit Maven Central and resolves the plugin by ID and version. Staging tests use exclusive repositories for precisely the candidate coordinates.

| Task | Hard dependencies and output |
| --- | --- |
| `stageCandidates` | Exact publication-to-file tasks for releaseStaging, including marker when applicable. Seal manifest, forbid partial sets, extra coordinates and overwrites. |
| `verifyCandidateResolution`, `releaseScenarios` | Each depends on stageCandidates. Resolve in clean independent projects and write disjoint final reports. |
| `collectEvidence` | Depends on every registered producer and the sealed manifest. Import bounded reports with explicit producer versions. |
| `releaseGate` | Depends on resolution, selected scenarios and evidence collection. Write the local decision and fail the task on any non-PASS. Missing worker or failed Gradle dependency is covered by an always-run external verifier. |
| Formal writer | Each eligible remote task depends on releaseGate and independently checks signed evidence at execution. Reject any path that can regenerate bytes, including direct Maven publication from sources. Credentials exist only in the independent approved-byte uploader. Local staging is never a dependent of releaseGate. |

Use lazy task registration and declared file/identity inputs, separate output directories, setup via supported plugin callbacks and `configureEach`. Do not capture Project or resolve providers inside task actions except declared task inputs. Reuse configuration safely. Force fresh official execution even with a warm build cache by disabling result caching and up-to-date reuse for live checks. Ordering hints, finalizers and command-line skips confer no authority.

### REL-1.4 · promotion protocol for all three products

1. Trusted controller pins the approved source, version, policy, protected ref and matrix. Build once with no signing access. Stage the exact JAR, POM, sources, Javadoc, any declared Gradle metadata, classifier inventory and marker when applicable. The external host verifies Maven metadata (name, description, URL, developers, license, SCM), notices, API/ABI comparison, provenance, checksums and minimal consumers. Staged repositories supply only the exact product under test including its own marker. Every other Korda artifact must already be public and pinned.
2. Run parallel isolated verification on the same bytes. In GitLab use explicit `needs` edges from candidate to verify jobs, then trusted verify-release, sign-and-check and serialized publish-release. Required jobs cannot be optional or allow failure. Pull independent cleanup receipts from trusted control storage. Missing or untrusted reports block signing. A GitHub host can use the same checks without GitLab. The policy, tool binaries and identity verification belong to a trusted revision outside the candidate.
3. The protected verifier authenticates worker and cleanup records, evaluates policy, signs the exact decision payload with an approved key and binds issue/expiry, nonce, audience, pipeline and identity roster. The independent signer verifies the trusted key, freshness and tag, current policy, immutable candidate bytes, exact matrix and unused nonce. Reserve nonce transactionally per release under a version lock, resume only the same durable operation. Never execute candidate code while holding signing credentials. Add detached PGP signatures and required MD5/SHA-1 plus SHA-256 sidecars, verify signatures against pinned fingerprints and rehash every payload. Weak hashes serve only repository interoperability. Preserve signed mapping of original manifest to final bundle hash. Changed binary content requires fresh verification over those bytes.
4. Against the [Portal API](https://central.sonatype.org/publish/publish-portal-api/) prefix `/api/v1/publisher`, persist upload intent first. POST multipart `bundle` to `/upload?publishingType=USER_MANAGED`, store returned deployment ID and hash. Poll POST `/status?id=ID` with 2 s exponential delay capped at 30 s and 30 min cutoff. Wait through PENDING and VALIDATING. FAILED or unexpected response blocks. Only VALIDATED with matching ID, coordinate inventory and still-valid signed authorization permits POST `/deployment/ID` once. Poll through PUBLISHING until PUBLISHED. Any ambiguous response triggers lookup, never blind replay. If upload identity is unknown, freeze the version for operator reconciliation. The host alone authorizes publication.
5. Verify public readback from a new cache, including marker, signatures and independent consumer. Retry propagation reads for 30 min with the same backoff. A persistent mismatch after publication creates an incident. Keep the immutable version and issue a new fixed one. No overwrite. All design and rehearsal tests use a private stub with outbound uploads disabled.

### Source record and acceptance boundary

Source review on 2026-12-16 covered [Korda inputs](https://github.com/IzuLoom/Korda/blob/4f124b9ea4c0015abdfe4a4ec412b696699fccd1/gradle/libs.versions.toml), [the existing release workflow](https://github.com/IzuLoom/Korda/blob/4f124b9ea4c0015abdfe4a4ec412b696699fccd1/.github/workflows/release.yml), the linked JUnit declarations, [Gradle 9.8.1 source](https://github.com/gradle/gradle/tree/39daf39feb60a18b1b6ddccde53366522fef516f), [plugin publications](https://docs.gradle.org/current/userguide/java_gradle_plugin.html), [GraalVM Native Build Tools 1.1.21](https://github.com/graalvm/native-build-tools/tree/4b86dc5ecfc3f1b79f8cbb2ec13b8641481cfdfd), [native testing](https://graalvm.github.io/native-build-tools/latest/gradle-plugin.html) and [Central requirements](https://central.sonatype.org/publish/requirements/). The existing wrapper is 9.8.1. Exercise 9.9.4 separately with JDK 27. Use Gradle APIs common to both. Source review and Central version checks establish input choices. Native execution, publication and integration are future gates.

Use [jtreg](https://openjdk.org/jtreg/) for the ideas of explicit prerequisites and fork isolation, [Lucene](https://lucene.apache.org/core/) for seeded reproductions and release smoke consumers, [Gradle Profiler](https://github.com/gradle/gradle-profiler) for comparable workload records, [Lincheck](https://github.com/JetBrains/lincheck) for dedicated concurrency testing, and [Maven Release Plugin](https://maven.apache.org/maven-release/maven-release-plugin/) for phase separation. Keep their implementations out of the core classpath. The Gradle host remains a JVM. The release algorithm, Jupiter extension and native consumer driven by the plugin all require matching-host Native Image execution.

## Implementation decisions

This section fixes the production algorithms behind REL-1.1–1.4. The public declaration catalogs remain the API authority. The release library has no embedded database, credentials, upload client or dependency on the CI executor. Jobs on other systems supply the same independently authenticated evidence.

### 1. Materialize the trusted matrix before launching any worker

There are three different identities. The host signs the **policy and required roster** before handing out work. A worker supplies a **factual record** for one assigned cell. A different trusted process signs the **decision and final bytes** after collecting those facts. Keep private keys away from candidate code even when all jobs share a machine.

Use the following v1 JSON objects. Field order below is the canonical order. All object names are case-sensitive. Each named record uses the API catalog's exact component order and optional encoding. Unknown control fields, duplicate keys, unpaired surrogates, malformed UTF-8, noncanonical integers, a BOM or trailing data invalidate the document. Use Jackson Core 3.3.0 streaming token reads with duplicate detection and per-field bounds. No polymorphic binding. Validate byte count before parsing and depth, token length and collection cardinality during parsing. Do not canonicalize untrusted duplicate keys into a single value.

| Object and location | Exact payload and constraints |
| --- | --- |
| Protected policy payload | `required, floors, requiredProducers, maxAge, maxWorkers`. required is a sorted array of ScenarioKey. floors is an ordered array of objects with `key,value` where value is Settings. Compute Policy.digest over these five fields before adding digest to the public record. Compare to a separately supplied trusted value. |
| Controller assignment | `schemaVersion, matrixId, identity, key, producer, targetFingerprint, toolVersion, cleanupRef, attemptPolicy`. Version 1, unique assignment per (matrixId, key, producer, job, attempt), exact Identity and ScenarioKey. attemptPolicy is `retain-all`. A different worker receives a new job identity. No wildcard targets. |
| Execution plan file | `schemaVersion, policy, plan, target, manifest` as required by the Jupiter catalog. The plan contains only this target's protected matrix. manifest is ScenarioManifest. One target per fork. Identity resides in a separate read-only file. The host checks the projection from the original protected matrix. |
| Environment fingerprint | `os, arch, osBuild, jdkVendor, jdkVersion, runtime, toolchainSha256, lockSha256, policyEpoch`. runtime is JVM or NATIVE, or GRADLE_HOST for plugin loading. Hash this exact observed object, never hostnames or cleartext environment values. Compare to the approved assignment. The supervisor holds the full fingerprint evidence. |
| Trusted observation | `assignment, evidence, evidenceFileSha256, processExit, rawReportSha256, cleanupReceiptSha256, issuedAt, expiresAt, signerKeyId`. Hash exact input files. processExit is the observed outer process status. Missing status is an incomplete observation. Store a detached Ed25519 signature outside the payload. No worker-provided Boolean substitutes for process or cleanup observations. |
| Decision file | `schemaVersion, decision, records`. Version 1. The separate attestation envelope binds the manifest, plan, roster, actual environment and exact decision file. `Decision.evidenceDigest` alone cannot distinguish two policies applied to the same record array. |

Split heterogeneous producers into homogeneous matrices before dispatch. The expected set for a matrix is required keys × required producers. Size limit 10,000 cells per matrix and 100 attempts per cell. Process matrices independently and aggregate with FAIL above INCOMPLETE above PASS. An artifact-only target still has one or more `artifact.<id>` cells. When the first SDK release has no previous binary to compare, bind a reviewed initial public ABI snapshot in the roster instead of inventing an earlier successful check.

### 2. Resolve plans and execute without timing ambiguity

For each required key construct a transient field map. Apply defaults, annotation, profile and permitted local overrides in order. Do not instantiate partial Settings after each assignment. On a mode change clear incompatible inherited fields first. ONCE fixes iterations=1, no duration, parallelism=1 and no rate. DURATION omits iterations, COUNT omits duration. BOTH carries both. Reject an incompatible explicit value in the same layer. Derive absent count from level only at the end. Resolve floor values by the same rule. Compare settings with normalized floor and record a source for all eleven fields. If a request exceeds the cap, reject the plan before opening a runner. Never silently truncate requested workers. Use `Math.multiplyExact`, quotient and remainder for ceiling division, rejecting overflow. Compare effective monotonic deadlines by elapsed deltas so clock adjustment cannot extend the run.

The runner owns a bounded platform-thread pool with maxWorkers threads, a single monotonic deadline scheduler and a fair admission lock. One context per key, one caller thread per context. Admission atomically reserves all requested resource names and the scenario's parallelism permits. A waiting context holds no subset of permits. FIFO tickets order conflicting requests, while disjoint eligible requests may proceed. Do not start callbacks under a state lock. The caller coordinates the following loop. Check callbacks use only the worker pool.

```text
start total deadline when opening the context
admit all leases together or record ADMISSION_TIMEOUT
t0 = monotonic time after setup and before the first start
nextIndex = 0, nextSlot = 0, outstanding = 0
while active:
    drain completed operations into their actual completion buckets
    fail on cancellation, earliest expired operation, or total deadline
    close each fully elapsed bucket including empty buckets
    when the mode's launch condition ends, stop issuing starts
    otherwise reserve a permit and eligible slot before assigning an index
    record skipped slots without consuming a logical input index
    snapshot index, seed, optional verified fixture and deadline, then submit
drain all reserved operations within the remaining budget
close the final partial bucket, seal counters and release uncontested leases
```

* Count mode stops issuing at successful plus outstanding equal to target and finishes on drain. In BOTH, continue while elapsed is below duration, then wait for outstanding work if it alone could reach the count. Stop once duration and successes meet both thresholds and the outstanding set drains. ONCE has no replacement slot. A failed callback ends admission immediately. Duration cutoff is exclusive for starts. Record all terminal callbacks even when too late to earn duration-rate credit.
* Compute start slots from integer quotient and remainder of slot index divided by R. Never repeatedly add a truncated period. Cap the total at 1,000,000,000 admitted inputs even for unbounded-duration scheduling. Preflight a rate-duration combination exceeding that cap as PLAN_RANGE. Use the slot's own boundary for lateness. A launch after the intended boundary but before the next slot is late, with jitter measured in ns. A slot at least one full period overdue is skipped. Compare completion counts per bucket with the declared tolerance. A 60/s bucket at 20,000 ppm needs 59 completions, 58 fails. Do not count a late completion twice. For fully paced successful COUNT, the measurement window includes the final earned slot interval. R02 therefore has 500 full buckets.
* Each operation transitions from reserved to running and exactly one terminal state via an atomic transition. An observed failure at or before its deadline wins over later success. An operation still live when its timeout fires becomes failed. Interrupt remaining owned tasks and mark cancelled only once. An uninterruptible worker forces external process reaping and pending cleanup. Do not return a still-held permit to another context. Preserve the original exception as primary and suppress later teardown errors in restricted diagnostics.
* For replay, keep the immutable fixture directory as the worker's private current directory with a read-only `fixtures/` child. Reject absolute, parent, empty and aliasing components. Hash each snapshot before scheduling and keep the original verified handle or sealed copy. Replay records specify original indices and offsets, never computed replacement indices. A mismatched sequence, subset or altered fixture cannot satisfy an official assignment. Concurrent observe calls enter a bounded MPSC queue of 4,096 events. A full queue sets TRACE_OVERFLOW and fails the run, with no unbounded retry. Write sanitized JSON lines to the protected sink in receipt order, incrementally hashing the actual emitted UTF-8 bytes including LF. Fields are `seq,index,kind,metric,value,unit`. Use kind START, SAMPLE or END. START and END use metric status and unit code, with value 0 for start or success, 1 for failure, 2 for cancellation. At most the first 100 discrepancies are retained in memory. Large traces are streaming inputs, separate from the 32 MiB structured report.

### 3. Freeze a candidate and verify independent evidence

`CandidateSet.manifest` receives a fresh **payload root** containing the expected release files only. Gradle's raw file repository also emits checksums and repository-level maven-metadata.xml. Validate these separately. Extract an exact allowed payload projection before sealing. Include the main JAR, POM, source and Javadoc JARs, declared module metadata and a POM-only marker if applicable. Reject any additional product file, variant, coordinate, case-folded or normalized alias. Recompute all generated sidecar digests before using the staged repository. Never quietly drop a suspect extra GAV. Use the payload hash for candidateDigest. Keep the derived signed bundle digest distinct.

The following exact compact UTF-8 bytes, excluding the code block newline, describe a digest fixture. File bytes are hex 61 62 63. A three-byte digest fixture does not pass binary-JAR validation.

```json
{"releaseId":"rel1","commit":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","entries":[{"path":"x/a/1/a-1.jar","gav":"x:a:1","classifier":"","size":3,"sha256":"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"}]}
```

Expected digest `3863eda2cf47a5dbbfb759e4a405c606ae0828eac21bac2d31d4e80d1e86129a`. Changing the final byte to 64 hex and recomputing its entry yields `12c90069d51f5648d556c416d9512959378401cda7fac0ad1f4b93d0dd2eb170`. Neither is interchangeable. At open and close require the same pinned filesystem object and length. Do not allow a writable actor into the parent's namespace during validation.

For XML use `XMLInputFactory.newDefaultFactory()` with SUPPORT_DTD and IS_SUPPORTING_EXTERNAL_ENTITIES false, an XMLResolver that throws and explicit rejection of DTD and entity events. Accept only testsuite or testsuites roots, distinguish parent aggregate totals from leaf case counts and identify leaves by ordered suite ancestry, classname and name. Validate counts and exact ID set. An actual failure with a forged summary is FAIL. A truncated or empty report supplies no trustworthy evidence. For JMH pin benchmark, params, mode, primaryMetric.scoreUnit, threshold and direction. Decode finite decimal values, reject duplicate matches and mismatched units. For LOWER at 2.5 ms/op, 2.50 passes and 2.51 fails. For HIGHER invert the comparison. An absent or infinite score cannot pass.

The verification process authenticates observations before calling the pure gate. Check exact signature key, signer scope, assignment, job/attempt, hash, release, time and terminal cleanup mapping. Inapplicable unsigned rows cannot stand in for missing data. Track all attempts externally. A prior confirmed failure is a sticky FAIL even when the latest legitimate attempt passes. Never encode an older failed attempt by silently overwriting the final item. Run the pure gate per frozen attempt roster, combine decisions and sign the final decision with the complete history hash.

| Condition | Stable code and result |
| --- | --- |
| Any field or archive identity differs from the approved assignment | IDENTITY_MISMATCH or PAYLOAD_CHANGED, FAIL |
| Two distinct terminal observations in the same cell | DUPLICATE_CELL, FAIL. Identical transport redelivery is deduplicated before the gate. |
| Assertion, nonzero worker status, timeout, confirmed dirty host, earlier failed attempt | ASSERTION, PROCESS_EXIT, TIMEOUT, CLEANUP_FAILED or PRIOR_FAILURE, FAIL |
| Rate, elapsed or count oracle missed | RATE_SHORTFALL, DURATION_SHORTFALL or COUNT_SHORTFALL, FAIL |
| No file, invalid format, disabled descriptor, partial listener sequence or no receipt | MISSING_INPUT, INVALID_REPORT, NOT_EXECUTED or CLEANUP_UNKNOWN, INCOMPLETE unless stronger failure evidence exists |
| now minus end exceeds maxAge | EVIDENCE_EXPIRED, INCOMPLETE. Equality is fresh. Inverted interval or end in the future is TIME_CONFLICT, FAIL. |

### 4. Durable reports and restart rules

Use a release root owned exclusively by the protected verifier, with each worker writing to a different incoming directory. Reserve a unique release and attempt directory with create-new semantics. Reject preexisting output including symbolic links. Under an exclusive writer lock and immutable ancestry, create a fresh private temporary sibling, stream, force file and metadata, then atomically move to the **still absent** destination and persist the parent directory. If the target cannot guarantee exclusive ancestry and durable commits, return a blocked result. The [JDK Files.move contract](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/nio/file/Files.html) permits an atomic move to replace an existing destination. ATOMIC_MOVE alone does not establish create-only publication.

A consumer accepts an output set only after a separate durable `commit.json` appears with `schemaVersion, releaseId, runId, decisionSha256, recordsSha256, xmlSha256, summarySha256`. Here recordsSha256 is the decision's canonical evidence digest. Reports without the marker remain incomplete. On restart verify every referenced digest, keep failed attempts for history and quarantine abandoned temporary directories. Never resume an in-memory counter or adopt a stale successful worker file. Re-run verification with a fresh attempt identity. v1 data is immutable. A v2 migration reads from a protected copy, checks the original signature, rewrites to a new version directory and regenerates evidence under its own policy. Never translate a signed PASS across versions. Roll back by reading the last verified version with its corresponding reader, leaving newer data untouched.

### 5. Jupiter discovery, execution and failure reconciliation

Use JUnit Jupiter and Platform 6.1.3. The controller constructs a LauncherDiscoveryRequest selecting the fixture classes, Jupiter engine and release tag. Call `Launcher.discover` once for the execution plan. In ScenarioDiscovery and its private shared traversal, iterate roots and descendants, keep test leaves, require a MethodSource, then resolve `MethodSource.getJavaMethod()`. Check annotation, void return, modifiers and the sole ReleaseContext parameter before collecting a binary descriptor. Reject duplicate IDs before map insertion. Keep the protected ID manifest independent from discovery. In the JVM verification fork execute the same discovered TestPlan with a TestExecutionListener. ReleaseScenario is a composed test, so the Jupiter engine owns setup and teardown. Never pair this annotation with another test template.

| Observation point | Required action |
| --- | --- |
| Worker startup | Read the three host paths in the catalog as JUnit configuration parameters. Set `junit.jupiter.extensions.store.close.autocloseable.enabled=true`. Disable parallel Jupiter test methods within each verification fork and reserve parallelism inside the runner. Parallel forks require disjoint resources and distinct identities. |
| beforeEach | Verify launch identity and descriptor, obtain `getRoot().getStore(namespace).computeIfAbsent("runner", factory, ScenarioRunner.class)`, open the exact key, store its context under the method unique ID. No static runner. |
| supportsParameter and resolveParameter | Match the declaring executable and parameter index as well as its type. A constructor, another extension's argument or a fixture lifecycle method is out of scope. Return the already-open context. |
| afterEach | Inspect getExecutionException, record method failure if present and close once in a finally path. A method failure remains the primary throwable. A secondary close failure is suppressed. Leave the root-owned runner to Jupiter's store closure. |
| Listener and outer process | Record executionStarted, executionSkipped, dynamicTestRegistered, executionFinished for containers and leaves plus testPlanExecutionFinished. A late skip or failed external teardown can overrule an earlier successful evidence file. A missing listener end marker, extra dynamic ID or a missing required leaf cannot pass. |

For Gradle Test workers register the listener on the isolated worker classpath using a service descriptor for `org.junit.platform.launcher.TestExecutionListener`. Restrict it to the verification worker so the plugin does not change normal builds. The protected side joins test unique IDs to descriptor and scenario key, verifies the signed file set, and checks process exit independently. For native images use build JVM discovery with the selected application methods and test engine metadata. Supply the sealed manifest to the native worker and verify that actual IDs and outcomes match the selected set. Ingredient registration must be explicit and narrow. No runtime classpath scan or fallback to a build JVM result. See [ExtensionContext store semantics](https://github.com/junit-team/junit-framework/blob/f59f60d2cebdf2224235d81f781b1f310cbc8138/junit-jupiter-api/src/main/java/org/junit/jupiter/api/extension/ExtensionContext.java) and [MethodSource](https://github.com/junit-team/junit-framework/blob/f59f60d2cebdf2224235d81f781b1f310cbc8138/junit-platform-engine/src/main/java/org/junit/platform/engine/support/descriptor/MethodSource.java).

### 6. Gradle wiring and isolated consumers

Use plugin declaration name `releaseVerification`. The resulting two publications are pluginMaven and releaseVerificationPluginMarkerMaven. Their lifecycle actions are `publishPluginMavenPublicationToReleaseStagingRepository` and `publishReleaseVerificationPluginMarkerMavenPublicationToReleaseStagingRepository`. Require both when verifying this plugin. For an ordinary Java artifact use mavenJava. Source the archive from the production component once. No cross-project task dependency resolves another library.

1. In apply instantiate a non-public extension implementation using ObjectFactory property creation and add it to ExtensionContainer under the public interface and releaseVerification name. Set conventions from ProjectLayout.buildDirectory and providers.gradleProperty("korda.release.runId"). Keep a run ID as an input to every live task. Validate plain names at input finalization. Never pass Project to a task action.
2. Register tasks through TaskContainer.register. On PluginManager.withPlugin("maven-publish") register the local releaseStaging Maven repository from the staging directory provider. Wire stageCandidates to exact publication task names via a mapped provider of candidate names, reject unknown names and cycles. The stage action seals a separate payload plus manifest. Imported official candidates use a distinct consumer-only task graph under ENG-01, with no Gradle producer. The two graphs must not be selected for the same release ID.
3. On PluginManager.withPlugin("java") create releaseTest via SourceSetContainer. Add only explicitly locked test dependencies, released adapter, required engine and externally resolved candidate classpath. Register `Test` with testClassesDirs from releaseTest output, useJUnitPlatform includeTags("release"), maxParallelForks=1, fresh directory and a declared CommandLineArgumentProvider for the host paths. Configure the ordinary test task to exclude that tag. Configure the releaseTest compilation to depend on the sealed classpath. Do not add main.output, main.runtimeClasspath or an included build to this source set. Make a separate non-transitively-substituted external consumer project for same-GAV shadowing checks.
4. Forward evidenceFrom to a declared ConfigurableFileCollection.from(report).builtBy(task) and an explicit dependsOn(task) on collectEvidence. Validate producer names and output mappings before reading. Use annotated inputs and @OutputFile or @OutputDirectory values for each task, and @DisableCachingByDefault for external effects. Also set outputs.upToDateWhen to false and outputs.doNotCacheIf for live observations. A reused configuration is safe only when new execution still checks selected bytes.
5. Use tasks.withType(PublishToMavenRepository.class).configureEach for all actual writers. Allow only the exact verified local staging path for raw publications. Disable direct source-to-remote publication, even for a listed remote name, whenever it would regenerate bytes. Bind an approved-byte writer separately to the gate and fresh signature verification. Reject a repository with a same-name URL substitution. Never place publishing credentials in project settings, build logic, CI test configuration or a test daemon.

Concrete **consumer** settings for a simple library fixture, assuming its Java and Maven publication and the release plugin are already configured, follow. A protected host supplies the run ID and a read-only verified policy path. The releaseTest configuration resolves the Jupiter extension and engine by explicit public versions. Use the registered verifier ID `maven` for an isolated external POM consumer, and match the exact ID against the protected policy.

```kotlin
releaseVerification {
    candidates.set(setOf("mavenJava"))
    requiredScenarios.set(setOf("bytes.roundtrip"))
    profiles.put("bytes.roundtrip", "standard")
    artifactsToVerify.put("mavenJava", "maven")
    retentionPolicy.set("standard")
    policyFile.fileProvider(providers.gradleProperty("verifiedPolicy").map { File(it) })
}
```

Keep supplier selection under a trusted host. A command-line property supplies a location, never proof. Verify Gradle behavior against [Plugin Development](https://docs.gradle.org/current/userguide/java_gradle_plugin.html), [Maven Publish](https://docs.gradle.org/current/userguide/publishing_maven.html), [TestKit](https://docs.gradle.org/current/userguide/test_kit.html) and [configuration cache requirements](https://docs.gradle.org/current/userguide/configuration_cache_requirements.html).

### 7. Trusted promotion journal and crash boundaries

For the independent controller use one serialized transaction stream per (repository, group, artifact, version). The marker is locked in the same operation as its implementation, acquire coordinate locks in lexical order. An external transactional store must provide these unique keys and atomic boundaries. Neither a database driver nor its private schema enters any Maven API.

| Record | Fields in addition to primary key | Constraints and indexes |
| --- | --- | --- |
| release_attempt(releaseId, attempt) | sourceCommit, tagObject, policyHash, rosterHash, candidateHash, phase, revision, decisionHash, historyHash, expiryUtc | Immutable identity after creation. Compare phase and revision on each transition. Index phase and expiry for reconciliation. |
| observed_cell(releaseId, attempt, matrixId, scenario, target, producer, job, workerAttempt) | signedEnvelopeHash, rawHash, cleanupHash, verdict, observedUtc | Immutable insert. Same primary key with different digest blocks as conflict. Index releaseId and attempt for complete roster selection. |
| promotion(operationId) | releaseId, attempt, audience, nonce, payloadHash, bundleHash, state, deploymentId, version, lastObservedUtc | Unique nonce scoped to audience, unique non-null deploymentId. Enforce one active operation per locked coordinate set. |
| action_log(operationId, seq) | kind, requestHash, status, responseHash, timestamp, authorityKeyId | Append-only monotonic sequence. No secrets, raw HTTP headers or body data in this store. |

The verifier transaction locks the attempt, checks exact roster and immutable observations, inserts decisionHash and historyHash, then moves VERIFYING to VERIFIED or BLOCKED. Sign detached Ed25519 bytes over the canonical fields `schemaVersion,releaseId,attempt,sourceCommit,tagObject,policyHash,rosterHash,candidateHash,decisionHash,historyHash,audience,nonce,issuedAt,expiresAt,keyId`. Use a 256-bit runtime nonce and a maximum 15-minute signing authority. Revalidate all inputs before reserving a nonce and every time credentials would be acquired. PGP signing remains a separate Central requirement. Re-read candidate bytes from a sealed repository and reject any change. In one transaction persist bundleHash and UPLOAD_INTENT **before** issuing HTTP. Store the response ID in a new transaction. A lost reply before durable ID leaves an unresolved intent, requiring human reconciliation through the trusted portal account. Do not infer failure or retransmit.

For an existing ID poll status only. At VALIDATED require an exact package URL set and a live matching approval. An expired approval requires a new protected attestation referencing the **same** operation and payload, never a new upload. Persist CONFIRM_INTENT before the single confirmation. Lost confirmation response allows polling, no second POST to publish. A response showing PUBLISHED leads only to readback. If the decision signing key is revoked or policy changes before visibility stop and hold the release. If visibility has already occurred, record an incident, withdraw promotion and prepare a new approved version. Recovery never removes a public coordinate. Versioned journal migrations run under an exclusive controller lock, copy to shadow storage, compare primary keys, hashes and outstanding intents before switching readers, and never reset a nonce. No migrations during an unresolved upload.

### 8. Evidence from isolated mechanism probes

Observed on 2026-12-16, GNU/Linux x64, JDK 27.0.1.1+4-22. Probes used disposable synthetic code outside the documentation repositories. Their scope is the underlying mechanisms.

* **JDK and digest.** A Java 21-targeted probe hashed the compact manifest above, matching an independent Python hashlib computation. A fresh Ed25519 key verified the original bytes and rejected a single-bit change. A same-directory atomic move over an existing file replaced the previous value on this host. This observation motivates the explicit exclusive namespace in section 4.
* **JUnit.** Using Jupiter 6.1.3 and the Platform Launcher, a composed release-tagged annotation with ParameterResolver selected two methods, ran one and skipped one disabled leaf. A third ordinary method did not execute. One BeforeEach and one invocation completed 1,000,000 increments under a 128 MiB heap. Engine JAR SHA-256 `414559e78bbfa3bdb2eab009ac3ab1e22369ac31117c270a0bd666da115c5c6c`. A zero test-failure count alone would have missed the disabled leaf.
* **Gradle.** An isolated 9.8.1 build applied java-gradle-plugin and maven-publish to a minimal synthetic plugin, generated the real releaseStaging publication tasks, produced marker packaging pom with the exact implementation dependency, and resolved it in a separate offline consumer. The second run reused the configuration cache. Removing the marker and bypassing the configuration cache failed plugin resolution. A real staging directory included .module, repository metadata and checksum sidecars in addition to payload files.
* These observations do not qualify any future Korda implementation, matching-host Native Image output, production credential flow or Central publication. No portal submission was performed.
