# search-lucene · Lucene snapshot factory

SEARCH-01 · Java 25 · native required. Resolve published search-api and documents-api independently from Maven Central. Implementation dependencies are `org.apache.lucene:lucene-core:10.6.1`. The throwing bodies exist only for signature checks. The factory is non-instantiable. It exports exactly one static method, with no overloads, public nested types or vendor-specific handle. All values and operations on the returned Search and IndexWriterPort have the exact search-api declarations.

```java
package io.github.izuloom.korda.search.lucene;

import io.github.izuloom.korda.search.IndexSpec;
import io.github.izuloom.korda.search.Policy;
import io.github.izuloom.korda.search.Search;
import java.nio.file.Path;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;

public final class LuceneSearch {
    private LuceneSearch() { throw new UnsupportedOperationException(); }
    public static CompletionStage<Search> open(Path directory, IndexSpec spec,
                                                Policy policy, Executor executor) { throw new UnsupportedOperationException(); }
}
```

## open contract and Javadoc

All four arguments are mandatory. Reject nulls synchronously with NullPointerException, invalid argument shapes with IllegalArgumentException. Accept an IndexSpec only with Engine.LUCENE. The factory is safe for concurrent use and has no process-wide current store. Open performs administrative readiness checks. It returns no authorization and does not expose store contents. There is no default file, identity, executor or credential. The host is responsible for granting the factory permission to open the storage itself.

Schedule I/O once on the borrowed bounded executor. Set a 30-second monotonic deadline at invocation, including queueing and acquisition. Never initialize runtime stores while building an image. On a lost observer, release an unpublished handle. On failure release all acquired resources before completing the stage. Only return a live Search after validating the store and obtaining the required handles. One Search belongs to one immutable scope epoch and profile. Each data operation separately checks its live grant through the borrowed, thread-safe Policy.

| Phase | Required behavior for open and returned Search | Coverage |
| --- | --- | --- |
| Directory | Require an absolute normalized owner-protected local directory with an existing durable commit. Reject links, network filesystems and path identity changes. Never create, wipe, migrate or repair the index inside open. | S-L1, S-06 |
| Codec and profile | Verify committed schema, exact SearchFormat.profileHash(spec), generation and latest receipt. Require lexical scalar-v1, zero dimensions and no model. Use NIOFSDirectory with the native writer lock and commit-on-close disabled. No uncommitted reader. | S-L1, S-06 |
| Reads | Lease the committed reader before use. Convert SearchFormat tokens to consecutive positions. Filter row kind and allowed versions before ranking. Use BM25Similarity with k1=1.2 and b=0.75, descending score then ascending ID. Release lease on every exit. No thread interruption while NIO resources are active. | S-L2, S-02, S-03 |
| Writes | One owner term per source, atomic head and chunk replacement. Receipt rows never carry that owner. Persist receipt and generation in the same explicit writer commit. Swap reader only after durable commit. If refresh fails, stop new reads until reopened at the committed generation. | S-L1/L2, S-01, S-04, S-05 |
| Close | Refuse new requests, quiesce leases and close owned reader, writer and directory in that order after settlement. Leave other processes, commits and caller executor intact. A new process can reopen the moved directory. | S-L1/L2, S-06, S-07 |

## Failures and consumer assertions

Operational failures complete the returned stage exceptionally with SearchException. Use DENIED for unsafe authority or storage ownership, UNSUPPORTED for an unapproved engine, profile or missing capability, CORRUPT for an existing invalid schema or contradictory durable history, UNAVAILABLE for missing storage or rejected dispatch, BUSY for established writer contention and DEADLINE for elapsed opening budget. Preserve a possible unacknowledged write as IN_DOUBT across reopen. Keep paths, payloads, query parameters, grants, vendor exceptions and credentials out of all error messages. No auto-migration, provider switching or retries.

S-L1 and S-L2 exercise the exact factory on the appropriate engine. Run S-01 through S-08 using the returned handle for every reader, writer, receipt, replay and close action. Include construction against a valid generation-zero store, each failure class above, two independently scheduled opens, an expired acquisition and immediate close twice. Use a fresh external JVM and a no-fallback native application against matching real storage. Reopen after failure and prove no leaked leases or implicit mutation. Preserve the caller's policy and executor.
