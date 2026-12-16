# Connect explicit MCP tools to devices and controlled execution

**MCP-02 · revision 4 · documented candidate.** Two separately published Java adapters implement `io.github.izuloom.korda.mcp.ToolHandler` from MCP-01. No adapter depends on its peer, a transport implementation, an MCP client or server, a model SDK, Spring, an installed native runtime or any product account. A host chooses which handlers to register. MCP protocols stay at the service edge. Start only explicitly declared operations with typed inputs under live authority.

## Decisions and evidence

* **source_audited**, 2026-12-16. [Tunnel client protocol](https://github.com/openai/tunnel-client/blob/72a71696e39463b60e1b9a9eb87fe98d75c3aec1/docs/protocol.md) separates polling, response correlation, progress and terminal delivery retries. Keep a correlated durable result even after the observer disappears. Korda uses its own device protocol. No hosted tunnel, model dependency or compatible control plane is implied.
* [ContextForge reverse proxy](https://github.com/IBM/mcp-context-forge/blob/7e8c1a31afd32dc372573d57e5477f9742c8361d/docs/docs/using/reverse-proxy.md) separates outbound registration from gateway-side virtual servers. Adopt explicit aliases with a fixed local catalog. No transport passthrough, arbitrary network target, provider authorization proxy or dynamically imported tools.
* Use [MCP HTTP authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) at the ingress. Issue a separate scoped device grant or execution authority on the trusted side. An external bearer token, JSON-RPC id and client tool hint each confer zero local permissions.
* **mechanism_verified** only for the device fixture's UTF-8 length, base64url and SHA-256 framing under Python 3 on Linux x86_64. **not_run** for Korda Java APIs, real delivery, process execution, native images and production workloads. Require MD01–MD07 and ME01–ME07 plus the independent composition gates.

Both contracts use public top-level types, immutable record components, defensive copies and no nulls. `S<T>` abbreviates `CompletionStage<T>`. Reject nulls synchronously with `NullPointerException` and malformed local configuration with `IllegalArgumentException`. Domain denials produce bounded MCP-01 results. A call has one terminal resolution and a separate durable lifecycle. Use the MCP-01 progress, cancellation and observation rules. Host supplies executors, clocks, journals, dispatch clients and security ports. Adapters own their subscriptions, timers and in-flight maps. They MUST release every owned item even if an injected operation throws before returning its stage.

## mcp-device

Package `io.github.izuloom.korda.mcp.device`. Required public Korda dependencies `mcp-core` and `device-contracts`, each at a locked Central version. Internal streaming JSON codec `tools.jackson.core:jackson-core:3.2.1`, aligned with the MCP validator graph. Never depend on the JDK connector or Boot gateway. Both can supply `DeviceClient`.

```java
record DeviceRoute(String route, ToolDef definition, Endpoint target) {}
record DeviceInput(String route, String version, String argumentsJson) {}
record DeviceOutput(Outcome outcome, List<Block> content,
                    Optional<String> structuredJson, Optional<String> receiptId) {}
record DeviceGrant(String grantRef, Instant expiresAt) {}
interface BridgeAuthority {
    S<DeviceGrant> issue(Invocation incoming, DeviceRoute route, String requestId,
                         String digest, long deadlineMs);
    S<Identity> receive(InvocationContext context, DeviceRoute route, String digest);
    S<Boolean> disclosure(Identity identity, DeviceRoute route);
}
interface Correlations {
    S<Void> append(Identity identity, String requestRef, String toolCallId, String deviceRequestId,
                   String idempotencyKey, String digest, String state,
                   Optional<String> receiptId, Optional<String> outputDigest);
}
final class McpDeviceBridge implements AutoCloseable {
    public McpDeviceBridge(DeviceClient client, BridgeAuthority authority, Correlations journal,
                           ToolPolicy localPolicy, ScheduledExecutorService timer, Executor worker, Clock clock);
    public static Method<DeviceInput,DeviceOutput> method();
    public ToolHandler expose(DeviceRoute route);
    public ServiceHandler<DeviceInput,DeviceOutput> receiver(Map<DeviceRoute,ToolHandler> routes);
    public S<Void> drain(Instant deadline);
    public void close();
}
```

The device types here are from `io.github.izuloom.korda.device`. `Invocation`, `Identity`, `Outcome`, `ToolDef`, `ToolHandler`, `ToolPolicy` and `Block` are MCP-01 types. A route has a fixed endpoint triple, a registered method, a pinned complete tool definition and a route token. Match route tokens to `[A-Za-z0-9_-]{1,64}`. Reject duplicate tokens, mismatched schemas, dynamic target arguments and routes whose required transport features are unavailable. Snapshot the map before returning a receiver. Allow at most 64 routes, stable for one generation. A new table needs a new registration revision and fresh grants. Expose returns a distinct outbound handler for exactly one route. A receiver invokes only host-injected local handlers. A received device route cannot chain into another device route.

### Method and fixture

`method()` returns service `mcp`, method `invoke`, version 1, scope `mcp.invoke`, maxParallel 4, progress true and cancellable true. Input and output schema IDs are `mcp.invoke.input.v1` and `mcp.invoke.output.v1`. Register once on `Services` before manifest freeze. The following lines are the decoded request and response, separately. Property order is mandatory for the codec. No whitespace outside JSON string values. UTF-8 without BOM, minimal escapes, control codes as standard short escapes where available and lowercase four-digit Unicode escapes otherwise. Omit absent optionals. `argumentsJson` and `Block.json` preserve the exact inner validated string.

```jsonl
{"route":"r1","version":"v1","argumentsJson":"{\"text\":\"ok\"}"}
{"outcome":"SUCCESS","content":[{"type":"text","json":"{\"type\":\"text\",\"text\":\"ok\"}"}]}
```

Remaining optional response properties follow `content` in order `structuredJson` then `receiptId`. Require exact object shapes and enum names. Reject unknown keys, duplicates, nulls, noncanonical encodings and rounding. Revalidate inner JSON before use. Apply the tighter of MCP-01 and DEVICE wire v1 limits, including a 32768-byte total decoded payload, ≤16 nesting levels and negotiated envelope size after base64url encoding. Never truncate or send file bytes. A tool with large results must commit them to a separately authorized artifact service and return a reference fitting the declared output schema. If already executed and no validated result fits, record uncertainty and return the minimal UNKNOWN output when representable. Otherwise preserve the uncertain attempt for authenticated reconciliation.

The request is 65 bytes, unpadded payload `eyJyb3V0ZSI6InIxIiwidmVyc2lvbiI6InYxIiwiYXJndW1lbnRzSnNvbiI6IntcInRleHRcIjpcIm9rXCJ9In0`. For authenticated subject `s1` and `pc-2/worker/i-4` the device dispatch digest is `95f915d75b111bbd58b864da5ee89ca26d208ef6d691dbb59c49e30b101f7142`. Reproduce by length-prefixing the eight fields per DEV-C01, with `mcp`, `invoke`, `1` and these exact bytes as the last four. The response is 94 bytes. The digest excludes changing request IDs and credentials.

### Dispatch, cancellation and recovery

1. Compare the invocation key with the stored definition. Verify identity, policy, schema, fixed endpoint and deadline, including a local authorization result on the exact arguments. Create a fresh random 128-bit hex device request ID, distinct from requestRef, toolCallId and execution IDs. Store the opaque external request reference through the gateway's existing authenticated correlation. Bind the stable effect key to the device digest. Use the earlier of invocation deadline, credential expiry and now + 60 seconds, rounded down to UTC milliseconds. `issue` must mint a grant valid through that deadline or refuse it. Resolve subject in the same tenant as DEV-C01. Do not send the external credential. A policy or journal error before dispatch refuses the call.
2. Persist `RESERVED` with the subject-scoped key and digest using the authenticated journal partition. Partition every append by identity.domain and identity.subjectRef. Store the gateway and receiver sides in separate namespaces. Persist identity references only. Reusing an effect key with changed bytes conflicts. A repeated equivalent invocation must never bypass the durable Device dispatch journal. Use `DeviceClient.call(route.target(), method(), input, new CallOptions(requestId,key,deadlineMs,traceId,grantRef))` once. Never perform automatic reselection or resubmission. Persist `SENT` on accepted local handoff. If that append fails, continue observing, prohibit re-invocation and preserve the uncertainty marker. Append-only updates must be idempotent on (requestRef,deviceRequestId,state). Reject conflicting equal state records and late state regressions.
3. The device transport owns authorization, epoch fencing and atomic dispatch consumption. The receiver checks context target and exact method, grant, payload digest, current local policy and schema even if catalog discovery succeeded. `receive` maps verified context to a fresh attenuated MCP identity. Use a new target-local request reference and local tool-call ID. Record their correlation against context.options.requestId(), preserving the original key and deadline. Never trust a caller-supplied principal or route overlay. If cancellation is already requested, return CANCELLED before invoking. A worker polls a live cancellation signal every 100 ms and issues at most one handler cancel while a call is active. Stop polling on every terminal path.
4. Encode device progress stream ID as the current hop’s device request ID, sequence from the local progress event and payload `{"value":"2","total":"5"}` using nonnegative finite plain decimals. Omit absent total. Drop messages, coalesce on backpressure and discard stale sequence numbers. Map outbound `CallHandle.cancel("CALLER_CANCEL")` once. REGISTERED and DELIVERED map to REQUESTED, FINISHED to ALREADY_TERMINAL, STOPPED to REQUESTED until a verified final outcome, unknown or loss to UNKNOWN. A pre-dispatch cancellation that wins the admission race starts no work. The gateway journal transitions RESERVED → SENT → OBSERVED or RECONCILE. Also allow RESERVED → RECONCILE on a failed post-write append, RESERVED → OBSERVED on early refusal and RECONCILE → OBSERVED on independent proof. At the receiver reserve before invoking and append SENT when the operation starts. Reject any attempt to process a second reservation as a fresh invocation. Subscribing or unsubscribing never starts or cancels an operation.
5. Verify output against the route's schema and current disclosure permission at both ends. Persist `OBSERVED` with the canonical output digest and, when present, a verified opaque receipt reference before resolving the caller. On expiry, invalid result, loss of evidence, post-effect revocation or channel loss after possible dispatch, resolve UNKNOWN with no unauthorized content and append `RECONCILE`. An authenticated pre-start refusal remains REFUSED. Durable results can be queried through a separate explicit read-only tool under fresh policy. Receipt redelivery never replays a tool. Keep correlations through the device journal retention window, never age out unresolved work. Never append a caller credential or raw arguments.
6. Admit at most four calls per route and 32 per bridge instance. Reject overflow before submission. `drain` closes admissions, awaits in-flight calls until the earlier supplied/operation deadline, requests stops, persists uncertain states then releases timers, permits and subscriptions. Fail the drain stage on missing journal confirmation. `close` schedules a single five-second drain. Do not close the client, registry, host workers or target handlers.

## mcp-execution

Package `io.github.izuloom.korda.mcp.execution`. Public dependencies are only the published `mcp-core`, `execution-api` and `workspace`. Internal JSON codec `tools.jackson.core:jackson-core:3.2.1`. Consume `ExecutionService` and `ApprovalPort` via constructor injection. The caller supplies the policy, immutable operation catalog, durable effect index and authorized execution provider. This artifact contains neither a launcher nor a remote client.

```java
record ExecutionRoute(ToolDef definition, WorkspaceRef workspace, String recipeId,
                      String recipeDigest, boolean detached) {}
enum Action { INVOKE, INSPECT, RECONCILE, CANCEL, DISCLOSE }
enum Stage { RESERVED, DENIED, SUBMITTING, ATTACHED, RECORDED, UNCERTAIN }
record Binding(ExecutionId execution, String operationId, String requestDigest,
               long revision, Stage stage, Optional<String> specDigest,
               Optional<String> receiptId) {}
record Claim(Binding binding, boolean created) {}
interface ExecutionAuthority {
    S<CallContext> authorize(Invocation invocation, ExecutionRoute route,
                             Action action, String operationId);
    S<ExecutionSpec> materialize(ExecutionRoute route, Invocation invocation,
                                 ExecutionId id, CallContext context);
}
interface EffectIndex {
    S<Claim> claim(CallContext context, String operationId, String requestDigest);
    S<Binding> find(CallContext context, String operationId);
    S<Boolean> advance(CallContext context, Binding expected, Binding replacement);
    S<Boolean> recordRevision(CallContext context, Binding recorded, ExecutionReceipt receipt);
}
final class McpExecutionBridge implements AutoCloseable {
    public McpExecutionBridge(ExecutionService execution, ApprovalPort approval,
                              ExecutionAuthority authority, EffectIndex effects,
                              Executor worker, ScheduledExecutorService timer, Clock clock);
    public ToolHandler expose(ExecutionRoute route);
    public ToolHandler status(ExecutionRoute route, ToolDef statusDefinition);
    public ToolHandler cancel(ExecutionRoute route, ToolDef cancelDefinition);
    public S<Void> drain(Instant deadline);
    public void close();
}
```

Here `CallContext` and `ExecutionId` are from `io.github.izuloom.korda.execution`. `WorkspaceRef` is from `io.github.izuloom.korda.workspace`. Use qualified names for the MCP and Execution outcome enums. No cast of a workspace context or device identity. Persist only opaque references and validated facts. A failed or missing policy/index is a closed gate.

### Public tool contracts

Each invocation schema includes a required `operationId` string generated by the authorized consumer for this operation, a 128-bit random token rendered as 32 lowercase hex digits. The handler validates syntax independently of JSON Schema. No caller may provide an executable, command string, native path, tool digest, environment, target selection, policy, approval flag or sandbox mode. Use a closed schema per trusted recipe. Bind the recipe digest to the selected tool, immutable input version, allowed parameters, work directory, artifact declarations and enforced resources. Owners can narrow limits without changing previously granted operations. A changed effective recipe or target requires a new grant.

An example echo recipe accepts exactly `operationId` and `text`, 1–64 scalar values without NUL, as its two input fields. `text` becomes a single argv value following a literal end-of-options delimiter on a fixed synthetic tool which explicitly supports it. Closed stdin, no script, empty environment refs, pinned cwd in WORKSPACE, no network, 64 KiB per channel, terminate on overflow, queue 2 seconds and run 5 seconds. Output consists of a receipt projection with no channel bytes. Fixture request follows.

```json
{"operationId":"00000000000000000000000000000009","text":"ok"}
```

Status and cancel definitions are distinct named tools with closed schema containing only `operationId`. Reject registration if these shapes or the success schema cannot be satisfied. The success schema is an object with required `operationId` and `state`, optional `receiptId` and `cleanup`, all strings, additionalProperties false. States are `ACCEPTED`, `ACTIVE`, `CANCEL_REQUESTED`, `SUCCEEDED`, `FAILED`, `TIMED_OUT`, `CANCELLED` and `UNKNOWN`. Terminal states with verified receipts include receipt ID and cleanup `CLEAN` or `CLEANUP_PENDING`. The following is the only valid success shape for the fixture's clean synchronous receipt `r9`.

```json
{"operationId":"00000000000000000000000000000009","state":"SUCCEEDED","receiptId":"r9","cleanup":"CLEAN"}
```

Use one text block containing the state and the structured object. Copy a verified receipt ID into `ToolResult.receiptId`. Status query success means a valid observation was returned, independent of the observed execution outcome. A detached submission success means durable acceptance. Neither means the process succeeded. Return no artifact bytes, policy digest, command, local path, environment, exit diagnostics or queue secrets. An application may expose a separate authorized artifact tool by immutable ID and version.

### Admission, idempotency and reconciliation

1. Check exact route key and schema, then authorize INVOKE. `ExecutionAuthority` derives a namespaced host subject from authenticated domain and subject, binds the exact route and operation, intersects scopes, assigns a distinct request ID and sets the execution idempotency key to operationId. Its deadline never exceeds the invocation or authenticated lifetime. Denied, expired or missing host context yields REFUSED before any fact lookup. Never accept an authority record in tool arguments.
2. Build the request digest using SHA-256 over individually framed fields, each length an unsigned big-endian 32-bit count of exact UTF-8 bytes. Order is `mcp-execution/1`, origin, name, version, recipeId, recipeDigest, deviceId, applicationId, instanceId, workspaceId, generation as unsigned decimal, detached as `0` or `1`, exact arguments JSON. Object reordering under the same key is a conflict. Local retry attempts reuse the same authorized wire bytes. No credentials or timers in this digest.
3. `claim` atomically reserves a unique (namespaced subject,operationId) row with its request digest, a new random 128-bit execution ID, stage RESERVED, revision 1 and no receipt. Reserve the operation ID across routes for that subject. Store authenticated route and workspace binding in the host's authorization record and verify it on every read. A different digest returns conflict, zero new submissions. A matching existing binding can only inspect or reconcile the original effect after fresh authorization. Never resubmit even when observation is missing. A pre-submit denial requires a new operation and valid grant. Keep terminal rows at least seven days and through the retry horizon, permanent ID tombstones and no expiry of ambiguous rows. Serialize changes on expected stage plus revision, increment revision by one, preserve immutable fields and query the winner on compare failure.
4. Only the creator can `materialize`. The host builds a complete immutable `ExecutionSpec` from its fixed recipe. Verify ID and workspace including generation, exact recipe policy, command metadata, `ExecutionMode.SANDBOX_REQUIRED`, closed stdin, no script, immutable input and bounded outputs. Require policy enforcement of all mandatory resources. The owner must enforce the same recipe allowlist at the execution boundary. Call `plan(spec,ctx)` once. Reject denial, expired evidence, changed generation or unequal `ExecutionDigests.spec(spec)`. Obtain `approval.approve(decision.planId(),ctx)` via the host. Compare plan ID, spec, policy and evidence digests, workspace and expiry. Unavailable authorization never enables local trusted launch.
5. Before submit, honor a winning cancellation and revalidate permission. Persist RESERVED → SUBMITTING with the verified spec digest through compare-and-set. Denial before that transition records DENIED with no process. Submit the trusted approved plan once. Check `handle.id()`, persist ATTACHED, then observe `handle.events(new Cursor(""))` for progress and `handle.completion()` for the receipt. Detached return is ACCEPTED only after durable admission with matching ID. Keep the durable row for later status. No background retry. If only part of history exists, inspect the snapshot and use a fresh authorized cursor. Never pass channel or argument text to progress. Map distinct ordered phase changes to increasing local sequence numbers and use no synthetic completion percentages.
6. Before delivery reacquire DISCLOSE authority and verify receipt origin, ID, execution ID, spec and policy digests, workspace, revision and cleanup against the persisted admission. The authoritative store retains the approved policy digest and grant independently from the binding. Move ATTACHED or UNCERTAIN to RECORDED atomically with the verified first settlement. Confirm the exact receipt with `recordRevision` before returning it, including when already RECORDED. A verified clean successful receipt maps to SUCCESS. Failed or timed-out execution maps to TOOL_ERROR. Verified cancellation maps to CANCELLED. CLEANUP_PENDING suppresses exports and turns a nominal success into TOOL_ERROR while retaining its real process state. Lost or inconsistent evidence after SUBMITTING means UNCERTAIN, UNKNOWN, no unverified receipt. Failure to persist observation also requires reconciliation.
7. The status handler authorizes INSPECT before `find`. Missing and forbidden are indistinguishable to unauthenticated callers. For SUBMITTING or UNCERTAIN, authorize RECONCILE then call `execution.reconcile(id,ctx)`. Otherwise use `execution.inspect(id,ctx)` for a known active or recorded operation. A RESERVED row reports pending observation only (state UNKNOWN), a DENIED row gives REFUSED. Never infer failure from an unavailable target. Verified active work reports ACTIVE. Only a fresh matching receipt and valid disclosure authority can settle an uncertain row. A durable reconciliation can first move SUBMITTING to UNCERTAIN, then to RECORDED. Never transition a stored SUBMITTING row back to RESERVED. A crash during reservation leaves a blocked operation until authoritative reconciliation proves its disposition.
8. Caller cancellation, the explicit cancel tool and host shutdown share one cancellation path. Authorize CANCEL against the original binding. A winning CAS on RESERVED blocks submit. A cancellation winning even before claim seals local admission and resolves the waiting call without creating or submitting a plan. Mark DENIED only if a RESERVED row exists and the cancellation compare wins. Resolve the winning pre-admission stop as CANCELLED with no receipt. For an accepted operation invoke `execution.cancel(id,new CancelRequest("CALLER_CANCEL",Duration.ofSeconds(2)),ctx)` once per authorized cancellation request. REGISTERED, RECEIVED or STOPPED project to REQUESTED until a final receipt. ALREADY_FINISHED maps to ALREADY_TERMINAL. An explicit cancel result returns CANCEL_REQUESTED only when a cancellation request was recorded, otherwise query the current state. A race with SUBMITTING is uncertain until reconciled. Observer disconnect never causes an implicit launch or a fabricated stop.
9. Cap in-flight work at 16 operations per instance and 4 per identity. Reject before reservation on overflow. Observe the monotonic wait deadline even while host stages are pending. A timeout before admission prohibits a late submit. A timeout after possible admission persists uncertainty. `drain` seals new calls, awaits active handlers to the supplied deadline and ends subscriptions, not detached operations. `close` schedules one five-second drain. Unverified delivery remains in the durable index for the next owner.

## Composition and release

Jackson Core 3.2.1 was checked against [Central](https://repo.maven.apache.org/maven2/tools/jackson/core/jackson-core/3.2.1/jackson-core-3.2.1.pom), observed POM SHA-256 `f927d4f4d318643eb8fc201636d6abda994fc1225f55d9dac17b7273adf789aa`. Apply the exact MCP-01 selection including databind, YAML and Core 3.2.1 and annotations 2.22 from the published Korda core. Require identical effective trees under Maven and Gradle. Use independent processes when a connector, Boot host, Google adapter or MXC runtime resolves a different JSON or SDK baseline. A host can implement `DeviceClient` or `ExecutionService` as a trusted authenticated proxy to its execution or routing service. Such a boundary must preserve endpoint, current authorization, framed digests, attempt and operation identity, deadline and cancellation semantics. No local dependency substitution, global override or serialization of Java objects across the boundary. Exercise each combination independently. Verify the standalone adapter with an external consumer implementing public ports, then verify real host composition before advertising that combination. Require identical behavior in real native binaries for both bridge modules including malformed data, async completion and cleanup. A JVM-only provider cannot satisfy these bridge gates.

## Implementation decisions

These seven decisions complete MCP-02. All public declarations remain in the two adapter catalogs. Database layouts below define the host-side records and fixture transaction semantics. Neither adapter selects or packages a database driver. An in-memory double is restricted to pure mapping tests.

### 1. Freeze route identity and wire bytes

Use case-sensitive service IDs and canonical UTF-8. The gateway owner binds the MCP identity domain to the Device principal tenant and subjectRef to its opaque subject. Distinct accounts cannot share this pair. If issuer-specific identifiers require remapping, the host must provision these canonical opaque aliases before it constructs the MCP identity. A grant issuance must compare the selected target and recomputed payload digest to that same authenticated identity. The receiver ignores identity data in arbitrary metadata. No unversioned forwarding fallback.

Build the POM with the exact Jackson Core 3.2.1 implementation dependency and apply MCP-01's reviewed runtime selections through the released Korda core. Use `JsonFactory.builder()` and `StreamReadFeature.STRICT_DUPLICATE_DETECTION`. Shape validation occurs in this order.

1. Check the negotiated envelope byte bound in the Device transport. Reject a decoded payload above 32768 bytes. Validate strict UTF-8 and a single root object. Reject unknown keys and out-of-order fields, then read actual strings and explicitly reject isolated surrogate code units. Duplicate detection alone does not establish valid scalar data.
2. At each level count the exact encoded bytes, decoded string lengths, nesting and tokens against both parent contracts. Apply the same checks to embedded argumentsJson, content json and structuredJson. Re-encode the outer object in the specified order using minimal escapes and compare bytes. Preserve the inner input strings exactly, including legal insignificant whitespace. Never defer validation until after a typed handler has started.
3. Compare the configured route, tool key, capability, input/output schema IDs and authorization proof against the immutable snapshot. Reject an unknown outcome or attempted serialized Java class name. No field discriminator selects a class. Use the fixed `Method<DeviceInput,DeviceOutput>` and the two registered codecs. `Services.register` precedes `manifest` and the transport invokes `Services.invoke` using the authenticated context and canonical input bytes.

Use the existing r1/v1 fixture. The following values are for exact payload bytes without LF. Unpadded base64url follows [RFC 4648 section 5](https://www.rfc-editor.org/rfc/rfc4648.html#section-5). The Device transport's own negotiated limit applies again after expansion.

| Value | Bytes | SHA-256 |
| --- | --- | --- |
| DeviceInput for text ok | 65 | 0a8569b41ec15ed062431c9680c6242f808ddcdd0b48a5f01c7e84d60338b3a4 |
| DeviceOutput for text ok | 94 | c6caf81e80f4a0e61b8dae74e934bf918b541156df56a13e63567eb35267ec67 |
| Progress `{"value":"2","total":"5"}` | 25 | 7d6ff68a4a4cc33c54d4bf8f82d0359d910cefb7b8d420b24b1863fd77ea194b |
| Subject s1, pc-2/worker/i-4, service mcp, invoke, version 1 and input, framed | 122 | 95f915d75b111bbd58b864da5ee89ca26d208ef6d691dbb59c49e30b101f7142 |

The canonical output payload is `eyJvdXRjb21lIjoiU1VDQ0VTUyIsImNvbnRlbnQiOlt7InR5cGUiOiJ0ZXh0IiwianNvbiI6IntcInR5cGVcIjpcInRleHRcIixcInRleHRcIjpcIm9rXCJ9In1dfQ`. The progress payload is `eyJ2YWx1ZSI6IjIiLCJ0b3RhbCI6IjUifQ`. Render finite progress values as plain decimal strings using BigDecimal.valueOf(value).stripTrailingZeros().toPlainString(), with either signed zero normalized to `0`. Drop a sample exceeding 64 decimal characters. Omit absent total. No text message goes into WSS progress. Require the current hop’s device request ID as stream ID, strictly increasing sequence and bounded positive total. A declined sink offer coalesces into the newest sample only.

### 2. Serialize device admission and delivery

Use one callback mailbox per device request. A worker consumes the mailbox, and the scheduler only posts deadlines or cancellation checks. Keep one pending terminal callback, one stop request and one latest progress sample. Admit under a short lock that checks seal state, bridge count <32 and route count <4. Reserve both counters in the same transition. All asynchronous callbacks include their captured operation token and may settle only that operation. Release both counters exactly once on terminal, even if a callback throws synchronously.

```text
outbound(incoming, configured)
  check tool key, endpoint, current grants and exact schema, reserve both permits
  encode the canonical input once, calculate digest and clamped absolute deadline
  await issue, reject a grant expiring before the proposed deadline
  await gateway RESERVED append, reject if sealed, expired or cancellation already won
  mark possible write, call the injected DeviceClient once with that endpoint and method
  install progress and result observers, append SENT and hold early results until commit
  validate response, recheck disclosure permission, append OBSERVED before release
  if post-write proof fails, append RECONCILE and return UNKNOWN without raw content

receiver(context, input)
  require current transport reservation consumption and matching authorized target
  recompute digest from context principal and canonical input, await receive
  check actual local policy against decoded arguments and the registered route
  allocate local request reference and call ID, bind to the device request ID
  append receiver RESERVED, check cancellation and deadline again
  invoke exactly one local handler after the authorized transition
  append SENT, observe an immediate result only after this commit
  validate content and current disclosure, commit observation before returning
```

Dispatch admission belongs to the authoritative Device journal. A duplicate RESERVED audit write alone never grants another admission. A connection handover may deliver a historical result on the new verified connection without admitting new work under an old lease. The bridge never stores a connection as an execution target. On a client-call exception after entering possible-write, classify UNKNOWN unless the transport proves refusal before handoff. A lost SENT acknowledgement triggers reconciliation even if an early result arrived. Keep observed facts under restricted storage for a fresh authorized query.

#### Bind the two Device attempts

An MCP route is fixed before dispatch. The upstream attempt U belongs to the caller of DeviceClient.call. The downstream attempt W belongs to the owner delivering mcp.invoke to a worker. A direct call has W = U. A call relayed between sessions has distinct U and W. The cluster forward preserves U and carries a separate authenticated relay correlation. Apply the following rules separately at the two bridge instances.

| Boundary | Worker side | Caller side |
| --- | --- | --- |
| Audit | Correlations.append uses the verified context.options().requestId(), W. Reserve a new target-local request reference and tool-call ID. | Correlations.append uses the ID supplied to DeviceClient.call, U. Retain the initiating request reference and tool-call ID. |
| Progress | Emit streamId W for this attempt only. The Device owner checks W against the current waiter, maps the frame request ID and this stream ID to U and preserves exact bytes and sequence. | Require streamId U on the returned handle. Drop a mismatched stream, a stale operation token, unknown or old connection callback or repeated sequence. A dropped sample never changes tool outcome. |
| Cancellation | Poll the authorized cancellation flag. A denied action leaves the flag unchanged. At most one handler cancel for the active attempt. | Use only the original handle. The Device owner maps an allowed cancel to W and its acknowledgement back to U. A mismatched acknowledgement, denied control or lost confirmation means UNKNOWN for the cancellation observer. Continue observing the actual result. |
| Receipt | Preserve its own immutable stream, revision and origin through delivery. | Never translate the receipt stream as if it were progress. Reauthorize before disclosure. |

BridgeAuthority.issue grants the original request. DEV-C01 issueDownstream creates an attenuated reference bound to W and the same verified tenant, subject, target, method, effect key and digest. BridgeAuthority.receive must check the actual downstream binding and its possibly shorter deadline. Neither bearer equality nor U = W is required. An original invoke decision cannot authorize cancellation. Device authorization evaluates cancellation separately at each enforcement point.

The transport host records both attempt IDs under the immutable DEV-C01 dispatch key K = (tenant,subject,idempotencyKey). Join gateway and receiver audit records through K, the verified delivery row and matching payload digest. Require that the originating row has U and the matching receiver row has W. Authorized duplicate observers can have distinct new U values and no counterpart at the worker. Link those observers to the same K and original binding. Never infer which attempt executed from arrival order. A missing link after a crash requires host reconciliation. Correlations is the append port only. The host owns readback, duplicate transition checks and recovery scans against the protected projection. It may append corroborated OBSERVED only with current authority and a verified immutable outcome. No recovered row starts a handler.

For startup without a dependency cycle, build the inbound bridge first using a host DeviceClient whose call returns a failed ACCESS_DENIED handle for every outbound attempt. This bridge exposes only receiver. Register that handler before the service table freezes. After the authenticated connector or gateway is ready, build the separate outbound bridge with the real borrowed DeviceClient and the gateway journal namespace. Calls to receiver must never invoke the denied client. A host proxy across incompatible Jackson graphs must preserve hop-local IDs, cancellation, progress and the authenticated delivery correlation. A result-only proxy cannot satisfy this profile.

### 3. Persist correlations without persisting credentials

Use opaque subjects and binary identifier comparison. The reference host stores UTF-8 tokens as case-sensitive text, SHA-256 as exactly 64 lowercase hex, revisions as positive signed 64-bit integers and instants as signed UTC epoch milliseconds. Nullable values are marked optional. Do not store raw arguments, bearer strings, credential references, model text or process channels.

| Relation and primary key | Fields and indexes | Transaction |
| --- | --- | --- |
| bridge_attempt(domain, subjectRef, side, requestRef, deviceRequestId) | side GATEWAY or RECEIVER, toolCallId, operationKey, digest, state, receiptId optional, outputDigest optional, revision, observedMs. Unique (domain,subjectRef,side,deviceRequestId). Index (domain,subjectRef,operationKey), (state,observedMs). | Insert first RESERVED row at revision one. Compare stored key, call identity and digest before observing an existing row. Update with previous revision and permitted state. |
| bridge_transition(domain, subjectRef, side, requestRef, deviceRequestId, state) | Parent foreign key, revision, digest, receiptId optional, outputDigest optional, recordedMs. Unique parent plus revision. | Insert in the same transaction as the attempt projection. An exact duplicate returns success. Conflicting values reject and mark the attempt for investigation. |
| bridge_receipt(domain, subjectRef, receiptId, receiptRevision) | Verified origin, deviceRequestId, bodyDigest, recordedMs. Index deviceRequestId and origin. | Host receipt inbox persists the immutable fact before acknowledgement. Match the reference on projection. No second effect on repeated ingest. |

The side is a trusted host journal namespace, selected at assembly. For a process serving both directions, use two bridge instances bound to their respective append ports. Key dispatch and audit separately. One operation may legitimately have more than one observer. A transport retry must keep the same stable operation key and payload, and must use the authorized receipt or state lookup rather than an automatic repeat invoke.

Use a single writer transaction with the order attempt → transition. Lock the attempt or atomically insert it, compare identity, digest and stage, insert the transition and update revision, then commit before completing the stage. On conflict roll back the whole transaction. On an indeterminate commit, query the transition with the same key and exact values. Repeating an immutable audit append is allowed. Starting another handler is forbidden. Receiver and gateway journals are independent. A network send cannot be atomically committed with them. A crash at this boundary must leave a lookup instruction and never pretend distributed exactly-once execution.

### 4. Derive and reserve the execution identity

The trusted host maps (domain,subjectRef) into an injective execution subject. Use the local registry's immutable opaque subject ID. Require a current relay authority binding the exact subject, action, route key, recipe digest, workspace and operation. The authority service records that binding on the issued context's unique request ID. Every EffectIndex method validates the host binding rather than trusting reconstructed Java record values. This gives the index the required route and issuer context without passing bearer data into it.

The execution request digest covers these 13 separately framed values with four-byte unsigned big-endian lengths. The last field is exact JSON, not its hash. The fixture recipe digest below is a synthetic test value of 64 lowercase a characters. Computing this framing does not approve any real recipe.

```json
["mcp-execution/1","local","echo","v1","echo1","aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","pc-2","worker","i-4","w-8","12","0","{\"operationId\":\"00000000000000000000000000000009\",\"text\":\"ok\"}"]
```

| 228-byte framed vector | SHA-256 |
| --- | --- |
| Original | e72a8b303b5f536a90f395dac3dac991d15d21d74ec69ce2221404405224acd3 |
| Detached field changed from 0 to 1 | e0407642ec4407f60f960aec8703d0bc03610d8523a8a5cce54709c1ff503ebb |
| Original detached flag, inner JSON fields reordered to text then operationId | 489790da568dd5e3d4668fb827262ea1dd403d132ae175d8482a740f65e2c635 |

Copy all other fields unchanged in the two mutations. Each mutation under an existing operation ID must fail before submission. Re-authorized queries carry only operationId and use the original durable binding. They never recalculate the invocation digest from a status or cancellation request.

| Relation and primary key | Required fields | Index and constraint |
| --- | --- | --- |
| bridge_effect(subjectKey, operationId) | requestDigest, executionId, target, workspaceId, generation, routeKey, recipeDigest, stage, revision, specDigest optional, receiptId optional, createdMs, changedMs | Unique executionId. Index (stage,changedMs). Require generation and revision positive. Preserve immutable identity and digest. |
| bridge_admission(subjectKey, operationId) | planId, executionId, specDigest, policyDigest, evidenceDigest, approvedUntilMs, trustedPolicyRef | Foreign key to effect. Unique planId. Store only an opaque reference to restricted policy evidence. Require matching authoritative plan when moving into SUBMITTING. |
| bridge_settlement(subjectKey, operationId, receiptRevision) | receiptId, verifiedOrigin, executionId, evidenceDigest, outcome, cleanup, endedMs | Unique (verifiedOrigin,receiptId,receiptRevision). Require a verified receipt from the execution store. Never replace a conflicting row. |
| bridge_retired(subjectKey, operationId) | executionId, requestDigest, retiredMs | Permanent identity tombstone. Compare before claiming an absent row. Protect deletion of unsettled records by foreign keys and the retention transaction. |

The host captures the admission facts in its trusted approval store during plan issuance. In the transition transaction resolve the admission by operation and execution ID under that same subject and require an identical trusted spec digest. The settlement host reads its authoritative receipt store under renewed authority before committing the settlement projection. A remote port must carry a verified immutable proof into host storage first. An unavailable corroborating record leaves work unresolved. Never accept a Binding alone as evidence or infer a terminal receipt revision from the index revision.

### 5. Fence concurrent creators and cancellations

Use the same order in all mutating transactions. Lock the subject's operation identity, compare live authority and tombstone, then effect, admission and settlement in that order. In a database supporting serializable isolation use a short transaction and unique insert. For the single-node SQLite fixture use BEGIN IMMEDIATE, foreign keys on, WAL and synchronous FULL. Follow [SQLite atomic conflict handling](https://www.sqlite.org/lang_upsert.html), [WAL](https://www.sqlite.org/wal.html) and [PostgreSQL transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html). No transaction remains open across a provider call or network wait.

```text
claim(subject, operation, digest)
  begin serialized transaction and verify live authority
  reject any retired identifier
  insert RESERVED, revision 1, fresh execution ID if absent
  read exact (subject, operation), compare digest in full
  on mismatch abort and return BAD_INPUT
  commit and return created only for the winner of the insert

advance(expected, replacement)
  verify immutable components and exact revision increment
  require an allowed state pair and its corroborating records
  update where subject, operation, execution, digest, revision and stage match
  commit corroborating records and projection together if one row won
  otherwise rollback, return false, load winner for observation only

submit(claim)
  require caller is creator, live evidence and complete immutable specification
  authorize and plan once, approve the exact decision, compare all bindings
  attempt RESERVED to SUBMITTING with verified spec digest
  if lost, inspect only
  call ExecutionService.submit once, require returned execution ID
  attach only through SUBMITTING to ATTACHED and observe or return ACCEPTED
  any ambiguous boundary goes to UNCERTAIN, never to a second submit
```

To reconcile a fresh receipt while the row is still SUBMITTING, first advance to UNCERTAIN then RECORDED. A confirmed pre-submit denial transitions only RESERVED → DENIED. An admission commit with unknown outcome is not a creator permit. If a grant is no longer valid after the submission fence, prohibit the delayed call and reconcile the reservation. Before a new claim, an already observed caller cancellation seals the local task and sends nothing. When cancellation arrives while claim is in flight, a successful creator callback must seal RESERVED → DENIED before returning. It cannot start materialization or reenter eligibility. The active actor and status/cancel handlers share one row, with the authoritative compare-and-set as the tie-breaker.

### 6. Bound observations, errors and recovery

At most four active calls per authenticated identity and sixteen per execution bridge. Keep a separate coalesced stop flag for each active operation and process expiry independently of subscriber demand. A new explicit status or cancel tool still requires fresh authorization. The active caller’s cancel() uses its own control slot even at full admission. A separately invoked status or cancel tool consumes an ordinary permit and returns REFUSED on overflow before host lookup. Detached work remains under provider control. A scheduler posts work onto the bounded actor, never executes user callbacks. Only phases strictly newer than the last observed revision are exposed. A new progress subscriber never receives raw channel output. On a stale event cursor, fetch a new authorized snapshot before attaching to its returned cursor. Never reset to the beginning to mask a gap.

| Failure or proof | Outer observation | Mandatory recovery behavior |
| --- | --- | --- |
| Invalid canonical bytes, route mismatch, signature or authority rejection before effect | REFUSED or the protocol BAD_INPUT projection | Zero handler or submit calls. Reveal no hidden route, subject or prior receipt. |
| Device capacity exceeded, unavailable admission store or elapsed deadline before handoff | REFUSED and bounded reason | Release permits. A future operation needs a fresh authorized entry. |
| Stop merely received, operator disconnected, outstanding callback expired or unverified remote receipt | REQUESTED on verified cancellation request, UNKNOWN for uncertain effect | Keep pending durable facts. A status read reauthorizes and reconciles. No new submit. |
| Known terminal receipt with changed digest, generation or policy | UNKNOWN, quarantine mismatched evidence | Preserve the prior verified revision and request independent reconciliation. |
| Verified clean success, known application failure or proven stop | SUCCESS, TOOL_ERROR or CANCELLED | Commit settlement before disclosure. No unauthorized content. A query can itself succeed while reporting a failed process. |
| Failed cleanup on nominal success | TOOL_ERROR with the authorized process state and CLEANUP_PENDING | Withhold artifact export. Verify cleanup independently before freeing the workspace. |

Restart with admission sealed. Validate schema markers and durable constraints, read unresolved attempts by (state,observedMs), then effects by (stage,changedMs), 128 records per keyset page with primary key as tie-breaker. For each row use current authority to query Device dispatch or execution evidence. A prior RESERVED row without a proved owner must remain blocked. RECONCILE and UNCERTAIN have observation rights only. A confirmed terminal result may be redelivered after authorization. Expired access keeps audit facts protected and inaccessible to that caller. Open unrelated routes only after old ownership is fenced and outstanding work accounted against capacity.

### 7. Migration and independent mechanism evidence

Initialize schema version one under an exclusive migration lock. Validate type, collation, uniqueness and foreign keys and write the version marker in the same transaction. Additive migration creates new columns as nullable, backfills in keyset chunks with per-row revision checks, compares identity sets and transition counts and verifies every stored digest. A second run is idempotent. Seal admissions for final comparison. Require zero missing or duplicate rows before advancing the marker. Preserve identity tombstones and all ambiguous records. Before accepting a new effect roll back by switching back to the untouched store. After a new effect, fence both stores and reconcile forward. Never restore a backup that makes an existing operation ID claimable. Purge only settled body data after the longer of seven days and the authorized retry horizon. Unknown schema version, failed integrity checks or missing authority proof block the affected host.

**mechanism_verified**, Linux x86_64, Python 3.15.2, SQLite 3.53.1, Oracle JDK 27.0.1.1 targeting release 25 and Jackson Core 3.2.1. Independent Python big-endian framing and Java ByteBuffer plus MessageDigest produced the same original 228-byte SHA-256 above. Jackson strict duplicate detection rejected repeated text with StreamReadException. Token iteration still returned one isolated surrogate for an escaped lone high surrogate. The explicit scalar check is mandatory.

A disposable local WAL database with FULL synchronization ran 32 independent connections at a barrier. Exactly one unique effect insert and one conditional RESERVED revision-one to SUBMITTING revision-two update succeeded. A child process exited abruptly before committing revision three. Reopening retained SUBMITTING/2. The same child procedure exiting immediately after commit retained UNCERTAIN/3. A stale revision-two update affected zero rows. A reconciliation advanced to RECORDED/4 with one receipt row after two identical inserts. Integrity check returned ok. This verifies transaction primitives and process-exit durability only. It provides no proof of multi-node fencing, power-loss behavior, actual execution policy, cross-process authentication, AOT or the future Java adapters.


## Rehearsal decisions

### Device bytes and terminal identity

Count bytes after both serializations. The bridge can validate the decoded payload cap, but only the Device transport knows the exact envelope. At each hop serialize the complete canonical envelope with an empty payload string to size the fixed fields as H UTF-8 bytes, including both quotes. Let B be negotiated maxBytes. Reject H greater than B. For n decoded bytes require n ≤ 32768 and `H + floor((4*n+2)/3) ≤ B`. Compute in signed 64-bit arithmetic and check the final serialized size as well. Repeat on the downstream connection with its own IDs and limits. No smaller payload is obtained by modifying the original JSON.

For the r1/v1 vectors replace only `ok` by repeated lowercase ASCII a. Use an input schema admitting that many characters and no output schema for this codec fixture. The following values were measured independently by serializing both JSON levels without spaces or ASCII escaping and hashing exact UTF-8.

| Payload | Repetitions | Decoded bytes | Base64url characters | SHA-256 |
| --- | --- | --- | --- | --- |
| Input | 32705 | 32768 | 43691 | 382dbefd5d711207611dcf1804c8cf237573e3d5b4a1e73a7f34a8e7575a8e7a |
| Output | 32676 | 32768 | 43691 | 9c4e7392e60464b1ffdc4bc4a6787837dd7df789b1cdc89ccac8cd3b5d495764 |

Replace the last a with U+00E9. Both vectors now occupy 32769 bytes despite unchanged scalar counts. Refuse the oversized input before issue. For an oversized result after possible effect append RECONCILE, emit only the 34 bytes `{"outcome":"UNKNOWN","content":[]}` if delivery permits and never invoke again. If a stricter transport limit rejects a locally valid input, only verified rejection before handoff permits REFUSED. Failure after possible dispatch gives UNKNOWN. Do not predict negotiated response space inside a handler that has no connection metadata.

The request digest alone cannot distinguish two different receiptless replies. Keep it unchanged throughout. On OBSERVED append outputDigest as SHA-256 of the complete canonical DeviceOutput, including the outcome and all present optionals, 64 lowercase hexadecimal digits. An authenticated pre-send refusal or acknowledged pre-start cancellation uses its canonical empty-content output. The other three states require both outputDigest and receiptId absent. Compare every supplied field for an existing transition before evaluating a new transition. An exact historical replay succeeds without rolling back the head. A difference aborts the write, preserves the first fact and blocks disclosure pending investigation. No digest alone confers authority or reconstructs content. When upgrading an earlier journal, backfill only from verified immutable output bytes. Quarantine any unprovable observation before enabling the affected route.

### Execution settlement after the first receipt

Treat binding revision, snapshot revision and receipt revision as distinct counters. Neither a provider phase nor a higher snapshot revision proves delivery. For INSPECT use the returned ExecutionSnapshot directly. For RECONCILE take `Reconciliation.snapshot()` and check outstanding obligations before disclosure. Require the reserved execution ID and OBSERVED confidence. Map QUEUED, STARTING, RUNNING, STOPPING and FINALIZING without a receipt to ACTIVE. A stop phase alone does not confirm a caller request. PLANNED, REJECTED or missing evidence after a submit fence resolve UNKNOWN until independently corroborated. A RECORDED snapshot must contain a verified receipt. A receipt in another phase or a mismatched identity is inconsistent. Never regress a settled operation to ACTIVE. A reserved lookup with no submit fence can expose only the authorized UNKNOWN state. A valid status read describing a failed or cleanup-pending process returns MCP SUCCESS. Missing proof after a possible effect returns MCP UNKNOWN with no receipt. Denied disclosure returns no projection.

1. The winning transition to RECORDED writes the binding and the first corroborated settlement together. A concurrent loser reloads the exact winner and can only observe. A missing acknowledgement never causes another submit. Use the provider's immutable receipt store for comparison, including process facts absent from the bridge projection. Keep a verified stored reference to those facts under the origin, receipt ID and receipt revision.
2. Before releasing any terminal projection call `effects.recordRevision(discloseContext, recorded, receipt)`. Validate current authority and lock the same subject, operation and effect in the established order. Require a matching RECORDED binding and receipt ID. Compare the supplied receipt with the independently verified provider version and immutable admission. Compare all earlier process facts including exit, signal, timestamps and outcomes. Allow only evidence additions and independently verified cleanup progress. Preserve the receipt ID. CLEAN never regresses. A verified CLEANUP_PENDING receipt remains reportable as pending even with an outstanding cleanup obligation. Any unverified conflicting obligation blocks settlement.
3. For an equal revision require identical immutable contents. A conflicting saved revision, changed outcome or forged newer revision aborts with PROTOCOL and quarantines the evidence. For an identical latest revision return true without inserting. A lower consistent revision or stale expected binding returns false. A newer valid revision inserts one settlement and returns true after commit. Concurrent writers re-read the unique winner in the same serialized comparison. Never increment the binding revision here. There is no RECORDED to RECORDED transition.
4. On false refresh the binding and snapshot once with new authority. A second stale result, failed commit or unresolved proof returns UNKNOWN with no receipt. A later authorized query may observe the same settlement. Recheck expiry and disclosure before returning. Cleanup repair changes the next authorized observation, never a result already delivered.
