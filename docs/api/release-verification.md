# release-verification · public Java declarations

**REL-1.1–1.3 · Java 21 · revision 2.** These declarations define the complete exported API. Throwing bodies permit declaration compilation. They specify no runtime fallback. Every following member note is required Javadoc content and names the acceptance fixtures. No package members, builders or overloads beyond these signatures are public.

Each record exposes exactly its component-order public canonical constructor, named accessors and standard component-based equals, hashCode and toString. Validate shape in the constructor, copy collections recursively into unmodifiable snapshots, and preserve ordered list positions. This contract applies also to components read from serialized data. Accessors never transfer ownership of an input file or service. Values are thread-safe, nulls anywhere fail with NullPointerException, malformed shapes and arithmetic outside the specified range fail with IllegalArgumentException. Optionals represent absence. Enum names are stable and case-sensitive. Neither implicit ordinals nor the textual rendering of a record is a persistence format. Document implicit record members and enum values()/valueOf(String) on their owner. Test each constructor, accessor, equality and copy rule in the cases assigned below, including round-trip, invalid input and mutation of the source collection.

**Level · R01.** The constants supply cumulative counts 5,000, 10,000, 50,000, 100,000 and 1,000,000 respectively. NORMAL is the default. Never multiply by worker count.

```java
package io.github.izuloom.korda.release;

public enum Level { VERY_LOW, LOW, NORMAL, HIGH, VERY_HIGH }
```

**Mode · R01–R04.** ONCE performs one operation, COUNT reaches the count, DURATION meets the elapsed-time and minimum success rules, BOTH requires count and time. Default COUNT.

```java
package io.github.izuloom.korda.release;

public enum Mode { ONCE, COUNT, DURATION, BOTH }
```

**Verdict · R09–R12.** PASS is the only promotable result. A verified failure overrides any incomplete observation. Missing facts otherwise yield INCOMPLETE.

```java
package io.github.izuloom.korda.release;

public enum Verdict { PASS, FAIL, INCOMPLETE }
```

**ScenarioKey · R01, R11.** Pair a stable scenario ID with one exact required target. Both use the REL-1.1 identifier syntax. Case differences are significant. Neither a blank value nor a wildcard is valid.

```java
package io.github.izuloom.korda.release;

public record ScenarioKey(String id, String target) {}
```

**Settings · R01–R06.** Caller constructs all fields. The initial tuple is COUNT, NORMAL, absent iterations and duration, 1 worker, absent rate, 0 ppm, PT30S, PT30M, seed 0, empty resources. Explicit counts override level. Apply REL-1.2 ranges and mode checks at construction. Durations have nanosecond precision. Reject zero effective counts, negative times and nonzero tolerance without a rate. Resources are distinct exclusive resource IDs.

```java
package io.github.izuloom.korda.release;

import java.time.Duration;
import java.util.Optional;
import java.util.OptionalInt;
import java.util.OptionalLong;
import java.util.Set;

public record Settings(
        Mode mode, Level level, OptionalLong iterations, Optional<Duration> duration,
        int parallelism, OptionalInt ratePerSecond, int tolerancePpm,
        Duration opTimeout, Duration deadline, long seed, Set<String> resources) {}
```

**Policy · R01, R02, R11, R12.** Supply the verified SHA-256 of the protected policy, a nonempty target-specific selection, exactly corresponding minimum settings, a nonempty set of producer IDs, positive maximum age and 1–256 workers. No relaxed defaults. The protected host verifies the original policy bytes before constructing this value. No parameter in a job may supply a replacement digest.

```java
package io.github.izuloom.korda.release;

import java.time.Duration;
import java.util.Map;
import java.util.Set;

public record Policy(
        String digest, Set<ScenarioKey> required, Map<ScenarioKey, Settings> floors,
        Set<String> requiredProducers, Duration maxAge, int maxWorkers) {}
```

**Resolved · R01, R02.** Record one resolved key, the normalized limits and exactly one origin per Settings field. Origin tokens are defaults, annotation, profile or override, suffixed with /level for a derived count, /once for forced one, or /absent for inapplicable settings. A suffix attaches to the source of the controlling value.

```java
package io.github.izuloom.korda.release;

import java.util.Map;

public record Resolved(ScenarioKey key, Settings effective, Map<String, String> origins) {}
```

**ReleasePlan · R01–R04, R11.** Constructor requires sorted, distinct nonempty scenarios and validated digests. resolve is a pure synchronous operation. Overlay exact field keys in argument order per required scenario. Missing map entries inherit. Reject unknown scenario keys, unsupported settings, malformed numbers, duplicates, weaker floors or an infeasible deadline before acquiring any permit. The protected caller passes an empty overrides map. Sort by id then target in unsigned UTF-8 order, compute the plan hash over scenarios and policyDigest as prescribed by REL-1.3.

```java
package io.github.izuloom.korda.release;

import java.util.List;
import java.util.Map;

public record ReleasePlan(List<Resolved> scenarios, String policyDigest, String planDigest) {
    public static ReleasePlan resolve(
            Policy policy, Settings defaults,
            Map<ScenarioKey, Map<String, String>> annotations,
            Map<ScenarioKey, Map<String, String>> profile,
            Map<ScenarioKey, Map<String, String>> overrides) { throw new UnsupportedOperationException(); }
}
```

**Operation · R03–R05.** Zero-based global logical index, deterministic signed seed, absolute UTC deadline and optional verified fixture reference. The deadline is the earlier of operation and run limits. No fixture reference for a fresh operation.

```java
package io.github.izuloom.korda.release;

import java.time.Instant;
import java.util.Optional;

public record Operation(long index, long seed, Instant deadline, Optional<String> fixtureRef) {}
```

**Check.run · R03–R06.** Supply a thread-safe synchronous callback. Return normally only after validating the operation. A thrown Exception or AssertionError records a failed operation with its index. Interrupts request cancellation and preserve the interrupt flag. Fatal VM errors must escape after best-effort evidence preservation.

```java
package io.github.izuloom.korda.release;

@FunctionalInterface
public interface Check {
    void run(Operation operation) throws Exception;
}
```

**Replay · R05.** Original nonnegative logical index, immutable fixture locator, raw SHA-256 and nonnegative launch delay relative to replay start. Resolve a locator as an authorized regular file under a fixed fixture root set by the host before starting an isolated worker. Use root-relative POSIX names and the same no-alias checks as the candidate manifest. Never resolve a URI or fetch a missing fixture.

```java
package io.github.izuloom.korda.release;

import java.time.Duration;

public record Replay(long index, String fixtureRef, String fixtureHash, Duration offset) {}
```

**ReleaseContext · R03–R06, R08–R10.** verifyEach schedules generated inputs once, replay schedules the supplied immutable timeline once after validating order, hashes and coverage. Exactly one of those two methods runs on the opening thread. Both block until drain or deadline and throw AssertionError on a recorded operation failure. observe appends an integral sample with stable metric and unit IDs. attachEvidence immediately snapshots one uniquely named, bounded regular file through the protected reader. Both accept concurrent callbacks. fail permanently records a sanitized discrepancy, stops admission and throws AssertionError. close is idempotent, seals and emits exactly one record, and throws AssertionError on a failed or unused context. Double submission or use after close raises IllegalStateException. File and sink failures surface as UncheckedIOException and prevent success.

```java
package io.github.izuloom.korda.release;

import java.nio.file.Path;
import java.util.List;

public interface ReleaseContext extends AutoCloseable {
    void verifyEach(Check check);
    void replay(List<Replay> inputs, Check check);
    void observe(String metric, long value, String unit);
    void attachEvidence(String name, Path file);
    void fail(String code, String detail);
    @Override void close();
}
```

**FileEntry · R07, R08.** A normalized, nonempty relative POSIX path, exact three-part group:artifact:version, classifier or empty string, nonnegative raw byte count and lowercase SHA-256. Reject absolute paths, empty, dot, parent and backslash components, substitutions, dynamic versions and snapshots.

```java
package io.github.izuloom.korda.release;

public record FileEntry(String path, String gav, String classifier, long size, String sha256) {}
```

**CandidateSet · R07, R08, R12.** Require full lowercase 40- or 64-hex commit ID, nonempty exact inventory sorted by path and content-bound digest. manifest performs blocking read-only verification on the caller worker. Compare every regular file and all claimed coordinates, reject missing or unexpected data and any invalid path or mismatched digest with IllegalArgumentException. Unreadable data and changing file identity throw UncheckedIOException. Own and close every opened handle. Return the canonical releaseId, commit and entries digest without including itself.

```java
package io.github.izuloom.korda.release;

import java.nio.file.Path;
import java.util.List;

public record CandidateSet(
        String releaseId, String commit, List<FileEntry> entries, String digest) {
    public static CandidateSet manifest(
            String releaseId, String commit, Path root, List<FileEntry> expected) { throw new UnsupportedOperationException(); }
}
```

**Identity · R11, R12.** Bind a protected nonempty tag, pipeline and job to a release, full source revision and the three exact hashes. Attempts begin at one. Do not drop an earlier attempt after a retry.

```java
package io.github.izuloom.korda.release;

public record Identity(
        String releaseId, String commit, String tag, String pipeline, String job, int attempt,
        String candidateDigest, String policyDigest, String planDigest) {}
```

**Bucket · R02, R04.** Zero-based second, due starts, actual starts, successful completions, late starts and maximum absolute scheduling jitter in nanoseconds. All fields are nonnegative. late cannot exceed started. Completion spillover can increase completed above started.

```java
package io.github.izuloom.korda.release;

public record Bucket(
        int second, long due, long started, long completed, long late, long maxJitterNanos) {}
```

**Counts · R02–R06.** All counters nonnegative, checked sums satisfy REL-1.2 at seal time. Buckets form a contiguous timeline beginning at zero for rate-limited runs. Empty for unpaced runs. Replay, warmup and retry observations cannot replace primary successes. activeNanos excludes setup and warmup.

```java
package io.github.izuloom.korda.release;

import java.util.List;

public record Counts(
        long scheduled, long started, long succeeded, long failed, long cancelled,
        long skipped, long retried, long warmup, long activeNanos, List<Bucket> buckets) {}
```

**Finding · R05, R09–R12.** Stable discrepancy code, sanitized expected and actual facts, optional nonnegative operation index. Use absent index for matrix or infrastructure errors. No arbitrary exception text.

```java
package io.github.izuloom.korda.release;

import java.util.OptionalLong;

public record Finding(String code, String expected, String actual, OptionalLong index) {}
```

**Evidence · R05, R09–R12.** One terminal observation per producer and key, with exact version, actual UTC interval, signed integer exit and raw and environment digests. Preserve contradictory external observations for gate rejection. cleanupRef is the opaque correlation ID in the trusted receipt store. Require a matching proof before evaluating as complete. Bound findings to the first 100 in stable capture order.

```java
package io.github.izuloom.korda.release;

import java.time.Instant;
import java.util.List;

public record Evidence(
        Identity identity, ScenarioKey key, String producer, String toolVersion,
        Instant start, Instant end, int exit, Verdict verdict, Counts counts,
        String rawSha256, String environmentDigest, String cleanupRef,
        List<Finding> findings) {}
```

**ArtifactVerifier.verify · R07, R08, R11.** Trusted external consumer adapter. On the caller worker, verify exactly one key and immutable artifact identity. Record negative check results as evidence. Throw IOException if verification cannot obtain trustworthy observations. Do not publish or mutate the candidate.

```java
package io.github.izuloom.korda.release;

import java.io.IOException;

@FunctionalInterface
public interface ArtifactVerifier {
    Evidence verify(CandidateSet set, Identity id, ScenarioKey key) throws IOException;
}
```

**EvidenceReader.read · R09–R12.** Host binds one trusted producer implementation and immutable process facts. Read the named regular file once, bound allocations, verify version, expected identity and raw digest, then close handles. v1 format tokens are junit-xml/1, jmh-json/1 and korda-release/1. Unknown, corrupt or incomplete input raises IOException. Return evidence for a negative oracle. Caller records missing observations as incomplete.

```java
package io.github.izuloom.korda.release;

import java.io.IOException;
import java.math.BigDecimal;
import java.nio.file.Path;
import java.util.Map;
import java.util.Set;

@FunctionalInterface
public interface EvidenceReader {
    static EvidenceReader junitXml(ReportFacts facts, Set<String> leafIds) { throw new UnsupportedOperationException(); }
    static EvidenceReader jmh(ReportFacts facts, String benchmark, Map<String,String> params,
            String mode, String unit, BigDecimal threshold, Direction direction) { throw new UnsupportedOperationException(); }
    static EvidenceReader korda(ReportFacts facts) { throw new UnsupportedOperationException(); }
    Evidence read(Path file, Identity expected, String producer, String schema) throws IOException;
}
```

**EvidenceSink.accept · R05, R10–R12.** The caller retains a concurrency-safe sink. Persist one immutable record before returning, deduplicate identical redelivery and reject conflicting duplicates with IOException. Never send credentials or raw fixtures.

```java
package io.github.izuloom.korda.release;

import java.io.IOException;

@FunctionalInterface
public interface EvidenceSink {
    void accept(Evidence item) throws IOException;
}
```

**ScenarioRunner · R02–R06, R10.** create validates identity, policy and normalized plan and creates the owned bounded scheduler. open may be called concurrently for different selected keys. Reject unknown keys with IllegalArgumentException, duplicate opening or sealed state with IllegalStateException. The created context belongs to its opening thread. close may be called repeatedly, stops new work, closes remaining contexts and releases executors, preserving the first failure and suppressing subsequent ones. Missing required keys remain visible even on shutdown.

```java
package io.github.izuloom.korda.release;

public interface ScenarioRunner extends AutoCloseable {
    static ScenarioRunner create(
            Policy policy, ReleasePlan plan, Identity id, WorkerInput input, EvidenceSink sink) { throw new UnsupportedOperationException(); }
    ReleaseContext open(ScenarioKey key);
    @Override void close();
}
```

**Decision · R09–R12.** Immutable adjudication, deterministic findings and SHA-256 of the canonical ordered evidence array. Sort records by scenario id, target, producer, job and numeric attempt, breaking ties by canonical bytes. A PASS alone does not authorize upload.

```java
package io.github.izuloom.korda.release;

import java.util.List;

public record Decision(Verdict verdict, List<Finding> findings, String evidenceDigest) {}
```

**ReleaseGate.evaluate · R07–R12.** Stateless, deterministic, no clock or network reads. Validate nonempty trusted roster and all hashes, require every expected job identity represented, then compare required key and producer coverage, freshness at now, counts, terminal observations and prior attempts. The host has already verified and resolved cleanup references. Missing receipts are represented by withheld rows or INCOMPLETE, failed receipts by FAIL. Emit all discrepancies with failure precedence. Return INCOMPLETE for an empty observation set. Never treat unknown jobs as authorized.

```java
package io.github.izuloom.korda.release;

import java.time.Instant;
import java.util.List;
import java.util.Set;

public final class ReleaseGate {
    private ReleaseGate() { throw new UnsupportedOperationException(); }
    public static Decision evaluate(
            Policy policy, ReleasePlan plan, CandidateSet set, Set<Identity> expected,
            List<Evidence> evidence, Instant now) { throw new UnsupportedOperationException(); }
}
```

**ReportWriter · R09, R10, R12.** standard supplies a stateless writer. writeJson emits the v1 canonical report, writeJUnitXml emits escaped cases and explicit gate failure on any blocked result, writeSummary writes UTF-8 diagnostics with replay selectors. Each method synchronously verifies the evidence digest, writes a new private temporary file and atomically promotes to a fresh output path. Reject existing paths or unavailable atomic promotion with IOException. Remove only owned temporary output after failure. Concurrent writes require distinct files.

```java
package io.github.izuloom.korda.release;

import java.io.IOException;
import java.nio.file.Path;
import java.util.List;

public interface ReportWriter {
    static ReportWriter standard() { throw new UnsupportedOperationException(); }
    void writeJson(Path output, Decision result, List<Evidence> records) throws IOException;
    void writeJUnitXml(Path output, Decision result, List<Evidence> records) throws IOException;
    void writeSummary(Path output, Decision result, List<Evidence> records) throws IOException;
}
```

**Boundary examples for R07 and R10.** Encode every Duration with its normalized java.time.Duration.toString() value, UTC instants with Instant.toString(), optional absence by omitted field, integral values with canonical decimal digits. Sort the floors map as an array of objects with fields key and value in that order, since ScenarioKey is a structured key. Render required as an array ordered by id and target. Use the configured protected policy hash in every plan. An EvidenceSink accepts records from the scenario worker before the protected verifier resolves cleanup. For callbacks, capture the environment fingerprint at runner creation and assign cleanupRef as SHA-256 of the canonical two-element array of Identity and ScenarioKey. Host supervision must join this reference to actual cleanup. A passing in-process callback alone is insufficient.

### Host inputs for a real worker and report readers

**WorkerInput · R34–R35.** Supply the absolute immutable fixture directory and a distinct, private, empty output directory for this runner. The runner validates both roots and their ownership before admission. Never derive either from the process working directory. The protected controller supplies a verified lowercase SHA-256 environmentDigest and the exact runner toolVersion (1–128 printable ASCII characters, excluding spaces). An absent or invalid profile blocks creation. Input construction validates shape only. The host retains the directory trees. The runner owns every handle it opens. No path enters the portable Evidence.

```java
package io.github.izuloom.korda.release;

import java.nio.file.Path;

public record WorkerInput(Path fixtureRoot, Path outputRoot, String environmentDigest, String toolVersion) {}
```

**ReportFacts · R36.** Required protected process facts bound to one external assignment. Use immutable, independently measured bytes, an exact ScenarioKey and authenticated exit, start, end, cleanup correlation, version and expected digest. rawSha256 is the digest of the *input file*, distinct from any raw trace hash embedded in an Evidence document. Reject blank identity fields, invalid shapes, digest syntax and reversed times at construction. An absent terminal observation cannot be fabricated to produce these inputs.

```java
package io.github.izuloom.korda.release;

import java.time.Instant;

public record ReportFacts(ScenarioKey key, String toolVersion, Instant start, Instant end, int exit,
        String rawSha256, String environmentDigest, String cleanupRef) {}
```

**Direction · R36.** LOWER means score at most threshold. HIGHER means score at least threshold. Use decimal comparison including equality.

```java
package io.github.izuloom.korda.release;

public enum Direction { LOWER, HIGHER }
```

**EvidenceReader factories · R36.** The immutable, thread-safe readers are part of the core. The host may still supply its own functional adapter. Copy the nonempty XML leaf set or complete JMH parameter map at construction and validate the control inputs. No file access until read. For each factory permit exactly its schema, junit-xml/1, jmh-json/1 or korda-release/1, respectively. Follow the exact leaf syntax, ONCE count projection, outer identity comparison and reason precedence in the [rehearsal contract](../libraries/release.md#rehearsal-decisions). A transport redelivery is deduplicated by the trusted host before evaluation. Fail closed on unreadable or malformed files. A cleanup reference is not proof of completion.
