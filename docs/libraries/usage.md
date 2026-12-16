# Context capacity and model usage

USG-01 · revision 3 · candidate. This is a single contract split across two existing artifacts, with zero new Maven coordinates. Consumption is an observed fact. Capacity is a prediction about a particular request. Prices, automatic debits, entitlements, budgets in currency and refunds remain host operations.

## harness-api

The API owns `io.github.izuloom.korda.harness.usage`, a JDK-only package. Root IDs, CallContext, Cursor, Page, ContextQuery and Problem follow the harness contract. `S<T>` means `CompletionStage<T>`. Use distinct value records for model call, attempt and fact IDs. Immutable collections, Optional for absence and one authorization check per request and replay batch apply throughout. Only the host's trusted collectors obtain a writable sink.

```java
interface UsageService {
    S<ContextBudget> context(ContextQuery query, CallContext caller);
    S<CallUsage> call(ModelCallId id, CallContext caller);
    S<Page<AttemptUsage>> attempts(ModelCallId id, Cursor after, CallContext caller);
    S<UsageSummary> run(RunId id, RollupOptions options, CallContext caller);
    S<UsageSummary> session(SessionId id, RollupOptions options, CallContext caller);
    S<UsageBreakdown> breakdown(UsageQuery filter, CallContext caller);
    Flow.Publisher<UsageEvent> watch(UsageScope scope, Cursor after, CallContext caller);
    S<RawUsageRef> raw(UsageFactId id, CallContext auditor);
}
interface UsageSink {
    S<IngestResult> record(UsageObservation observation);
    S<CorrectionReceipt> correct(UsageCorrection correction);
}
```

### Trusted storage SPI

The public `UsageStore` lives in `io.github.izuloom.korda.harness.usage`. The host implementing it supplies the same instance to the ledger and durable builder. Query-only consumers never receive the store. SPI records and interfaces are public, immutable and non-null. A field marked optional is absent only when explicitly allowed below.

```java
interface UsageStore {
    S<StoreHead> head(String partition);
    S<StoreCommit> append(String partition, long expectedSeq, StoreEntry entry);
    S<List<StoreEntry>> read(String partition, long after, long through, int limit);
    S<Long> acknowledge(String partition, long expectedAck, long through);
    S<Void> flush(String partition, long through);
}
record StoreHead(int schemaVersion, boolean durable, long committed, long acknowledged) {}
record StoreEntry(long seq, String sourceId, String sourceDigest, UsageFactId factId,
                  long revision, Optional<UsageObservation> observation,
                  Optional<UsageCorrection> correction, Optional<UsageEvent> event) {}
record StoreCommit(boolean duplicate, long seq, UsageFactId factId, long revision) {}
```

One host-controlled opaque partition per tenant/application/provider family. Each observation binds an exact providerScope within that authorized family. Validate nonempty partition, schemaVersion 1 and `durable=true` for durable startup. Empty watermarks are zero. A writer reads head, catches up its projection and validates the observation or correction before append. Exactly one of observation and correction is present. Source ID includes its kind. Source digest is SHA-256 over canonical source bytes excluding local sequence, assigned revision and publication metadata. Check uniqueness before sequence CAS. Identical retransmission returns the original StoreCommit with duplicate=true and no new event. A changed digest for the same key fails with OBSERVATION_CONFLICT or REVISION_CONFLICT. For new entries require expectedSeq equal committed and seq equal expectedSeq+1, with checked arithmetic. A stale head fails STORE_CONFLICT. Re-read, revalidate and retry the mutation only, never the model request. Revision zero denotes a provisional record. Validate final and correction revisions by the ledger rules. An optional event is absent only for a corroborating input without a public change.

Atomically commit entry, source and fact indexes, current projection, head and pending outbox event. Resolve append only after durable commit. Read strictly in increasing sequence in (after,through] with 0 ≤ after ≤ through ≤ committed and limit 1–200. Missing retained required input fails STORE_GAP. Never skip a gap. A dispatcher reads after acknowledged, publishes pending events in order and advances acknowledged by CAS through the contiguous processed prefix, including entries with no event. Return the new watermark. Refuse stale or backward movement and acknowledgements beyond committed. Redelivery after interruption reuses event IDs. Flush waits until all local writes through the supplied committed watermark are durable, independent of subscriber demand. Timeout or I/O failure returns STORE_UNAVAILABLE and leaves durable outbox work pending. The host retains ownership of storage connections.

### Values and validation

| Public value | Fields and invariants |
|---|---|
| Count | `OptionalLong value, CountState state, String source, Instant asOf, Optional<String> reason`. UNKNOWN and NOT_APPLICABLE forbid value and require reason. ESTIMATED, COUNTED, CONFIRMED and DERIVED require a nonnegative value. Preserve explicit zero. Overflow or negative evidence is never clamped. |
| TokenVector | Counts for input, cachedInput, uncachedInput, candidateOutput, reasoning, providerToolPrompt, providerTotal, derivedTotal. Also immutable modality details, traffic class, optional first-hop prompt count and discrepancies. By-modality values and attribution overlap totals. |
| ContextComponent | kind, refId, estimatedTokens, modality, included, truncation, sourceVersion, measurementMethod, optional cache coverage. Treat residual overhead separately. |
| ContextBudget | modelRef, branchHead, inputLimit, outputLimit, combinedLimit, reservedOutput, safetyMargin, preparedInput, lastConfirmedPrompt, remainingInput, overflow, components, requestDigest, snapshotTime and confidence EXACT, UPPER_BOUND or UNKNOWN. Last confirmed input has its own time and digest. |
| AttemptUsage | Scope, modelCallId, attemptId, optional providerResponseId, operation, purpose, requested and resolved model versions, projectRef, location, status, tokenVector, timings, optional rawRef, revision, coverage and reasons. Status STARTED, STREAMING, SUCCEEDED, FAILED, CANCELLED or UNCERTAIN is independent from count validity. |
| CallUsage | modelCallId, originating runId, agentId, purpose, ordered attempt references, optional selectedResult, knownUsage and missingAttempts. The selected result does not replace failed attempts. |
| UsageSummary | Scope, half-open UTC time range, asOfSeq, observedAttempts, confirmedAttempts, unresolvedAttempts, knownTotals, provisional, coverage, byModel, byOperation and revision. Each field subtotal includes number known, missing and inapplicable. A missing breakdown can coexist with a confirmed provider total. |
| RawUsageRef | SDK type/version, API version, capture layer, WIRE_USAGE or SDK_SNAPSHOT, scoped object ID, SHA-256, access policy and expiry. Authorize independently of summary access. Never retain credentials, full response, file contents, prompts or private reasoning through this port. |
| CallTimings | UTC submittedAt, start, firstChunk, firstVisibleText, lastChunk and end where observed. Use local monotonic differences for durations. Separate queue, approval, provider, tool and execution references. Missing firstVisibleText is valid. Compute elapsed union for overlapping intervals, retain worker sums separately. |

`RollupOptions(includeChildren,asOfSeq,from,to)` defaults to children included, current committed watermark and unrestricted time. Filter by original attempted-at instant even for a late correction. `UsageQuery(scope,options,groupBy)` permits model, operation, purpose, agent and status. `UsageBreakdown` returns disjoint grouping keys, summaries and one snapshot watermark. Page by stable (attemptedAt, attemptId). Cursor binds watermark, filter and grant revision. `UsageScope` always carries namespace and session. A run scope additionally carries runId, a call scope additionally carries both runId and modelCallId. Reject modelCallId without runId. Emit typed UsageEstimated, UsageConfirmed, UsageCorrected and explicit coverage changes with stable event ID, scope sequence, fact ID, revision and value delta. Delivery follows the replay rules of the harness. Observers cannot initiate invoice adjustments.

### Admission arithmetic

1. Pin model and capability evidence. I, O and W denote independently documented input, output and combined limits. Never infer W by adding I and O. Validate nonnegative reserved output R and margin M, R ≤ O if known, and ensure the actual maximum output cannot exceed R on a shared window. Missing required evidence blocks a hard limit. Refuse negative available capacity even for an empty input.
2. Fingerprint the final ordered input, including selected history, summaries, system/developer rules, current input, memory, tool schemas and pairs, attached parts, skills, selected sources, cache references, exact model, region, options, versions and grants. Hash canonical metadata plus content digests. A cache entry marks coverage of a component, never a second copy of that component. Any bound change invalidates the count.
3. Editing estimates may use local estimates marked ESTIMATED. Cloud counting requires transfer permission. P is the complete official count for that exact request. If equivalent measurement is impossible mark incomplete and refuse hard admission. The sum of per-part estimates is not a substitute. Keep discrepancies against the latest confirmed prompt for diagnosis.
4. For independent input use B = I − M. With known combined and input limits use B = min(I, W − R) − M. With only W use W − R − M as an upper bound if other limits are unknown. Report remainingInput = max(0, B − P), overflow = max(0, P − B) with checked signed arithmetic. For ratios require a positive denominator and report P/I or separately labelled P/W. Overflow triggers policy truncation, then an optional metered compaction and a fresh count. If protected groups still overflow, refuse generation.
5. Refusal codes include INVALID_RESERVE, COUNT_INCOMPLETE, CONTEXT_OVERFLOW, TRANSFER_DENIED and ARITHMETIC_OVERFLOW. Preview results never increase a generation total. Count operations have separate observations. The projection never subtracts session usage from new capacity.

### Ledger and ordering

Partition by tenant/application and provider family. Include the exact provider scope (cloud project, region, backend and API version) in each fact key. Assign a modelCallId before a logical request, an attemptId per observed physical send, an observation ID per callback and a stable fact ID per (partition, providerScope, attemptId, operation). Request correlation travels with the invocation, including agent, parent run and purpose. Do not derive it from callback threads, text or the latest active run. Record an opaque coverage gap if the SDK hides individual sends. A logical SDK call with an aggregate but no attributable physical attempt is stored as unresolved evidence under the logical call, separate from confirmed physical subtotals.

`UsageObservation` contains its IDs, scope, source, source sequence, stream mode, observedAt, optional response ID, status, finality, vector, timings and raw reference. `UsageCorrection` supplies factId, correctionId, expectedRevision, replacement vector, source proof digest, time and reason. Both are trusted-only inputs. In one durable transaction:

1. Check scope, operation, count validity and grant. Insert observation ID with digest. Identical replays return `IngestResult(DUPLICATE,factId,revision)`. Same identity with different bytes produces OBSERVATION_CONFLICT and quarantine. A reliable provider ID can flag contradictory aliases for review, never silently merge unrelated attempts.
2. Retain latest cumulative snapshots by increasing source sequence. Add genuine deltas only if source mode is proven and each numbered chunk unique and contiguous. Gaps stay provisional. Unknown stream type stays ESTIMATED. Out-of-order previews never overwrite a terminal fact. A terminal execution status alone cannot confirm token usage.
3. Insert one authoritative terminal revision 1. Identical terminal reports across layers are duplicates. Divergent reports become discrepancies until a trusted correction. A late final report may complete a previously unresolved attempt. Failed or cancelled calls with final provider counts still contribute. Missing counts remain unknown.
4. Corrections compare expectedRevision to latest and append revision + 1. Deduplicate correctionId before comparing revisions. A stale conflicting correction returns REVISION_CONFLICT. Return `CorrectionReceipt(factId,revision,sequence)`. In the same commit update current index, emit an ordered outbox event and advance the watermark. Readers select the latest revision at or before their watermark. Rebuild projections from immutable revisions after failure. Applying a signed delta requires a unique (factId,revision) guard.
5. Aggregate the set union of attempt keys across parent and child runs. Attribute session membership at attempt creation. Shared branch history, retries of report delivery and deletion of a branch cannot duplicate or negate facts. Use `Math.addExact` and `subtractExact`. Overflow fails the affected subtotal with ARITHMETIC_OVERFLOW. Never emit wrapped totals. Report known, provisional and unresolved separately. COMPLETE requires proven attempt coverage and confirmed non-conflicting totals for the queried operation. Partial observations yield PARTIAL. With no reliable observations and potential sends use UNKNOWN. A known empty set is distinct from unknown.
6. Tombstone expired raw objects under retention policy and retain only permitted normalized evidence. Expired raw access returns GONE. Denied access does not reveal existence. A crash before ledger commit cannot yield an acknowledged confirmation. Rebuild failures block exact-use claims. Trace sampling is never a ledger input.

## harness-adk

Source audit on 2026-12-16 covered Google ADK Java 2.0.0 and Gen AI Java 2.7.0 Central sources. The [pinned Google type](https://github.com/googleapis/java-genai/blob/f498833df78e8ab91053eb809a4e9ef95dfdff8c/src/main/java/com/google/genai/types/GenerateContentResponseUsageMetadata.java) and [ADK stream aggregator](https://github.com/google/adk-java/blob/0539ae537803160efd2b5d77e1433f79b5e0a346/core/src/main/java/com/google/adk/models/StreamingResponseAggregator.java) establish field semantics and last-present metadata behavior. Neither proves cloud response completeness, retry visibility or successful deployment.

| GenerateContent metadata field | Normalized interpretation |
|---|---|
| promptTokenCount / cachedContentTokenCount | Input includes cache. Derive uncachedInput only if both are present and 0 ≤ cached ≤ input. An excess reports CACHE_CONFLICT. |
| candidatesTokenCount | All candidates together, regardless of selected text. |
| thoughtsTokenCount | Reasoning count only when reported. No reasoning content collection. |
| toolUsePromptTokenCount | Provider-reported tool prompt. Local tool output bytes and token attribution stay separate. |
| totalTokenCount | Authoritative providerTotal. When all four summands exist verify input + candidateOutput + providerToolPrompt + reasoning. Preserve disagreement and discrepancy. If total is missing expose only derivedTotal when all summands exist. |
| promptTokensDetails, cacheTokensDetails, candidatesTokensDetails, toolUsePromptTokensDetails | Per-modality dimensions, never additional summands. Preserve unknown labels where available. |
| trafficType and firstHopPromptTokenCount | Supplemental only. The SDK initialPromptTokenCount helper can fall back to the full count. Preserve absence explicitly. Detect continuation hops and mark coverage partial if unattributable. |

Use [CountTokens](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/model-reference/count-tokens) through `Client.models.countTokens(model,contents,CountTokensConfig)` including systemInstruction, tools and applicable generationConfig. The [SDK configuration](https://github.com/googleapis/java-genai/blob/f498833df78e8ab91053eb809a4e9ef95dfdff8c/src/main/java/com/google/genai/types/CountTokensConfig.java) has no arbitrary cached-content field. Verify effective equivalence after ADK request preparation, cache substitution and provider-specific transforms. If unprovable mark COUNT_INCOMPLETE. Do not count a different request silently.

Use the adapter's instrumented BaseLlm boundary once per model invocation. Preserve the last available aggregate and compare final ADK Event metadata only as corroboration. A missing partial flag cannot determine finality. If transport observation is unavailable, qualify a single-send profile with SDK and continuation retries controlled and measured. Otherwise mark coverage gaps, including hidden retries and cancelled sends. Record metadata-only terminal responses without requiring text. Never invoke generation a second time to recover accounting. Capture an SDK snapshot if wire usage bytes are unavailable. Protect the raw object with a dedicated scoped encryption and retention policy.

Operation GENERATE includes purpose ANSWER, SUBAGENT, COMPACT or RERANK. COUNT uses CountTokensResponse.totalTokens as counted input only. EMBED preserves EmbedContentResponse metadata, optional billableCharacterCount and per-embedding tokenCount/truncated in separate dimensions. Validate finite integral values before conversion and keep fractional values as raw measurements. CACHE_CREATE, CACHE_DELETE and unsupported LIVE have distinct mappings or UNKNOWN. Never apply the generation formula to another response type. External tool CPU, memory, storage, GPU, wall time and transfer metrics remain separately typed.

## Implementation decisions

### 1. Exact contract and trust boundary

A single API publication owns this slice. The declaration revision freezes the wire-independent records. The sole consumer allowed to submit observations is the trusted provider adapter. The host acts as the retention authority. The ledger never infers ownership from a model response. Use one immutable tenant, application and provider partition per UsageLedger. The usage partition can aggregate agents, runs, model versions, projects and regions within that authorization boundary. Bind providerScope specifically to Cloud backend, project reference, location and API version, excluding secrets.

Require a scope with runId and modelCallId for every recorded observation. Confirm equality with the outer call and all nested AttemptUsage IDs. Enforce a unique immutable mapping of modelCallId to originating session, run, agent and purpose. The ancestorRunIds list is root-first and excludes the originating run. Require zero through 32 unique IDs, no self-reference, no cross-session parent and the same prefix for each repeated run. A node without any direct requests can still be represented by a child's ancestry. Validate the entire supplied path under the host grant. Membership is fixed at send time. Reparenting or contradicting an adopted lineage is SCOPE_CONFLICT. Bind each attempt to one logical call and one provider scope. The selectedResult flag identifies at most one observed adopted result per call. A later adoption notification references the same attempt with a new observation ID. It never adds consumption.

A real provider send owns a physical attempt ID. Allocate IDs before I/O and persist an intent. If downstream delivery cannot be observed, mark the intent UNCERTAIN until authoritative evidence is available. A missing attempt plus gapReason represents a logical blind spot. An unresolvedVector records unattributed provider evidence. Keep it outside physical sums. Do not add a guessed physical attempt or presume the missing quantity is one. The known unresolvedAttempts counter includes only identified physical attempts lacking terminal measurement. A separate gap downgrades coverage even when that counter is zero. For a gap whose cardinality cannot be reconstructed, v1 keeps coverage incomplete for that scope and exposes the reason to authorized diagnostics. Do not erase the gap through a correction to one attempt.

### 2. Capacity before dispatch

Use the same canonical digest profile as HNS-01 for local metadata, with body references replaced by content hashes. Require model/version, location, exact order of inputs and tool definitions, options, grant revision and all selected file versions. A preview and a dispatch snapshot have different IDs even when their content hashes coincide. Reject negative R or M. A known output limit requires R ≤ O. A shared limit requires the configured maximum output to fit R. Reject any mismatch between requestDigest and measuredDigest for hard admission. Unknown and NOT_APPLICABLE are distinct. A missing shared limit is permitted only when the provider is known to have independent limits and sharedWindowRequired=false.

```text
validate shapes, reservation and digest
if no exact measured input: return UNKNOWN or fail hard admission
cap := known I, otherwise absent
if sharedWindowRequired or W is known:
    shared := subtractExact(W,R) when W is known
    cap := minimum of available cap and shared
if no cap: return UNKNOWN or fail hard admission
B := subtractExact(cap,M)
if B < 0: fail INVALID_RESERVE
if P > B: remaining := 0, overflow := subtractExact(P,B)
else: remaining := subtractExact(B,P), overflow := 0
```

Missing required constraints yield only an UPPER_BOUND on remaining capacity. For such a bound the observed excess is a lower bound on overflow. Label that Count DERIVED with explicit source LOWER_BOUND. If P is only estimated, return UNKNOWN confidence with estimated components and no exact remaining or overflow. A hard request with missing official bounds, inexact input or unverified output restriction fails COUNT_INCOMPLETE. An exactly measured over-limit request returns the exact overflow from BudgetCalculator so ContextService can reduce optional groups. The dispatcher refuses CONTEXT_OVERFLOW if final recount still overflows. A zero or unavailable denominator produces no ratio. Compute a display ratio from the declared denominator, with BigDecimal scale 6 and HALF_EVEN rounding, never used for admission. Capacity uses no usage rollup or historical spend.

### 3. Physical identity, stream evidence and normalization

Use lowercase SHA-256 over the compact UTF-8 array `[partition,providerScope,attemptId,operation]` as the fact ID. Use raw identifier strings and the operation enum name. A gap gets a distinct tagged key `[partition,"gap",providerScope,modelCallId,observationId]`. Store source IDs as `o/<observationId>` and `c/<correctionId>`. Compute sourceDigest over the complete immutable source record excluding server-assigned sequence, fact revision and delivery cursor. Include original observedAt, logical and physical identifiers, ordered ancestry and payload. Never include a regenerated delivery time. Uppercase transport enum names are exact. The SDK and wire mappers are confined to harness-adk.

| Source mode | Accepted order | Handling at interruption |
|---|---|---|
| SINGLE | One authoritative terminal or a corroborating observation against the same attempt. | Preserve failure/cancel status independently. Missing terminal usage remains pending. |
| CUMULATIVE | Retain the latest authenticated sourceSeq for the preview. Equal seq and equal values are duplicates. A conflicting seq/value pair is quarantined. | Never add snapshots. Older previews cannot overwrite a confirmed value. An authoritative final must be explicitly correlated. |
| DELTA | Require a source contract proving per-chunk deltas, unique positive sequence beginning at 1 and a terminal index. Deduplicate before addition. | Accumulate only contiguous fields. Buffer at most 256 out-of-order indices or 1 MiB. On a remaining gap or overflow, downgrade to PARTIAL and require a complete authorized snapshot. No exact claim on incomplete deltas. |
| UNKNOWN | Keep the vector and provenance as an estimate. | No automatic promotion on stream close, partial flag, visible text or elapsed time. |

For a field absent from a required delta, mark that field incomplete. Never fill from the prior preview or compute missing reasoning by difference. Validate nonnegative integral counts before summing. The public raw count states and presence constraints apply to every dimension. Preserve cachedInput as a subset, calculated uncachedInput as DERIVED only when valid, providerTotal independently, and observed discrepancies in stable code order. If a provider total disagrees with all four known components, preserve the provider total in the attempt and its raw proof, mark TOTAL_CONFLICT, do not promote the disputed amount into confirmed knownTotals. Put it in the provisional view with incomplete coverage. If only the cache breakdown is contradictory, mark CACHE_CONFLICT, invalidate the derived uncached value and keep an independently confirmed total visible with a diagnostic. Unrelated missing details do not turn an observed total into a zero. Neither case authorizes billing.

### 4. Immutable ledger layout and transaction protocol

The host provider implements UsageStore. The memory implementation is a test or explicit ephemeral profile. The storage codec uses the HNS-01 internal record conventions, except the explicit fact ID input arrays above. Protect raw references and stored event bodies with the host envelope. The materialized indexes are disposable. The committed entry stream is authoritative.

| Relation | Constraints and index order |
|---|---|
| usage_head | Primary partition, schemaVersion, durable, committed, acknowledged. Invariant 0 ≤ acknowledged ≤ committed. |
| usage_entry | Primary (partition,seq), unique (partition,sourceId). Columns sourceDigest, factId, revision, kind, protected source bytes, optional protected outbox event, schema and integrity proof. One of observation/correction. |
| usage_fact | Primary (partition,factId,revision) for definitive revisions ≥1. Store effective vector, original scope, initial attempt instant, status, revision proof and effective seq. Index (partition,factId,effectiveSeq descending). |
| usage_preview | Primary (partition,factId,source,sourceSeq). Bind digest and observed stream mode. Retain only replay-relevant active data in this projection. |
| usage_member | Primary (partition,sessionId,ancestorOrSelf,originRun,modelCallId,factId), plus lookup by (partition,modelCallId,submittedAt,attemptId). One row for self and each validated ancestor. Join the distinct fact IDs before aggregation. |
| usage_adoption | Unique (partition,modelCallId) with selected attemptId and adoptionSeq. Duplicate same attempt is idempotent. Another selection requires explicit reconciliation. |
| usage_raw | Primary (partition,objectId), factId, capture kind, proof digest, expiresAt, access policy and key version. Index expiry for cleanup. Never store the full model response. |

Serialize one writer per partition with the same local SQLite BEGIN IMMEDIATE or server partition-row lock as the RunStore reference profile. Never keep a transaction open during model execution, network audit, subscriber dispatch or host approval. Preflight validation and candidate projection happen outside the writer lock. Use durable schema version 1. Each transaction covers one source entry and all derived changes.

```text
read head, catch projections up through committed, prepare candidate
lock partition, authenticate source and re-read head
if sourceId already present:
    same digest -> prior StoreCommit(duplicate=true), no increment
    changed digest -> fail source conflict, retain separate security diagnostic
if committed differs from expectedSeq: STORE_CONFLICT
if incoming fact is a correction: require current revision = expectedRevision
validate lineage, source ordering, selection, immutable identity and new revision
allocate next seq via addExact, write exactly one entry plus projection changes
if there is a visible change append durable event with the same seq and empty cursor
advance committed and commit, then signal watchers
```

On STORE_CONFLICT re-read missing entries and recompute the candidate from the same source bytes, up to three additional attempts within the original deadline. Never resend a model request. Persistent contention completes exceptionally with STORE_CONFLICT. Equal source retries after lost ACK hit dedup before revision checks. A same-identity divergent observation is OBSERVATION_CONFLICT. A reused correction ID with different bytes or a stale revision is REVISION_CONFLICT. A new, semantically conflicting report from another layer appends an auditable quarantined observation with no extra confirmed amount. A contradictory adopted result downgrades coverage. When an asynchronous commit outcome is unknown, retry only the identical source ID and source bytes. The durable store is responsible for unique source and sequence constraints even if an in-memory projection is stale.

A provisional entry has revision 0. The first authoritative terminal is revision 1, including a late terminal after an interrupted stream. A corroborating observation has no new authoritative revision. An accepted correction appends current+1 with independent proof and reason. Preserve the old effective vector and original attempt instant. Compute delta only for fields known in both versions. If either side is absent emit a coverage change and force a snapshot refresh of that field. Never use zero to form a delta from a missing operand. The signed delta carries no separate consumption. Event IDs derive from partition, fact ID, committed sequence and kind. The same event ID cannot be used by two acknowledged changes.

### 5. Queries, replay and observer isolation

At query start capture one upper watermark and the current caller grant. Reject future or unavailable watermarks. Use half-open [from,to) on CallTimings.submittedAt after pinning the watermark. Resolve each physical fact exactly once. Choose the highest revision whose effectiveSeq ≤ watermark. Filter by immutable originating run for includeChildren=false. For true, take the distinct union from the verified ancestry index. A session query takes each originating physical attempt once irrespective of branch history. For session scope includeChildren=false means only attempts on root runs. An unauthorized ancestor or descendant does not expose a count. Reject the whole exact query if the required membership cannot be proved. Order attempts by submittedAt then attemptId, 50 per page with exclusive cursor. A cursor binds partition, caller authorization revision, filter, chosen watermark and last ordering tuple.

Compute scalar subtotals separately by token field. Use selected model version when known and requested model with its unresolved marker otherwise. Count known, missing and inapplicable per field. No values plus applicable missing evidence yields an absent subtotal. A genuinely empty qualified result is zero with zero participants. Detect overflow with checked long arithmetic and leave just the affected subtotal unavailable with ARITHMETIC_OVERFLOW. Continue unaffected fields. Known totals, provisional values, per-model and per-operation projections are alternative views of the same set. Never include COUNT, EMBED, CACHE or LIVE in the generation amount. A view with only opaque evidence is UNKNOWN. Proven sends plus a missing confirmation or unresolved gap are PARTIAL. No missing attempt, complete transport evidence and no unresolved discrepancy are required for COMPLETE. A complete known generation total may still have missing modality fields.

Use a single serialized subscription drain per watcher. Allocate no more than 256 queued references. Watch reads authorized entries strictly after its cursor, filters eventless records and exposes a fresh caller-bound Cursor on every delivered UsageEvent. Persisted events carry an empty cursor. Restrict batch size to available demand and 200. Observers cannot advance the durable delivery acknowledgment. If the cursor expires, fail with CURSOR_EXPIRED and require a fresh usage query. Reject nonpositive demand once. A cancelled observer leaves the ledger and other subscribers untouched. A slow subscriber resumes from the durable stream without data loss. A grant change terminates affected subscriptions before the next delivery.

### 6. Provider boundary measurement

An independent Linux x64 JVM probe used the actual Central `com.google.genai:google-genai` binaries at 2.7.0 and 2.10.0, Java 25.0.5.1, Jackson core/databind/JDK8/JSR310 2.20.2 and annotations 2.20. The probe called `GenerateContentResponseUsageMetadata.fromJson`, inspected Optional getters, and called `toJson`. Both versions produced these outcomes without contacting Google. This probe establishes parser behavior only. It proves no transport, credentials, retry coverage, pricing, model or Native Image support.

| Literal or input condition | Observed SDK view on both versions | Required adapter behavior |
|---|---|---|
| `{}` | Both total and provider tool count were absent. | Keep UNKNOWN. |
| A from US-T01 | Total 1300, tool prompt present as 0. firstHopPromptTokenCount absent and initialPromptTokenCount returned 1200. | Use the original optional getter for first hop. Never manufacture another physical send. |
| `{"totalTokenCount":0,"futureKind":77}` | Serialized snapshot retained zero and dropped futureKind. | SDK_SNAPSHOT cannot attest wire completeness. Retain a separately captured, validated usage subtree only when permitted. |
| `{"totalTokenCount":55,"totalTokenCount":99}` | Last value 99 survived. | A strict wire reader rejects duplicates before normalization. Without wire access do not claim duplicate-detection coverage. |
| `{"totalTokenCount":-1}` | Getter returned -1. | Quarantine invalid negative quantity and retain safe proof. |
| `{"totalTokenCount":1.5}` | Getter returned 1. | A wire value must be a nonnegative integer, with no float coercion. SDK-only evidence cannot prove the original number format. |
| `{"totalTokenCount":2147483648}` | GenAiIOException. | Explicit provider decoding gap. Never attribute zero or repeat generation to recover metadata. |

Reference the [pinned Java serialization layer](https://github.com/googleapis/java-genai/blob/f498833df78e8ab91053eb809a4e9ef95dfdff8c/src/main/java/com/google/genai/JsonSerializable.java) and the [usage type](https://github.com/googleapis/java-genai/blob/f498833df78e8ab91053eb809a4e9ef95dfdff8c/src/main/java/com/google/genai/types/GenerateContentResponseUsageMetadata.java). Use a strict parser for a separately available raw subtree with a 64 KiB cap, depth 32, 2,048 fields and no duplicate object keys. Do not introduce an unsupported transport interceptor or duplicate the request for audit. If only the SDK snapshot exists, label it accurately, still validate all observable fields, retain source counts with provenance and refuse any assurance requiring inaccessible raw evidence.

### 7. Crash boundaries and migration

Recover opens only an eligible schema, validates head and entry continuity, replays authenticated entries in strictly increasing pages and rebuilds disposable projections. Abort on the first missing committed sequence, arithmetic corruption, source digest mismatch or unauthorized redirection. A worker may reissue a durable delivery only with the same event ID. Acknowledge a contiguous sequence only after every preceding event has reached its authorized durable projection, including explicit eventless entries. The first projector crash after delivery leaves the prior watermark and causes idempotent redelivery. The UsageStore acknowledgment is independent of UI or monitoring subscribers. Flush captures a head and confirms persistence through it. Close seals admission, drains pending source writes, retains undelivered outbox work and does not close the injected executor or host store.

For the run projection, key confirmed changes by fact ID and revision. Use a separate source sequence key for provisional and coverage-only changes so revision zero cannot hide a new snapshot. Compare the projected source digest before recording the corresponding RunEvent. ACK only after RunStore commit. On restart replay those notifications without new model inference. Quarantine contradictory source data separately from unrestricted user history. A raw-object expiry hides the underlying object and returns GONE only to an otherwise authorized auditor. Use policy-driven erasure of encryption keys for expired private fields, retaining permitted aggregate proofs. A denied read exposes no object existence.

For an upgrade freeze new writes, drain pending ACKs through a recorded cut, build the new tables and indexes beside the old generation and verify all source, revision, membership, subtotal and raw-proof inventories at the cut. Migrate earlier records lacking lineage only with authoritative origin evidence. Otherwise retain unknown coverage and disable exact descendant queries. Reissue cursors after switching. A failed comparison retains the old generation. After a new committed fact, rollback requires replay into a compatible generation and renewed equality checks. Never truncate authoritative facts. The [SQLite window function](https://www.sqlite.org/windowfunctions.html) latest-revision oracle over rows (A,1,1,1300), (B,2,1,1750), (B,3,2,1760) returned 1300, 3050 and 3060 at successive watermarks on SQLite 3.53.1. This tests selection order only.


## Rehearsal decisions

### Which bytes, which sequence and which amount

Use a single UsageLedger per authorized namespace, application and backend family. In the ADK adapter derive the partition as lowercase SHA-256 of JCS([namespace,app,"google-cloud"]). Use providerScope equal to lowercase SHA-256 of JCS(["google-cloud",projectRef,location,apiVersion]). The literal unit/cloud fixtures bypass this host mapping and test the core SPI directly. An ID-only query, such as call or attempts, uses the authenticated namespace and this fixed app/family to choose a ledger, resolves the immutable membership there and rechecks the subject grant before any result. Never scan all tenants or infer the last active subject from a thread.

The durable entry sequence, source sequence and fact revision are distinct. SourceSeq is a positive index local to (partition,factId,source,mode). For DELTA, authoritativeFinal=true on sourceSeq N seals terminal index N. Preserve N even when received before 1. Missing chunks through N are pending. A complete contiguous prefix 1..N creates one terminal revision even if the last arriving chunk lacks the final flag. Its cumulative status and completion time come from chunk N. Bind initial submittedAt and operation at first observation. Forbid a second terminal index, a chunk past N or a mode switch within one source. Compare duplicate chunk content using the normalized counts, terminal flag, source index and provider response identity, excluding local observation ID and arrival time. A new observation identifier for a matching chunk is an eventless corroboration. Divergent payload at that index quarantines the observation, never adds a second amount. Mode UNKNOWN never contributes an authoritative sum without a separate verified terminal. Count the completeness of each field independently.

Serialize entry reduction per partition. Keep a map of (fact,source) to (mode,nextIndex,terminalIndex,buffer,partialVector). First retain an arriving chunk in the buffer, then drain every contiguous item in increasing order before checking the outstanding 256 and 1 MiB buffer caps. Exact duplicates require no buffer capacity. Use checked addition per field. A source with an inapplicable field in every chunk remains inapplicable. A mixture of known and inapplicable, or any unknown required component, produces a missing field with a reason. An explicit zero is known. Promote only the completed aggregate of one trusted measurement source. Secondary SDK and event views corroborate that fact only. A later terminal disagreement sets coverage PARTIAL until a trusted correction. On restart rebuild unfinished buffers from usage_entry, including eventless entries, through the captured high watermark. Never derive missing deltas by subtracting cumulative previews.

For a fixed asOfSeq call resolve the latest eligible authoritative revision separately from its most recent preview. Use revision zero for attempts with no definitive evidence. A correction replaces the selected vector from its own commit onward. Use a half-open attempted-at filter, defaulting to Instant.MIN and Instant.MAX. UsageSummary.revision equals the captured ledger watermark. Grouping uses the case-sensitive enum name for operation, status and purpose, exact originating agent ID for agent, and JCS([publisher,name,version]) for model. Use resolved model if present. When absent retain the requested model and expose unresolved provenance in the individual attempt. A provider blind spot lacks a physical status, model and possibly purpose. Place it in a separate diagnostic group with the reserved key `~gap` for missing dimensions, no invented attempts and no added tokens. Reject agent IDs equal to this reserved key. A query containing only opaque evidence has UNKNOWN coverage, including when its physical counters are zero. No empty-result shortcut may erase a recorded scope gap.

Use the exact TokenVector component names as scalar subtotal keys. knownTotals, provisional and byModel are generation-only. byOperation reports each operation in its own units, including COUNT.input and a separate GENERATE projection. Never add operation totals across different units. The primary consumption for one GENERATE attempt is its providerTotal if present. If absent the derivable amount is available in derivedTotal only, never promoted to providerTotal or counted twice. Populate derivedTotal only when the authoritative provider field is absent and the four required components are known and nonnegative. A disagreement with all components present preserves the providerTotal and marks the discrepancy. Fields without an amount retain the known, missing and inapplicable counters. A confirmed zero participates in known. A terminal status alone never upgrades coverage. For a measured operation require assigned operation-specific primary data, e.g. COUNT.input, not a fabricated generation total.

### Separate the store ACK from subscribers

The host adapter is the only owner of acknowledge. Read the protected entry through the next contiguous ordinal. For a visible event, apply it to the original run under the HNS lease or retain a recovery obligation for a closed run without reopening it. Use `usage/<factId>/<revision>` for a new authoritative revision and `usage/<factId>/seq/<entrySeq>` for provisional or coverage-only changes. The terminal fact's proof cannot be overwritten by a coverage event at the same revision. Require exact proof or commit the receipt and projection before ACK. For an eventless corroboration validate its immutable entry and advance only its own ACK. Advance the contiguous prefix by CAS, reloading after a conflict. An undeliverable earlier event forbids ACK past it but does not prevent new usage capture or unrelated in-memory projections. Replaying a confirmed receipt reuses the applied watermark. An observer's cursor is never accepted as an ACK.
