# Connect explicit MCP tools to devices and controlled execution

**MCP-02 · revision 1 · documented candidate.** Two separately published Java adapters implement `io.github.izuloom.korda.mcp.ToolHandler` from MCP-01. No adapter depends on its peer, a transport implementation, an MCP client or server, a model SDK, Spring, an installed native runtime or any product account. A host chooses which handlers to register. MCP protocols stay at the service edge. Start only explicitly declared operations with typed inputs under live authority.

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
                   Optional<String> receiptId);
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

Remaining optional response properties follow `content` in order `structuredJson` then `receiptId`. Require exact object shapes and enum names. Reject unknown keys, duplicates, nulls, noncanonical encodings and rounding. Revalidate inner JSON before use. Apply the tighter of MCP-01 and DEVICE wire v1 limits, including a 32768-byte total decoded payload, ≤16 nesting levels and negotiated envelope size after base64url encoding. Never truncate or send file bytes. A tool with large results must commit them to a separately authorized artifact service and return a reference fitting the declared output schema. If already executed and no validated result fits, record uncertainty and return a minimal UNKNOWN output.

The request is 65 bytes, unpadded payload `eyJyb3V0ZSI6InIxIiwidmVyc2lvbiI6InYxIiwiYXJndW1lbnRzSnNvbiI6IntcInRleHRcIjpcIm9rXCJ9In0`. For authenticated subject `s1` and `pc-2/worker/i-4` the device dispatch digest is `95f915d75b111bbd58b864da5ee89ca26d208ef6d691dbb59c49e30b101f7142`. Reproduce by length-prefixing the eight fields per DEV-C01, with `mcp`, `invoke`, `1` and these exact bytes as the last four. The response is 94 bytes. The digest excludes changing request IDs and credentials.

### Dispatch, cancellation and recovery

1. Compare the invocation key with the stored definition. Verify identity, policy, schema, fixed endpoint and deadline, including a local authorization result on the exact arguments. Create a fresh random 128-bit hex device request ID, distinct from requestRef, toolCallId and execution IDs. Store the opaque external request reference through the gateway's existing authenticated correlation. Bind the stable effect key to the device digest. Use the earlier of invocation deadline, credential expiry and now + 60 seconds, rounded down to UTC milliseconds. `issue` must mint a grant valid through that deadline or refuse it. Resolve subject in the same tenant as DEV-C01. Do not send the external credential. A policy or journal error before dispatch refuses the call.
2. Persist `RESERVED` with the subject-scoped key and digest using the authenticated journal partition. Partition every append by identity.domain and identity.subjectRef. Store the gateway and receiver sides in separate namespaces. Persist identity references only. Reusing an effect key with changed bytes conflicts. A repeated equivalent invocation must never bypass the durable Device dispatch journal. Use `DeviceClient.call(route.target(), method(), input, new CallOptions(requestId,key,deadlineMs,traceId,grantRef))` once. Never perform automatic reselection or resubmission. Persist `SENT` on accepted local handoff. If that append fails, continue observing, prohibit re-invocation and preserve the uncertainty marker. Append-only updates must be idempotent on (requestRef,deviceRequestId,state). Reject conflicting equal state records and late state regressions.
3. The device transport owns authorization, epoch fencing and atomic dispatch consumption. The receiver checks context target and exact method, grant, payload digest, current local policy and schema even if catalog discovery succeeded. `receive` maps verified context to a fresh attenuated MCP identity. Use a new target-local request reference and local tool-call ID. Record their correlation against context.options.requestId(), preserving the original key and deadline. Never trust a caller-supplied principal or route overlay. If cancellation is already requested, return CANCELLED before invoking. A worker polls a live cancellation signal every 100 ms and issues at most one handler cancel while a call is active. Stop polling on every terminal path.
4. Encode device progress stream ID as the device request ID, sequence from the local progress event and payload `{"value":"2","total":"5"}` using nonnegative finite plain decimals. Omit absent total. Drop messages, coalesce on backpressure and discard stale sequence numbers. Map outbound `CallHandle.cancel("CALLER_CANCEL")` once. REGISTERED and DELIVERED map to REQUESTED, FINISHED to ALREADY_TERMINAL, STOPPED to REQUESTED until a verified final outcome, unknown or loss to UNKNOWN. A pre-dispatch cancellation that wins the admission race starts no work. The gateway journal transitions RESERVED → SENT → OBSERVED or RECONCILE. Also allow RESERVED → RECONCILE on a failed post-write append, RESERVED → OBSERVED on early refusal and RECONCILE → OBSERVED on independent proof. At the receiver reserve before invoking and append SENT when the operation starts. Reject any attempt to process a second reservation as a fresh invocation. Subscribing or unsubscribing never starts or cancels an operation.
5. Verify output against the route's schema and current disclosure permission at both ends. Persist `OBSERVED` plus a verified opaque receipt reference before resolving the caller. On expiry, invalid result, loss of evidence, post-effect revocation or channel loss after possible dispatch, resolve UNKNOWN with no unauthorized content and append `RECONCILE`. An authenticated pre-start refusal remains REFUSED. Durable results can be queried through a separate explicit read-only tool under fresh policy. Receipt redelivery never replays a tool. Keep correlations through the device journal retention window, never age out unresolved work. Never append a caller credential or raw arguments.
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
6. Before delivery reacquire DISCLOSE authority and verify receipt origin, ID, execution ID, spec and policy digests, workspace, revision and cleanup against the persisted admission. The authoritative store retains the approved policy digest and grant independently from the binding. Move ATTACHED or UNCERTAIN to RECORDED atomically. A verified clean successful receipt maps to SUCCESS. Failed or timed-out execution maps to TOOL_ERROR. Verified cancellation maps to CANCELLED. CLEANUP_PENDING suppresses exports and turns a nominal success into TOOL_ERROR while retaining its real process state. Lost or inconsistent evidence after SUBMITTING means UNCERTAIN, UNKNOWN, no unverified receipt. Failure to persist observation also requires reconciliation.
7. The status handler authorizes INSPECT before `find`. Missing and forbidden are indistinguishable to unauthenticated callers. For SUBMITTING or UNCERTAIN, authorize RECONCILE then call `execution.reconcile(id,ctx)`. Otherwise use `execution.inspect(id,ctx)` for a known active or recorded operation. A RESERVED row reports pending observation only (state UNKNOWN), a DENIED row gives REFUSED. Never infer failure from an unavailable target. Verified active work reports ACTIVE. Only a fresh matching receipt and valid disclosure authority can settle an uncertain row. A durable reconciliation can first move SUBMITTING to UNCERTAIN, then to RECORDED. Never transition a stored SUBMITTING row back to RESERVED. A crash during reservation leaves a blocked operation until authoritative reconciliation proves its disposition.
8. Caller cancellation, the explicit cancel tool and host shutdown share one cancellation path. Authorize CANCEL against the original binding. A winning CAS on RESERVED blocks submit. A cancellation winning even before claim seals local admission and resolves the waiting call without creating or submitting a plan. Mark DENIED and resolve the original local invocation as CANCELLED with no receipt. For an accepted operation invoke `execution.cancel(id,new CancelRequest("CALLER_CANCEL",Duration.ofSeconds(2)),ctx)` once per authorized cancellation request. REGISTERED, RECEIVED or STOPPED project to REQUESTED until a final receipt. ALREADY_FINISHED maps to ALREADY_TERMINAL. An explicit cancel result returns CANCEL_REQUESTED only when a cancellation request was recorded, otherwise query the current state. A race with SUBMITTING is uncertain until reconciled. Observer disconnect never causes an implicit launch or a fabricated stop.
9. Cap in-flight work at 16 operations per instance and 4 per identity. Reject before reservation on overflow. Observe the monotonic wait deadline even while host stages are pending. A timeout before admission prohibits a late submit. A timeout after possible admission persists uncertainty. `drain` seals new calls, awaits active handlers to the supplied deadline and ends subscriptions, not detached operations. `close` schedules one five-second drain. Unverified delivery remains in the durable index for the next owner.

## Composition and release

Jackson Core 3.2.1 was checked against [Central](https://repo.maven.apache.org/maven2/tools/jackson/core/jackson-core/3.2.1/jackson-core-3.2.1.pom), observed POM SHA-256 `f927d4f4d318643eb8fc201636d6abda994fc1225f55d9dac17b7273adf789aa`. Apply the exact MCP-01 selection including databind, YAML and Core 3.2.1 and annotations 2.22 from the published Korda core. Require identical effective trees under Maven and Gradle. Use independent processes when a connector, Boot host, Google adapter or MXC runtime resolves a different JSON or SDK baseline. A host can implement `DeviceClient` or `ExecutionService` as a trusted authenticated proxy to its execution or routing service. Such a boundary must preserve endpoint, current authorization, framed digests, attempt and operation identity, deadline and cancellation semantics. No local dependency substitution, global override or serialization of Java objects across the boundary. Exercise each combination independently. Verify the standalone adapter with an external consumer implementing public ports, then verify real host composition before advertising that combination. Require identical behavior in real native binaries for both bridge modules including malformed data, async completion and cleanup. A JVM-only provider cannot satisfy these bridge gates.
