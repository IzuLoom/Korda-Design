# DOC-01 · Bounded extraction and durable source positions

Revision 3 · candidate · optional · public Java contracts and headless adapters. A plain Java import process and an independent search consumer need the same stable citation after re-indexing. That shared behavior is the reason to package this family. Activate a format adapter only for a named consumer that actually needs that format. A host needing a single vendor's native parsing API can use it directly. No rendering, editing, file picker, account, storage engine, network client, OCR, raw HTML export or model dependency belongs here.

## documents-api

Package `io.github.izuloom.korda.documents`. JDK only. The following are public declarations in signature notation. Data tuples are public records with canonical constructors and exact component accessors. All values are required, except explicit optional values. Copy collections on ingress and return immutable views. Reject nulls synchronously with `NullPointerException`, invalid value constructions with `IllegalArgumentException`. Identifiers match `[A-Za-z0-9_-]{1,96}`. Hashes are lowercase hexadecimal SHA-256 of the exact bytes noted. No ID confers authority.

```java
record Source(String domain, String id, long revision)
record DocumentVersion(Source source, String rawHash, String mediaType,
                       String parser, String profileHash, String textHash)
record Block(int page, int index, String text)
record Snapshot(DocumentVersion version, List<Block> blocks)
record Locator(DocumentVersion version, int page, int block, int start, int end,
               String quote, String prefix, String suffix)
record Chunk(String id, Locator locator)
enum Status { EXACT, CHANGED, AMBIGUOUS, MISSING, FORBIDDEN }
record Resolution(Status status, Optional<Locator> candidate)
interface Access { boolean permits(Source source); }
final class Positions {
    static Locator select(Snapshot snapshot, int page, int block, int start, int end)
    static Resolution resolve(Access access, Locator saved, Snapshot target)
    static List<Chunk> split(Snapshot snapshot, int size, int overlap)
}
```

`Positions` is a non-instantiable utility with public static methods. Sources have a positive, host-assigned revision immutable for a given domain/id and byte sequence. Reusing a revision with a new raw hash, or changing textHash under the same revision and profileHash, is a conflict. Media type is a supported lowercase MIME essence without parameters. Parser is an ASCII identifier with a version, for example `pdfbox-3_0_8`. Use profile `doc-v1` with `profileHash = H("doc-v1", parser, mediaType, "lf-v1", settingsHash)`. The adapter fixes settingsHash as SHA-256 of UTF-8 `text-v1`, `html-v1` or `pdf-v1` respectively. Output-affecting changes require a new settings token. Budget changes never truncate successful output.

**Canonical framing.** `H` hashes concatenated fields. Encode each string in strict UTF-8 and prepend its byte count as four unsigned big-endian bytes. Encode integers as unsigned decimal strings with no leading zeros except `0`. Hash typed records by expanding components in declaration order recursively. Encode lists by field count of elements followed by the expanded elements. `textHash = H("blocks-v1", blocks)`. `rawHash` uses unframed input bytes including any BOM. `Chunk.id = H("chunk-v1", version, page, block, start, end, quote)`. Validate a snapshot's textHash and a chunk's ID on construction. Equal page and offset across parser revisions can have different identity. Persist these components with schema number 1. On decode enforce sizes, reject duplicate keys, invalid scalars, unknown required fields, enum values or schema version before interpreting a position. Never persist Java serialization. Unknown optional fields may be ignored.

**Coordinates.** One block per logical page in v1, with consecutive one-based pages and index 0. Plain text and HTML have page 1. Empty pages retain an empty block. No inferred bounding boxes. Normalize CRLF and CR to LF, preserve all other decoded scalars including combining marks. Reject unpaired surrogates and U+0000. Offsets count Unicode scalar values in that block, start inclusive and end exclusive. Use `String.offsetByCodePoints` from a known boundary or build a single scalar-to-UTF-16 index per block. A selection contains 1–4096 scalars. `select` copies the exact substring and up to 32 adjacent scalars each side. Invalid coordinates and invalid quote length are argument errors. No flattening across pages. Persist multi-page selections as a host-owned ordered list. Reference [W3C selectors](https://www.w3.org/TR/annotation-model/#selectors) for the combination of quote, context and position. v1 does not claim JSON-LD interoperability.

**Resolution order.** The host must authorize before fetching either input. At use, check both source revisions and matching domain/id before examining text. Denial, policy exception or unrelated source returns FORBIDDEN with no candidate. Same revision with conflicting raw hashes or with the same profileHash but conflicting textHash fails as DocumentException(CONFLICT). For identical versions, compare `select` to all saved fields at the stored coordinates. Return EXACT with the validated locator or MISSING on invalid position or mismatch. For a changed version, scan every block for the literal quote, counting overlapping matches. Use a linear-time scalar matcher and constant-size context checks. A unique literal match is CHANGED even if context differs. Among multiple matches accept only a single match with both saved context strings immediately adjacent. Empty context is a wildcard. Any unresolved multiplicity is AMBIGUOUS. Zero matches is MISSING. Only EXACT and CHANGED carry a candidate. Recheck access before return. CHANGED requires separate host confirmation before replacing a citation. Resolution never mutates a saved location. No fuzzy guess, cross-source relocation or automatic permission inheritance.

**Chunking.** `size` 1–4096, `overlap` 0 to size minus one. For each nonempty block in order, take `[start,min(start+size,n))`, call `select`, emit the chunk and stop at n, else advance to end minus overlap. Empty blocks emit none. Compute count and total quoted scalars before allocating. Reject more than 65,536 chunks or 8,388,608 quoted scalars with LIMIT. Pre-index offsets once. Indexers may deduplicate by ID within the authorized domain.

### Parsing boundary

```java
record Limits(int bytes, int scalars, int pages, Duration timeout)
record Request(Source source, String expectedHash, String mediaType, Limits limits)
interface Input { InputStream open() throws IOException; }
interface Control { boolean cancelled(); boolean permits(Source source); }
interface Detector {
    CompletionStage<String> detect(Request request, Input input, Control control);
}
interface DocumentParser extends Detector {
    CompletionStage<Snapshot> parse(Request request, Input input, Control control);
}
final class TextParser implements DocumentParser { public TextParser(Executor executor); }
enum Failure { FORBIDDEN, CANCELLED, DEADLINE, LIMIT, DIGEST_MISMATCH, CONFLICT,
               WRONG_FORMAT, UNSUPPORTED, ENCRYPTED, MALFORMED, UNAVAILABLE, IO, CLEANUP }
final class DocumentException extends RuntimeException {
    public DocumentException(Failure code);
    public Failure code();
}
```

The API supplies `Limits.defaults()`, public static, equal to the hard v1 ceilings of 16,777,216 bytes, 4,194,304 decoded output scalars, 512 pages and 30 seconds. Require positive values within those ceilings. A request declares a single allowed media type and expected immutable bytes. An external caller may not label its own data trusted. `detect` returns a recognized MIME essence or `application/octet-stream` for an unknown format. It does not modify the request. `parse` repeats recognition against its own verified bytes and fails WRONG_FORMAT for a mismatch or UNSUPPORTED for an uninstalled type. `TextParser` uses parser ID `text-1` and handles `text/plain` alone, using strict UTF-8 with at most one leading BOM removed. Reject a PDF signature or leading HTML root/doctype as a type mismatch. Treat text as inert. A valid empty text input produces one empty block. Invalid encoding yields MALFORMED on parse and unknown on detect.

1. Accept concurrent calls. Snapshot an absolute monotonic deadline at invocation. Dispatch once on the borrowed executor. Rejection yields UNAVAILABLE. Validate the grant before invoking the source. A throwing policy denies. Each operation opens a fresh input once, incrementally hashes up to the byte limit and probes one extra byte for overflow. Close the stream exactly once, including on cancellation. Never reopen by filename or consume a URL. Reject overflow before digest mismatch. Only parse verified bytes held privately for that invocation.
2. Enforce control and deadline before opening, each 8192 bytes or emitted scalars, per page and before publishing. Cancellation uses `Control`, independent of future abandonment. No partial snapshot. First observed failure wins, with denial before cancellation before deadline at a common poll. The stage completes exceptionally with `DocumentException` for operational failures. Adapters pass the stable code only. Derive the message from its enum name. Invalid pure helper inputs throw synchronously. Close failure alone yields CLEANUP, otherwise preserve the original code and record cleanup failure independently. Hide raw exceptions, paths, quotes, metadata and byte hashes from public diagnostics.
3. Parsing is cooperative inside the library. A hostile stream or a library call can block beyond a deadline. Require a separate host-confined worker for arbitrary input including network files, archives and all externally supplied PDFs and HTML. No ambient network, credentials, child launch or writable paths except a quota-limited private scratch volume. Set worker limits to 512 MiB resident memory, 64 MiB scratch, one request per worker and the request deadline. The supervisor terminates on breach, verifies process-tree exit and removes scratch before admitting another job. Reject when any required enforcement is missing. Revalidate output shape, identity, grants and limits in the parent. A trusted in-memory fixture can run inline. The host may assemble public sandbox and execution packages externally. No Korda parser links them.
4. Borrowed executor and host grant remain open. Each invocation owns parser objects, buffers, streams and worker-local files. Avoid global provider discovery. Keep per-adapter counters by operation, format, status and duration only. No source content in `toString`, logs, traces or metrics. Override record diagnostics where needed. Consumer must separately authorize persistence, export, indexing, embedding and transfer.

**Consumer path.** Pin the version from the published POM. Create `new TextParser(pool)`, pass `new Request(source, hash, "text/plain", Limits.defaults())` plus a replayable input and grant to `parse`, then map completion to `Positions.split(snapshot, 1024, 128)`. Store the source revision and locators only after final authorization. Resolve a saved locator against a newly read snapshot before emitting the quote. Explicitly dispose the host pool after outstanding work settles.

## documents-html

Public `io.github.izuloom.korda.documents.html.HtmlParser(Executor executor)`, final class implementing DocumentParser. Only API dependency is the public documents-api GAV. Implementation dependency [org.jsoup:jsoup:1.24.1](https://github.com/jhy/jsoup/tree/5e3c2843106967cba8ac1b12e6f821518fb2f5d2), MIT. Parser ID `jsoup-1_24_1`. Detect `text/html` by matching an ASCII case-insensitive `<!doctype html` or `<html` after BOM removal and leading ASCII whitespace, followed by whitespace or `>`. Require strict UTF-8. Reject fragments with no such root. Parse with `Jsoup.parse(String)` and no fetches. Traverse the body iteratively in DOM order, rejecting depth over 128 or over 100,000 body nodes before filtering. After counting, emit an empty page when the body or its html ancestor carries hidden, even with value false. Otherwise remove `script,style,template,noscript,iframe,object,embed,svg,math,[hidden]` descendants. In the latter case emit `body.text()` as page 1, including jsoup's whitespace behavior, then apply LF normalization. No CSS evaluation or promise of matching rendered visibility. A node limit after DOM creation cannot bound parser allocation. Enforce worker limits during construction. Verify entity-table resources in the native consumer.

## documents-pdf

Public `io.github.izuloom.korda.documents.pdf.PdfParser(Executor executor)`, final class implementing DocumentParser. API dependency documents-api. Implementation dependency [org.apache.pdfbox:pdfbox:3.0.8](https://github.com/apache/pdfbox/tree/9286e47d89d6877005c9d2d0f2fd38793a62519a), Apache-2.0. Parser ID `pdfbox-3_0_8`. Detect `application/pdf` only with `%PDF-` at byte 0. Use `Loader.loadPDF(byte[])` within a close scope. Reject password requirements and any encrypted document with ENCRYPTED. Reject denied extraction with FORBIDDEN, broken structures with MALFORMED. Validate positive page count and page limit before extraction. Use one `PDFTextStripper` with sorting by position enabled, beads disabled, word separator space, line separator LF, and empty article, paragraph and page separators. Associate bounded writer segments using the one-based `getCurrentPageNo()` from page callbacks, preallocating empty page slots so blank pages are preserved. Include all text, even a trailing LF if the configured writer emits one. No OCR, rendering, annotation activation, embedded document expansion, external font downloads or URL resolution. A scanned page may be empty. Pin font resources and host font profile in qualification, reject unsupported resource combinations. Verify CMaps and font data in the headless native consumer. No view or toolkit initialization.

## documents-tika

Public `io.github.izuloom.korda.documents.tika.TikaDetector(Executor executor)`, final class implementing Detector alone. API dependency documents-api. Implementation dependency [org.apache.tika:tika-core:4.3.0](https://github.com/apache/tika/tree/e6f0a38c9345d0650ec4f75f98ec4518f6c70931), Apache-2.0. Use when dispatching among installed formats. Supply only the versioned `org/apache/tika/mime/tika-mimetypes.xml` resource stream to `MimeTypesFactory.create(InputStream)`. Check for duplicate resources and verify the audited resource checksum from the locked JAR during packaging. With a closed-after-use `TikaInputStream.get(byte[])` over verified input, call `MimeTypes.detect(stream, new Metadata(), new ParseContext())`. Do not import a filename, custom detector, external command, autoloaded parser pack or MIME hint. Return the lowercase base type from the allowlist text/plain, text/html, application/pdf, otherwise application/octet-stream. Unknown type stays unsupported until a new approved adapter exists. Independent format checks still apply. Missing detector resource yields UNAVAILABLE. No JSON/XML parser expansion on input beyond Tika's bounded classification work. Enforce worker containment for untrusted detection as well.

## Evidence and compatibility

Source audit on 2026-12-16 used the above release commits and matching Maven Central source archives. Reproduce by resolving each `group:artifact:version:sources`, computing SHA-256 and inspecting `Jsoup.parse`, `PDFTextStripper` page callbacks and `MimeTypes.detect`. Verified public entry points in source, including the Tika 4 three-argument call. The following source JAR digests identify that audit.

| Artifact | SHA-256 of source JAR |
| --- | --- |
| jsoup | `c3fb396a945371e62dd3749e18e8cf235532353d5c98ff67681914a36a61e92e` |
| pdfbox | `eaed642d27599c78229857e4ab571805979f828f5ec8c695e3135ca933766132` |
| tika-core | `ea3a7d4fdd8bacfb7a990f20070a244b8026265f5aef431e5e6d4f574ccfc7c9` |

These digests identify inspected sources only. Lock actual binary POMs and artifacts separately. No parser, sandbox, JVM consumer or native executable has been qualified. All four public packages require independent JVM and Native Image acceptance. Supply narrow resource and reflection metadata under the owning artifact. Missing native parity blocks that target. Version selector, framing, output or normalization changes require schema/compatibility review and reindexing from retained originals. Old references remain tied to their original versions until explicitly reconciled. Acceptance includes scalar fixtures, collisions, grant loss, overlapping anchors, denial before input, worker resource exhaustion, network isolation and crash cleanup.

## Implementation decisions

This section fixes the v1 algorithms and failure precedence for the published declarations. The implementation builds four separate JARs. No new public surface or storage API is implied. Internal helpers below belong to their respective packages. Code blocks are algorithm specifications.

### 1. Entry, input ownership and the one-result boundary

All parsers and the detector follow one observable state machine per invocation. One owner controls `NEW → QUEUED → READING → VERIFIED → CLASSIFYING → EXTRACTING → VALIDATED → RELEASED`. Detect skips EXTRACTING. A rejection or failure before RELEASED disposes owned resources and completes exactly once with a stable error. A successful completion is the only value-bearing transition. A cancelled downstream observer must never trigger a second call.

```text
admit(request, input, control, operation):
    reject nulls on caller thread
    start = monotonicNanos()
    timeout = request.limits.timeout.toNanos()
    enqueue one runnable on the borrowed bounded executor
    if rejected: finish failure UNAVAILABLE
    in worker:
        poll() before open
        acquire input once
        while bytesRead < cap:
            poll()
            read at most min(8192, cap - bytesRead) bytes
            EOF -> break
            no progress for a positive read -> IO
            append only the bytes read and update SHA-256 once
        if bytesRead == cap: poll(), one byte probe, any byte -> LIMIT
        verify expected raw SHA-256 or DIGEST_MISMATCH
        close input, stop on failure
        poll(), classify privately, extract if requested
        validate bounds, canonical profile, text digest and block order
        release all remaining owned resources
        poll(), release result to caller
```

`poll` invokes permits, then cancelled, then compares elapsed monotonic nanoseconds with the saved timeout using subtraction. Denial or throwing policy yields FORBIDDEN, cancellation or failure to determine cancellation yields CANCELLED, elapsed ≥ timeout yields DEADLINE. Perform the same poll per page and every 8192 output scalars. If multiple conditions are seen at different points, the first recorded cause wins. Null or failing stream, failed source open/read, or broken zero-progress read yields IO. A close failure after success yields CLEANUP. A close failure after a primary error increments a separate bounded counter and preserves the primary code. Do not suppress a payload-bearing exception onto the outward exception. Malformed construction is synchronous. A parse request naming a valid essence other than this parser’s type fails UNSUPPORTED after the entry authorization poll and before opening, whether or not a different parser is installed. Detect may classify a type other than the request hint. For a supported parser with conflicting magic use WRONG_FORMAT. Every new parse independently repeats input and grant verification after detection.

### 2. Byte, scalar and block domains

Input identity is SHA-256 over raw bytes before BOM or newline handling. Decode strict UTF-8 with [CharsetDecoder](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/charset/CharsetDecoder.html), REPORT for malformed and unmappable data. Bytes are already bounded and verified. Feed successive windows with at most three unconsumed bytes carried forward, signal final input once, drain until underflow then flush. Preserve a pending high surrogate over char buffer boundaries. Reject an unmatched surrogate, NUL, illegal sequence, truncated multibyte sequence or UTF-8 encoded surrogate. A text/HTML detection encountering invalid encoding returns application/octet-stream. A parse of such bytes yields MALFORMED.

Remove only the first leading U+FEFF in UTF-8 source text. Keep later U+FEFF. Normalize line endings **on emitted text**. For PDF this includes writer boundaries. On CR remember pendingCR. At the next scalar, emit one LF if pendingCR, suppress the incoming scalar only when it is LF, clear pendingCR, then process any remaining scalar. Flush pendingCR at block end. A new block never inherits it. Account for the scalar limit while emitting, before builder growth. Do not trim, case-fold or apply [Unicode normalization](https://www.unicode.org/reports/tr15/) to stored text. jsoup has its own text extraction rules before this step. An empty block is a position-preserving value.

For each selected block build a temporary `int[n+1]` mapping scalar boundaries to UTF-16 offsets. Walk code points with [Character.charCount](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Character.html) after surrogate validation. The first entry is zero and the sentinel is the string length. Slice `substring(offset[start], offset[end])`. Prefix begins at `max(0,start−32)` and suffix ends at `min(n,end+32)`. UTF-8 bytes, UTF-16 units and PDF glyph indices never become authoritative positions. For `A😀中` followed by LF and B, the scalar boundaries are 0…5, UTF-16 boundaries are [0,1,3,4,5,6] and UTF-8 boundaries after normalization are [0,1,5,8,9,10]. A selection [1,3) yields the same two scalars across both runtimes. Build the map once per block in a split and release it before the next block. Public select can construct one on demand.

### 3. Hash frames and persistence

A frame is four bytes of unsigned big-endian length followed by that many UTF-8 bytes. Even integers, list counts and the schema number are framed canonical decimal strings. Reject leading zeroes except the single digit 0, signs, whitespace and replacement decoding. Accumulate byte totals in checked signed longs, compare to remaining input before narrowing. Feed the digest incrementally. Do not allocate a single concatenated string as a substitute for the frames.

| Value | Ordered fields after record expansion |
| --- | --- |
| Version | domain, source ID, revision, rawHash, mediaType, parser, profileHash, textHash |
| Snapshot persistence | schema 1, expanded version, block count, then for each page its number, index and text |
| Locator persistence | schema 1, expanded version, page, block, start, end, quote, prefix, suffix |
| Chunk persistence | schema 1, chunk ID, expanded locator **without another schema field** |
| Chunk identity | chunk-v1, expanded version, page, block, start, end, quote. Context remains independently verified on resolution. |

A positional v1 frame has exactly the expected fields and no extensions or trailing bytes. The rule allowing extra optional fields applies only to a separately versioned named host envelope. Use a maximum 17 MiB snapshot frame and 64 KiB locator or chunk frame. Check the declared count before allocating. Verify the normalized block hash and profile before accepting a snapshot. A stored hash authenticates no actor. Resolve a locator against authorized text before publishing it. For the DOC-01A block list the **entire** text-hash input is the following 42-byte hex vector.

```text
00000009626c6f636b732d76310000000131000000013100000001300000000a41f09f9880e4b8ad0a42
```

A host that persists snapshots uses a source-revision row unique on (domain, source, revision) with rawHash, a version row unique on (domain, source, revision, profileHash) with textHash, schema, immutable object reference and byte length, and a head row unique on (domain, source) with current revision, profile and CAS generation. Multiple views of identical raw bytes may have different parser profiles. Different raw hashes under one revision or different text hashes under one fixed profile and revision are CONFLICT. These are host obligations and an external fixture schema, with no database dependency in any parser.

### 4. Citation repair and chunk splitting

Use the [prefix-function string matcher](https://doi.org/10.1137/0206024) on scalar arrays. Build failure links once per saved quote. Never concatenate pages. Bound retained candidates to one literal position and one contextual position, saturating both counts at 2.

```text
failure[0] = 0
for i from 1 to m−1:
    j = failure[i−1]
    while j > 0 and pattern[i] != pattern[j]: j = failure[j−1]
    if pattern[i] == pattern[j]: j += 1
    failure[i] = j
for block in page order:
    matched = 0
    for each scalar x at i:
        while matched > 0 and x != pattern[matched]: matched = failure[matched−1]
        if x == pattern[matched]: matched += 1
        if matched == m:
            observe literal at [i+1−m, i+1)
            test suffix of preceding text and prefix of following text against contexts
            remember contextual position only for a two-sided match
            matched = failure[m−1]
```

Do not allocate a locator for every match. Compare at most 64 context scalars for each completed match. Empty context matches without requiring a page boundary. At end, if there is exactly one literal, select it. Otherwise use exactly one contextual match, else AMBIGUOUS for multiplicity or MISSING for zero. Reconstruct the candidate via select to obtain **new** contexts. Changed-target positives always return CHANGED. For the identical version, check only the saved position and every locator field. A mismatch returns MISSING. Apply Access before inspection and again before returning any candidate or status, including the conflict path. Access rejection forbids disclosing whether a conflict exists.

For splitting use checked long arithmetic. Set `step = size − overlap`. For a nonempty block of length n the number of chunks is `c = 1 + (max(0,n−size)+step−1) div step` and total quoted length is `n+(c−1)×overlap`. Empty blocks contribute zero. Preflight the sum over **all** blocks before construction. Emit exactly c ranges at `j×step` through `min(n,j×step+size)` for 0 ≤ j < c. Contexts and offsets stay scalar-based. Enforcing limits on the number of chunks alone misses excessive total quotation. A block of 4,194,304 scalars with size 4096 and overlap 2049 produces 2048 chunks and 8,388,607 quoted scalars. Overlap 2050 yields 2049 chunks and 8,392,704 quoted scalars, above the limit.

### 5. Format adapters

| Boundary | Fixed implementation and incompatible cases |
| --- | --- |
| TextParser | Match PDF magic only at raw byte zero. Detect HTML markers after optional UTF-8 BOM and leading ASCII whitespace. For a supported request, positive conflicting magic precedes decoding as plain text. Valid empty text is one empty block. |
| HtmlParser | Require the opening marker defined above. Call [Jsoup.parse(String)](https://github.com/jhy/jsoup/blob/5e3c2843106967cba8ac1b12e6f821518fb2f5d2/src/main/java/org/jsoup/Jsoup.java). Traverse body in pre-order using (node, next child) stack frames. Body counts as node one at depth one. Count all element, text, comment and data nodes before removing anything. Short-circuit a hidden root or ancestor only after quotas. Otherwise remove the specified descendants with one fixed selector, call body.text(), then apply scalar validation. No user selector or base URI. |
| PdfParser | Call [Loader.loadPDF](https://github.com/apache/pdfbox/blob/9286e47d89d6877005c9d2d0f2fd38793a62519a/pdfbox/src/main/java/org/apache/pdfbox/Loader.java) once. Reject InvalidPasswordException and encrypted documents before emitting any pages. Unavailable required crypto classes yield UNAVAILABLE and no output. Detect unsupported configurations during release checks. Never enable decryption. One [PDFTextStripper](https://github.com/apache/pdfbox/blob/9286e47d89d6877005c9d2d0f2fd38793a62519a/pdfbox/src/main/java/org/apache/pdfbox/text/PDFTextStripper.java) per call. From startPage reset the current bounded segment and bind getCurrentPageNo(). In endPage drain pending characters, record that slot and close segment. A missing callback leaves its preallocated slot empty. Reject repeated or out-of-range callbacks. A writer abort for quota or cancellation retains that exact public failure through vendor IOException wrapping. |
| TikaDetector | Resolve exactly one audited MIME table from the defining loader. Check length and hash before [MimeTypesFactory.create](https://github.com/apache/tika/blob/e6f0a38c9345d0650ec4f75f98ec4518f6c70931/tika-core/src/main/java/org/apache/tika/mime/MimeTypesFactory.java). Confine the table and ParseContext to the invocation. After verifying the whole input, use TikaInputStream.get(bytes), new Metadata and [MimeTypes.detect](https://github.com/apache/tika/blob/e6f0a38c9345d0650ec4f75f98ec4518f6c70931/tika-core/src/main/java/org/apache/tika/mime/MimeTypes.java). Apply the MIME allowlist only after classification. No service-loaded parser or resource-name hint. |

### 6. Worker crash, publication and rollback

The parent accepts at most one bounded response per attempt. Use a private host pipe or equivalent local transport. Prefix a response with one unsigned four-byte body length. Body fields are framed `doc-worker-v1`, attempt ID, expected raw hash, kind and payload. Kinds `DETECTED`, `PARSED` and `FAILED` carry respectively the MIME essence, a length-prefixed binary snapshot frame or a stable failure name. Cap the whole body at 18 MiB. No secondary references, arbitrary paths or stack traces. Reject unknown kinds, incomplete reads, duplicate frames and noncanonical lengths. The host already possesses the granted source and supplies only verified bytes and a scoped descriptor to the child. It must compare source, request hash, media type, profile and recomputed hashes, await successful child exit, prove cleanup and reauthorize before disclosing data. An authenticated parent can run direct trusted synthetic fixtures without the pipe. These fields are the interoperation fixture protocol, outside the artifact ABI.

| Cut point | Durable visibility and deterministic recovery |
| --- | --- |
| Before final input byte, malformed response or child lost | No snapshot. Deadline termination yields DEADLINE, explicit cancellation CANCELLED, supervisor-observed quota breach LIMIT, other premature exit IO. Reap the process group and destroy only the attempt directory. |
| After a complete frame, before child exit or grant recheck | Still no visible snapshot. Revocation yields FORBIDDEN. Missing cleanup proof yields CLEANUP and quarantines that worker. No new admission on the stale root. |
| After private object sync, before database commit | Write the immutable object to a private temporary name, verify hash and length, sync and rename on the same volume, then sync its directory. Commit revision, version and CAS head in one host transaction. Unreferenced objects have no visibility. On restart remove only abandoned objects whose attempt has terminated and for which no durable reference exists. |
| After commit, before acknowledgement | Look up the exact (domain, source, revision, profileHash) and stored hashes under fresh authority. A matching row permits returning the same result. A contradictory row yields CONFLICT. Never overwrite the original. |
| Changed parser or frame schema | Keep the v1 reader and original bytes. Decode old versions with their recorded profile. Write new results beside them only under a newly reviewed profile or schema. Compare every expected block and switch the head by CAS. Rollback points to a still-authorized retained predecessor. Failed migration leaves old references readable and never edits saved locators. |

### 7. Independent upstream and framing observations

On 2026-12-16 the Linux x64 probe compiled an isolated, purely synthetic consumer using OpenJDK 27.0.1.1+4-22, `javac --release 25 -proc:none` and the pinned upstream binary JARs. The consumer used no Korda implementation. Runtime was headless with 256 MiB Java heap. The Central binary SHA-256 values observed were jsoup `fabbb4aaf7fb5340aed0613826ecd110427999d765d8e0367cedde2950d7097c`, PDFBox `97647cfbde61ebcfc06b4cf8c9b0ffcaaee073396eceb4a7f6836a9b9128903c` and tika-core `25b7c1b2c2207f17ec84d352ddb8df9b2f3ed552fbde62d4dc14bd9739e6ceb7`. Same-origin checksum comparison identifies the tested files. Release trust remains a separate verification.

* HTML removal on DOC-H2 produced `A & B 中` and the independent framed block digest `8d2c7e4fcd012dc8f7f32a663938d4ffcf3b0999ff0ea6f6f0d0b7d529e1891a`.
* Three generated PDF pages with embedded DejaVu Sans, a text origin of (72,720) and 12 point size produced UTF-8 hex `414c504841`, empty, `42455441` with no extra LF. Their framed block digest is `8e2a96506caee30d1fd27908d997cad3b8864de3e8c5875267b42fa3cb03e3cd`. Probe font SHA-256 `57f73e11f51999432bf7ab22ce55b6f945d5eca1bf824404cfa9ec2e3718c84e`.
* Tika's MIME XML measured 399,103 bytes, SHA-256 `e40d6beb68d66805b620eeee304cc687788d087b8e0e18df11f1161f0bb07643`, getMinLength() 65,536. The synthetic PDF, UTF-8 HTML, hex `504b0304000000`, DOC-01A input and empty bytes yielded application/pdf, text/html, application/zip, text/plain and application/octet-stream before filtering. The adapter must collapse application/zip to application/octet-stream.
* An independent Python integer check enumerated 37,026 combinations of n=0…65, size=1…33 and all legal overlaps. A direct loop clipping each range agreed with both chunk-count and quoted-length formulae in all cases. These are mechanism results. The future parser JARs, worker isolation and Native Image paths still need execution.

## Rehearsal decisions

### Format selection and effective visibility

Each concrete detector recognizes only its declared format. Tika is a separate classifier that can suggest any of three types. After null and constructor checks, start the deadline and attempt exactly one submission. If the worker runs on the calling thread as part of Executor.execute, fail UNAVAILABLE before opening. A trusted fixture may use a worker process without relaxing the executor rule. A rejected submission performs zero permission and source operations. Once dispatched, run the policy poll before the requested-type check. On an admitted read, poll before each read including the overflow probe. Close once in a finally path after any read failure. Control supplied by another invocation may not affect the result.

| Component | Detection order on verified bytes | Parse order after type admission |
| --- | --- | --- |
| TextParser | Raw PDF magic → unknown. Strict UTF-8 without NUL, strip at most one BOM. Invalid input or HTML root → unknown. Otherwise text/plain. | Raw PDF magic → WRONG_FORMAT, invalid decoding or NUL → MALFORMED, HTML marker → WRONG_FORMAT, then LF conversion. |
| HtmlParser | Strict decode and reject NUL before jsoup. A valid marker yields text/html, otherwise unknown. | Invalid decoding or NUL → MALFORMED, no marker → WRONG_FORMAT, then DOM quotas, root exclusion, filtering, extraction, normalization and limits. |
| PdfParser | Raw offset-zero magic is sufficient even for a five-byte body. | Check magic before opening the document. Invalid password and any encryption take precedence over extraction permissions. Never run a text decoder on raw PDF bytes. |
| TikaDetector | Use the audited MIME resource, no filename. Do not override an allowlisted result using a format parser's stricter signature check. | No parse method. A suggested type never bypasses the chosen parser's admission checks. |

Here unknown means application/octet-stream. For HTML markers ASCII whitespace is exactly HT, LF, FF, CR or space. The doctype marker has exactly one space between its words. Match ASCII case-insensitively with no locale-sensitive folding. Test the marker against the decoded text **after** the one BOM removal. A second BOM is data, not whitespace. A blocking data supplier never runs in the authority process for arbitrary bytes. The supervisor streams the already bounded child input from a verified private copy.

In the pinned jsoup 1.24.1 probe, selecting and removing [hidden] on a retained hidden body detached it yet body.text() still returned its text. A hidden html element above the body was outside the selection entirely. After quota checks inspect body and its parsed ancestors for the presence of hidden before any removals. A match yields page 1 with text empty. Never use the detached node for extraction. Apply the same rule for hidden attributes with nonempty values. An input NUL must be rejected before DOM creation because the vendor can discard it. Do not infer browser-level visibility.

### Parent and worker frame algorithm

Use binary stdin to the one-shot worker and binary stdout back, one frame in each direction followed by EOF. Keep diagnostics off the frame channel. Let F(x) mean unsigned four-byte big-endian byte length and the bytes. String arguments use strict UTF-8. Integer arguments are canonical decimal strings. Concatenate fields in the following order. Only raw, body and snapshot are binary arguments of F.

```text
inputBody = F(doc-job-v1) F(attemptId) F(operation) F(adapter)
            F(domain) F(sourceId) F(revision) F(expectedHash) F(mediaType)
            F(byteLimit) F(scalarLimit) F(pageLimit) F(remainingNanos) F(raw)
outputBody = F(doc-worker-v1) F(attemptId) F(expectedHash) F(kind) F(payload)
stdin  = F(inputBody)
stdout = F(outputBody)
```

Operations are DETECT or PARSE. Adapter is the exact selected parser ID or tika-4_3_0 for DETECT only. An attempt ID obeys the DOC-01 ID grammar, allocated once by the parent. Match it to the private job, never a user path. The input and output bodies each have an inclusive 18 MiB maximum. Never allocate from an unverified length. Compare each unsigned prefix against both the remaining bytes in the parent frame and that field's own cap. Verify raw length and digest on both sides. Empty payload is invalid. Output kind PARSED carries the schema-1 snapshot bytes as a single F field. Do not hex-encode or double-frame that payload. DETECTED and FAILED carry the allowed type or exact Failure name. A failed result also exits cleanly after releasing resources. Treat a second frame, unsupported protocol, incorrect attempt, malformed payload or incorrect result kind as MALFORMED. Premature EOF or nonzero exit without a supervisor disposition is IO. A size overrun is LIMIT. Keep the first observed cause and prohibit publication after any later cleanup error.

For real dispatch subtract elapsed time from the original deadline immediately before creating inputBody. Reject exhausted budgets, clamp the child to remainingNanos and keep the earlier external deadline even if child startup consumed most of it. The parent monitors authority, cancellation and time while sending, receiving and waiting for exit. Never rely on stdin remaining open as a cancellation channel. Recheck the binding, current grant and cleanup before committing. Only the exact same Source, profile, rawHash and textHash can replay a committed outcome. A late writer must compare the old head generation as well as revision to prevent switching a newer head backwards. An unreferenced same-name object is never replaced implicitly. Inspect its digest and length under the publication fence, reuse only identical bytes, else quarantine and fail CONFLICT.
