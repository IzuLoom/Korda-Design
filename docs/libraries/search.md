# SEARCH-01 · Versioned search over authorized chunks

Revision 3 · candidate · optional. Activate after a caller needs common citation semantics across engines or explicit access revocation and exact version filtering beyond a single native query. Use the existing store directly for simpler requirements. Each backend is independently installable. A plain JVM process and a Native Image consumer must both support the selected backend. Each backend reuses a mature engine for indexing and ranking.

## search-api

Package `io.github.izuloom.korda.search`. The only Korda dependency is the published documents-api. Import `Source`, `DocumentVersion`, `Locator` and `Chunk` from `io.github.izuloom.korda.documents` at the pinned DOC-01 revision. No AI, database driver or execution dependency. The API defines how a caller opens a scoped index, replaces a whole document and receives citations. No account lookup, application table, remote sync, embedding generation or storage credential belongs here.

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

**Limits and lifetime.** Require timeouts in (0,30s], take a monotonic deadline per call at entry, or from begin through commit for writes. Poll cancellation, policy and clock between batches, before storage and before response. Bound connection acquisition and engine waits to time remaining, use cancellable statements or cooperative search deadlines. Discard timed-out results. Never retry a write on transport loss. One BUILDING writer per handle, one owning thread per writer during mutation, one persistent commit fence per physical store, thread-safe concurrent readers. At most 16 in-flight read requests per instance, else BUSY. Dispatch I/O on a borrowed executor. Null arguments fail synchronously with NullPointerException and invalid value constructors with IllegalArgumentException. Synchronous mutations report SearchException directly. Operational asynchronous errors complete the stage exceptionally with the stable Reason only. Invalid filter or schema inputs fail before executing generated SQL. Use UNSUPPORTED for unknown profiles or missing backend capabilities and UNAVAILABLE for transient connection failure before possible side effects. No partial successful query. Close is idempotent. Closing a building writer discards changes. Closing after commit has started does not withdraw it. Closing the Search rejects new work, invalidates cursors, cancels reads, lets submitted writes settle to their deadline and closes owned leases, readers and directories. Return borrowed connections after rollback or commit and reset, or evict after cleanup failure. Keep pool, executor and grants host-owned.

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
SELECT c.cid,bm25(terms) AS distance,c.payload,c.source,c.rev
FROM terms JOIN chunks AS c ON c.rid=terms.rowid
WHERE terms MATCH ? ORDER BY distance ASC,c.cid COLLATE BINARY ASC LIMIT ?
```

For a version filter insert `AND (c.source,c.rev) IN (VALUES (?,?),...)` before ORDER BY, with exactly one pair per allowlisted source. Generate the MATCH argument from the canonical tokens only. Use `"u4e2d u6587"` for the phrase 中文, `"u4e2d" AND "u6587"` for independent terms. Bind parameters including limit. Handle lock deadline with BUSY before a possible commit. Pin the JNI binary that Xerial selects for the actual host and use an owner-private extraction location. The upstream Native Image feature and optional build-time `org.sqlite.lib.exportPath` require a real native consumer exercising the packaged driver. When exporting, verify the sibling library's hash before launching.

## search-lucene

Final factory `io.github.izuloom.korda.search.lucene.LuceneSearch` with `public static CompletionStage<Search> open(Path directory, IndexSpec spec, Policy policy, Executor executor)`. Same path restrictions. Public dependencies search-api and documents-api. Implementation [org.apache.lucene:lucene-core:10.6.1](https://github.com/apache/lucene/tree/e9bf7d4ff571ccd9271c8c7d24943418f5c2ad52), Apache-2.0. Select for measured multi-field or larger-corpus needs. v1 indexes body only. Use NIOFSDirectory, default writer locking, explicit `setCommitOnClose(false)` and a committed DirectoryReader. Avoid interrupting threads with open NIO channels. Pass cooperative query cancellation and close the reader lease independently.

| Logical row | Required Lucene fields |
| --- | --- |
| Header | Commit user data `schema`, `specHash`, `specBytes`, `generation` via setLiveCommitData. specBytes is canonical unpadded base64url of the SQL spec blob (with schema). specHash excludes the schema and must equal profileHash. Provision generation 0 with one initial commit. |
| Head | StringField `kind=head`, `owner=sourceId`, stored rev and deleted bit. One live head even for a deletion. |
| Chunk | StringFields `kind=chunk`, `owner=sourceId`, `versionKey=H(source)`. SortedDocValuesField `cid`, stored binary payload, TextField `tokens` from a custom TokenStream with position increment 1 and explicit term, position and offset attributes. |
| Receipt | StringFields `kind=receipt` and `op`, stored request hash and generation. No owner field. |

Read the latest committed head and receipt under the writer fence. Replace a source's head and chunks as a block using `updateDocuments(new Term("owner", id), rows)`. Append the receipt, expunge pending deletions under the writer fence as specified below and set commit data in the same writer transaction. Explicitly commit once. Abort pre-commit failures via rollback and reopen. On ambiguous failure reopen the latest durable commit before reconciliation. No near-real-time reader over uncommitted data. Use an atomic published-reader swap with reference counting for in-flight requests. If refreshing fails after commit, block readers until the committed generation is visible. Use BooleanQuery FILTER clauses on kind and optional TermInSetQuery on versionKey. Add MUST clauses for canonical TermQuery terms or a single zero-slop PhraseQuery. Use BM25Similarity with k1=1.2 and b=0.75, SortField.FIELD_SCORE followed by ascending STRING on cid, and request scores explicitly. Cross-engine score equality is outside the contract. Verify codec, service provider and resource discovery under Native Image. A failed provider lookup blocks delivery.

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
SELECT cid, embedding <=> ? AS distance, payload, source, rev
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

## Implementation decisions

The v1 contract below fixes the bytes and ordering shared by the four public artifacts. The backend names select **separate** physical stores. No cross-engine transaction, automatic engine selection or implicit refresh from a product database is permitted.

### 1. Frozen classification and offsets

Generating the lexical table on the current build JVM would change results. A Linux x64 mechanism probe observed 145,378 single-token positions using Java 25 categories and 150,077 using Java 27. U+323B0 is unassigned on the former and a letter on the latter. Use the following exact format for scalar-v1 in search-api. The classifier is shared only through the published SearchFormat methods.

```text
allocate 278528 zero bytes
for cp in 0..0x10ffff inclusive:
    tag = 1 if cp in ASCII A..Z, a..z or 0..9
          2 otherwise if Character.getType(cp) from JDK 25 is 1..11 inclusive
          0 otherwise
    table[cp >> 2] |= tag << (2 × (cp & 3))
```

Include surrogate slots as zero for stable indexing. Reject NUL and unpaired surrogates in inputs before use. At build time validate counts [968672, 62, 145378] and SHA-256 `117fe5bef48d8d2823630868917a617136076dc996f708b8cbe9fae7157dc4ce`. Package once at `io/github/izuloom/korda/search/scalar-v1.bin`. At first lexical use require the expected unique resource, length and digest, else fail UNAVAILABLE. No engine-local reconstruction. The [Java 25 category constants](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Character.html) cover letters, marks and numbers. Java 27 still compiles the product. The generator runs under a pinned Java 25 launcher.

Scan input once from left to right. For tag 1, extend a maximal ASCII run and map A…Z to a…z by adding 32, without locale-dependent transforms. Prefix the term with `a`. Reject run length 257 rather than splitting or truncating. Tag 2 emits `u` and lowercase hexadecimal scalar digits with no padding. Flush a pending ASCII run before any other tag and at EOF. Tag 0 consumes no token position. Consecutive terms from this projection have position increment 1 even across punctuation. No case-folding outside ASCII, synonym injection, normalization, prefix, wildcard, stopword or query-language parsing. An argument such as `A OR B` becomes three literal terms. A query containing no terms is invalid. A stored chunk containing no terms is retained and contributes no lexical match.

Index each chunk separately. The primitive lexer operates on ≤4096 scalar values. Text narrows this to ≤1024 and 1–64 emitted tokens. Standalone SearchFormat.tokens rejects invalid scalars with INVALID and excess input with LIMIT. Constructor shape errors are IllegalArgumentException, including a structurally invalid Text. If a complete document is divided through a word or phrase, v1 does not promise that every possible phrase remains visible. The indexing host selects sufficient overlap before publishing. Return the original immutable chunk locator. For Lucene use synthetic offsets `[i,i+1)` in token ordinal units with final offset equal to count. They are internal stream bookkeeping. Only DOC-01 scalar offsets can be returned to a consumer. Do not calculate an original source range from an engine byte offset.

### 2. Frame layout, hash keys and validation order

Use the DOC-01 framing `F` of a single strict UTF-8 string prefixed by four unsigned big-endian length bytes. All integer values, schema numbers, counts and optional flags use framed decimal notation. The strings 0 and 1 are the only allowed optional flags. Bounded decode rejects a sign, noncanonical leading zeros, overflow, wrong length, malformed encoding and trailing bytes. Four-byte lengths are unsigned, compared to the remaining bounded byte count **before** allocation. The following rows list successive fields. A nested record expands in place, with no class names.

| Object | Exact order |
| --- | --- |
| Scope | domain, partition, epoch |
| Profile | engine name, analyzer, model presence flag, model if present, dimensions |
| IndexSpec | Scope, Profile. The SQL spec blob is F(1) followed by expanded IndexSpec. Lucene commit data stores the schema number separately. |
| Payload | F(1), chunk ID, document domain, source ID, revision, rawHash, mediaType, parser, profileHash, textHash, page, block, start, end, quote, prefix, suffix |
| Embedding | model, value count, each component as eight lowercase hex digits of Float.floatToRawIntBits. Preserve negative zero. Nonfinite values rejected before framing. |
| Batch digest input | search-batch-v1, Scope, Profile, operation ID, expected generation, total mutation count, then the ordered mutation records |
| Replacement | upsert, expanded DocumentVersion, entry count, each expanded Chunk **without payload schema field**, embedding presence, optional expanded Embedding |
| Deletion | delete, domain, source ID, new revision |

scopeHash hashes only expanded Scope. profileHash hashes expanded IndexSpec, excluding the schema field. requestHash hashes the entire batch digest input. All three yield 64 lowercase SHA-256 hex characters. The 32 MiB batch ceiling applies to that exact expanded preimage. Preflight via checked long addition, streaming into the hash after validation. Sort combined mutations by ASCII source ID once the domain has been fixed, entries by ASCII chunk ID. Empty replacement means a live source with zero rows. Reject duplicate (domain, source ID) within and across operations regardless of revision, duplicate chunk IDs, mismatched versions, undeclared embedding or missing vector. A rejected mutation leaves the previously staged batch unchanged. When an explicitly scoped Search operation receives a different domain, deny before storage. Standalone requestHash reports INVALID for the same input because it has no authorization context.

For every SQL hit, read source and rev from the final two selected columns in that order. Lucene must use stored owner and versionKey in addition to cid doc values. Read all comparison fields in the result snapshot. A decoder verifies the payload size ≤65,536, schema, all shapes, recomputed DOC-01 identity and final position. Compare decoded ID and source revision against the row selected by the engine before releasing it. Recompute the profile pairing and ensure the requested version and scope still match. Treat an invalid stored payload as CORRUPT and stop the response. A hash collision or contradictory row is never resolved by taking an arbitrary first row. Payload integrity relies on trusted storage and restricted writers. A chunk hash intentionally omits context. It cannot establish that a prefix is authentic. A caller must still revalidate a citation against the original source.

### 3. Transaction fence and durable outcomes

Local begin reserves one slot by atomic transition. It does not hold a JDBC connection while the caller builds a batch. Each successful synchronous mutation belongs to the original thread. Reject foreign threads or duplicate operations with INVALID and any mutation after seal with CLOSED. A single close or commit transition wins by compare-and-set. Commit works from an immutable snapshot. Empty commit seals and aborts with INVALID. The exclusive persistent writer fence below is required in addition to the in-memory slot.

```text
commit(frozen):
    verify WRITE, cancellation, deadline and spec
    acquire persistent writer fence with remaining time
    read receipt under this fence
    if present and digest equal: reauthorize, return original receipt
    if present and digest differs: fail CONFLICT
    if actual generation != expected: fail CONFLICT
    if generation == Long.MAX_VALUE: fail LIMIT
    validate every new revision > durable head for that source
    replace images, upsert heads including tombstones
    append one receipt at generation + 1 and advance header
    verify WRITE and time again
    mark COMMIT_SENT before calling the engine's durable commit
    complete or reconcile the commit
    release engine locks and local slot, reauthorize before response
```

Each row applies independently of the engine.

| Cut or failure | Required behavior |
| --- | --- |
| Before fence or staging failed | No durable changes. For pre-effect capacity use BUSY, bad shape INVALID, denied capability DENIED, cancelled request CANCELLED, elapsed timeout DEADLINE. |
| After replacing rows but before COMMIT_SENT | Roll back the entire transaction or writer. If rollback cannot be confirmed quarantine the writer and reopen through reconciliation. No success from buffered rows. |
| At or after COMMIT_SENT with transport, process or cancellation uncertainty | Mark IN_DOUBT to authorized observers. Preserve operation ID and digest. Do not allocate a new ID or automatically resubmit. Reopen the durable store under a new exclusive fence and inspect the same receipt. |
| Durable state visible but disclosure revoked | Keep the committed rows and receipt. Return DENIED. Only a newly authorized RECONCILE lookup can disclose the outcome. |
| Receipt exists with matching hash | Return the stored operation ID, hash and generation. The original request's expected generation can now be stale. Replaying does not increment generation. |
| Receipt missing after fencing | Return empty only when the previous transaction can no longer commit. Re-submit the same bytes only on an explicit caller decision and with live WRITE authority. A competing newer revision still wins. |
| Broken signature, duplicate receipt generation, missing contiguous generation, orphan payload or contradictory heads | CORRUPT. Stop admissions. Rebuild from verified sources in another location. No inferred success or mutation of damaged evidence. |

Keep the local writer slot until rollback or durable resolution, or fail future mutation admission with IN_DOUBT while quarantined. An uncertain operation must be reconciled before handling new writes. Release locks before completing observer futures. When checks coincide before the commit fence, prioritize DENIED, then CANCELLED, then DEADLINE. A thrown cancellation callback is CANCELLED and a thrown policy callback is DENIED.

Use a contiguous generation chain beginning at 1, retaining all receipts for a live incarnation. Validate uniqueness, count and min/max on reopen. Generation 0 requires no receipts. Retain immutable versioned source data externally. Tombstones outlive deleted payloads. Failure to persist an administrative diagnostic can never turn an unknown commit into a successful one.

### 4. Query snapshots, cursor races and disclosure

Use one deadline measured as monotonic elapsed time including admission and queueing, 30 seconds maximum. Reserve one of 16 reader permits before dispatch. Return BUSY on exhaustion and release permits on executor rejection, error, cancellation, timeout and success. Callbacks and policy hooks may not run an unbounded operation on an engine thread. The host supplies live Policy bound to the grant epoch, including a release-of-data decision serialized with revocation. Linearize policy authorization at the final affirmative permits call. Hold no map or engine lock across it. A host requiring stronger delivery guarantees must itself fence output delivery in the same revocation service. Never use a stale permit cached before a long read.

Query evaluates only the caller's physical partition. Narrow by exact versions **inside** the engine before limiting. For explain require QUERY and EXPLAIN. Use the same topK sorted set and return empty outside it, regardless of page size. A live query takes one committed generation. Cached continuation verifies the current generation afresh. The final generation check is the read linearization point. A commit completing later may be ordered after the response. A caller starting after commit acknowledgement must observe the newer generation. An in-flight query that read the old generation must compare it again at release and fail STALE if a new generation already won.

Store only the bounded encoded topK results, next index, digest of normalized Query, bound grant reference, scope, per-open incarnation, generation and creation time. Normalize Text using its term sequence, retaining duplicates and order for phrases, sorting and deduplicating non-phrase tokens. Normalize Nearest with the embedding frames. Include version filters sorted by domain then ID, topK and pageSize, in the query digest with domain `search-query-v1` and a predicate tag. Encoded hit cost equals payload length plus four-byte length, one score-kind byte and eight bytes of score, using raw double bits. Charge all serialized metadata against the 16 MiB aggregate. No unbounded object graph retained in parallel.

```text
page(token):
    require QUERY before all lookups
    decode canonical 43-character unpadded base64url to 32 random bytes
    locate token under short lock, reject foreign grants without spending it
    pin expected generation and copy only bounded page offsets
    release map lock, read live generation, recheck grant and time
    enter short lock, verify same entry and unexpired absolute lifetime
    compare generation, invalidate stale entry without returning content
    consume token once and rotate only if another nonempty page remains
    leave lock, double-check disclosure, return page or fail closed
```

Use a cryptographic random source initialized at runtime and reject a generated token collision before insertion. An invalid, consumed or unknown token gives EXPIRED to an authorized caller. A retained generation mismatch gives STALE. A known foreign token gives DENIED and remains available to its owner. A concurrent successful advance invalidates all other attempts with the same token. Set the cache age at initial query admission and account by framed lengths of scope, grant reference, digest, incarnation, generation, monotonic creation timestamp, index, count, plus the 32 token bytes and encoded hits. Use 32 random bytes as a lowercase hexadecimal incarnation, 64 lowercase hexadecimal digits for the request digest and unsigned decimal for the raw monotonic timestamp bits. Snapshot failures leave no partial token visible. Never extend the original 60-second lifetime on rotation. Evict least recently used complete entries, never a fragment of a result. If the final grant fails, revoke the entire remaining snapshot including any rotated token. No tokens survive process restart.

### 5. Backend algorithms and concrete bindings

**SQLite.** Use [SQLiteConfig](https://github.com/xerial/sqlite-jdbc/blob/fa41ae0cbb712f4bb79843aa58e6b0a453e82060/src/main/java/org/sqlite/SQLiteConfig.java). Its defaults include CREATE and OPEN_URI. Validate the absolute local path and parent before connection, then explicitly clear SQLiteOpenMode.CREATE and SQLiteOpenMode.OPEN_URI on the writer after selecting READWRITE. Reject ambiguous path syntax and verify file identity again. Disable loadable extensions, require WAL and set synchronous FULL per writer. Use read-only connections for queries with bounded busy timeout. Keep the explicit BEGIN IMMEDIATE transaction path in JDBC auto-commit mode with SQL COMMIT/ROLLBACK statements, avoiding a nested implicit transaction. Verify actual packaged FTS5 by executing a bounded read before serving.

For each prevalidated source perform terms deletion via the by_source index **before** deleting chunks. Insert a replacement using `INSERT INTO chunks(cid,source,rev,payload) VALUES(?,?,?,?) RETURNING rid`. Close that result and insert the corresponding FTS row with that exact rid before processing the next entry. Update heads via `ON CONFLICT(source) DO UPDATE` guarded by increasing revision. Verify one changed row per source, then one row on the header CAS `UPDATE state SET generation=? WHERE singleton=1 AND generation=?`. Unique receipt insertion, header update and FTS mutations share one commit. Verify two anti-joins on rowid in the audit fixture and run `INSERT INTO terms(terms) VALUES('integrity-check')` on the disposable audit copy. SQLite WAL and rollback requirements follow [transaction behavior](https://sqlite.org/lang_transaction.html).

Use [FTS5 BM25](https://sqlite.org/fts5.html#the_bm25_function) without weights or custom ranking. Feed only pre-encoded terms. For a phrase quote the entire sequence. For independent terms deduplicate and join individually quoted terms by AND. Its sign favors ascending order. A common phrase on the three-row fixture gives −0.000001, two common terms −0.000002. Never compute Lucene relevance by rescaling this score.

**Lucene.** Reuse [IndexWriter](https://github.com/apache/lucene/blob/e9bf7d4ff571ccd9271c8c7d24943418f5c2ad52/lucene/core/src/java/org/apache/lucene/index/IndexWriter.java) and the directory's exclusive writer lock. Retain one writer per open writable store. A second writable open blocked on this lock returns BUSY. Entry cancellation does not interrupt a thread holding a shared NIO channel. Replace the owner's head and chunks through one updateDocuments block. A tombstone block contains a single head. Include receipt as an owner-free document and set commit user data before explicit commit. Store owner and version keys as indexed StringField values with Store.YES and store the payload for independent checking. Never use an internal document number as persistent ID. Reconciliation after a failed commit opens the last durable DirectoryReader with a new exclusive writer lock. Receipt and header must agree.

Use a custom TokenStream consuming SearchFormat.tokens, call clearAttributes for every token and reset index to 0 on reuse. All canonical terms are ASCII and well below Lucene's length limit. Request score computation on a compound sort. [Lucene BM25Similarity](https://github.com/apache/lucene/blob/e9bf7d4ff571ccd9271c8c7d24943418f5c2ad52/lucene/core/src/java/org/apache/lucene/search/similarities/BM25Similarity.java) uses IDF `ln(1+(N−df+0.5)/(df+0.5))` and term contribution `weight−weight/(1+frequency/K)`, with `K=1.2×(0.25+0.75×length/averageLength)` using the engine-decoded norm. Use its actual float computation and losslessly widen to double. Never recompute or round for sorting. Phrase scoring is the engine's zero-slop phrase query. Retain one reference to the current reader. Acquire leases with tryIncRef, verify published identity again and retry on swap. Decrement in finally. After successful commit, publish the new reader under the generation barrier, then release the previous publisher reference. A refresh error blocks reads until reopened.

**PostgreSQL.** Use one schema per scope/profile, constant schema identifiers selected by trusted deployment and pre-provisioned roles. Complete the vector table defined above with the following v1 tables. Qualify all data statements against the selected immutable namespace. On this profile the three-dimensional fixture is a concrete instantiation. Never run privileged changes through the Search API.

```sql
CREATE TABLE state (
  singleton smallint PRIMARY KEY CHECK (singleton=1),
  scope_key text COLLATE "C" NOT NULL,
  spec bytea NOT NULL,
  generation bigint NOT NULL CHECK (generation>=0)
);
CREATE TABLE heads (
  source text COLLATE "C" PRIMARY KEY,
  scope_key text COLLATE "C" NOT NULL,
  rev bigint NOT NULL CHECK (rev>0),
  deleted boolean NOT NULL
);
CREATE TABLE receipts (
  op text COLLATE "C" PRIMARY KEY,
  scope_key text COLLATE "C" NOT NULL,
  hash text COLLATE "C" NOT NULL,
  generation bigint NOT NULL UNIQUE CHECK (generation>0)
);
```

On all four tables install a scope constant CHECK, ENABLE and FORCE ROW LEVEL SECURITY and the corresponding USING and WITH CHECK policy per designated role. Grant SELECT on all four, UPDATE(generation) on state, INSERT/UPDATE on heads, INSERT on receipts and INSERT/DELETE on chunks. Revoke default database TEMPORARY from PUBLIC in the isolated fixture and grant only the required USAGE on the approved schemas. The application role must lack table ownership, schema creation, temporary-table creation and the ability to switch to privileged roles. Remove PUBLIC grants to writable schemas and verify a read-only extension search path. Use `SHOW server_version_num`, pg_extension, pg_class, pg_policy and effective role/privilege checks plus the live cross-scope cases. Validate that pgvector operators resolve to the pinned extension. Connect with [pgJDBC verified TLS](https://jdbc.postgresql.org/documentation/ssl/). Never accept an unverified endpoint or a connection with preexisting uncommitted work.

Before each SQL transaction set the intended isolation, enter explicit transaction scope, then bind remaining whole milliseconds with `set_config('statement_timeout',?,true)` and `set_config('lock_timeout',?,true)`, min 1 ms with an independent deadline. Read generation and results in the same repeatable-read snapshot. Use the singleton row fence for writes and uncertain-receipt checks. SQLSTATE 55P03 maps to BUSY before commit, 57014 to the observed CANCELLED or DEADLINE, 42501 to DENIED, 40001/40P01 to a known-aborted conflict, and class 08 after COMMIT_SENT to IN_DOUBT. Any ambiguous status takes precedence over treating a failed connection as a rollback.

Bind the private copy via PGvector. Its [Java binary representation](https://github.com/pgvector/pgvector-java/blob/10a644487b7c438b6c18d8982dc2bc87b4560ab6/src/main/java/com/pgvector/PGvector.java) uses a big-endian 16-bit dimension, two zero bytes, then float32 values. The vendor constructor retains its input array. Copy on both sides of that boundary. Validate a double norm before statement preparation. Exact cosine distance is one minus the dot product divided by the product of norms. Rank using the **database** result, tie-breaking by C-collated ID. Use no approximate index, client-side post-filter or lookup that lacks scope binding. Verify the plan on the actual schema. Commit or roll back, restore JDBC properties and return a clean connection. On reset failure invalidate via Connection.abort on a separate bounded control executor and quarantine the connection instead of a normal pool return.

### 6. Migration, invalidation and rollback

Each rebuild has its own immutable destination identifier, schema, visibility epoch, profile hash, source high-water mark, verified generation and state `COPYING → REPLAYING → VERIFIED → ACTIVE → RETIRED`. Record checkpoints outside the new store in the host migration journal. Copy live sources and tombstones, re-authorize each source, process deterministic batches with durable receipts and replay later changes in revision order. Carry unresolved operations in the original route's reconciliation ledger. Never replay an old operation blindly against a fresh generation counter.

The host fences writes before cutover, drains the last source changes and verifies exact source-head, chunk-ID and deletion manifests. A changed embedding model requires an independent authorized embedding run. Never relabel persisted bytes. Swap the host route by CAS on previous epoch, profile and high-water mark. Invalidating the previous grant epoch and closing old cursors precedes exposure under the new scope. A crash during copy resumes from the last verified receipt. A crash at cutover consults the host's durable CAS result rather than timestamps. Rollback requires a still-authorized predecessor caught up through every intervening tombstone. Otherwise disable the route and complete a fresh rebuild. Remove old files only after leases expire and the retention owner permits it.

### 7. Independent binary observations

The 2026-12-16 Linux x64 disposable probe used `javac --release 25 -proc:none` and the same synthetic three-source inputs on JVMs 25.0.5.1+2-jvmci-25.6-b29 and 27.0.1.1+4-22, headless, heap 256 MiB. These observations supplement the Python SQLite mechanism check. Neither run used a Korda implementation or live application database.

| Mechanism | Observed results on both JVMs |
| --- | --- |
| SQLite JDBC 3.55.0.0, SQLite engine 3.55.0 | Temporary WAL file and FTS5 ASCII tokenizer. Phrase 中文 returned d3,d1 at −0.000001. Independent terms returned d3,d1,d2 at −0.000002. A deleted term row rolled back to a count of 3 and integrity-check completed. |
| Lucene Core 10.6.1 | NIOFSDirectory, explicit updateDocuments and generation 1 commit, four encoded tokens per row, one-position increments. Phrase d3,d1 and independent d3,d1,d2 each scored 0.12139216 in the printed float representation. No incubator Vector API enabled. |
| pgvector Java 0.1.6 and pgJDBC 42.7.15 | Local PGvector binary round-trip for [1.0,−0.0,−1.0] produced hex `000300003f80000080000000bf800000` and preserved signed zero. No live PostgreSQL server, RLS, TLS, SQL operator or transaction behavior was tested by this codec probe. |
| Category table | Raw JVM 27 yielded [963973,62,150077] and hash `01808e83137493f4740b52951e3273fe314463ca9340b2090c27d3695584e523`. This is a rejected generator output for scalar-v1. JVM 25 measured the accepted digest above. |

Observed binary JAR SHA-256 values for reproduction, separate from source archives and formal release verification, were SQLite `e3c658125a6faf6399baa84bb4418c739f4eab8266be9648c0c1a0df97ec2c0f`, Lucene `13a83b0285b887009bc9f5c02bef91638bf762dc43a74b612cb0cbcc8fe9606c`, pgvector `3ccd6a4114e9cbc9f811419bebf41df51d8963a742b7e495d51a7afc6c795504` and pgJDBC `9776fca62dfc84f312d5c1aff9791f6f3cf56d518a8eca4a3a8dca7a95ef8881`. All native, concurrency, isolation and product acceptance claims still require the execution matrix.

## Rehearsal decisions

### From validated values to a commit

Perform constructor checks in declaration order. Treat a Text lexical shape error as IllegalArgumentException even if the general-purpose lexer reports INVALID or LIMIT. Propagate a missing or invalid shipped bitmap as UNAVAILABLE. Validate a vector by converting each finite float to double exactly, accumulating the squares left-to-right in double and applying StrictMath.sqrt once. Do not round the norm to float, clamp a small vector or collapse signed zero in hashes. In a lexical upsert run tokens on every quote **before** staging. A 257-character ASCII run in an otherwise valid DOC-01 chunk fails LIMIT. A punctuation-only chunk is valid and retained with zero tokens. A vector upsert never invokes the lexical classifier. No partial source from the rejected operation enters the batch.

The reference batch oracle serializes entries inline. In particular the schema marker from encode belongs only on the stored payload. For each lexical replacement concatenate F(upsert), the eight version fields, F(entry count), and for each entry its chunk ID, the same eight version fields, the seven locator fields (page, block, start, end, quote, prefix, suffix) and F(0). Vector entries substitute F(1) and the expanded embedding for this final F(0). Do not represent the ordered replacements and tombstones as two lists. Include one total count, use canonical source order and do not append a trailing empty deletions count. A changed sign bit in a zero component changes the mutation identity even when the ranking is identical.

After seal compute the final digest over the frozen values. Until COMMIT_SENT use the remaining budget from begin. For a lock wait use the smaller of 1000 ms and the remaining whole positive milliseconds, with an independent deadline check. If less than 1 ms remains, do not enter a blocking call. A lock timeout before the absolute deadline is BUSY. An expired deadline wins over a concurrent lock-timeout observation. A shorter wait may be injected in a test-only fixture. Exceptions after COMMIT_SENT use the transaction recovery table. Never reinterpret COMMIT_SENT as a known rollback. For SQL allow multiple handles but serialize physical writes at the database fence. Lucene reserves the directory on writable open. The test distinction between intra-handle BUSY, an open conflict and stale-generation CONFLICT is deliberate.

### Exact query and cursor bytes

Normalize the predicate to one of three literal tags. Hash the following ordered fields, all using F with no implicit list counts besides those shown. Use the term bytes emitted by SearchFormat. The digest excludes grant, scope and store because they are bound separately in the private cache key. Never expose the digest as a bearer cursor.

```text
query = F(search-query-v1) predicate F(versionCount) sortedSources F(topK) F(pageSize)
terms predicate = F(terms) F(distinctCount) distinct ASCII-sorted framed terms
phrase predicate = F(phrase) F(count) framed terms in encounter order
nearest predicate = F(nearest) expanded Embedding
source = F(domain) F(id) F(revision)
```

Charge the exact concatenation of expanded Scope, F(grant), F(query digest), F(incarnation), F(generation), F(unsigned raw creation nanoseconds), F(next zero-based hit index), F(total cached hits), unframed 32-byte token and all ranked hits. Each hit is u32be(payload bytes) followed by payload, one unsigned byte (1 SQLite, 2 Lucene, 3 cosine), then the 64 raw bits of the binary64 score in eight big-endian bytes. Use the widened Lucene float. This is cache accounting, never an on-disk format or API. Retain the entire result until the last page. Recompute the charge on rotation, permitting digit-width changes in next index. The absolute cap is 16777216 bytes and 128 entries. At the same monotonic instant, order by successful installation or successful rotation under the single cache lock. A failed lookup, stale token or foreign grant cannot refresh LRU. Purge expired entries before capacity eviction. On rotation atomically remove the old token, evict oldest others until both limits fit, then append the new token as newest. A generated collision includes the just-consumed token. Try at most eight draws under that lock, then fail UNAVAILABLE and invalidate the snapshot rather than looping. Never return an immediately repeated token.

At initial query release, use a fresh generation observation after materializing bounded hits. On SQL backends close the result transaction and read the header on the authoritative writer database in a fresh snapshot. Reading it again inside the earlier repeatable-read transaction is insufficient. Lucene checks the currently published reader generation under the swap barrier. A changed generation gives STALE with no hits or cursor. Complete the final permission decision after that comparison. Grant failure returns DENIED. A commit after the comparison may be ordered after the read. The same check applies to explain. For an existing continuation validate a fresh generation before consuming the token. Never keep a database snapshot alive during an inter-page wait.

### Data consistency and backend boundaries

**SQLite.** In a consistent committed audit snapshot run both anti-joins and FTS integrity verification, then scan live payloads by rid. For each decode the chunk, require cid, source, revision, current LIVE head and exact canonical reconstruction of terms.tokens = ASCII-space join of tokens(quote). The empty token projection is the empty string. Reject NULL, any byte difference or tombstoned head as CORRUPT. Stream one row at a time without a second in-memory index. Run the semantic check before admitting a rebuilt or restored store and on an isolated copy for qualification. At ordinary open verify the committed header, receipt set and both directions of row ownership. On a selected result also retrieve terms.tokens in that same statement as a final comparison column and repeat semantic validation before disclosure. Missing hits from a mismatched index require the full audit. Quarantine a failing copy for a rebuild from source. Never repair mismatched terms from the query process.

**Lucene.** Use the same BM25Similarity on writer configuration and each searcher. Set OpenMode.APPEND for normal open, SerialMergeScheduler and TieredMergePolicy with setForceMergeDeletesPctAllowed(0.0). After all replacement blocks and receipt insertion, flush and invoke forceMergeDeletes(true) before the final permission check and explicit commit if a live source was replaced or removed. A new source with no previous owner needs no forced merge. Treat a merge error as a precommit failure and roll back. No independent maintenance commit or concurrent compactor may rewrite scores within one declared generation. On open and refresh require zero numDeletedDocs on the committed reader before publishing. If not, return CORRUPT and require a separately built clean store. If an earlier merge during a write exceeded the budget, finish quiescing the writer and abort rather than making an unbounded commit. This exact-score contract trades higher replacement cost for a stable authorized corpus. Benchmark replacement-heavy workloads independently. Avoid this adapter where the required update budget cannot be met.

For auditing Lucene use stored kind, owner, versionKey, cid doc value, revision, deleted bit and receipt op/hash/generation fields. Scan the committed reader only. A chunk must have a LIVE owner, payload ID equal to cid and recomputed H(source) equal to versionKey. A head may have no chunks, but exactly one head exists for every referenced owner, including tombstones. Header specBytes must decode exactly to the schema-1 SQL spec blob, not merely to a matching hash. Verify kind and op are indexed and stored, rev/generation stored as signed longs and deleted as integer 0/1. Integrity audits cover nondisclosed rows too.

**PostgreSQL.** Pin the database role, tenant schema and extension schema in host configuration. The factory receives only a DataSource. Provision exactly two entries in current_schemas(false), the trusted tenant schema first and vec_ext second. Resolve the name from the authenticated connection on each borrow. Require exact membership of the deployed schema and role pair in the trusted pool configuration and validate all effective privilege and scope proofs before use. Only the fixture mappings reader_writer_e→east_idx and reader_writer_w→west_idx are used in SR05. Never derive identifiers from caller scope or grant. Restrict deployed identifiers to lowercase ASCII letters followed by lowercase letters, digits or underscore, length ≤63. Quote verified identifiers and use schema-qualified tables. The extension type and operator must resolve to vec_ext, use OPERATOR(vec_ext.<=>) for live queries. Never admit a preexisting temporary schema shadowing a referenced object. Use pg_catalog functions for session inspection. A pool unable to certify the mapping or evict a failed physical reset is not eligible. The 30 s open deadline and each operation deadline include acquisition. Cancel a delayed acquisition logically, return a late unused connection only after a clean reset, and never schedule a statement on it.

### Independently reproduced failures

Linux x64, Java 27 with release 25 fixtures. With sqlite-jdbc 3.55.0.0, replacing the matching FTS content by another valid token stream at the same rowid still passed the FTS integrity command and both anti-joins. An independent semantic comparison detected exactly one mismatched row. In Lucene 10.6.1 a one-term 100-row fixture with two matching rows retained an IDF contribution after deleting one match. Before expunging, an engine reader returned 1.68129 for the remaining match. A test-only maintenance commit with unchanged generation and no logical edit returned 1.90896. Performing the expunge before the logical commit stabilized both reads at 1.90896. A pgvector 0.1.6 Java wrapper reflected mutation of its caller array, requiring the defensive copy above. A fresh Java DataOutputStream and independent Python struct.pack oracle reproduced SR01 byte-for-byte hash values. These checks cover isolated mechanisms only. No live PostgreSQL service, permissions, native artifact or Korda implementation was exercised.
