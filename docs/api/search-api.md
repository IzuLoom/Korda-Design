# search-api · Scoped search declarations

SEARCH-01 · Public declarations · Java 25 · native required. Direct API input `io.github.izuloom.korda:documents-api` at the exact public version specified by the graph lock. No engine dependency. These declarations exist for compilation review. Throwing bodies are never implementations. Each public top-level declaration owns a same-named source file. There are no public nested types, convenience overloads, setters or implicit profiles.

## Shared value and error semantics

A record exposes its public canonical constructor and all field-named accessors with the precise component types in declaration order. Every value, including each collection element, key and nested value, is required unless represented by an explicit Optional. Reject null arguments and elements with NullPointerException. Invalid local value shapes throw IllegalArgumentException before storage access. Construct immutable snapshots of collections, copy byte inputs and return fresh encoded bytes. Record equality and hashing use ordinary record semantics. The supplier in Call is borrowed and compared by its own equality. Override record toString to emit the simple type name only. The only enum methods beyond the constants are the standard values() and valueOf(String). Persist enum names exactly, never ordinal numbers. Validate enum coverage, record constructor and accessor identity, copies, equality, exceptions and redaction with S-A1/A2 and the first consumer of every adapter.

Unless a narrower limit is given, IDs are ASCII `[A-Za-z0-9_-]{1,96}` and hashes are 64 lowercase hexadecimal digits. Domain and source IDs are DOC-01 IDs. Collection order is significant except for explicitly sorted or set-valued inputs. No result grants further access. No implicit vector generation, database connection, human identity, scheduler or paid service.

## Engine, policy and calls

```java
package io.github.izuloom.korda.search;

public enum Engine { SQLITE, LUCENE, PGVECTOR }
```

```java
package io.github.izuloom.korda.search;

public enum ScoreKind { SQLITE_BM25_ASC, LUCENE_BM25_DESC, COSINE_DISTANCE_ASC }
```

```java
package io.github.izuloom.korda.search;

public enum Right { QUERY, EXPLAIN, WRITE, RECONCILE }
```

```java
package io.github.izuloom.korda.search;

public record Scope(String domain, String partition, long epoch) {
    public Scope { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

import java.util.Optional;

public record Profile(Engine engine, String analyzer, Optional<String> model, int dimensions) {
    public Profile { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

public record IndexSpec(Scope scope, Profile profile) {
    public IndexSpec { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

import java.time.Duration;
import java.util.function.BooleanSupplier;

public record Call(String grant, Duration timeout, BooleanSupplier cancelled) {
    public Call { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

public interface Policy {
    public boolean permits(String grant, Scope scope, Right right);
}
```

| Member family | Constructor constraints, accessor meaning and Javadoc | Coverage |
| --- | --- | --- |
| Engine, ScoreKind, Right | One engine per store. SQLite and cosine rank ascending. Lucene ranks descending. Resolve equal scores by ASCII chunk ID ascending. Rights are distinct. Query permission never implies write or reconcile. | S-02, S-03, S-08, S-P2 |
| Scope, IndexSpec | Domain and partition are independent IDs, epoch strictly positive. All components frozen per store. An identity change requires a new authorized store. The same grant cannot expand the scope. | S-03, S-07, S-P3 |
| Profile | SQLITE and LUCENE require analyzer `scalar-v1`, empty model and dimensions 0. PGVECTOR requires `cosine-v1`, an immutable model ID and dimensions 1–2000. No normalization of user names. | S-A1, S-06, S-P2 |
| Call | Opaque grant reference, positive timeout up to 30 seconds, nonblocking cancellation supplier. Retain supplier, do not cache its answer. Explicit false continues and true requests cancellation. Treat a failing supplier as cancellation. No restart authority. | S-03, S-06 |
| Policy.permits | Synchronous, thread-safe, host-implemented and fail-closed. False or runtime exception denies. Check entry, before storage work, immediately before committing and before every response. Bind the supplied grant, exact scope including epoch and requested right. Serialize final delivery against grant revocation. | S-03, S-06, S-08, S-P3 |

## Entries, write identity and query results

```java
package io.github.izuloom.korda.search;

import java.util.List;

public record Embedding(String model, List<Float> values) {
    public Embedding { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

import io.github.izuloom.korda.documents.Chunk;
import java.util.Optional;

public record Entry(Chunk chunk, Optional<Embedding> embedding) {
    public Entry { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

public record Batch(String operationId, long expectedGeneration) {
    public Batch { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

public record Receipt(String operationId, String requestHash, long generation) {
    public Receipt { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

public sealed interface Predicate permits Text, Nearest {}
```

```java
package io.github.izuloom.korda.search;

public record Text(String literal, boolean phrase) implements Predicate {
    public Text { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

public record Nearest(Embedding vector) implements Predicate {
    public Nearest { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

import io.github.izuloom.korda.documents.Source;
import java.util.Set;

public record Query(Predicate predicate, Set<Source> versions, int topK, int pageSize) {
    public Query { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

public record Score(ScoreKind kind, double value) {
    public Score { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

import io.github.izuloom.korda.documents.Chunk;

public record Hit(Chunk chunk, Score score) {
    public Hit { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

import java.util.List;
import java.util.Optional;

public record Page(long generation, List<Hit> hits, Optional<String> cursor) {
    public Page { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.search;

public record Explanation(String chunkId, long generation, Score score, Profile profile) {
    public Explanation { throw new UnsupportedOperationException(); }
    @Override public String toString() { throw new UnsupportedOperationException(); }
}
```

| Member family | Constructor constraints, accessor meaning and Javadoc | Coverage |
| --- | --- | --- |
| Embedding, Entry | Values list length 1–2000 in model order. Finite floats, Euclidean norm in [0.000001, 1000000] via double arithmetic. Preserve signed zero bits in hashing. At mutation validate exact model, dimension and chunk ID. Lexer requires absent embedding. Vector engine requires present embedding. | S-A1, S-P2 |
| Batch | Opaque operation ID unique to this store. Nonnegative signed 64-bit expected generation. New store starts at 0. No automatic generation lookup or increment on retry. | S-01, S-05 |
| Receipt | Same operation ID, canonical request hash and strictly positive durable generation. An identical accepted retry reproduces this value. | S-01, S-05, S-P3 |
| Predicate, Text, Nearest | Exhaustive alternatives. Text accepts 1–1024 scalars and 1–64 derived tokens. Constructor validates grammar and term limits as shape errors. True requires a consecutive phrase, false an intersection of distinct tokens. Nearest takes one verified embedding in the store's model. A structurally valid predicate for another engine yields UNSUPPORTED on query. | S-A2, S-02, S-08, S-P2 |
| Query | Empty version set means all currently permitted live documents. At most 256 exact versions, no repeated (domain,id) pair, one domain. An out-of-scope source fails DENIED. Apply filters before ranking. Require `1 ≤ pageSize ≤ topK ≤ 100`. | S-02, S-03, S-04, S-P2 |
| Score, Hit | Finite score plus engine-bound direction, immutable authorized chunk. Preserve exact engine score, no cross-engine arithmetic by raw value. | S-02, S-P2 |
| Page | Generation ≥0, zero to requested pageSize hits in rank order, at most 100, unique IDs, one score kind. Cursor present only if there is another nonempty page in the bounded result. Cursor is 32 random bytes in canonical unpadded base64url, 43 characters. | S-01 through S-04 |
| Explanation | Exact chunk ID hash, nonnegative generation, profile and matching score kind. No arbitrary engine diagnostic, count or unrelated row. | S-02, S-04 |

## Framing and tokenization

```java
package io.github.izuloom.korda.search;

import io.github.izuloom.korda.documents.Chunk;
import io.github.izuloom.korda.documents.DocumentVersion;
import io.github.izuloom.korda.documents.Source;
import java.util.List;
import java.util.Map;
import java.util.Set;

public final class SearchFormat {
    private SearchFormat() { throw new UnsupportedOperationException(); }
    public static List<String> tokens(String input) { throw new UnsupportedOperationException(); }
    public static byte[] encode(Chunk chunk) { throw new UnsupportedOperationException(); }
    public static Chunk decode(byte[] payload) { throw new UnsupportedOperationException(); }
    public static String scopeHash(Scope scope) { throw new UnsupportedOperationException(); }
    public static String profileHash(IndexSpec spec) { throw new UnsupportedOperationException(); }
    public static String requestHash(IndexSpec spec, Batch batch,
                                     Map<DocumentVersion, List<Entry>> replacements,
                                     Set<Source> deletions) { throw new UnsupportedOperationException(); }
}
```

All six operations are pure and thread-safe. They use the pinned scalar category table and DOC-01 framed UTF-8 fields. They perform no I/O or implicit authorization. The public surface exposes no mutable retained state.

| Method | Exact result and failures | Coverage |
| --- | --- | --- |
| tokens | Input is raw query or one chunk, maximum 4096 scalars. Empty input yields an empty list. Reject NUL and unpaired surrogates with INVALID. Reject excess size or ASCII runs over 256 with LIMIT. Emit maximal ASCII alphanumeric runs as `a` plus lowercased ASCII. Emit every other Unicode letter, mark or number as `u` plus lowercase hex scalar without leading zeros. Other scalars delimit without adding positions. Preserve order and repetitions. | S-A2, S-L2 |
| encode | Prepend schema field 1 and frame expanded Chunk components including contexts in declaration order. Emit a fresh array at most 65,536 bytes. Exceeding it raises LIMIT. | S-A2/A3 |
| decode | Reject excess length before copying, decode strict UTF-8 into a fresh validated Chunk, require canonical fields, valid hash and exact end of input. Any invalid persisted bytes, including overlength or trailing data, yield CORRUPT. | S-A2, S-06 |
| scopeHash | Apply H from DOC-01 to domain, partition, epoch in that order. | S-A2, S-P3 |
| profileHash | Apply H to the entire IndexSpec, including scope then engine, analyzer, framed optional model and dimensions. No profile-only shorthand. | S-A2, S-L1 |
| requestHash | Apply SEARCH-01 batch framing including domain string `search-batch-v1`. Optional flags are framed decimal 0 or 1. All list counts are framed decimal integers. Sort mutations together by ASCII source ID, and each replacement's entries by chunk ID. Encode floats as eight lowercase hex digits of raw bits. Require one or more mutations. Duplicate source, wrong domain, duplicate ID, mismatched chunk version or profile yields INVALID. Size limits yield LIMIT. Do not read current store state. | S-A3, S-01, S-05 |

## Writer and search handles

```java
package io.github.izuloom.korda.search;

import io.github.izuloom.korda.documents.DocumentVersion;
import io.github.izuloom.korda.documents.Source;
import java.util.List;
import java.util.concurrent.CompletionStage;

public interface IndexWriterPort extends AutoCloseable {
    public void upsert(DocumentVersion version, List<Entry> entries);
    public void delete(Source tombstone);
    public CompletionStage<Receipt> commit();
    @Override public void close();
}
```

```java
package io.github.izuloom.korda.search;

import java.util.Optional;
import java.util.concurrent.CompletionStage;

public interface Search extends AutoCloseable {
    public IndexWriterPort begin(Call call, Batch batch);
    public CompletionStage<Optional<Receipt>> receipt(Call call, String operationId);
    public CompletionStage<Page> query(Call call, Query query);
    public CompletionStage<Page> page(Call call, String cursor);
    public CompletionStage<Optional<Explanation>> explain(Call call, Query query,
                                                          String chunkId);
    @Override public void close();
}
```

Search is thread-safe. Its one active writer stages mutations on the owner thread. Use a single writer fence per store, at most 16 concurrent reads per instance and the supplied bounded executor for I/O. No callback on a database lock-holding thread may re-enter Search. Translate rejected dispatch to UNAVAILABLE before effects. The monotonic call deadline begins at entry, or at begin for the entire write. Cancellation uses Call.cancelled().getAsBoolean(). Future abandonment never retracts durable work. Operational failure in a synchronous method throws SearchException. A method returning CompletionStage reports operational failure by exceptional completion with SearchException. Never expose partial read results.

| Member | Rights, state, ownership and test oracle | Coverage |
| --- | --- | --- |
| Search.begin | WRITE. Reserve the writer locally or fail BUSY. Return an empty BUILDING writer. No database mutation or receipt yet. Snapshot Call and Batch. | S-01, S-05 |
| IndexWriterPort.upsert | WRITE. Stage a complete immutable replacement without changing readers. Empty list is a live empty document. Each entry exactly matches DocumentVersion. Require one operation per source. Maximum 128 sources, 4096 entries and 32 MiB encoded per batch. Reject a bad mutation atomically without appending it. | S-A3, S-01, S-05 |
| IndexWriterPort.delete | WRITE. Stage a newer tombstone, count it as one source and keep the revision fence after deletion. Duplicate source within batch yields INVALID. | S-04, S-07 |
| IndexWriterPort.commit | WRITE. Seal once. Reject empty batch with INVALID. Reverify policy and hash under the store fence. Existing exact receipt wins before generation CAS. Different hash, stale CAS or non-increasing source revision gives CONFLICT. Reject generation exhaustion with LIMIT. Commit changes and receipt atomically. Resolve as COMMITTED, ABORTED or IN_DOUBT. Subsequent mutation or commit fails CLOSED. | S-01, S-04, S-05, S-P3 |
| IndexWriterPort.close | Idempotent. Discard an uncommitted BUILDING batch and release its reservation. If COMMITTING, leave its terminal stage and fence owner responsible for release. | S-05, S-06 |
| Search.receipt | RECONCILE. Return the durable matching operation under a writer fence. Empty only after proving no pending writer can commit that operation. If unresolved return IN_DOUBT, never unconditional replay permission. | S-01, S-05, S-P3 |
| Search.query | QUERY. Evaluate one committed, fully authorized snapshot with the exact selected profile. Sort and bound topK before returning the first page. Limit cache to 128 snapshots or 16 MiB encoded, evict least recently used until both hold. No unrequested total count. | S-01, S-02, S-08, S-P2 |
| Search.page | QUERY. Use a single-use token bound to grant, scope, normalized query, generation and store incarnation. Absolute TTL 60 seconds from initial query, no renewal. Consume atomically only after grant verification. Reject grant mismatch with DENIED, changed retained generation with STALE, missing, malformed, restarted, evicted or used token with EXPIRED. | S-03, S-04 |
| Search.explain | Require QUERY and EXPLAIN. Reexecute the same constrained topK query. Return an explanation only for an exact authorized match in that result, otherwise empty. Denial takes precedence over absence. | S-02, S-04, S-08 |
| Search.close | Idempotently reject new work with CLOSED, cancel reads, invalidate cursors and discard open BUILDING writers. Let submitted writes settle to deadline and preserve uncertain outcomes. Release all owned resources, retain borrowed executors and pools. Run close on an administrative thread. | S-05, S-06, S-L1, S-P3 |

## Stable failures

```java
package io.github.izuloom.korda.search;

public enum Reason {
    INVALID, LIMIT, DENIED, CANCELLED, DEADLINE, CONFLICT, STALE,
    EXPIRED, UNSUPPORTED, BUSY, IN_DOUBT, CORRUPT, UNAVAILABLE, CLOSED
}
```

```java
package io.github.izuloom.korda.search;

public final class SearchException extends RuntimeException {
    public SearchException(Reason code) { throw new UnsupportedOperationException(); }
    public Reason code() { throw new UnsupportedOperationException(); }
}
```

SearchException accepts one non-null Reason. code() returns that exact value. The message is the stable enum name with no vendor cause, query, payload, count or grant. Enumerate and assert every member with S-A1, plus the negative fixtures S-03 through S-08. At a common check deny first, then observe cancellation and deadline. After a possible unconfirmed commit retain IN_DOUBT until reconciliation where disclosure is authorized. CANCELLED and DEADLINE are never proof of rollback. BUSY and known pre-effect UNAVAILABLE may be retried within a fresh grant and deadline. Other failures require correcting inputs, rebuilding a corrupt store, restoring capability or starting a newly authorized query.
