# Agent tool bridges and Spring assembly

HBT-01 · revision 2 · candidate. These three independent artifacts project existing public APIs into host-owned compositions. Each bridge works from the JDK-only harness API without loading the Google runtime, including in Native Image. The Boot assembly uses the Google runtime directly and carries the ai-jvm profile. None grants authority, manages devices, owns a public web route or introduces a new model provider.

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
    static ToolHandler<String,String> handler(McpPeer peer, McpBinding binding,
                                               McpGrantGate gate);
}
record McpSelection(String origin, Set<ToolKey> allowed, long policyEpoch,
                    Instant expiresAt) {}
record McpBinding(ToolDef definition, String schemaDigest, String localName,
                  String scopeDigest, String directoryRevision, long policyEpoch, Instant expiresAt) {}
interface McpGrantGate {
    S<Boolean> permits(McpBinding binding, String argumentsDigest,
                       String toolCallId, Instant deadline);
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
3. A host-validated handle to the original scoped caller and fresh grant is retained in the dispatcher, never exposed in the model request. Recheck the stored binding and plan expiry on dispatch. Reserve the effect once using the trusted tool intent. The host's ApprovalPort verifies the same committed grant and issues an ApprovedPlan for that exact plan. This step cannot consume a different grant or synthesize approval. Compare all fingerprints and generation before `service.submit(approved,ctx)`. Authoritative denial terminates without launch. Changed policy or expiry requires a new plan and decision. A lost submit response requires inspection or reconciliation using the original ID.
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

Require one resolved identity, policy service and agent configuration. A missing or ambiguous mandatory bean fails startup before dispatch. An empty tool registry is the only default. Custom host-provided SPI instances stay borrowed. A managed lifecycle transitions to ready only on successful start, refuses new runs during shutdown, drains once and reports pending IDs. Optional health and metrics expose readiness, bounded capability classifications, duration distributions and counts only. Exclude user, session, prompt, credentials, filenames and model payloads from all tags. No web endpoint is activated by this starter.

### Fixed invocation bridge

Register the execution binding by calling `registry.register(binding.registration(definition))` on the trusted host registry before startup. Use the same durable PreparationStore instance on restart. The preflight stage returns a ToolProposal, the handler receives the protected prepared row only after approval and the reconciliation path is read-only. Exact public declarations, storage CAS and restart obligations are in the [execution tool catalog](../api/harness-execution.md).
