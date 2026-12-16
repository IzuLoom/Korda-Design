# documents-html · Inert HTML extraction

DOC-01 · Public declaration · Java 25 · native required. Compile against the single released API `io.github.izuloom.korda:documents-api`. The only direct vendor input is `org.jsoup:jsoup:1.24.1`, implementation scope. The throwing bodies express signatures only. There are no other public types, overloads, service registrations or implicit defaults.

```java
package io.github.izuloom.korda.documents.html;

import io.github.izuloom.korda.documents.Control;
import io.github.izuloom.korda.documents.DocumentParser;
import io.github.izuloom.korda.documents.Input;
import io.github.izuloom.korda.documents.Request;
import io.github.izuloom.korda.documents.Snapshot;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;

public final class HtmlParser implements DocumentParser {
    public HtmlParser(Executor executor) { throw new UnsupportedOperationException(); }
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
| `HtmlParser(Executor)` | Borrow a non-null bounded executor. Never shut it down. Rejecting dispatch yields a stage failed with DocumentException(UNAVAILABLE). No parser state, inputs or native handles are shared between operations. | DOC-H1–H3, DOC-01F |
| `detect` | Verify all raw bytes and strict UTF-8. Ignore one leading BOM and ASCII HT, LF, FF, CR or space. Require case-insensitive ASCII `<!doctype html` or `<html` followed by ASCII whitespace or `>`. Return text/html or application/octet-stream. A fragment, XML or malformed UTF-8 yields the latter. | DOC-H2 plus no-root and malformed UTF-8 cases |
| `parse` admission | Require text/html. Invalid bytes yield MALFORMED. Missing root yields WRONG_FORMAT. Use Jsoup.parse on the decoded string. No fetch, CSS, renderer or URL action. | DOC-H1/H2 |
| `parse` extraction | Iterative traversal starts with body at depth 1, counting body and all descendant nodes before exclusion. More than 128 depth or 100,000 nodes yields LIMIT. Remove script, style, template, noscript, iframe, object, embed, svg, math and hidden-attribute subtrees. Emit body.text() with DOC-01 normalization, one page and block 0. Use parser `jsoup-1_24_1` and settings `html-v1`. | DOC-H2/H3, DOC-01A framing applied to the extracted text |
| All operations | Open exactly one new source stream per admitted invocation. Close it once. Reject overflow with LIMIT before DIGEST_MISMATCH. Map source open/read failures to IO and isolated close failure to CLEANUP. Preserve an earlier cause as a stable enum code only. Do not log bytes, hashes, filenames or content. No partial result. | DOC-01E/F adapted to this format |

A request naming an unimplemented type fails parse with UNSUPPORTED before opening. Detection and parsing are independent. Parse must satisfy all limits and the DOC-01 snapshot digest before releasing any result. External JVM and no-fallback native consumers must exercise the constructor and every method under success, revocation, deadline, cancellation and rejected-executor cases. Preserve the exact parser resource hashes and verify worker exit and scratch removal independently.
