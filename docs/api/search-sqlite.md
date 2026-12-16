# search-sqlite · SQLite FTS5 factory

SEARCH-01 · Java 25 · native required. Resolve published search-api and documents-api independently from Maven Central. Implementation dependencies are `org.xerial:sqlite-jdbc:3.55.0.0`. The throwing bodies exist only for signature checks. The factory is non-instantiable. It exports exactly one static method, with no overloads, public nested types or vendor-specific handle. All values and operations on the returned Search and IndexWriterPort have the exact search-api declarations.

```java
package io.github.izuloom.korda.search.sqlite;

import io.github.izuloom.korda.search.IndexSpec;
import io.github.izuloom.korda.search.Policy;
import io.github.izuloom.korda.search.Search;
import java.nio.file.Path;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;

public final class SqliteSearch {
    private SqliteSearch() { throw new UnsupportedOperationException(); }
    public static CompletionStage<Search> open(Path file, IndexSpec spec,
                                                Policy policy, Executor executor) { throw new UnsupportedOperationException(); }
}
```

## open contract and Javadoc

All four arguments are mandatory. Reject nulls synchronously with NullPointerException, invalid argument shapes with IllegalArgumentException. Accept an IndexSpec only with Engine.SQLITE. The factory is safe for concurrent use and has no process-wide current store. Open performs administrative readiness checks. It returns no authorization and does not expose store contents. There is no default file, identity, executor or credential. The host is responsible for granting the factory permission to open the storage itself.

Schedule I/O once on the borrowed bounded executor. Set a 30-second monotonic deadline at invocation, including queueing and acquisition. Never initialize runtime stores while building an image. On a lost observer, release an unpublished handle. On failure release all acquired resources before completing the stage. Only return a live Search after validating the store and obtaining the required handles. One Search belongs to one immutable scope epoch and profile. Each data operation separately checks its live grant through the borrowed, thread-safe Policy.

| Phase | Required behavior for open and returned Search | Coverage |
| --- | --- | --- |
| File | Require an absolute normalized local path to an existing regular database. Never interpret a URI, query parameter or special memory name. Reject symlinks, untrusted parent ownership, network filesystems and identity changes during open. Do not create an empty database when a file disappears. | S-S1, S-S3 |
| Driver and profile | Verify the reviewed SQLite JNI binary, private extraction or verified export directory, FTS5 availability, lexical scalar-v1, no model and zero dimensions. Disable extension loading. Require the SEARCH-01 schema, single header, WAL and FULL synchronization. | S-S1/S3, S-06 |
| Reads | Read generation and ranked rows in one transaction. SearchFormat supplies ASCII-safe terms only. Bind a single MATCH argument, version pairs and limit. Ascending distance then binary chunk ID. EXPLAIN uses the same bounded results. | S-S2, S-02, S-08 |
| Writes | Acquire BEGIN IMMEDIATE before checking receipt and generation. Remove old terms before chunks, reserve rid for each replacement and update rows, heads, state and receipts on that connection. Roll back known failures, fence ambiguous COMMIT on a new writer. | S-S1/S2, S-01, S-04, S-05 |
| Close | Close result sets, prepared statements and owned connections. Do not erase the database, force a checkpoint on another writer's behalf or remove another process's driver files. | S-S3, S-06, S-07 |

## Failures and consumer assertions

Operational failures complete the returned stage exceptionally with SearchException. Use DENIED for unsafe authority or storage ownership, UNSUPPORTED for an unapproved engine, profile or missing capability, CORRUPT for an existing invalid schema or contradictory durable history, UNAVAILABLE for missing storage or rejected dispatch, BUSY for established writer contention and DEADLINE for elapsed opening budget. Preserve a possible unacknowledged write as IN_DOUBT across reopen. Keep paths, payloads, query parameters, grants, vendor exceptions and credentials out of all error messages. No auto-migration, provider switching or retries.

S-S1 through S-S3 exercise the exact factory on the appropriate engine. Run S-01 through S-08 using the returned handle for every reader, writer, receipt, replay and close action. Include construction against a valid generation-zero store, each failure class above, two independently scheduled opens, an expired acquisition and immediate close twice. Use a fresh external JVM and a no-fallback native application against matching real storage. Reopen after failure and prove no leaked leases or implicit mutation. Preserve the caller's policy and executor.
