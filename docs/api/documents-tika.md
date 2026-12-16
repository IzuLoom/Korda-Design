# documents-tika · Bounded MIME classification

DOC-01 · Public declaration · Java 25 · native required. Compile against the single released API `io.github.izuloom.korda:documents-api`. The only direct vendor input is `org.apache.tika:tika-core:4.3.0`, implementation scope. The throwing bodies express signatures only. There are no other public types, overloads, service registrations or implicit defaults.

```java
package io.github.izuloom.korda.documents.tika;

import io.github.izuloom.korda.documents.Control;
import io.github.izuloom.korda.documents.Detector;
import io.github.izuloom.korda.documents.Input;
import io.github.izuloom.korda.documents.Request;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;

public final class TikaDetector implements Detector {
    public TikaDetector(Executor executor) { throw new UnsupportedOperationException(); }
    @Override public CompletionStage<String> detect(Request request, Input input,
                                                     Control control) { throw new UnsupportedOperationException(); }
}
```

## Member contracts and Javadoc

All operations follow the documents-api Request, Input, Control and Failure contracts. Null arguments throw NullPointerException synchronously. Use an asynchronous worker per operation on the injected executor, independent state for concurrent requests and no caller-thread parsing. Before submitting work compute the absolute monotonic deadline from the requested positive timeout, at most 30 seconds. No ambient authority. At each check prefer denial over cancellation over deadline. Before opening, at every 8192 bytes or decoded scalars, at every page and before completing the result, consult the live control. Check permission before each new read operation. A separate confined worker supervised by the host is mandatory for arbitrary input.

| Member | Required behavior | Coverage |
| --- | --- | --- |
| `TikaDetector(Executor)` | Borrow a non-null bounded executor. Never shut it down. Rejecting dispatch yields a stage failed with DocumentException(UNAVAILABLE). No parser state, inputs or native handles are shared between operations. | DOC-T1–T3, DOC-01F |
| `detect` initialization | Open only the reviewed `org/apache/tika/mime/tika-mimetypes.xml` with MimeTypesFactory.create(InputStream). Close resource input once. Missing, duplicate or wrong-hash resource yields UNAVAILABLE. Pin the checksum from the binary JAR in verification metadata. | DOC-T1/T2 including a deliberately missing resource |
| `detect` recognition | Ignore names, extensions and caller type hints. Operate on verified bytes through TikaInputStream.get(byte[]) and MimeTypes.detect with a fresh Metadata and ParseContext. Close the Tika stream. Per-call state is private. No embedded parsers, default service discovery, shell detector or external reference. | DOC-T2/T3 |
| `detect` output | Lowercase base MIME essence only. Return text/plain, text/html or application/pdf exactly when recognized. Return application/octet-stream for all other types. No parse member. A separate parser repeats content checks against freshly granted bytes. | DOC-T2/T3 plus the API surface check rejecting a parse method |
| All operations | Open exactly one new source stream per admitted invocation. Close it once. Reject overflow with LIMIT before DIGEST_MISMATCH. Map source open/read failures to IO and isolated close failure to CLEANUP. Preserve an earlier cause as a stable enum code only. Do not log bytes, hashes, filenames or content. No partial result. | DOC-01E/F adapted to this format |

The sole public action is classification. External JVM and no-fallback native consumers must exercise the constructor and every method under success, revocation, deadline, cancellation and rejected-executor cases. Preserve the exact parser resource hashes and verify worker exit and scratch removal independently.
