# SEARCH-01 · Versioned search over authorized chunks

Revision 1 · candidate · optional. Activate after a caller needs common citation semantics across engines or explicit access revocation and exact version filtering beyond a single native query. Use the existing store directly for simpler requirements. Each backend is independently installable. A plain JVM process and a Native Image consumer must both support the selected backend. Each backend reuses a mature engine for indexing and ranking.

## search-api

Package `io.github.izuloom.korda.search`. The only Korda dependency is the published documents-api. Import `Source`, `DocumentVersion`, `Locator` and `Chunk` from `io.github.izuloom.korda.documents` at DOC-01 revision 1. No AI, database driver or execution dependency. The API defines how a caller opens a scoped index, replaces a whole document and receives citations. No account lookup, application table, remote sync, embedding generation or storage credential belongs here.

### Public surface

Public signature notation. Tuples are public records with canonical constructors and accessors. All method declarations below are public. Require all values including collection elements. Use immutable copies. No arrays, SQL, Lucene, filesystem handles or vendor types in results.

```java
enum Engine { SQLITE, LUCENE, PGVECTOR }
enum ScoreKind { SQLITE_BM25_ASC, LUCENE_BM25_DESC, COSINE_DISTANCE_ASC }
enum Right { QUERY, EXPLAIN, WRITE, RECONCILE }
record Scope(String domain, String partition, long epoch)
record Profile(Engine engine, String analyzer, Optional<String> model, int dimensions)
record IndexSpec(Scope scope, Profile profile)
record Call(String grant, Duration timeout, BooleanSupplier cancelled)
interface Policy { boolean permits(String grant, Scope scope, Right right); }
record Embedding(String model, List<Float> values)
record Entry(Chunk chunk, Optional<Embedding> embedding)
record Batch(String operationId, long expectedGeneration)
record Receipt(String operationId, String requestHash, long generation)
sealed interface Predicate permits Text, Nearest {}
record Text(String literal, boolean phrase) implements Predicate
record Nearest(Embedding vector) implements Predicate
record Query(Predicate predicate, Set<Source> versions, int topK, int pageSize)
record Score(ScoreKind kind, double value)
record Hit(Chunk chunk, Score score)
record Page(long generation, List<Hit> hits, Optional<String> cursor)
record Explanation(String chunkId, long generation, Score score, Profile profile)
final class SearchFormat {
    static List<String> tokens(String input);
    static byte[] encode(Chunk chunk);
    static Chunk decode(byte[] payload);
    static String scopeHash(Scope scope);
    static String profileHash(IndexSpec spec);
    static String requestHash(IndexSpec spec, Batch batch,
        Map<DocumentVersion,List<Entry>> replacements, Set<Source> deletions);
}
interface IndexWriterPort extends AutoCloseable {
    void upsert(DocumentVersion version, List<Entry> entries);
    void delete(Source tombstone);
    CompletionStage<Receipt> commit();
    void close();
}
interface Search extends AutoCloseable {
    IndexWriterPort begin(Call call, Batch batch);
    CompletionStage<Optional<Receipt>> receipt(Call call, String operationId);
    CompletionStage<Page> query(Call call, Query query);
    CompletionStage<Page> page(Call call, String cursor);
    CompletionStage<Optional<Explanation>> explain(Call call, Query query, String chunkId);
    void close();
}
enum Reason { INVALID, LIMIT, DENIED, CANCELLED, DEADLINE, CONFLICT, STALE,
              EXPIRED, UNSUPPORTED, BUSY, IN_DOUBT, CORRUPT, UNAVAILABLE, CLOSED }
final class SearchException extends RuntimeException {
    SearchException(Reason code);
    Reason code();
}
```

SearchFormat is a non-instantiable public utility. Its static methods implement the only shared tokenization, framing and hashing rules for these adapters. Return an immutable token list, a new byte array per encode and a validated DOC-01 Chunk on decode. The chunk payload is the schema field 1 followed by the expanded Chunk using DOC-01 framing. Enforce a 64 KiB payload cap before copying. Reject invalid persisted values with CORRUPT. For scopeHash and profileHash apply H to the argument including all fields of IndexSpec in the latter case. Validate and sort the replacement map and deletion set together under the mutation rules before hashing. Reject a duplicate source or a stale shape with INVALID. No backend may import implementation classes from a neighboring library.

Use DOC-01 identifier grammar for opaque IDs, including `grant`, a host-generated reference to a validated caller binding. Model ID includes immutable provider/model revision, or is a hash of that descriptor. Scopes require epoch ≥1. One physical partition contains only data visible to **every** grant eligible for it under that epoch. Never put restricted documents in the same lexical corpus as excluded rows. Even score statistics can carry information. The host prepares a new filtered partition for narrower rights, invalidates previous grants before acknowledging revocation and verifies target access again at citation open, export or model transfer. `Policy` obtains decisions from current trusted state. No permission from a cached search result. Missing policy state and thrown exceptions deny. Check on entry, before committing and before each response. A revocation must serialize with the host's final release-of-data decision. A revoked caller receives DENIED even for missing IDs or stale cursors. No row count, path, excerpt, vector, grant or query in error strings, telemetry or default record diagnostics. Bounded metrics include engine, outcome, latency, generation lag and cache pressure.

**Version and profile.** `IndexSpec` is fixed for a store. A changed partition, epoch or profile requires an empty new store. Lexical profile `scalar-v1` has no model and dimension 0. Vector profile `cosine-v1` requires a model, 1–2000 dimensions, all vector components finite, and Euclidean norm in [0.000001, 1000000] computed in double precision. Each entry and query must match the profile. Reject embeddings on lexical backends, absent embeddings on vector writes and mixed models. A model/version change requires a separate index. The host computes vectors under a distinct authorized operation. A search artifact contains no provider client.

**Limits and lifetime.** Require timeouts in (0,30s], take a monotonic deadline per call at entry, or from begin through commit for writes. Poll cancellation, policy and clock between batches, before storage and before response. Bound connection acquisition and engine waits to time remaining, use cancellable statements or cooperative search deadlines. Discard timed-out results. Never retry a write on transport loss. One active writer per store, one owning thread per writer during mutation, thread-safe concurrent readers. At most 16 in-flight read requests per instance, else BUSY. Dispatch I/O on a borrowed executor. Null arguments fail synchronously with NullPointerException and invalid value constructors with IllegalArgumentException. Synchronous mutations report SearchException directly. Operational asynchronous errors complete the stage exceptionally with the stable Reason only. Invalid filter or schema inputs fail before executing generated SQL. Use UNSUPPORTED for unknown profiles or missing backend capabilities and UNAVAILABLE for transient connection failure before possible side effects. No partial successful query. Close is idempotent. Closing a building writer discards changes. Closing after commit has started does not withdraw it. Closing the Search rejects new work, invalidates cursors, cancels reads, lets submitted writes settle to their deadline and closes owned leases, readers and directories. Return borrowed connections after rollback or commit and reset, or evict after cleanup failure. Keep pool, executor and grants host-owned.

### Atomic mutation and restart

1. Create a private, empty store with generation 0 and one immutable header containing `schema=1` and the full IndexSpec. Administrators control provisioning. Store current source revision and state (LIVE or DELETED) per source, current document chunks by ID and receipts keyed by operationId. The caller supplies authoritative, validated DOC-01 chunks as a whole-document replacement including empty content. Store the encoded chunk alone in each payload. Store vectors separately in the selected vector column. Validate each recomputed ID, scope domain, entry version, profile and uniqueness. Reject duplicate source operations within a batch. Tombstones carry a strictly newer revision. Bound a batch to 128 sources, 4096 entries and 32 MiB encoded. Bound the request before mutating storage.
2. `begin` creates a BUILDING writer. Stage mutations in memory. Commit a nonempty batch once via BUILDING → COMMITTING → COMMITTED, ABORTED or IN_DOUBT. Once sealed, further mutation or commit fails CLOSED. Under the single-writer lock compute `requestHash` with DOC-01 H over `"search-batch-v1"`, scope, profile, operationId, expectedGeneration, then the mutation list sorted by ASCII source ID. Encode enums by name and optional fields by 0/1 presence then value. Encode each mutation as `"upsert"` plus version and entries sorted by chunk ID or `"delete"` plus tombstone. Expand records and counted lists in declaration order. Floats use eight lowercase hex digits of raw IEEE 754 bits. Persist payloads with that same bounded field framing, preceded by a schema field. Reject unknown schema, inconsistent lengths and invalid hashes on read.
3. Lookup receipt under lock **before** generation checks. Same ID and hash returns the original receipt under valid authority. Same ID with a different hash fails CONFLICT. For a new ID require expectedGeneration equal to current and each revision strictly greater than the highest ever recorded for that source, including tombstones. Reject overflow of the signed 64-bit generation. Atomically replace old chunks, update heads, increment generation once and insert receipt. Persist all or none. Keep receipts and tombstones for the lifetime of that partition. Reject writes if storage is full. No silent pruning.
4. Publish only a durable commit. On loss after a possible commit, quarantine that writer, return IN_DOUBT and reconcile via `receipt` under RECONCILE permission against durable state after acquiring the writer fence. If no receipt is present after proving the previous writer terminated and no transaction can still commit, the exact same operation may be resubmitted subject to CAS. Otherwise keep the outcome unresolved. Never treat a deadline or cancellation as rollback evidence. After commit with subsequent denial suppress the receipt for that caller. Recovery validates the header and generation against durable receipts before serving. Missing, malformed or contradictory state yields CORRUPT and a rebuild from authorized originals. A valid header for a different profile yields UNSUPPORTED.
5. Rebuild in an independent location. Read a consistent source snapshot with a high-water mark including deleted source heads. Replay changes beyond that mark in revision order, fence concurrent updates at cutover, verify source counts and chunk IDs, then atomically swap the host's route and invalidate old sessions. Drain readers before deleting the old store. Roll back only with a still-authorized, fully replayed store, otherwise fail closed. Logical deletion removes visibility upon commit. Erasure of WAL, obsolete segments, backups and original bytes remains a separately audited storage operation.

### Query and page contract

`versions` is an optional narrowing filter represented by an immutable set of at most 256 exact source revisions in the domain, at most one per source. Empty means all visible live versions. Filter before ranking and limit. `1 ≤ pageSize ≤ topK ≤ 100`. No result-count field or arbitrary backend query language. Search uses a single committed snapshot. A newly invoked query after durable commit must see the new generation. Before serving a page, re-read generation under the read fence. If advanced, discard the snapshot with STALE. A current reader may complete before a concurrent commit by taking that fence first.

For `Text` accept 1–1024 scalars and 1–64 derived tokens, no wildcards, syntax, locale or stop list. Tokenize identically for index and query. A maximal ASCII letter/digit run becomes `a` plus the ASCII-lowercased run, max 256 characters. Each other Unicode letter, combining mark or number emits `u` plus its lowercase hexadecimal scalar value without padding. All remaining characters delimit and consume no position. Generate the reviewed three-way scalar category bitmap (ASCII run, separate token, delimiter) from Java 25 Character data at build time. Ship the bitmap in search-api to keep classification stable across runtime versions. Reject unpaired surrogates with INVALID and oversized tokens with LIMIT. Preserve original chunk text. Require all distinct tokens for a non-phrase query. A phrase requires consecutive token positions including repetitions within one chunk. This gives deterministic Chinese character matching, with no linguistic word segmentation claim. Matches spanning two chunks require a sufficiently large indexing overlap.

Rank by native score, smaller SQLite BM25 or cosine distance first, larger Lucene BM25 first, then ASCII chunk ID ascending. Reject non-finite scores. Return score kind on every hit. `explain` re-executes the same constrained topK query, returning only the matching score and profile or empty when absent. No unrestricted lookup or raw engine explanation. For multiple independently permitted corpora, the caller can merge by reciprocal rank `sum(1/(60+rank))` using one-based rank per source, deduplicate exact chunk IDs and break ties by ID. Report missing sources separately. No direct comparison of heterogeneous raw scores.

Cache the sorted topK snapshot privately only when more pages exist. Bind it to the scope, exact grant, normalized request, store incarnation and generation. Issue an opaque 256-bit random unpadded base64url cursor per next page. TTL 60 seconds absolute from initial query, process-local only. Handle cursor lookup and advance atomically after checking policy, grant and generation. Reject cross-grant access with DENIED without consuming the owner's cursor. Unknown, malformed, expired, evicted, replayed or restarted tokens return EXPIRED to authorized callers. Invalidate on deletion or generation change with STALE when the generation marker remains available. Bound to 128 snapshots and 16 MiB encoded per instance with least-recently-used eviction. No cursor persists payloads to disk. On lost page reply issue a fresh query. No automatic continuation across epochs.

## search-sqlite

Final factory `io.github.izuloom.korda.search.sqlite.SqliteSearch` with `public static CompletionStage<Search> open(Path file, IndexSpec spec, Policy policy, Executor executor)`. Host supplies a private, canonical local path with protected parent and no symlinks. No URI parameters or network filesystems. Open only an existing provisioned SQLite file matching the exact header. Public dependencies search-api and documents-api. Implementation [org.xerial:sqlite-jdbc:3.55.0.0](https://github.com/xerial/sqlite-jdbc/tree/fa41ae0cbb712f4bb79843aa58e6b0a453e82060), Apache-2.0 with bundled notices. Use [SQLite FTS5](https://sqlite.org/fts5.html) for offline lexical search. Provision a single scoped database with WAL, synchronous FULL and the following v1 layout. Deny extension loading. Test actual FTS5 availability.

```sql
CREATE TABLE state (singleton INTEGER PRIMARY KEY CHECK(singleton=1),
  spec BLOB NOT NULL, generation INTEGER NOT NULL CHECK(generation>=0));
CREATE TABLE heads (source TEXT PRIMARY KEY NOT NULL, rev INTEGER NOT NULL,
  deleted INTEGER NOT NULL CHECK(deleted IN (0,1)));
CREATE TABLE receipts (op TEXT PRIMARY KEY NOT NULL, hash TEXT NOT NULL,
  generation INTEGER NOT NULL UNIQUE);
CREATE TABLE chunks (rid INTEGER PRIMARY KEY, cid TEXT UNIQUE NOT NULL,
  source TEXT NOT NULL, rev INTEGER NOT NULL, payload BLOB NOT NULL);
CREATE INDEX by_source ON chunks(source,rev);
CREATE VIRTUAL TABLE terms USING fts5(tokens, tokenize='ascii');
```

Within `BEGIN IMMEDIATE` check receipt and CAS, delete all old terms using `DELETE FROM terms WHERE rowid IN (SELECT rid FROM chunks WHERE source=?)` before deleting the source's chunks. Insert chunk, get its rid on the same connection, insert `terms(rowid,tokens)` with that rid and space-separated encoded tokens. Update heads, state and receipts then COMMIT. Roll back any pre-commit failure. Reconcile uncertain COMMIT under a new writer lock. Check consistency both ways by rowid and run the documented FTS5 integrity-check on a disposable audit copy. Keep a read transaction around header and query.

```sql
SELECT c.cid,bm25(terms) AS distance,c.payload
FROM terms JOIN chunks AS c ON c.rid=terms.rowid
WHERE terms MATCH ? ORDER BY distance ASC,c.cid COLLATE BINARY ASC LIMIT ?
```

For a version filter insert `AND (c.source,c.rev) IN (VALUES (?,?),...)` before ORDER BY, with exactly one pair per allowlisted source. Generate the MATCH argument from the canonical tokens only. Use `"u4e2d u6587"` for the phrase 中文, `"u4e2d" AND "u6587"` for independent terms. Bind parameters including limit. Handle lock deadline with BUSY before a possible commit. Pin the JNI binary that Xerial selects for the actual host and use an owner-private extraction location. The upstream Native Image feature and optional build-time `org.sqlite.lib.exportPath` require a real native consumer exercising the packaged driver. When exporting, verify the sibling library's hash before launching.

## search-lucene

Final factory `io.github.izuloom.korda.search.lucene.LuceneSearch` with `public static CompletionStage<Search> open(Path directory, IndexSpec spec, Policy policy, Executor executor)`. Same path restrictions. Public dependencies search-api and documents-api. Implementation [org.apache.lucene:lucene-core:10.6.1](https://github.com/apache/lucene/tree/e9bf7d4ff571ccd9271c8c7d24943418f5c2ad52), Apache-2.0. Select for measured multi-field or larger-corpus needs. v1 indexes body only. Use NIOFSDirectory, default writer locking, explicit `setCommitOnClose(false)` and a committed DirectoryReader. Avoid interrupting threads with open NIO channels. Pass cooperative query cancellation and close the reader lease independently.

| Logical row | Required Lucene fields |
| --- | --- |
| Header | Commit user data `schema`, `specHash`, `generation` via setLiveCommitData. Provision generation 0 with one initial commit. |
| Head | StringField `kind=head`, `owner=sourceId`, stored rev and deleted bit. One live head even for a deletion. |
| Chunk | StringFields `kind=chunk`, `owner=sourceId`, `versionKey=H(source)`. SortedDocValuesField `cid`, stored binary payload, TextField `tokens` from a custom TokenStream with position increment 1 and explicit term, position and offset attributes. |
| Receipt | StringFields `kind=receipt` and `op`, stored request hash and generation. No owner field. |

Read the latest committed head and receipt under the writer fence. Replace a source's head and chunks as a block using `updateDocuments(new Term("owner", id), rows)`. Append the receipt and set commit data in the same writer transaction. Explicitly commit once. Abort pre-commit failures via rollback and reopen. On ambiguous failure reopen the latest durable commit before reconciliation. No near-real-time reader over uncommitted data. Use an atomic published-reader swap with reference counting for in-flight requests. If refreshing fails after commit, block readers until the committed generation is visible. Use BooleanQuery FILTER clauses on kind and optional TermInSetQuery on versionKey. Add MUST clauses for canonical TermQuery terms or a single zero-slop PhraseQuery. Use BM25Similarity with k1=1.2 and b=0.75, SortField.FIELD_SCORE followed by ascending STRING on cid, and request scores explicitly. Cross-engine score equality is outside the contract. Verify codec, service provider and resource discovery under Native Image. A failed provider lookup blocks delivery.

## search-pgvector

Final factory `io.github.izuloom.korda.search.pgvector.PgVectorSearch` with `public static CompletionStage<Search> open(javax.sql.DataSource source, IndexSpec spec, Policy policy, Executor executor)`. Borrow the host pool. Public dependencies search-api and documents-api. Implementation [org.postgresql:postgresql:42.7.15](https://github.com/pgjdbc/pgjdbc/tree/5873f9abf7f4ebabf818d8c1beb20ec8f8fc4a9d), BSD-2-Clause, and [com.pgvector:pgvector:0.1.6](https://github.com/pgvector/pgvector-java/tree/10a644487b7c438b6c18d8982dc2bc87b4560ab6), MIT. Qualification target PostgreSQL 19 with [pgvector 1.0.0](https://github.com/pgvector/pgvector/tree/5ffa949c3f286ec8fe3b37ec4c17dd24d2522afc). Admin provisions extension in a protected schema, predictable search_path with no user-writable schema, one index profile per dedicated schema, verified TLS and least-privilege data roles. The client never creates extensions or accepts user-selected identifiers.

Reuse the relational state, heads and receipts fields with PostgreSQL bigint counters, bytea blobs, C collation for identifiers. For this provider add `scope_key text NOT NULL` to every table and enforce the host-provisioned constant `H(scope)`. Use a dedicated NOINHERIT, non-owner, non-superuser role without BYPASSRLS, role switching rights or cross-schema grants. Enable and force [row security](https://www.postgresql.org/docs/19/ddl-rowsecurity.html) for every table. Administrator policy uses both USING and WITH CHECK against the provisioned scope literal for that role. Do not derive the trusted scope from a client-controlled session setting. Reject a mismatch before data access. Example vector table for the three-dimensional fixture follows. Generate dimensions from the validated profile at provisioning only.

```sql
CREATE TABLE chunks (
  scope_key text NOT NULL,
  cid text COLLATE "C" PRIMARY KEY,
  source text COLLATE "C" NOT NULL, rev bigint NOT NULL,
  payload bytea NOT NULL, embedding vector(3) NOT NULL
);
CREATE INDEX by_source ON chunks(source,rev);
SELECT cid, embedding <=> ? AS distance, payload
FROM chunks WHERE scope_key=?
ORDER BY distance ASC,cid ASC LIMIT ?
```

Select exact nearest neighbors. No approximate index in v1. Apply version filters before ordering with bound source/revision pairs. Prevent unexpected ANN plans by checking the deployed schema for unapproved indexes. Register `PGvector.addVectorType(connection)` on the borrowed physical connection, copy values into a private float array, bind `new PGvector(copy)` via PreparedStatement, and pin constructor reflection metadata as required. Never concatenate a vector into SQL. Use a read-only repeatable-read transaction for generation and query. Use a read-committed write transaction with `SELECT ... FOR UPDATE` on the singleton scope row before checking idempotency and revision fences. Delete old rows, insert replacements, heads, receipt and generation before COMMIT. Reconcile lost acknowledgements on a new connection under the same fence. Set transaction-local statement and lock timeouts within the remaining deadline, verify pool reset on every exit. No fallback from a missing extension to another model or database.

## Data integration decisions

| Capability | Reuse and boundary |
| --- | --- |
| Schema and SQL | Hosts can use [Flyway](https://documentation.red-gate.com/fd) to apply reviewed per-engine scripts and [jOOQ](https://www.jooq.org/doc/latest/manual/) for typed application queries. Validate edition, dialect and migration license before selection. Backend adapters use bound JDBC statements. No ORM, application migration engine or persistent account module. |
| Pool and cache | [HikariCP](https://github.com/brettwooldridge/HikariCP) may supply DataSource. [Caffeine](https://github.com/ben-manes/caffeine) may cache immutable metadata in a host. Grant and generation checks remain live. No cached denial reversal or implicit query-result sharing. |
| Durable updates | A host outbox may use [Spring Modulith](https://docs.spring.io/spring-modulith/reference/events.html) publication tracking or [db-scheduler](https://github.com/kagkarlsson/db-scheduler) for retry. The same operation ID and source revision survive transport. Acknowledge only a matching durable receipt. Reject reordered obsolete revisions. |
| Diagnostics | Host may bridge counters and timings to [Micrometer](https://micrometer.io/) and [OpenTelemetry Java](https://opentelemetry.io/docs/languages/java/). No required exporter or scheduled task runtime. |

## Audited evidence and open gates

Reviewed Central sources against the named commits on 2026-12-16. Reproduce with each release source JAR, SHA-256 and a search for SQLiteJDBCLoader, IndexWriter.updateDocuments, IndexSearcher.search, PGvector.addVectorType and PGConnection. These are source digests, separate from required binary verification.

| Artifact | Source archive SHA-256 |
| --- | --- |
| sqlite-jdbc | `a0bd6340ae6d13e7534de22563d8da27d506db9229817a4256455b7c77c18874` |
| lucene-core | `806e2a9674ee407007aeac28f207211785e9e0a983557c2e2a6cabae7f481253` |
| postgresql | `7005f8e282dfcd38d0af5dc35357fdffe4c0a9266befb05406016e971735b8d3` |
| pgvector | `1db3ab2ec83c3dd5c11941f0d8d0a1ce2ac95f7f9bfbf0df50cd8b4dff1f2a96` |

A Linux x64 in-memory Python 3.15.2 probe with SQLite 3.53.1 exercised the exact FTS join, three tokenized rows for 中文索引, 中索文引, 中文索引, synthetic IDs a, b, c and the quoted 中文 phrase. Ordered results were a,c at equal BM25 −0.000001, then c during deletion, a,c after rollback and c after commit. This is mechanism evidence only. The actual JDBC binary, Lucene, PostgreSQL, locked POM graphs, policy enforcement and all native consumers remain unqualified. A new tokenizer, Unicode classification, codec, model, distance function or incompatible engine format creates a new profile and rebuild path. Preserve previous readers only for authorized migration.
