# Context capacity and model usage

USG-01 · revision 1 · candidate. This is a single contract split across two existing artifacts, with zero new Maven coordinates. Consumption is an observed fact. Capacity is a prediction about a particular request. Prices, automatic debits, entitlements, budgets in currency and refunds remain host operations.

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

One host-controlled opaque partition per tenant/application/provider scope. Validate nonempty partition, schemaVersion 1 and `durable=true` for durable startup. Empty watermarks are zero. A writer reads head, catches up its projection and validates the observation or correction before append. Exactly one of observation and correction is present. Source ID includes its kind. Source digest is SHA-256 over canonical source bytes excluding local sequence, assigned revision and publication metadata. Check uniqueness before sequence CAS. Identical retransmission returns the original StoreCommit with duplicate=true and no new event. A changed digest for the same key fails with OBSERVATION_CONFLICT or REVISION_CONFLICT. For new entries require expectedSeq equal committed and seq equal expectedSeq+1, with checked arithmetic. A stale head fails STORE_CONFLICT. Re-read, revalidate and retry the mutation only, never the model request. Revision zero denotes a provisional record. Validate final and correction revisions by the ledger rules. An optional event is absent only for a corroborating input without a public change.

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

`RollupOptions(includeChildren,asOfSeq,from,to)` defaults to children included, current committed watermark and unrestricted time. Filter by original attempted-at instant even for a late correction. `UsageQuery(scope,options,groupBy)` permits model, operation, purpose, agent and status. `UsageBreakdown` returns disjoint grouping keys, summaries and one snapshot watermark. Page by stable (attemptedAt, attemptId). Cursor binds watermark, filter and grant revision. `UsageScope` is exactly one session, run or call with a namespace. Emit typed UsageEstimated, UsageConfirmed, UsageCorrected and explicit coverage changes with stable event ID, scope sequence, fact ID, revision and value delta. Delivery follows the replay rules of the harness. Observers cannot initiate invoice adjustments.

### Admission arithmetic

1. Pin model and capability evidence. I, O and W denote independently documented input, output and combined limits. Never infer W by adding I and O. Validate nonnegative reserved output R and margin M, R ≤ O if known, and ensure the actual maximum output cannot exceed R on a shared window. Missing required evidence blocks a hard limit. Refuse negative available capacity even for an empty input.
2. Fingerprint the final ordered input, including selected history, summaries, system/developer rules, current input, memory, tool schemas and pairs, attached parts, skills, selected sources, cache references, exact model, region, options, versions and grants. Hash canonical metadata plus content digests. A cache entry marks coverage of a component, never a second copy of that component. Any bound change invalidates the count.
3. Editing estimates may use local estimates marked ESTIMATED. Cloud counting requires transfer permission. P is the complete official count for that exact request. If equivalent measurement is impossible mark incomplete and refuse hard admission. The sum of per-part estimates is not a substitute. Keep discrepancies against the latest confirmed prompt for diagnosis.
4. For independent input use B = I − M. With known combined and input limits use B = min(I, W − R) − M. With only W use W − R − M as an upper bound if other limits are unknown. Report remainingInput = max(0, B − P), overflow = max(0, P − B) with checked signed arithmetic. For ratios require a positive denominator and report P/I or separately labelled P/W. Overflow triggers policy truncation, then an optional metered compaction and a fresh count. If protected groups still overflow, refuse generation.
5. Refusal codes include INVALID_RESERVE, COUNT_INCOMPLETE, CONTEXT_OVERFLOW, TRANSFER_DENIED and ARITHMETIC_OVERFLOW. Preview results never increase a generation total. Count operations have separate observations. The projection never subtracts session usage from new capacity.

### Ledger and ordering

Partition by tenant/application and provider scope (cloud project, region, backend and API version). Assign a modelCallId before a logical request, an attemptId per observed physical send, an observation ID per callback and a stable fact ID per (partition, providerScope, attemptId, operation). Request correlation travels with the invocation, including agent, parent run and purpose. Do not derive it from callback threads, text or the latest active run. Record an opaque coverage gap if the SDK hides individual sends. A logical SDK call with an aggregate but no attributable physical attempt is stored as unresolved evidence under the logical call, separate from confirmed physical subtotals.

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
