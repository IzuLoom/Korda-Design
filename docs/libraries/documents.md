# DOC-01 · Bounded extraction and durable source positions

Revision 1 · candidate · optional · public Java contracts and headless adapters. A plain Java import process and an independent search consumer need the same stable citation after re-indexing. That shared behavior is the reason to package this family. Activate a format adapter only for a named consumer that actually needs that format. A host needing a single vendor's native parsing API can use it directly. No rendering, editing, file picker, account, storage engine, network client, OCR, raw HTML export or model dependency belongs here.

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

`Positions` is a non-instantiable utility with public static methods. Sources have a positive, host-assigned revision immutable for a given domain/id and byte sequence. Reusing a revision with a new raw hash is a conflict. Media type is a supported lowercase MIME essence without parameters. Parser is an ASCII identifier with a version, for example `pdfbox-3_0_8`. Use profile `doc-v1` with `profileHash = H("doc-v1", parser, mediaType, "lf-v1", settingsHash)`. The adapter fixes settingsHash as SHA-256 of UTF-8 `text-v1`, `html-v1` or `pdf-v1` respectively. Output-affecting changes require a new settings token. Budget changes never truncate successful output.

**Canonical framing.** `H` hashes concatenated fields. Encode each string in strict UTF-8 and prepend its byte count as four unsigned big-endian bytes. Encode integers as unsigned decimal strings with no leading zeros except `0`. Hash typed records by expanding components in declaration order recursively. Encode lists by field count of elements followed by the expanded elements. `textHash = H("blocks-v1", blocks)`. `rawHash` uses unframed input bytes including any BOM. `Chunk.id = H("chunk-v1", version, page, block, start, end, quote)`. Validate a snapshot's textHash and a chunk's ID on construction. Equal page and offset across parser revisions can have different identity. Persist these components with schema number 1. On decode enforce sizes, reject duplicate keys, invalid scalars, unknown required fields, enum values or schema version before interpreting a position. Never persist Java serialization. Unknown optional fields may be ignored.

**Coordinates.** One block per logical page in v1, with consecutive one-based pages and index 0. Plain text and HTML have page 1. Empty pages retain an empty block. No inferred bounding boxes. Normalize CRLF and CR to LF, preserve all other decoded scalars including combining marks. Reject unpaired surrogates and U+0000. Offsets count Unicode scalar values in that block, start inclusive and end exclusive. Use `String.offsetByCodePoints` from a known boundary or build a single scalar-to-UTF-16 index per block. A selection contains 1–4096 scalars. `select` copies the exact substring and up to 32 adjacent scalars each side. Invalid coordinates and invalid quote length are argument errors. No flattening across pages. Persist multi-page selections as a host-owned ordered list. Reference [W3C selectors](https://www.w3.org/TR/annotation-model/#selectors) for the combination of quote, context and position. v1 does not claim JSON-LD interoperability.

**Resolution order.** The host must authorize before fetching either input. At use, check both source revisions and matching domain/id before examining text. Denial, policy exception or unrelated source returns FORBIDDEN with no candidate. Same revision with conflicting raw hashes fails as `CONFLICT`. For identical versions, compare `select` to all saved fields at the stored coordinates. Return EXACT with the validated locator or MISSING on invalid position or mismatch. For a changed version, scan every block for the literal quote, counting overlapping matches. Use a linear-time scalar matcher and constant-size context checks. A unique literal match is CHANGED even if context differs. Among multiple matches accept only a single match with both saved context strings immediately adjacent. Empty context is a wildcard. Any unresolved multiplicity is AMBIGUOUS. Zero matches is MISSING. Only EXACT and CHANGED carry a candidate. Recheck access before return. CHANGED requires separate host confirmation before replacing a citation. Resolution never mutates a saved location. No fuzzy guess, cross-source relocation or automatic permission inheritance.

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

Public `io.github.izuloom.korda.documents.html.HtmlParser(Executor executor)`, final class implementing DocumentParser. Only API dependency is the public documents-api GAV. Implementation dependency [org.jsoup:jsoup:1.24.1](https://github.com/jhy/jsoup/tree/5e3c2843106967cba8ac1b12e6f821518fb2f5d2), MIT. Parser ID `jsoup-1_24_1`. Detect `text/html` by matching an ASCII case-insensitive `<!doctype html` or `<html` after BOM removal and leading ASCII whitespace, followed by whitespace or `>`. Require strict UTF-8. Reject fragments with no such root. Parse with `Jsoup.parse(String)` and no fetches. Traverse the body iteratively in DOM order, rejecting depth over 128 or over 100,000 body nodes before filtering. Remove `script,style,template,noscript,iframe,object,embed,svg,math,[hidden]` subtrees. Emit `body.text()` as page 1, including jsoup's whitespace behavior, then apply LF normalization. No CSS evaluation or promise of matching rendered visibility. A node limit after DOM creation cannot bound parser allocation. Enforce worker limits during construction. Verify entity-table resources in the native consumer.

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
