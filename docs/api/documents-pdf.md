# documents-pdf · Page-preserving PDF extraction

DOC-01 · Public declaration · Java 25 · native required. Compile against the single released API `io.github.izuloom.korda:documents-api`. The only direct vendor input is `org.apache.pdfbox:pdfbox:3.0.8`, implementation scope. The throwing bodies express signatures only. There are no other public types, overloads, service registrations or implicit defaults.

```java
package io.github.izuloom.korda.documents.pdf;

import io.github.izuloom.korda.documents.Control;
import io.github.izuloom.korda.documents.DocumentParser;
import io.github.izuloom.korda.documents.Input;
import io.github.izuloom.korda.documents.Request;
import io.github.izuloom.korda.documents.Snapshot;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;

public final class PdfParser implements DocumentParser {
    public PdfParser(Executor executor) { throw new UnsupportedOperationException(); }
    @Override public CompletionStage<String> detect(Request request, Input input,
                                                     Control control) { throw new UnsupportedOperationException(); }
    @Override public CompletionStage<Snapshot> parse(Request request, Input input,
                                                      Control control) { throw new UnsupportedOperationException(); }
}
```

## Member contracts and Javadoc

All operations follow the documents-api Request, Input, Control and Failure contracts. Null arguments throw NullPointerException synchronously. Use an asynchronous worker per operation on the injected executor, independent state for concurrent requests and no caller-thread parsing. Before submitting work compute the absolute monotonic deadline from the requested positive timeout, at most 30 seconds. No ambient authority. At each check prefer denial over cancellation over deadline. Before opening, at every 8192 bytes or decoded scalars, at every page and before completing the result, consult the live control. Check permission before each new read operation. A separate confined worker supervised by the host is mandatory for arbitrary input.

| Member | Required behavior | Coverage |
| --- | --- | --- |
| `PdfParser(Executor)` | Borrow a non-null bounded executor. Never shut it down. Rejecting dispatch yields a stage failed with DocumentException(UNAVAILABLE). No parser state, inputs or native handles are shared between operations. | DOC-P1–P3, DOC-01F |
| `detect` | Verify all bytes. Only `%PDF-` beginning at byte zero yields application/pdf. All other signatures return application/octet-stream. Recognition gives no statement about structure or permission. | DOC-P1/P3 including signature after a leading byte |
| `parse` admission | Require application/pdf and matching magic. Wrong magic yields WRONG_FORMAT. Open with Loader.loadPDF(byte[]) in a close scope, reject password requirements and all encryption with ENCRYPTED. Denied extraction yields FORBIDDEN. Corrupt structure and zero pages yield MALFORMED. Excess pages fail LIMIT before extraction. | DOC-P1/P3 |
| `parse` extraction | Use the single configured PDFTextStripper, position sort enabled, beads disabled, space word delimiter, LF line delimiter and empty article, page and paragraph separators. Keep remaining pinned defaults. Preallocate one empty block per page. Route writer output by one-based callback page number. Preserve a final LF if emitted. Include blank and scanned pages, index 0. No OCR, renderer, external action or attachment expansion. Parser `pdfbox-3_0_8` and settings `pdf-v1`. | DOC-P2/P3, compare output hashes and CMap/font availability in native consumers |
| All operations | Open exactly one new source stream per admitted invocation. Close it once. Reject overflow with LIMIT before DIGEST_MISMATCH. Map source open/read failures to IO and isolated close failure to CLEANUP. Preserve an earlier cause as a stable enum code only. Do not log bytes, hashes, filenames or content. No partial result. | DOC-01E/F adapted to this format |

A request naming an unimplemented type fails parse with UNSUPPORTED before opening. Detection and parsing are independent. Parse must satisfy all limits and the DOC-01 snapshot digest before releasing any result. External JVM and no-fallback native consumers must exercise the constructor and every method under success, revocation, deadline, cancellation and rejected-executor cases. Preserve the exact parser resource hashes and verify worker exit and scratch removal independently.
