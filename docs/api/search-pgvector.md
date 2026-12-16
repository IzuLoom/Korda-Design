# search-pgvector · PostgreSQL vector factory

SEARCH-01 · Java 25 · native required. Resolve published search-api and documents-api independently from Maven Central. Implementation dependencies are `org.postgresql:postgresql:42.7.15 and com.pgvector:pgvector:0.1.6`. The throwing bodies exist only for signature checks. The factory is non-instantiable. It exports exactly one static method, with no overloads, public nested types or vendor-specific handle. All values and operations on the returned Search and IndexWriterPort have the exact search-api declarations.

```java
package io.github.izuloom.korda.search.pgvector;

import io.github.izuloom.korda.search.IndexSpec;
import io.github.izuloom.korda.search.Policy;
import io.github.izuloom.korda.search.Search;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;
import javax.sql.DataSource;

public final class PgVectorSearch {
    private PgVectorSearch() { throw new UnsupportedOperationException(); }
    public static CompletionStage<Search> open(DataSource source, IndexSpec spec,
                                                Policy policy, Executor executor) { throw new UnsupportedOperationException(); }
}
```

## open contract and Javadoc

All four arguments are mandatory. Reject nulls synchronously with NullPointerException, invalid argument shapes with IllegalArgumentException. Accept an IndexSpec only with Engine.PGVECTOR. The factory is safe for concurrent use and has no process-wide current store. Open performs administrative readiness checks. It returns no authorization and does not expose store contents. There is no default file, identity, executor or credential. The host is responsible for granting the factory permission to open the storage itself.

Schedule I/O once on the borrowed bounded executor. Set a 30-second monotonic deadline at invocation, including queueing and acquisition. Never initialize runtime stores while building an image. On a lost observer, release an unpublished handle. On failure release all acquired resources before completing the stage. Only return a live Search after validating the store and obtaining the required handles. One Search belongs to one immutable scope epoch and profile. Each data operation separately checks its live grant through the borrowed, thread-safe Policy.

| Phase | Required behavior for open and returned Search | Coverage |
| --- | --- | --- |
| DataSource | Borrow a host-configured DataSource with a scope-restricted database role, verified TLS, protected search_path, bounded acquisition timeout and clean session reset. Reject untrusted or ambiguous scope configuration. No credential parameters, dynamic identifier selection, role switch, DDL or extension installation. | S-P1, S-P3 |
| Driver and profile | Require the qualified PostgreSQL 19 and pgvector 1.0.0 graph, forced RLS with matching policy for every scoped table and no bypass role. Verify header, cosine-v1, model ID, dimension and absence of ANN indexes. Register the vendor vector mapping on each physical connection. | S-P1/P2, S-06 |
| Reads | Read-only repeatable-read snapshot. Copy validated float values into a private array. Bind vector, scope hash, optional revision filters and limit. PostgreSQL cosine distance ascending then C-collated chunk ID. No approximate query or model fallback. | S-P2, S-02, S-08 |
| Writes | Use a read-committed transaction with SELECT FOR UPDATE on the scoped singleton row. Validate receipt before generation and source version. Change rows, heads, receipt and generation atomically. A lost COMMIT response requires a new fenced transaction. | S-P3, S-01, S-04, S-05 |
| Close | Set statement and lock waits from the remaining budget. On exit close result sets and statements, roll back unfinished work, reset transaction, role and schema state and return the connection. Evict a failed reset. Never close the host DataSource. | S-P3, S-03, S-06, S-07 |

## Failures and consumer assertions

Operational failures complete the returned stage exceptionally with SearchException. Use DENIED for unsafe authority or storage ownership, UNSUPPORTED for an unapproved engine, profile or missing capability, CORRUPT for an existing invalid schema or contradictory durable history, UNAVAILABLE for missing storage or rejected dispatch, BUSY for established writer contention and DEADLINE for elapsed opening budget. Preserve a possible unacknowledged write as IN_DOUBT across reopen. Keep paths, payloads, query parameters, grants, vendor exceptions and credentials out of all error messages. No auto-migration, provider switching or retries.

S-P1 through S-P3 exercise the exact factory on the appropriate engine. Run S-01 through S-08 using the returned handle for every reader, writer, receipt, replay and close action. Include construction against a valid generation-zero store, each failure class above, two independently scheduled opens, an expired acquisition and immediate close twice. Use a fresh external JVM and a no-fallback native application against matching real storage. Reopen after failure and prove no leaked leases or implicit mutation. Preserve the caller's policy and executor.
