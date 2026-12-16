# Remote execution over an authenticated device

EXD-C01 · revision 2 · candidate · service `execution` version 1.

## execution-device

Publish `io.github.izuloom.korda:execution-device:0.1.0`. Expose three published APIs, each version 0.1.0, `workspace`, `execution-api` and `device-contracts`. Use `tools.jackson.core:jackson-core:3.3.0` internally with explicit streaming codecs. JDK 27, `--release 25`. No dependency on an execution implementation, connector, starter, MXC, database, identity provider, MCP, model or host repository. The submitter can run where no sandbox exists. A separate worker owner supplies an independently released and qualified sandbox executor. A trusted local executor is never eligible. An isolated consumer must be able to select either half.

### Public entry points

Use package `io.github.izuloom.korda.execution.device`. The symbols below are public. Stage means `CompletionStage`. `ExecutionService`, `ExecutionHandle`, `ExecutionReceipt`, `ExecutionId`, `TransferService`, `ArtifactStore`, `OutputReader` and `ApprovalPort` retain their execution-api definitions. `CallContext`, `ExecutionJournal` and `Observation` are domain-local to execution-api. `WorkspaceRef` and `TargetRef` come from workspace. Never import the other CallContext by wildcard. `Receipt` and `Ack` are device envelopes. The bridge never exposes Spring, a concrete connector, Jackson, an OS path or a native handle.

```text
RemoteExecution.open(Endpoint target, DeviceClient client, GrantResolver grants,
    RouteStore routes, Exchange exchange, Clock utc, ScheduledExecutorService timer,
    Executor io) -> RemoteExecution
RemoteExecution extends ExecutionService, AutoCloseable
RemoteExecution.outputs() -> OutputReader
RemoteExecution.transfers() -> TransferService
RemoteExecution.artifacts() -> ArtifactStore
RemoteExecution.observation(ExecutionId id, CallContext context) -> Stage<Observation>
RemoteExecution.closeAsync() -> Stage<Void>
RemoteExecution.close() -> void

DeviceExecutionEndpoint.open(Endpoint self, ExecutionService restricted,
    ApprovalPort approvals, ExecutionJournal journal, OutputReader outputs, TransferService transfers,
    ArtifactStore artifacts, GrantResolver grants, RouteStore routes,
    Exchange exchange, ReceiptSender sender, Clock utc, Executor io) -> DeviceExecutionEndpoint
DeviceExecutionEndpoint.bind(Services services) -> void
DeviceExecutionEndpoint.recover(int limit) -> Stage<Integer>
DeviceExecutionEndpoint.closeAsync() -> Stage<Void>
DeviceExecutionEndpoint.close() -> void

GrantResolver.tenant(CallContext context) -> Stage<String>
GrantResolver.approved(String planId, CallContext context) -> Stage<ApprovedPlan>
GrantResolver.issue(String operation, Endpoint target, String inputDigest, CallContext authority) -> Stage<String>
GrantResolver.resolve(String operation, InvocationContext invocation, String inputDigest) -> Stage<CallContext>
GrantResolver.confirmRestricted(Endpoint target, ExecutionService service, CallContext context) -> Stage<Boolean>
RouteStore.get(ExecutionId executionId) -> Stage<Optional<Route>>
RouteStore.forPlan(String planId) -> Stage<Optional<Route>>
RouteStore.compareAndSet(long expectedRevision, Route next) -> Stage<Boolean>
RouteStore.pending(Optional<String> cursor, int limit) -> Stage<RoutePage>
Exchange.store(Endpoint target, String purpose, byte[] payload, CallContext context) -> Stage<DocumentRef>
Exchange.load(Endpoint target, DocumentRef ref, CallContext context) -> Stage<byte[]>
Exchange.transfers(Endpoint target) -> TransferService
Exchange.artifacts(Endpoint target) -> ArtifactStore
ReceiptSender.send(Receipt receipt) -> Stage<Ack>
```

Factories `open` are static. RemoteExecution is an interface. DeviceExecutionEndpoint is a final AutoCloseable with private constructor. The other owners are interfaces. Both handles are thread-safe. `bind` is one-time before service-table freeze, failing synchronously on collision. `recover` scans a bounded page of unresolved routes and pending receipt IDs and returns the number examined. Limit 1…256. Host scopes each RouteStore to its own authenticated tenant partition, validates authority before every lookup, and persists independent worker and coordinator copies. Each copy has its own revision. An untrusted subject is never a partition key without tenant verification.

| Immutable public record or enum | Contract |
| --- | --- |
| `Observation` | Execution-api enum `OBSERVED, DISCONNECTED, RECONCILING, UNKNOWN`. Communication state alone never changes execution outcome. |
| `Route(String tenant, String subjectRef, ExecutionId executionId, WorkspaceRef workspace, String specDigest, String policyDigest, String planId, long approvedEpoch, Instant expiresAt, long revision, Observation observation, Optional<String> cursor, Optional<String> receiptId, long receiptRevision)` | One logical intent. Revision begins at 1, compare-and-set against 0 for creation. Receipt revision 0 iff absent. Endpoint derives from workspace. Never overwrite target, subject, ID, approval binding or digests. Require a fresh ID and new approval if the original cannot be used. |
| `RoutePage(List<Route> values, Optional<String> next)` | Stable increasing key order for a bounded scan, no skipped pending records during a restart. Repeat complete sweeps. |
| `DocumentRef(String objectId, String purpose, long length, String sha256, Instant expiresAt)` | Private immutable metadata store. Object ID follows the device ID character restrictions. Digest is lowercase SHA-256 of original bytes. Never interpret the value as a URL or filesystem location. |

Expose no public mutable arrays. Copy buffers, references and list contents before scheduling. Null fails with NullPointerException, invalid local inputs with IllegalArgumentException. Async failures retain the execution code and trace ID or a safe transport problem. Never expose wire bytes, remote exception classes, credentials or host paths. No callback performs blocking I/O. All executors, ports, services and sockets are borrowed. The adapter owns only its waiters, subscriptions and timers. Close stops new admissions, detaches observations, preserves recoverable state and completes after owned callbacks quiesce. A second close shares the same completion. Synchronous close is for administrative threads only. It never terminates a remote process or closes injected services.

### Method table and canonical bytes

Use `DeviceClient.call` with `Method<I,O>` descriptors shared by both sides. Register service `execution`, version 1. Input/output schema IDs are `execution.<methodId>.in.v1` and `execution.<methodId>.out.v1`. Maximum concurrency 16 per method except write and eof, each limited to 1 per service. Require a writer lease per execution across both methods. Advertise progress only on attach. Set transport cancellation capability false for all methods. The explicit cancel operation owns physical cancellation. Each scope below is prefixed `execution.`.

| ID / scope | Canonical input keys in order | Successful response and target action |
| --- | --- | --- |
| `plan / plan` | `spec, specDigest` | `PlanDecision` and `approvedEpoch` after checking exact endpoint, target epoch, workspace generation, mode and digest. Persist plan reference and binding before reporting an approvable result. |
| `submit / start` | `executionId, planId, specDigest, policyDigest, approvedEpoch` | Reload authoritative approval via `ApprovalPort.approve`. Compare all binding data. Submit the existing plan once and return `{executionId}` only after durable acceptance. |
| `query / read` | `executionId` | `ExecutionSnapshot` from inspect. Does not submit. |
| `attach / read` | `executionId, after, limit` | Bounded replay page `{events,next,more}` after opaque cursor, limit 1…64. Specific event order comes from execution-api. Progress is a wakeup hint only. |
| `cancel / cancel` | `executionId, reason, graceMs` | Execution `CancelAck`. Return the target's evidence state, never convert transport acceptance into STOPPED. |
| `reconcile / read` | `executionId` | `Reconciliation`. No action retry or process creation. |
| `output / output` | `executionId, channel, offset, maxBytes` | Exact OutputReader range value. STDOUT and STDERR independent. No inferred ordering. |
| `write / stdin` | `executionId, chunk` | Execution `WriteAck` with accepted position. Never persist sensitive bytes in a transport journal. Reserve on a digest and a one-shot, short-lived reference. |
| `eof / stdin` | `executionId` | Empty object after closeInput completes. After EOF reject further writes. |
| `acknowledge / receipt` | `streamId, through` | Return the committed device Ack. Internal only. Sender may use the equivalent verified Device Ack on the receipt stream. No user-supplied watermark advances delivery. |

Use DEV-C01 framing and correlation. For method payloads encode record components under their exact Java component names in declaration order including nested workspace values. Preserve list order, sort sets by unsigned encoded bytes and map keys by unsigned UTF-8. Encode `ExecutionSpec.inputs` as a list of `{"file":<FileRef>,"blob":<BlobRef>}` pairs sorted by unsigned framed FileRef from the workspace contract. Reject duplicate destinations. Encode Channel map keys by exact enum name. Wrap alternatives as `{"kind":"<registered simple variant>","value":{...}}` with a closed table fixed from the pinned public API. For Detail whitelist Changed, OutputAvailable, OutputGap, Sampled, Published, Fault and Recorded. Never reflect on the wire name. Scalar wrappers with a single `value` component encode as the scalar. IDs are case-sensitive. Emit enums by name, long/Instant/Duration as canonical decimal strings (epoch ms and whole ms respectively), int as JSON number, boolean as JSON boolean, bytes as unpadded base64url. Reject sub-ms values for ms fields, out-of-range values and unknown required semantics. Use strict UTF-8, compact encoding, no whitespace, escape quote and backslash, controls as lowercase six-character Unicode escapes. Optional absence omits a member. Reject duplicate fields, explicit null, non-canonical identity values and invalid nested references. Enforce input/output identity, byte quotas and known version before decoding any method data.

For example after DEV-C01 decoding, the exact v1 output request and the logical file reference nested in a spec are as follows.

```jsonl
{"executionId":"e9","channel":"STDOUT","offset":"0","maxBytes":3}
{"workspace":{"target":{"deviceId":"pc-2","applicationId":"worker","instanceId":"i-4"},"workspaceId":"w-8","generation":"12"},"area":"ARTIFACTS","segments":["reports","result.xml"]}
```

Compute the execution spec digest using `ExecutionDigests.spec(spec)`. For plan results use the object keys decision and approvedEpoch in that order. The separate transport digest in DEV-C01 protects the actual method payload. Use a stable per-operation device key equal to SHA-256 over length-prefixed UTF-8 fields `execution/v1`, service method, host idempotency key and logical execution ID. The host must use a new key for each distinct operation or page. A changed request with a reused key is a conflict. Generate a fresh attempt ID for every Device invocation. Never reuse an ExecutionId as the waiter ID. Bind `GrantResolver.issue` and `resolve` to SHA-256 of the full decoded canonical input, principal, target, exact operation and current grant expiry. Resolve against live trusted host state. The target constructs a reduced execution CallContext from this decision and the authenticated invocation. Never copy peer subject or scope claims.

When an encoded envelope cannot fit the negotiated limit, use `{"document":<DocumentRef>}` in place of the full method body. Retain exact bytes for immutable metadata up to 8 MiB and a maximum 15-minute issuance window bounded by authorization. Verify purpose, target, tenant, subject, expiry, length and hash before decode. Never recursively resolve another reference. Each purpose equals the full input or output schema ID. Use HTTPS and an allowlisted host, no redirect. Return `LIMIT_EXCEEDED` above the bound and require smaller pages or transfer handles. Ship every stdin request this way through one-shot in-memory exchange storage, purge at first read or after 30s, prohibit logging or recovery of bytes. Lost response means inspect position or set UNKNOWN, never issue new input automatically. Receipt recovery must not depend on a short-lived metadata reference. Regenerate a fresh authorized download grant for the same immutable body or reference while retaining stable envelope bytes.

### Admission, observation and evidence

1. **Route binding.** Resolve the DEV-C01 selection before planning. Compare Endpoint and WorkspaceRef target field-for-field. No host paths, alternate instance or device alias. Reject LOCAL_TRUSTED before any dispatch. Both sides check that the submitted workspace, all file references, generation and digest match. The worker calls `confirmRestricted` before planning and again immediately before submit. Host must attest the exact injected executor, its enforced isolation and current capabilities. False, missing, stale or unverifiable proof returns `ISOLATION_UNAVAILABLE`. The executor also rejects a mode mismatch. A bridge cannot turn a trusted process launcher into a sandbox.
2. **Approval.** A policy denial passes through as the original PlanDecision without a usable route. For an eligible proposal store `{decision,approvedEpoch}` on the authorized worker and coordinator. Create the Route with the epoch from the actual dispatch to the target. Store the decision's evidence digest in the host approval record and index Route by unique plan ID. Resolve tenant through the trusted GrantResolver.tenant operation only. On caller submit reload that record via GrantResolver.approved and compare the entire supplied ApprovedPlan, including live authorizationRef and evidenceDigest. The worker uses its own authoritative ApprovalPort, only after a host-approved decision exists. A call to this port cannot create consent. Check exact plan, tenant, subject, execution ID, workspace and generation, policy, capability evidence, constraints, deadline and expiry. DEV-C01 consumption is the epoch fence for **new** admissions. The restricted service performs the final check at launch. A changed connection requires fresh authorization and a new plan before new work. Reconnect with a pending effect first reconciles the original ID. A new attempt ID never changes the underlying execution identity.
3. **Lost admission.** Persist route before invoking submit. Return the original authorized handle on known duplicate. Timeout before the invocation is known sent may be retried only with proof of no admission. After possible send record DISCONNECTED, then RECONCILING. Inspect and reconcile by immutable ID under freshly issued read authority. If target state cannot prove launch or non-launch, persist UNKNOWN. Never change the target, lower isolation, repeat a write or launch from recovery. A terminal fact can arrive later. An instance restart permits only historical read or receipt delivery under explicit retained ownership proof. New instance cannot inherit the old approval. An idle gateway may hold no open waiter while the worker still runs.
4. **Handle.** `ExecutionHandle.id` returns the bound ID. Original submit may hold one ephemeral writer at the target while the original connection and authority are live. Do not serialize its handle. An attached observer has no stdin privileges. On disconnect seal the writer, account for an uncertain flush as INPUT_UNKNOWN and perform policy-required EOF. For events, authorize through the restricted service and page `ExecutionJournal.events` on the worker executor. Start after the subscriber's authorized opaque cursor, never before the attach floor. Take at most min(remaining demand,64), advance only after delivery and deduplicate by execution ID, event ID and sequence. When the page is empty return its input cursor. If the page is full set `more=true`. On a gap retain the previous cursor and query again. CURSOR_EXPIRED requires explicit snapshot and a new cursor. Cancelled subscriptions stop polling, leaving execution intact.
5. **Completion.** Use authorized query as the source of truth when event notifications lag. While observed, poll with a 250 ms initial wait doubled to a 5 s maximum and reset on an authorized state change. Stop upon terminal receipt, close, expired authority or unresolved transport loss. Deliver the first durable confirmed receipt from query or inbox. On unresolved loss fail the waiter with UNKNOWN. A caller can freshly attach later. Never expose a PID, secret, grant proof, host diagnostic or raw policy document to the remote observer. Use an empty pid in ProcessView and only policy-approved immutable references. Ordinary events expose ranges, raw OutputReader demands explicit permission. Preserve body hashes and distinctions between retained and observed bytes. Propagate execution cancel statuses unchanged. REGISTERED or RECEIVED is not physical stop. A late natural exit remains natural.
6. **Receipt handling.** The worker reads `ExecutionJournal.outbox` only after terminal commit. One stream per execution, stream ID the lowercase SHA-256 over the four framed fields deviceId, applicationId, instanceId and executionId in the authenticated tenant partition. Map sequence to receipt revision starting at 1. For every retry keep receipt ID, original route, revision and bytes identical. If the canonical receipt is too large, the durable payload is a fixed descriptor `{executionId,receiptId,revision,sha256,length}` for immutable receipt bytes in a host store retained through acknowledgment. Load by freshly authorized HTTPS lookup, verify exact length, identity and digest before acceptance. Do not embed expiring URLs. Outer Receipt.digest hashes the actual payload or descriptor. Store canonical bytes and protected evidence references in the approved domain. Limit a single receipt to 8 MiB. A violated bound quarantines the outbox row and blocks acceptance.
7. **Receiver transaction.** The coordinator's host implements DEV-C01 ReceiptInbox. Authenticate the delivering device or explicitly authorized historical custodian. Verify stream ID and route, origin, workspace, spec and policy digests, receipt ID and revision, artifact authorization references and event consistency. Transactionally insert once per `(tenant,executionId,revision)` plus `(tenant,receiptId,revision)`, update the highest contiguous position and the Route by revision CAS, then return Ack. Equal bytes deduplicate. Conflicting bytes quarantine without Ack. Revisions may append cleanup evidence only, preserving the terminal outcome. Call `ExecutionJournal.ack` only for actual covered rows after verified Ack, never on successful I/O alone. Recover every pending stream and retry delivery with jitter bounded to 1–60 seconds. Preserve journals, watermarks and tombstones for at least the execution-api horizon. Unresolved or unacknowledged records never expire.
8. **Failure translation.** Map safe execution problems with the public static execution-api ExecutionException.of(Problem) factory. Preserve safe domain failures. Authentication or hidden-route denial maps to ACCESS_DENIED. Epoch change before dispatch maps to POLICY_CHANGED. Unknown result maps to UNKNOWN. Authority outage before dispatch maps to BUSY only when no effect can have occurred. A write with possible delivery maps to INPUT_UNKNOWN. A disabled or unverifiable worker maps to ISOLATION_UNAVAILABLE. No result, receipt or audit success flag can erase CLEANUP_PENDING.

### HTTPS profile

The host supplies a private HTTPS metadata and byte service. Workers make outbound requests even for downloads. Both connectors bind to the same immutable transfer authorization record and use a trusted configured origin. No peer-selected destination, redirect, query credential or implicit cross-origin retry. Reauthorize each operation, range and bounded read. Back the routes with the actual target TransferService and ArtifactStore, either directly or through the host's staging agent. The receiver is authoritative. A coordinator upload is staged until the device fetches and verifies the input. A worker upload is staged until committed and reconciled. Use the declared TransferSpec direction relative to the connector. A transport acknowledgment alone never makes a staged file visible.

| Future host route under `/execution/v1` | Preconditions, result and replay |
| --- | --- |
| `POST /transfers` | Exact authorized TransferSpec and Idempotency-Key. Reserve receiver quota, bind workspace and target. Return 201 plus TransferState or 200 for matching replay. Reject different bytes under the key with 409. |
| `PUT /transfers/{id}/parts/{index}` | Use exact Content-Length, raw bytes, `Content-Digest: sha-256=:<base64>:`. Verify part and receiver authority before accepting. Return 200 and TransferState on first or identical replay, 409 on changed part, 422 on wrong digest or length. |
| `GET /transfers/{id}` | 200 and TransferState. For a large present set return pages of 1024 ascending part indices under a stable authorized snapshot with `next`. Combine only pages for the same descriptor and snapshot. |
| `POST /transfers/{id}/commit` | Verify complete part set by index, exact lengths and whole content hash. Return 200 plus BlobRef after atomic publication, same on replay. Missing part returns 409. |
| `DELETE /transfers/{id}` | Abort only pending upload. 204 on successful or repeated abort, 409 if committed. Expired pending bytes are reclaimed outside published content. |
| `GET /artifacts/{id}/versions/{version}` | Strong stable ETag, identity encoding and content length. Resume by exact version with If-Match and `Range: bytes=<offset>-`. Require 206 and matching Content-Range on partial response. On 200 discard partial bytes and restart only under a fresh authorized whole-object operation. Stop on mismatched validator (412), unsatisfiable offset (416) or changed manifest. Verify full digest before publication. |
| `GET /executions/{id}`, `GET /executions/{id}/receipts/{revision}` | Host read model only. Serve a committed authorized snapshot or immutable historical receipt. Absent corroboration returns 409 with UNKNOWN. No state change, selection or admission. |

Quota ≤1 TiB per transfer, 4 MiB parts, zero-based indexes, exactly the final remainder, empty object has zero parts. At most four concurrent parts per transfer and 16 MiB outstanding. Use receiver expiry at most 24h or earlier authority expiry. No multipart ETag as digest. Reject ambiguous destination, stale generation and path alias before visibility. The host must authorize artifact list, open, export, expiry and any collect operation separately. Remote collect always denies. Export and expiry disabled without explicit host authorization. Inaccessible object yields the same safe denial as a hidden object. Use bounded error bodies, no arbitrary retry on 401/403/409/412/416/422. Require signed route evidence or HTTP request authentication independent of plain hashes.

### Evidence and release condition

- [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) sections 8.8, 13, 14 and 15 inform validator, conditional and range handling. [RFC 9530](https://www.rfc-editor.org/rfc/rfc9530.html) distinguishes message and representation digests. The route layout, grants, quotas and replay rules are application decisions. [JDK Flow](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/Flow.html) informs demand handling.
- Source and binary inspection only. Central Jackson Core 3.3.0 SHA-256 `1496eda4c353276416bd4f672fb3f98be95fb4c86707e8ffcebe04425d63aa63`, same constraint APIs and provenance steps as DEV-C01. Use that graph with the JDK client and worker. Keep the stock Boot Gateway in a separate process. Version conflicts block same-process integration.
- An actual non-GUI Native Image consumer of the client and of the worker is mandatory on each declared host. Initialize TLS, clocks, credentials and process state at runtime. Execute the same typed adapters and byte checks in the JVM and native images with no fallback. Underlying service availability, real sandbox operation and replays through independent gateways remain `not_run` pending the implementation plan.

## Implementation decisions

### 1. Host composition and trust order

Use a distinct protected runtime and journal for each tenant, target tuple and SANDBOX_REQUIRED mode. A submitter injects its already resolved Endpoint, authenticated DeviceClient and tenant-scoped RouteStore. The target supplies the very same ExecutionJournal, ExecutionService, output reader, TransferService, ArtifactStore and approval authority as its restricted executor. Reject an unprovable binding. Use the worker's verified InvocationContext and live lease to obtain the approved epoch. Never cast the client to a particular connector. Register all ten method descriptors before freezing Services and discard the unpublished table on any registration error. Host-provided HTTPS ingress lives on a trusted configured server. The worker only makes outbound calls, including for staging and historical receipts. No implicit server, database driver or public worker port.

Three independently verified digests cover different bytes.

- `ExecutionDigests.spec` covers immutable typed execution inputs using execution-api binary framing.
- `GrantResolver.inputDigest` is SHA-256 of the **complete canonical method input** before reference wrapping. Bind operation, target, subject, policy, execution ID, operation key, payload and expiry to the grant.
- DEV-C01 dispatch digest covers original authenticated subject, target, method and exact Device payload, including the wrapper when used. Its key covers tenant, verified subject and device idempotency key.

Authorize the envelope first. Check the outer digest against the host record binding the grant to its immutable reference. For inline input compute the inner digest directly. For a referenced input use the authenticated descriptor's digest for preliminary authorization, check purpose, owner, target and expiry, load bytes once, compare length and SHA-256 and confirm the live grant covers these exact bytes. Only then fully decode and dispatch. A one-shot stdin reference is bound to the original writer connection epoch. An interrupted load yields INPUT_UNKNOWN and cannot cause another write.

### 2. Byte identity and allocation limits

Use compact UTF-8 with DEV-C01 escaping, no BOM or newline. Record field order follows EXD-C01. Sort maps with FileRef keys as ordered file/blob pairs by unsigned framed file bytes. String-keyed maps sort by unsigned UTF-8. Encode enum keys by spelling. Emit int values as numbers and all long values as canonical decimal strings. Omit absent optionals. Empty initial Cursor is `""`, an authorized zero-length output is `""` and the EOF response is `{}`. Reject duplicate fields, invalid surrogate, unknown method or variant, extra root, null and noncanonical identity. Extensions belong to the Device envelope. Version the method for changed payloads.

The following seven lines are exact fixture bodies. Line 3 verifies encoding before mandatory one-shot wrapping. Line 7 is a transfer service response.

```jsonl
{"executionId":"e9","channel":"STDOUT","offset":"0","maxBytes":3}
{"channel":"STDOUT","offset":"0","bytes":"YWJj","eof":true,"truncated":false}
{"executionId":"e9","chunk":{"seq":"1","bytes":"YWJj"}}
{"executionId":"e9","reason":"CALLER_CANCEL","graceMs":"2000"}
{"executionId":"e9","after":"","limit":64}
{"events":[],"next":"","more":false}
{"id":"tr9","partSize":4194304,"present":[0,1],"committed":true,"expiresAt":"1800000600000"}
```

| Fixture | Octets | SHA-256 |
| --- | ---: | --- |
| Output request | 65 | `82866772ee3713defcbe6d2f994cd2f5a7d7ab77ce42deeea972a292c2ad7024` |
| Output response | 77 | `cf7c2b2ad5031ae15d059aa99086de96c79a5a0f85b04dacb3735da95ede217c` |
| Input before storage | 55 | `ac69a4fc239d115b8c53e13af45a8a31684dc70eeb95b1caa9cad4f95459e115` |
| Cancel | 62 | `068195ae7aa99c7ef7dfda793ec632d27389536d95d777d51a1cc01aaccc9f71` |
| Attach | 42 | `898ead7531a5b1a31834ef6e92946e2034e1553b2aa4821520d5da2b2e95868b` |
| Empty page | 36 | `4e5ea512a23ea2eb07073aec2cea71e0525135b3637f113e74163cac7b728da7` |
| Transfer state | 92 | `8ca8c8c2ddad5fb45f7cd8c84ac051909ff8cfcbfb40abe3f24f0717d1a4417b` |

Frame `execution/v1`, `output`, `k9` and `e9` with big-endian unsigned 4-byte byte lengths. SHA-256 is the operation key in this exact 462-byte Invoke with digest `3d917d88da5e71e602377f12e0253f0f56886aa34fb9b1db7d0d96bbb06296bf`. For verified subject `s1` its separate DEV-C01 dispatch digest is `26c9a5e207ab54dc3c838a2d73733dc693c4f4f25cbd484b9803d22f5c6d47f9`.

```json
{"v":1,"kind":"Invoke","connectionId":"c7","epoch":"7","direction":"down","requestId":"r9","target":{"deviceId":"pc-2","applicationId":"worker","instanceId":"i-4"},"service":"execution","methodId":"output","version":1,"deadlineMs":"1800000010000","idempotencyKey":"68b10f0954791f294ed315501d7ee42b6296661af913ed7649c545ecacb6876f","traceId":"t9","grantRef":"g9","payload":"eyJleGVjdXRpb25JZCI6ImU5IiwiY2hhbm5lbCI6IlNURE9VVCIsIm9mZnNldCI6IjAiLCJtYXhCeXRlcyI6M30"}
```

Use an inline cutoff of 4096 canonical bytes, 2048 tokens and depth 12. The base64url body is ≤5462 ASCII bytes, allowing room within the minimum 8192-byte envelope without a profile query. Above any cutoff use one DocumentRef, always wrapping stdin. The separate HTTPS metadata reader allows depth 24, 524288 tokens, keys ≤128 bytes, individual strings ≤1048576 UTF-8 bytes and total length ≤8388608. Apply narrower domain limits independently, including the execution-api 1 MiB framed specification. Read no more than the declared length plus one byte. No recursive wrappers or decompression. Return LIMIT_EXCEEDED before allocating beyond budget. If a page exceeds the cap, send a nonempty fitting prefix with more=true. A single oversized event must fail the page without advancing its cursor.

### 3. Admission barriers and identity continuity

Choose a fresh 128-bit hex request ID per attempt. Keep the approved mutation's logical operation key across explicit verified retries. Each internal poll or page is a separate read. Derive its host key as the lowercase SHA-256 of framed caller key, operation, previous cursor or revision, and fresh request ID. Mutations preserve original serialized bytes, descriptor and key. A stale descriptor after uncertain delivery requires reconciliation, never a new invocation.

| Barrier | Required control and persistence | Recovery without repeating the effect |
| --- | --- | --- |
| Plan | Match every endpoint, mode, workspace and generation. Check live restricted service. Worker commits decision and route. Coordinator validates the returned digest and epoch and commits its route before exposing eligibility. | A denial has no usable binding. If one side is absent, recover the authenticated original decision or allow expiry. |
| Approval | Host issues consent independently. GrantResolver.approved reads the full record. Target ApprovalPort verifies the same approval with matching subject, target, evidence, policy, expiry and input digest. | Never grant automatically. A changed binding invalidates new admission. |
| Dispatch | Record the exact target lease epoch and DEV-C01 reservation. Recheck grant and mode before consuming on the authorized worker. | Lost consume response remains uncertain. A new epoch cannot inherit the pending launch. |
| Execution | The protected execution journal atomically claims ID, approval and capacity. A submit reply is legal only after durable acceptance. | Same verified binding observes the original ID. Crash between launch and process identity recording requires the executor's group and intent proof. |
| Settlement | Commit snapshot, terminal event and immutable receipt in the target journal together. | Reread authoritative state. No gateway-generated exit fact, no synthesized receipt. |
| Delivery | Coordinator verifies receipt, commits inbox and route with highest contiguous revision, then sends Ack. Worker journals only those exact covered revisions. | Repeat immutable delivery after Ack loss. Never rerun the command or infer completion from queued delivery. |

Authorization expiry occurs at equality, independently of caller wait, queue, launch, run and stop budgets. Verify read permission again before returning protected bytes. Stale workspace generation returns STALE_WORKSPACE. Different endpoint or unauthorized detail returns ACCESS_DENIED. An epoch change definitely before consumption yields POLICY_CHANGED. Unknown isolation yields ISOLATION_UNAVAILABLE. A timeout after possible delivery returns UNKNOWN pending authoritative reconciliation. Reporting a new ID without first resolving the prior uncertain action needs independent explicit host authorization and cannot be an implicit retry.

### 4. Ledger and commit boundaries

Use separate stores at the worker and coordinator, each partitioned before any lookup. The authoritative worker journal and receiver transfer tables use the execution-api layout. The bridge adds only these host-owned logical projections. No device code stores a duplicate queue of launch intents. IDs use case-sensitive text with binary ordering. Digest columns are 32 raw bytes. Counters and UTC milliseconds are signed 64-bit nonnegative integers. Columns below are required unless marked `?`.

| Projection | Key, fields and index | Transaction and retention |
| --- | --- | --- |
| `route_v1` | PK tenant + executionId. Unique tenant + planId. subjectRef, endpoint tuple, workspaceId, generation, specDigest, policyDigest, approvedEpoch, expiresMs, revision, observation, protectedCursor?, receiptId?, receiptRevision, canonicalHash. Index tenant + observation + executionId. | Insert at 1 by CAS against 0. Update current revision plus one only. Freeze binding including approval and generation. Allow only observation, cursor and monotone receipt advances. |
| `decision_link_v1` | PK tenant + planId. executionId, evidenceDigest, authorizationRefHash, decisionExpiry, revocationVersion, bodyHash. Index expiry. | Host-owned trusted record. Bind eligibility and approval to immutable inputs. Never persist credentials in the route. |
| `exchange_v1` | PK tenant + objectId. endpoint tuple, subjectRef, purpose, length, sha256, expiresMs, immutableObjectKey, state. Index tenant + expiresMs. | Publish only a complete immutable object under a fresh grant. TTL at most 15 minutes. Exclude stdin entirely from persistent storage. |
| `delivery_v1` | PK tenant + executionId + revision. Unique tenant + receiptId + revision and tenant + streamId + seq. executionReceiptHash, wireBodyHash, immutableBodyKey, committedMs. | In the coordinator's ReceiptInbox transaction verify route and immutable content, then insert and update route and DEV-C01 watermark together. Never separate receipt commit from cursor update. |
| `pending_scan_v1` | PK tenant + tokenHash. snapshotRevision, lastExecutionId, expiresMs. | Recovery sweep cursor only. Opaque 32 random bytes, unpadded base64url, 60 s lifetime. On expiry restart the sweep from the beginning with idempotent checks. |

For route canonicalHash use the execution-api framing with domain `execution-device/route/1` and Route fields in declaration order, flattening workspace, framing enums by name and representing the optional cursor by SHA-256 of its token bytes when present. Protect any restorable recipient cursor independently with the host's confidential storage. The target event and snapshot storage retain the execution-api empty-cursor placeholder. Hydrate a fresh scope-bound cursor only on authorized delivery. The target cursor table retains token hashes only.

Lock the current route then delivery stream, current watermark and receipt keys in a stable order. Use one serializable transaction for coordinator verification and Ack eligibility. RouteStore.compareAndSet must participate in that transaction through the host unit of work. A standalone RouteStore with no shared transaction must expose committed receipt state through the same authoritative inbox read model, never acknowledge a split write. Compare immutable fields after any CAS loss. Retry a proven transaction rollback up to three total attempts without repeating a remote call. Ambiguous commit means reread. Crash between target and coordinator commits is normal and leaves an explicit outstanding obligation. No distributed transaction spans the two machines.

On startup validate schema, row hashes, unique indexes and prior high-water marks before accepting new work. recover(limit) takes 1…256 records. Alternate pending route and pending outbox work, sharing one total page budget. A repeated call continues the scan and a simultaneous caller joins the current sweep. Consult journal rows only under the original partition. No PID lookup by remote callers. Preserve unresolved rows, receipt bytes awaiting confirmation and permanent execution identity tombstones. Settled bodies remain at least seven days and beyond any authorized recovery horizon. Rebuild indexes from old version snapshots and verify counts, hashes and fences on migration. Read both schemas before switching writes. After any new effect on the new store a rollback must fence both sides and reconcile forward. A wire-only downgrade is legal solely when both readers preserve every retained identity and digest.

### 5. Stream boundaries and bidirectional cancellation

A handle is an observation plus, only for the original submitter, a live writer capability. One subscriber per returned publisher. Use saturating demand, serialize callbacks and send no attach while demand is zero. With demand, read at most min(64,demand) after the later authorized attachment floor and supplied cursor. Never compare opaque token strings as positions. Use target journal position mapping, reject stale or changed subject, scope, generation or retention epoch. Issue fresh 32-byte random cursor tokens expiring at min(authority expiry, now + 24 h). Empty retained page returns the original cursor and more=false. While demand remains, wake on a verified hint or a 100 ms timer, at most one outstanding page. Completion polling independently follows the 250 ms to 5 s interval.

For each event verify execution ID, event schema 1, expected monotone sequence, immutable ID and authorized payload. A duplicate requires the original ID and matching canonical body ignoring hydrated cursors. Skip only an identical duplicate. On a missing position stop before the gap and request again after the previous accepted cursor. If still unavailable require an authorized snapshot and fresh attach. Never fabricate a missing lifecycle event. Commit the accepted cursor only after successful onNext. A crashing subscriber can therefore see a duplicate on recovery. Recorded terminates that observation once. Cancel or a thrown subscriber callback releases the observer without cancelling work. Invalid demand terminates only that subscription.

Writer admission compares original subject, execution, connection epoch and still-live writer lease. One write at a time. Serialize seq, exact length, digest and cumulative accepted-through offset on the original volatile writer only. Never cache stdin in a dispatch body, ledger, event, metric, crash attachment or durable exchange. Store only its bound descriptor and digest outside the one-shot memory slot. Erase the slot at first read or at 30 s, whichever comes first. An interrupted flush yields INPUT_UNKNOWN and seals the writer. Replay on a fresh connection is prohibited even for identical bytes. EOF waits for a settled write or seals the uncertain writer. Closing a handle, cancelling a future or dropping a WebSocket is not an instruction to stop the remote process.

Use the explicit execution cancel call only. Verify original target and independent cancellation grant. Preserve REGISTERED, RECEIVED, STOPPED, ALREADY_FINISHED and UNKNOWN exactly. Only the restricted executor can prove a physical stop. If the exit won, preserve the original result. A request deadline expiring before verified delivery may end only its waiter. Observers may reconcile using the same logical ID and fresh read authority.

### 6. Receiver-side files, range resumption and receipts

Bind the chosen host transfer adapter to `TransferService.open(TransferStore,Clock,Executor)` on the receiver. Authority applies to the immutable workspace, exact authorized file reference, direction, content digest, version and receiving principal. UPLOAD moves connector → service. DOWNLOAD moves service → connector. Receiving transfer status is authoritative even if intermediate relay staging is complete. Distinguish an unverified relay's buffered bytes from a committed target object.

Compute part count as zero for length zero, otherwise `1 + floor((length−1)/4194304)` with checked 64-bit arithmetic. Bound first by 1099511627776 bytes, then validate the part number before multiplying it. Each expected byte count equals min(4194304, length minus starting offset). At most four concurrent requests, 16 MiB outstanding. For the sample suffix the exact header is `Content-Digest: sha-256=:Hgu9bGhroFC46wP/7txk/cnYCUf86CGrvl1tyNJSxaw=:`. Reject extra algorithms, duplicate digest keys, nonidentity Content-Encoding and inconsistent lengths. Verify constant-time digest equality against the received body. On duplicate compare original bytes too. Keep numeric part indices ordered by their 4-byte unsigned value. Re-read in 65536-byte buffers, verify final length and SHA-256 and perform the receiver's atomic publish CAS at that same revision. A completed commit returns the same BlobRef on replay. Abort cannot remove committed data. Sweep up to 256 expired, uncommitted rows on startup and each minute.

Resume against a stable full-resource strong ETag. Send `Accept-Encoding: identity` with Range and If-Match. At exact authorized length return a local empty stream without an invalid range. Reject negative, past-end or unknown offsets. For a partial response require status 206, the exact expected start, end, object length, validator and body count. If a ranged request receives 200 close and discard the partial append path, then request fresh authority before restarting at byte zero. Reject 3xx, 412 and 416 without appending any body. Recheck authorization at each bounded read. Verify the final object against the manifest before exporting. 401 and 403 deny. 409 requires status lookup, 422 marks INTEGRITY_FAILURE, quota saturation is BUSY only before admission. A connection error during commit yields UNKNOWN until status and manifest agree.

The execution journal retains immutable `execution/receipt/1` binary bytes. The separate wire projection uses the exact declared record order, lowercase hex digests and no private diagnostics. Its SHA-256 is not the hash of the binary framing. Keep both identities linked to the same receipt ID and revision. For the sample target and e9 the complete stream preimage is `0000000470632d3200000006776f726b657200000003692d34000000026539`. Expect stream ID `039d1697e890b3f8fb4158db143fb6dd71e18d846888525164e9de00626a72e4` within the authenticated tenant. For an oversized delivery keep the five-field immutable descriptor in the outbox projection, serve the same record bytes through a newly authorized HTTPS request, and retain payload and descriptor through Ack. An expired DocumentRef cannot substitute for this retention.

Stable body comparison for an authorized duplicate precedes any Ack. The coordinator advances only over consecutive revisions starting at 1. A higher cleanup revision can close an outstanding cleanup obligation but cannot change outcome or execution identity. Out-of-order and gap handling use DEV-C01. Sender confirms each covered existing journal row with `ack(receiptId,revision)` after verifying the stream and highest sent position. A wrong stream or impossible high response leaves all rows pending. Use the execution-api recovery schedule capped at 60 s, retaining original bytes, identity and target provenance during retries.

### 7. Independent transport evidence

Linux x86_64, JDK 27.0.1.1+4-22 with release-25 fixture, Python 3.15.2 HTTPS peer and a temporary certificate scoped to localhost. A JDK HttpClient configured with Redirect.NEVER requested the two-byte suffix of a 4194306-byte fixture using `Range: bytes=4194304-` and `If-Match: "v1"`. The peer asserted those headers and identity content encoding. Observed 206 with `Content-Range: bytes 4194304-4194305/4194306` and exact bytes `bc`, 412 and 416 with no body, 200 with 4194306 bytes and 307 without redirect. A declared length of two with one delivered byte raised IOException. Java SHA-256 matched the independently recomputed whole and suffix values. This confirms platform transport behavior only. No Korda execution, store durability, physical sandbox or native application is claimed.

See [RFC 9110 preconditions](https://www.rfc-editor.org/rfc/rfc9110.html#section-13), [range semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-14), [RFC 9530 Content-Digest](https://www.rfc-editor.org/rfc/rfc9530.html#section-2), [JDK HTTP client](https://docs.oracle.com/en/java/javase/27/docs/api/java.net.http/java/net/http/HttpClient.html) and [JDK Flow](https://docs.oracle.com/en/java/javase/27/docs/api/java.base/java/util/concurrent/Flow.html). The explicit cutoffs, storage and authorization order here are bridge requirements.
