# documents-api · Extraction and citation signatures

DOC-01 · Public declarations · Java 25 · JDK only · native required. These are type-checking signatures. Throwing bodies have no runtime semantics. Each declaration owns its same-named Java source file. No overloads, implicit parsers, builder, nested public declarations or mutable public fields. The named tests are the mandatory coverage for the matching members on both consumer runtimes.

## Contract for every declaration

Every record exposes its public canonical constructor and one accessor per component in declaration order. Javadoc on each constructor and accessor must state the field constraints below, scalar or byte units and ownership. Constructors reject null arguments and elements with `NullPointerException` and malformed shapes with `IllegalArgumentException` before I/O. Accessors expose immutable values, snapshotting collections on construction. `equals` and `hashCode` use ordinary record value semantics. Override `toString` with the simple type name alone. Enums expose the listed constants, `values()` and `valueOf(String)`. Persist stable names only, never ordinals. No automatic fallback for unknown names. DOC-01A/D and DOC-A3 check constructors, all accessor values, round-trip equality and rejection. Mutate the original list, try to mutate the result, compare independently constructed instances, enumerate every constant by name and search diagnostics for synthetic sensitive markers.

## Source identity and positions

```java
package io.github.izuloom.korda.documents;

public record Source(String domain, String id, long revision) {
    public Source { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.documents;

public record DocumentVersion(Source source, String rawHash, String mediaType,
                              String parser, String profileHash, String textHash) {
    public DocumentVersion { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.documents;

public record Block(int page, int index, String text) {
    public Block { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.documents;

import java.util.List;

public record Snapshot(DocumentVersion version, List<Block> blocks) {
    public Snapshot { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.documents;

public record Locator(DocumentVersion version, int page, int block, int start, int end,
                      String quote, String prefix, String suffix) {
    public Locator { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.documents;

public record Chunk(String id, Locator locator) {
    public Chunk { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.documents;

public enum Status { EXACT, CHANGED, AMBIGUOUS, MISSING, FORBIDDEN }
```

```java
package io.github.izuloom.korda.documents;

import java.util.Optional;

public record Resolution(Status status, Optional<Locator> candidate) {
    public Resolution { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.documents;

public interface Access {
    public boolean permits(Source source);
}
```

```java
package io.github.izuloom.korda.documents;

import java.util.List;

public final class Positions {
    private Positions() { throw new UnsupportedOperationException(); }
    public static Locator select(Snapshot snapshot, int page, int block,
                                 int start, int end) { throw new UnsupportedOperationException(); }
    public static Resolution resolve(Access access, Locator saved, Snapshot target) { throw new UnsupportedOperationException(); }
    public static List<Chunk> split(Snapshot snapshot, int size, int overlap) { throw new UnsupportedOperationException(); }
}
```

| Member family | Required semantics and Javadoc | Mandatory tests |
| --- | --- | --- |
| Source, DocumentVersion | Domain, ID and parser satisfy `[A-Za-z0-9_-]{1,96}`. Positive host revision. Hashes are exactly 64 lowercase hex digits. Media type is text/plain, text/html or application/pdf. v1 pairs these with text-1, jsoup-1_24_1 or pdfbox-3_0_8, respectively. Validate the DOC-01 profile hash from that pair. Preserve separate raw, configuration and extracted-text identities. | DOC-01A/B, DOC-A3 |
| Block, Snapshot | Page 1–512, index 0, LF-normalized text. Reject NUL, CR and unpaired surrogates. Require 1–512 blocks numbered from 1 in list order, 1 for non-PDF. Empty text is valid. Total at most 4,194,304 scalars. Recompute and compare textHash. | DOC-01A/D/E, DOC-P2 |
| Locator, Chunk | Same page and block rules. `0 ≤ start < end ≤ 4194304` in Unicode scalars, length 1–4096, quote length exactly end minus start. Adjacent prefix and suffix each at most 32 scalars. Prefix cannot exceed start. Validate normalized text. Chunk ID must equal the DOC-01 framed digest. A stored locator still requires resolution. | DOC-01A/C/D, DOC-A3 |
| Status, Resolution | A present candidate is mandatory exactly for EXACT and CHANGED. CHANGED requires explicit host confirmation. FORBIDDEN, AMBIGUOUS and MISSING expose no candidate, hit count or context. | DOC-01B/C |
| Access.permits | Trusted synchronous host callback for both revisions. Treat false or a thrown runtime exception as denial. Recheck before disclosure. No network call inside pure helpers. | DOC-01B/F |
| Positions.select | Return a locator only for a valid half-open range within this block. Capture the full adjacent 32-scalar contexts or as many as exist. Bad coordinates throw IllegalArgumentException. | DOC-01A/D, DOC-A3 |
| Positions.resolve | Check authorization before reading text. Reject same-revision raw-hash changes by DocumentException(CONFLICT). Equal versions require exact fields. Changed versions use linear literal matching with overlapping hits and both contexts for disambiguation. Never edit input. | DOC-01B/C/F, DOC-A3 |
| Positions.split | Use size 1–4096 and overlap 0 through size minus one, no implicit values. Return immutable chunks in page and offset order. No cross-page chunks. Reject aggregate overflow with DocumentException(LIMIT) before allocating. | DOC-01A/D/E, DOC-A3 |

## Requests, execution and failures

```java
package io.github.izuloom.korda.documents;

import java.time.Duration;

public record Limits(int bytes, int scalars, int pages, Duration timeout) {
    public Limits { throw new UnsupportedOperationException(); }
    public static Limits defaults() { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.documents;

public record Request(Source source, String expectedHash, String mediaType, Limits limits) {
    public Request { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.documents;

import java.io.IOException;
import java.io.InputStream;

public interface Input {
    public InputStream open() throws IOException;
}
```

```java
package io.github.izuloom.korda.documents;

public interface Control {
    public boolean cancelled();
    public boolean permits(Source source);
}
```

```java
package io.github.izuloom.korda.documents;

import java.util.concurrent.CompletionStage;

public interface Detector {
    public CompletionStage<String> detect(Request request, Input input, Control control);
}
```

```java
package io.github.izuloom.korda.documents;

import java.util.concurrent.CompletionStage;

public interface DocumentParser extends Detector {
    public CompletionStage<Snapshot> parse(Request request, Input input, Control control);
}
```

```java
package io.github.izuloom.korda.documents;

import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;

public final class TextParser implements DocumentParser {
    public TextParser(Executor executor) { throw new UnsupportedOperationException(); }
    @Override public CompletionStage<String> detect(Request request, Input input,
                                                     Control control) { throw new UnsupportedOperationException(); }
    @Override public CompletionStage<Snapshot> parse(Request request, Input input,
                                                      Control control) { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.documents;

public enum Failure {
    FORBIDDEN, CANCELLED, DEADLINE, LIMIT, DIGEST_MISMATCH, CONFLICT,
    WRONG_FORMAT, UNSUPPORTED, ENCRYPTED, MALFORMED, UNAVAILABLE, IO, CLEANUP
}
```

```java
package io.github.izuloom.korda.documents;

public final class DocumentException extends RuntimeException {
    public DocumentException(Failure code) { throw new UnsupportedOperationException(); }
    public Failure code() { throw new UnsupportedOperationException(); }
}
```

| Member family | Required semantics and Javadoc | Mandatory tests |
| --- | --- | --- |
| Limits and defaults | Positive bytes, scalars, pages and Duration up to exactly 16,777,216, 4,194,304, 512 and 30 seconds. defaults returns that exact tuple. Reject zero, negative and one-unit excess in each field. | DOC-01A/E/F |
| Request | Require one Source, a lowercase 64-hex expected raw digest, one of the three supported MIME essences, and explicit Limits. No trust or authority inferred from an expected digest. | DOC-01A/E |
| Input.open | Replayable supplier. Return one new owned non-null stream from byte zero per authorized operation. Open and read IOException map to IO. Close exactly once. Close failure by itself maps to CLEANUP. First failure wins. | DOC-01E/F |
| Control.cancelled and Control.permits | Thread-safe synchronous nonblocking callbacks. Deny on failed policy evaluation. At the same observation prioritize denial over cancellation over deadline. Cancellation is explicit. Abandoning the returned stage grants no additional work. | DOC-01F |
| Detector.detect, TextParser.detect | Read and verify raw bytes. Return text/plain for valid inert UTF-8 under the text profile, otherwise application/octet-stream including invalid text, PDF or HTML signatures. Detection alone never authorizes parse. | DOC-01A/D/E/F |
| DocumentParser.parse, TextParser.parse | Independent verified read. Reject an unsupported requested type with UNSUPPORTED and a conflicting format with WRONG_FORMAT. Malformed UTF-8 or NUL yields MALFORMED. Strip at most one leading BOM, normalize CRLF and CR, publish a single page only after the final policy check. | DOC-01A/D/E/F |
| TextParser constructor and inherited operations | Thread-safe. Retain the borrowed bounded executor. Dispatch exactly once per operation. Rejection yields UNAVAILABLE. No shutdown or global state. No blocking I/O on the caller thread. | DOC-01F, DOC-A3 |
| DocumentException constructor and code, Failure | Accept one non-null enum, expose only the stable name as message and exact code without raw cause. Synchronous helper errors throw the typed exception directly. An asynchronous operational failure completes its stage exceptionally with that exception. Test every code for exact round-trip including IO, WRONG_FORMAT, UNSUPPORTED and ENCRYPTED. | DOC-01B/D/E/F, DOC-H2, DOC-P3, DOC-T2 |

The worker deadline starts at call entry before dispatch. Poll before opening, per 8192 bytes or output scalars, each page and before publication. Enforce byte cap with one-byte excess detection before hashing success. Input transport, executor and caller controls must be supplied by trusted hosts. Use the DOC-01 supervisor boundary for arbitrary input. No parser supports an unconfined arbitrary-input mode.
