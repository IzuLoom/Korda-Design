# Agent tool bridges and Spring assembly

HBT-01 · revision 4 · candidate. These three independent artifacts project existing public APIs into host-owned compositions. Each bridge works from the JDK-only harness API without loading the Google runtime, including in Native Image. The Boot assembly uses the Google runtime directly and carries the ai-jvm profile. None grants authority, manages devices, owns a public web route or introduces a new model provider.

| Orchestration | Tool placement | Required binding |
|---|---|---|
| Local | Local process | Plain HarnessBuilder and an approved local execution service. Cloud egress still requires consent. |
| Local | Remote | Grant-bound peer or an execution service backed by a separately selected remote adapter. Authorize transfer and returned artifacts. |
| Server | Server | Plain Java worker or Boot starter, with a scoped read handler or a controlled worker. No default process launcher. |
| Server | User device | Host authorization, one exact remote workspace and a remote execution service or mediated peer. Final policy at target. Never install MXC on the orchestrator by implication. |

All factories below expose public static methods. `S<T>` means `CompletionStage<T>`. Constructors are private for factories. Immutable records require non-null inputs. Programming errors fail synchronously in the factory. Policy rejection is a typed result. After intent persistence any unknown dispatch outcome requires reconciliation. Revocation, lease expiry and transport failure never authorize automatic rerouting or repetition. The host supplies established sessions and supervises their drain. Each adapter closes its own subscriptions only.

## harness-mcp

Package `io.github.izuloom.korda.harness.mcp`. Direct public dependencies harness-api, mcp-client and mcp-core. No Google, ADK, Spring or device dependency. The authoritative peer model, normal/error statuses, limits and cancellation acknowledgements are in MCP-01. Qualify both admitted protocol profiles. This bridge must not start an implicit MCP child.

```java
final class McpTools {
    static S<List<McpBinding>> discover(McpPeer peer, McpSelection selection,
                                        CallContext caller);
    static RegisteredTool<String,String> registration(McpPeer peer, McpBinding binding,
                    McpGrantGate gate, ToolDefinition<String,String> definition, String policyDigest);
    static ToolHandler<String,String> handler(McpPeer peer, McpBinding binding,
                                               McpGrantGate gate);
}
record McpSelection(String origin, Set<ToolKey> allowed, long policyEpoch,
                    Instant expiresAt) {}
record McpBinding(ToolDef definition, String schemaDigest, String localName,
                  String scopeDigest, String directoryRevision, long policyEpoch, Instant expiresAt) {}
interface McpGrantGate {
    S<Boolean> permits(McpBinding binding, String argumentsDigest,
                       String toolCallId, RunId runId, String effectKey,
                       CallContext caller, Instant deadline);
}
```

1. Bind the trusted caller to the peer's exact origin, profile, subject, epoch and scopes through host provisioning. Capture `peer.directoryRevision()` and require the same opaque value before and after each page and when freezing McpBinding. Discard a changed listing as a whole. Discover via `listTools(Optional.empty())` and subsequent opaque cursors. Cap at 32 pages, 512 entries and 2 MiB total definitions. Stop on cursor cycle, deadline or revision change. Validate each definition with McpValidation, retain only explicitly allowed ToolKeys, use exact UTF-8 schema bytes and length prefixes for the digest. A duplicate key with different schema fails discovery. Filter before exposing model descriptors. Never accept executable metadata, caller credentials or privileges from a remote description or readOnlyHint.
2. Generate local names as `mcp_` plus the first 40 lowercase SHA-256 hex digits of length-prefixed UTF-8 origin, name, version and schema digest. Reject any collision. Store the full reversible mapping with the frozen registry. Discovery yields no permission to invoke. On peer replacement or tool-list invalidation require fresh discovery and approvals for changed keys. Never resolve by name alone.
3. The handler accepts a strict JSON object as a string and a scoped ToolContext. Validate arguments via McpValidation, compare current schema and scope, enforce the earlier of binding expiry, run and tool deadlines and recheck the grant immediately before send. A changed schema or scope yields REFUSED before transport. Send exactly one `ToolRequest(key,argumentsJson,toolCallId,idempotencyKey,deadline)` through `peer.call(request,binding.directoryRevision())` after durable intent. Compare the live directory revision before handler use. The two-argument overload must recheck it atomically at dispatch so a concurrent invalidation cannot slip through. Do not assume an external server honors idempotency.
4. Request one progress item at a time. Discard invalid progress, redact messages and never use progress as a receipt. Cancellation calls `ToolCall.cancel()` at most once. REQUESTED, UNSUPPORTED, ALREADY_TERMINAL and UNKNOWN are control acknowledgements. Await `result()` or classify the effect as unresolved. Validate results against the bound definition. Return SUCCESS only for valid content and known result. Map TOOL_ERROR to a bounded failure, REFUSED to policy refusal, CANCELLED to confirmed stop, UNKNOWN to unresolved. Invalid post-dispatch content yields a quarantined result with uncertain effect where applicable. Preserve receipt ID and provenance. Resource links are inert. Cap model text at 16 KiB, handle larger authorized output by artifact reference.
5. Keep ADK's transitive MCP 2.0.0 and Korda MCP 2.2.1 in separate processes by default. The host may place the bridge in an isolated tool worker and expose its typed handler through an authenticated host port. Bind tool key, schema, argument digest, call and idempotency IDs, subject grant reference, epoch and deadline across the hop. The worker reauthorizes, returns only approved content and receipt and persists ambiguous outcomes. No bearer, model key or raw session travels. A host without that port disables this combination until independently qualified. For the MCP 2.2.1 profile align Jackson core, databind and YAML 3.2.1 with annotations 2.22 as required by the NetworkNT closure. Same-process composition requires explicit graph approval, one SDK version, full ADK and both MCP protocol suites, including concurrent catalog filtering. No forced alignment or shaded alternate SDK.

## harness-execution

Package `io.github.izuloom.korda.harness.execution`. Public dependencies harness-api, execution-api and workspace. No concrete local, sandbox, remote or MXC dependency. The host injects one approved ExecutionService and ApprovalPort for a target. The bridge depends only on the execution API's public contract, which defines receipt members and cancellation states.

```java
final class ExecutionTools {
    static <I> ExecutionBinding<I> bind(ExecutionService service, ApprovalPort approvals,
                                       ExecutionTemplate<I> template, GrantMapper grants,
                                       PreparationStore store);
}
interface ExecutionTemplate<I> {
    ExecutionSpec materialize(ToolCall<I> call, ExecutionId id, WorkspaceRef workspace);
}
interface GrantMapper {
    io.github.izuloom.korda.execution.CallContext map(
        io.github.izuloom.korda.harness.CallContext caller, WorkspaceRef workspace,
        String effectKey, Instant deadline);
}
interface ExecutionBinding<I> {
    RegisteredTool<I,ExecutionReceipt> registration(ToolDefinition<I,ExecutionReceipt> definition);
    S<PreparedExecution> prepare(ToolCall<I> call, WorkspaceRef workspace,
                                 CallContext caller);
    ToolHandler<I,ExecutionReceipt> handler(PreparedExecution prepared);
    S<Reconciliation> reconcile(ExecutionId id, CallContext caller);
}
record PreparedExecution(ExecutionId id, PlanDecision plan, String toolCallId,
                         String argumentsDigest, String effectKey, String scopeDigest) {}
```

1. A trusted host selects a static ExecutionTemplate by authorized definition version, maps explicit typed input to approved tool, argv, files and resource ceilings, then calls prepare before approval. Never interpolate generated text into an implicit shell, construct a host path from model output or permit a caller to choose an arbitrary executable. Reject unrecognized fields, link escapes, missing digest, unsupported capabilities and non-SANDBOX_REQUIRED requests. Use CLOSED stdin unless a separately qualified handler explicitly owns streaming input.
2. Reserve the effect key in the run tool ledger and its distinct execution ID in PreparationStore once, before plan I/O. Both are distinct random 128-bit values encoded as unpadded base64url. Bind them to the exact target application/device/instance, workspace ID and generation, immutable tool call and input digest. On re-observation retrieve the same values. GrantMapper intersects trusted scopes, never adds permissions and preserves trace and earliest deadline. Call `service.plan(spec,ctx)`. Reject any denial. Bind planId, specDigest, workspace, policyDigest, evidenceDigest and expiresAt in the approval view and persist PreparedExecution. The host tool registry uses a per-call dispatcher to obtain the bound handler after preparation.
3. A host-validated handle to the original scoped caller and fresh grant is retained in the dispatcher, never exposed in the model request. Recheck the stored binding and plan expiry on dispatch. Reserve the effect once using the trusted tool intent. Call ApprovalPort.approve(planId,ctx) once to verify the same committed grant and issue an ApprovedPlan for that exact plan. This step cannot consume a different grant or synthesize approval. Compare all fingerprints and generation before `service.submit(approved,ctx)`. Authoritative denial terminates without launch. Changed policy or expiry requires a new plan and decision. A lost submit response requires inspection or reconciliation using the original ID.
4. On ExecutionHandle, subscribe to events with bounded demand and project offsets to OutputAvailable. Output bytes require separate scoped reads. Never log stdout or stderr implicitly. Translate ArtifactManifest.blob into the artifact value by algorithm, digest and length under independent transfer permission. Verify origin, user grant, expiry, length and hash before exposure. Do not count tool output bytes as model usage. Keep receipt ID, revision, policy, evidence and target references. Require matching ExecutionId, specDigest and WorkspaceRef. Only SUCCEEDED with acceptable cleanup can yield an unqualified success. FAILED, TIMED_OUT and CANCELLED preserve the actual receipt. CLEANUP_PENDING keeps its outstanding reference until reconciliation.
5. On cancellation call `service.cancel(id,CancelRequest(reason,grace),ctx)` once. REGISTERED or RECEIVED is pending. STOPPED or ALREADY_FINISHED still requires inspection of the receipt. UNKNOWN is unresolved. Use `inspect`, `attach` or `reconcile` with fresh authorization. Never resubmit on a callback, reconnect or approval replay. Restrict receipt serialization to a safe projection for the model. Durable host records may retain the full receipt under their own policy.

## harness-spring-boot-starter

Package `io.github.izuloom.korda.harness.spring`. The independent starter selects public harness-api and harness-adk, then `org.springframework.boot:spring-boot-autoconfigure:4.2.0` with matching Boot core and Spring Context 7.1.0 when used directly. Do not import an application-wide platform. No embedded HTTP server, public controller, default scheduler scan, product database, account, API key property or automatic tool discovery. Reuse [Boot's auto-configuration contract](https://docs.spring.io/spring-boot/reference/features/developing-auto-configuration.html). The Central auto-configuration JAR SHA-256 was `08457337540344ea3878ed3d20d9a576f8392b4850b3147ca42e13d10f59d488`. Entry inspection confirmed AutoConfiguration, ConditionalOnClass, ConditionalOnMissingBean and ConditionalOnProperty. Runtime and graph acceptance remain separate.

Register `HarnessAutoConfiguration` through `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`. A classpath guard on the API and builder plus `korda.harness.enabled=true` is mandatory. Default false. Place optional adapter types behind isolated nested configuration. A host Harness bean wins and is never started, drained or destroyed by the starter. Create a factory, Cloud client binding, Runner factory and lifecycle solely for a starter-owned instance. Bind properties under a validated dedicated prefix. Reject unknown keys when enabled.

| Suffix | Default | Validation and behavior |
|---|---|---|
| enabled | false | Missing or false produces no harness resources. |
| project, location, api-version, credential-ref | absent | All required for managed assembly. Reject inline credentials, blank references, custom endpoint surprises and conflicting environment API selection. |
| durability | DURABLE | Require RunStore, SessionJournal and UsageStore. EPHEMERAL requires explicit choice and no promise of restart. |
| max-model-calls, max-tool-calls, max-parallel-tools | 16, 32, 4 | Positive bounded values, cannot exceed the host policy. Zero tool availability is represented by an empty registry. |
| run-timeout, drain-timeout, output-bytes | 300s, 30s, 1048576 | Positive durations and byte count. Running callbacks inherit the earliest deadline. |

Require one resolved IdentitySource, InstructionSource, PolicyService, AgentDefinition and EgressPolicy. A missing or ambiguous mandatory bean fails startup before dispatch. An empty tool registry is the only default. Custom host-provided SPI instances stay borrowed. A managed lifecycle transitions to ready only on successful start, refuses new runs during shutdown, drains once and reports pending IDs. Optional health and metrics expose readiness, bounded capability classifications, duration distributions and counts only. Exclude user, session, prompt, credentials, filenames and model payloads from all tags. No web endpoint is activated by this starter.

### Fixed invocation bridge

Register the execution binding by calling `registry.register(binding.registration(definition))` on the trusted host registry before startup. Use the same durable PreparationStore instance on restart. The preflight stage returns a ToolProposal, the handler receives the protected prepared row only after approval and the reconciliation path is read-only. Exact public declarations, storage CAS and restart obligations are in the [execution tool catalog](../api/harness-execution.md).

## Implementation decisions

### 1. Freeze a remote tool directory safely

For each peer maintain a private map of discovered bindings, owned by the binding context, scoped to peer object identity and the current directoryRevision. Never use equality on a caller-constructed record as proof of provenance. Hold a weak association with the peer lifecycle and remove entries on revision mismatch, closure, expiry or authority change. The human-readable origin is a label. The host binds the actual peer to a verified endpoint and principal.

The framing function F accepts UTF-8 strings, each prefixed with its unsigned 32-bit big-endian byte length. Reject malformed UTF-8, unpaired surrogates, duplicates and oversized entries before computing any digest. Hash the original declared schema bytes, never a pretty-printed version. Use the exact following digest domains.

| Value | Inputs and transformation |
|---|---|
| schemaDigest | Lowercase SHA-256 hex of F(inputSchemaJson, outputSchemaJson or empty string). An explicitly empty output declaration is malformed. |
| localName | `mcp_` concatenated with the first 40 lowercase hex characters of SHA-256 of F(origin,name,version,schemaDigest). The digest is its ASCII hexadecimal spelling. |
| scopeDigest | SHA-256 of HNS-01 canonical metadata array [namespace,subject,sortedScopes,grantRevision,origin,policyEpoch,directoryRevision]. The host still compares peer identity separately. |
| mapping | Harness ToolKey namespace `mcp`, name localName, version equal to the exact remote version. Reverse mapping keeps the full remote ToolKey and schemaDigest. Reject a collision before recording any binding. |

```text
read live directory revision D, set cursor to empty
do:
    require current D, policy epoch, identity, deadline and next unique cursor
    request one list page, await asynchronously and recheck D
    bound raw totals, validate definitions, reject key/schema conflicts
    retain exact allowlisted keys and their mapping in a private build buffer
while a nonempty continuation exists
require D and current grants again
publish immutable sorted binding list once or suppress the entire result
```

Measure discovery limits before filtering, including entries a remote peer supplied without permission. Count up to 32 pages and 512 definitions. The 2 MiB budget counts F(origin,name,version,description,inputSchemaJson,outputSchemaJson-or-empty) plus one readOnlyHint byte per entry. Deduplicate identical definitions only after charging the budget. Different definitions for a single key reject the generation. Fail repeated cursors as BAD_CURSOR, excessive values as LIMIT, changed bindings as VERSION and expired deadlines as DEADLINE. No partial result upon failure. A successfully empty authorized list is distinct from discovery failure.

### 2. MCP dispatch and result mapping

The host creates a ToolDefinition with a trusted codec and explicit effect policy from its own registry. Never derive an approval decision from the remote readOnlyHint. Require READ plus an explicit host exemption for the no-preflight registration shorthand. For gated operations use McpTools.registration with a trusted policy digest and a local ToolPreparation that binds local key, full remote key, input/schema digests, immutable endpoint, revision, identity, scope and deadline. Use the HNS-01 proposal and grant transaction before invoking the handler. MCP planning cannot create a child, execute a tool or authorize itself.

Call McpValidation.arguments on the strict encoded object. Validate both the typed argument digest and the schema. Compare scope and D, consult McpGrantGate with the exact toolCallId, runId, effect key, trusted caller and deadline, then compare both again. Complete the check through the peer's guarded two-argument call. Use the original tool call ID value and effect key in ToolRequest. The caller cannot recreate a live binding by choosing identical strings. Denial or invalidation before a write produces REFUSED. After a write a lost reply or invalid effect receipt produces UNKNOWN, with a durable reconciliation record. Never regenerate a key after a timeout.

One invocation has one result stage, one optional progress subscription and an atomic cancel-request flag. Acquire one progress item at a time, ignore decreasing or repeated sequence values and discard the optional remote message unless its contents pass the host allowlist. Send at most one cancel request, release the progress subscription on terminal delivery or local deadline and continue receipt reconciliation independently. Only the terminal outcome can establish a stop. Cancel of a progress subscriber is local. Ensure late terminal and timeout callbacks race through one terminal CAS. A late verified receipt can refresh the ledger without a second model result.

McpValidation.result verifies the complete response before projection. A valid declared output object becomes ToolResult.value as serialized JSON. Otherwise return an absent structured value and a safe text projection. Preserve source and receipt IDs when present. Keep text blocks in order, separated by one LF, restricted to approved content. A resource_link is an inert reference with no automatic dereference. Truncate only at a Unicode scalar boundary. The cap is min(definition.resultBytes,16384) on the UTF-8 text projection. If an allowed original exceeds the cap, use a host-staged artifact reference only after upload, digest verification and authorization. Without a permitted staging path, omit the body, mark truncation and expose no reference. Never coerce truncated JSON into a successful typed object. A malformed post-dispatch response cannot prove execution did not occur.

Use the authenticated host worker port for the normal process-isolated ADK composition. Its immutable command contains mapping digest, toolCallId, effectKey, operation scope, expiry, argument digest and content reference. The worker resolves data under a fresh local grant, reevaluates identity, records the same effect identity and returns a bounded result with the originating call ID. The worker never accepts direct credential or host file fields in the command. No direct dependency on harness-adk or an MCP server. Without an authenticated worker or a separately certified aligned classpath, disable this host combination. The independent plain-Java bridge still qualifies on its own profile.

### 3. Execution plan and durable reservation

Map exactly one approved template version to each EXECUTE/ONCE registration. The host creates the registry entry before Harness startup by the registration method. The template materializer receives the pre-reserved execution identity and workspace. Require deterministic command, files, policy and resource ceilings. Mandatory properties must be enforceable by the selected target. In particular refuse unverified confinement before planning any process. The input specifies a registered tool ID with a pinned digest, fixed working area, argument vector, closed stdin, explicit environment references and output bounds. No inferred shell, ambient environment or trusted-local fallback.

Compute the execution scope digest from the exact array in Rehearsal decisions below. Do not include the transient trace or request ID. GrantMapper must preserve the original subject, apply a subset of scopes, carry the current request/trace IDs, use the original effect key and not increase the deadline. Validate the mapped value after the callback. If the deadline is already elapsed, map nothing and return REFUSED. PreparationKey binds the full ToolKey including version, originating run, toolCallId, workspace, argument digest, scope digest and effect key. Reserve distinct random 128-bit effect and execution identities once, under the authorities specified by the API catalog.

Persist the reservation in a host table `tool_preparation`. Its primary key is (namespace,subject,runId,toolCallId). Require unique (namespace,executionId) and (namespace,subject,effectKey). Store immutable canonical key digest, protected full key, revision, executionId, nullable protected PreparedExecution and digest, createdAt, validUntil and tombstone. Index (namespace,subject,validUntil,revision) for expired inert rows. Persist protected bytes by the harness storage policy. Never serialize a Java handler or credential. The public PreparationStore is the only role allowed to mutate this table. Do not hold its transaction over network or callback work.

| Starting state | Required operation and postcondition |
|---|---|
| Absent | reserve under writer transaction. Insert revision 1 with no plan, or reload the unique winner after a collision. An ID collision for another operation allocates a new execution ID before exposure. Never overwrite an existing identity. |
| Reserved | Compare every immutable key field. Materialize the exact spec. Use ExecutionDigests.spec over the producer's framing and call plan. No effect is possible. Validate returned digests, target, evidence, policy, expiry and absence of denial. |
| Competing plans | CAS revision 1→2 to store the first valid prepared plan. A different plan cannot replace the winner. A losing caller rereads the winning row and revalidates its immutable spec, policy and authority before continuing. Never accept a different policy because a concurrent request succeeded. |
| Prepared | Durable row revision 2 is immutable. Project its full bound plan into a ToolProposal with numeric ceilings and input hashes. A fresh prepare for an equal live key reuses the same plan. Missing, expired or denied evidence fails closed. Expired obligations require an explicitly new operation after settlement, never a hidden replacement under the old key. |
| Tombstone | A retired settled operation leaves identity and digest tombstones. Never reopen a previously issued operation ID. Pending rows survive cleanup until resolution. |

### 4. Join the stores without duplicate execution

The preparation store and run tool row can be separate databases. The ordering invariant is mandatory. Durable planning precedes approval. The run transaction stores the exact proposal and approval and records the approved intent and grant consumption before invocation. ApprovalPort verifies the already committed host decision against the original plan. This is a target-side proof exchange, never a second human decision. The execution provider independently validates and consumes its scoped launch authorization. A model-visible approval is insufficient for either step.

```text
host tool row RECEIVED -> reserve execution identity -> plan -> persist PREPARED
persist immutable proposal and request -> collect trusted decision
CAS under run lease: consume one use and commit INTENT with effect key
find existing preparation, compare caller, tool, grant, plan and scope again
obtain target proof for the same approved plan
submit once, attach observer, record receipt before model-facing result
```

The dispatch admission lock is per (authority,runId,toolCallId), with a persistent state CAS across processes. Local mutexes are insufficient. Do not send if intent cannot be confirmed, the active owner has expired or any digest differs. On restart with an unresolved intent call inspect or reconcile by the existing execution ID. An absent target row during a partition is inconclusive. Never repair uncertainty by invoking prepare, approve or submit. A trusted authoritative determination that no launch occurred allows refusing the old operation. Only an explicit new request may start subsequent work.

### 5. Receipt, cancellation and artifact boundaries

Only a matching target, execution ID, workspace generation, spec digest and policy digest can advance the public projection. Require monotonic receipt revision. Identical equal-revision receipt is a duplicate. Equal revision with differing proof fails RECEIPT_CONFLICT. Ignore older deliveries after checking the identity. Validate outcome and cleanup separately. Map SUCCEEDED with CLEAN to SUCCESS. SUCCEEDED with CLEANUP_PENDING remains pending and exposes an outstanding ID. FAILED and TIMED_OUT map to TOOL_ERROR with safe status. A confirmed cancellation maps to CANCELLED. Missing proof yields UNKNOWN with RECONCILE_FIRST. The adapter never automatically retries an execution.

Request stop at most once with a five-second grace capped by the remaining operation deadline. A deadline already expired records a pending cancellation and asks an independently authorized owner to reconcile. REGISTERED or RECEIVED is pending, STOPPED or ALREADY_FINISHED requires an actual terminal receipt and UNKNOWN remains unresolved. An observation disconnect releases event subscribers only. Keep the last acknowledged cursor and request an authorized attachment or inspect snapshot if the old cursor is stale. Never expose raw process output in a progress notification.

The typed receipt is trusted host data. A ToolCodec for model-facing projection can serialize only safe outcome, cleanup, bounded counts and separately authorized artifact references. Remove native causes, filesystem locations, raw authorization references and unrestricted output. Translate an artifact by verifying execution identity, target, current permission, expiry, byte length, SHA-256 and media constraints. If content is remote, use the host's separately authorized transfer service and verify again after commit. An unselected file or unavailable transfer becomes an explicit omitted item. There is no direct dependency on device or storage providers. Tool resource usage remains separate from Google usage.

### 6. Boot binding and lifecycle

Follow the exact [Boot metadata and bean names](../api/harness-spring-boot-starter.md) and the [official auto-configuration](https://docs.spring.io/spring-boot/reference/features/developing-auto-configuration.html) and [external configuration](https://docs.spring.io/spring-boot/reference/features/external-config.html) contracts. The declarations define the public properties and lifecycle entry. Keep conditions at configuration level so a host-provided Harness disables every managed binding. A missing class in disabled mode must not resolve a signature referencing the adapter. Constructor-bind properties with parameter names, reject unknown fields and avoid logging conversion values. Treat credential-ref only as an opaque key accepted by the configured identity resolver, disallow userinfo, secret payloads, token literals and ambient endpoint selection.

Assemble exactly one resolved dependency per required type. Use the primary candidate only when unambiguous. Validate all dependencies and store schema versions before building any owned instance. DURABLE must use a shared lease authority for SessionJournal and RunStore. Require UsageStore head schema 1 and durable=true for its authorized partition. The runtime factory must also validate each further partition before first admission. EPHEMERAL suppresses durable claims. Optional custom ToolRegistry and HostServices are borrowed. A missing registry permits no tools. Compare every explicitly listed tool with a frozen registration before readiness.

Set effective limits to the minimum of configured property, caller request and evaluated host policy. Never increase an incomplete deadline. If maxParallelTools exceeds effective maxToolCalls reduce it to that cap. For a zero effective tool allowance reject any request selecting tools. An initial invalid property is a binding failure. A later stricter grant reduces capabilities for new work. Session, provider and identity references stay per context. Do not pool instances between application contexts.

Managed lifecycle states are CREATED, STARTING, RUNNING, STOPPING, STOPPED and FAILED. A single shared start completion prevents duplicate acquisition. SmartLifecycle start waits for a bounded management completion outside SDK callbacks and registry locks. Use the shorter of 30 seconds and run-timeout. A failure or concurrent stop seals admission and unwinds acquired resources in reverse order. No late READY can reopen a stopped context. Stop joins one drain future, invokes every registered stop callback once after cleanup or recorded timeout and prevents inferred destroy-method double closing. Pending receipt references and incomplete usage must remain recoverable. Public health and metrics are opt-in host projections. No implicit HTTP endpoint, credential replay or startup prompt.

### 7. Qualification evidence, migration and rollback

A Linux x64 independent probe ran Spring Boot 4.2.0 Binder with Framework 7.1.0 on Java 25.0.5.1. The Boot core JAR SHA-256 was `8c74737b2d6cc9fd3f7c8d0f7677fdef8e7b18ba484de571f867720e09f30661`. A synthetic three-component record using DefaultValue for 300s and 4 bound to PT5M and 4. Explicit 1500ms and 7 bound to PT1.5S and 7. A NoUnboundElementsBindHandler rejected an extra key with BindException caused by UnboundConfigurationPropertiesException. An invalid duration failed with ConversionFailedException as cause. This checks the binder only, without Google or a product context. A separate SQLite 3.53.1 uniqueness/CAS fixture produced insert row counts 1 then 0, update counts 1 then 0 and final (run/call,e1,2,p1). This isolates the reservation transition. The separate deterministic byte vectors in Plan were computed with unsigned big-endian lengths and SHA-256, without a protocol client.

When changing schema or adapter version, disable new registrations and stop new preparations, preserve active and ambiguous effects, snapshot grant/plan and receipt digests and migrate only after verifying all identity constraints. Never mutate stored operation keys. Discard directory snapshots on process replacement and require discovery with fresh peer revision. Reject prepared plans if their version or policy cannot be revalidated. A prior binary can be restored only if it reads every outstanding row and retains fencing. Otherwise maintain read-only recovery and reconcile with the validated forward version. A rollback is never authority to repeat a prior effect.

## Rehearsal decisions

1. The harness coordinator allocates a random 16-byte unpadded base64url effect key for each RECEIVED tool row. Both adapters receive that winning value in ToolCall.idempotencyKey on every callback. Never take it from the outer CallContext or arguments. For the digests below use lowercase SHA-256 of compact UTF-8 JCS arrays, integer fields as minimal decimal strings and unique scopes in unsigned UTF-8 byte order. No trailing LF. Each bridge copies immutable values across published API boundaries.
2. MCP registration requires ONCE, exact mapped key, policy hash of 64 lowercase hex characters and matching literal input and declared output schemas. If output is undeclared use a closed empty-object codec and leave the typed output absent. Pin the actual verified endpoint and peer identity in the private binding table. A replacement requires a new binding, even under the same label. Compute scopeDigest over [namespace,subject,sortedScopes,grantRevision,origin,policyEpoch,directoryRevision]. The planner repeats local key, target, scope, codec, revision, expiry and digest checks without peer I/O. Use null for absent target or workspace. Otherwise T is [deviceId,applicationId,instanceId] and W is [workspaceId,generation] with identical target. Reject a workspace without the same selected target. Let E be the earliest binding, caller and tool deadline, retaining seconds and nanoseconds.
3. Compute planDigest over [`hbt.mcp.1`,origin,name,version,schemaDigest,scopeDigest,localName,runId,toolCallId,effectKey,argumentsDigest,policyDigest,effectName,T,W,resultBytes,E.epochSecond,E.nano]. Use ToolProposal with ref `mcp_` followed by planDigest, that planDigest, the trusted policy digest, the singleton argumentsDigest input, one ceiling `resultBytes`, expiry E and safeDiff equal to localName. Host approval may expire earlier. At invoke the gate looks up (caller.namespace,caller.subject,runId,toolCallId) from the trusted ledger. Match stored intent, effect key, plan, current policy, authorization revision and grant consumption or recorded READ exemption. Compare the original expiry against the earlier live deadline. Missing or expired proof refuses without a write. Pass the same canonical JSON, remote key, ID and effect key through guarded peer.call. This adapter never acquires Google credentials.
4. Execution scopeDigest covers [namespace,subject,sortedEffectiveScopes,grantRevision,runId,toolCallId,[deviceId,applicationId,instanceId],workspaceId,generation]. Use the approved mapped scope intersection. If it changes between preparation and dispatch, refuse. Map once again with the actual observation authority for reconcile. Use PreparationStore.findByExecutionId(id,caller) under the caller's fresh read grant before mapping. Empty means no visible observation, return the same sanitized refusal for every such miss. Verify returned owner, ID, prepared plan and workspace against the issued row. Use the stored effect key and workspace with the new caller deadline. Compare mapped subject, scope subset, trace, request, key and deadline before service.reconcile(id,ctx). Do not require a still-live launch approval to observe a pending receipt. A changed read grant gives no launch authority.
5. Boot resolves exactly one InstructionSource by the same candidate rules as IdentitySource. Pass the borrowed source to HarnessBuilder.instructions. Do not fetch instructions from configuration or interpolate the reference. Require this binding in either durability mode before building owned resources. Resolve the pinned bytes for each authorized agent under its ADK-01 scope. Disabled and host-owned configurations must never resolve this dependency or read any bytes.
