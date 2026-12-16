# Integration profiles and failure containment

**INT-01 · revision 3 · candidate.** External hosts are consumers, never additional Korda libraries. Their acceptance is a separate claim from publishing a component. A host assembles previously released coordinates, or exactly one subject candidate against its already public prerequisites. The design catalog gives all direct Korda compile/runtime inputs in `public`, including each BOM constraint. `acceptAlso` names additional **published** implementations or consumers required only for qualification in an external application. Neither list permits a local dependency. The host owns all real credentials, data and lifecycle decisions.

## Composition boundaries

| Profile | Minimum material and process | Invariant |
| --- | --- | --- |
| Plain trusted job | `execution-local`, API, workspace, JDK and trusted fixture | Explicit LOCAL_TRUSTED selection. No containment claim or automatic downgrade. |
| Isolated job | `execution-sandbox` with injected `sandbox-mxc`, approved host controls and existing single JAR | Required assurances are enforced for this operation at launch. Job code never resolves an arbitrary host root. |
| Device worker | JDK connector and `execution-device` in front of the isolated job. Boot WSS gateway is a separate process. | Worker and submitter use reviewed Jackson Core 3.3.0. The stock gateway remains on its own reviewed Boot dependency graph. A pure submitter has no native binding. |
| Standard tools | Korda MCP client/server processes and explicitly registered bridges | Keep SDK 2.2.1 and the selected JSON provider. A host implementing remote ports is subject to the same live policies. |
| Agent | ADK 2.0.0, Gen AI 2.7.0 and their graph in the agent process. Tool workers are independent. | No ambient SDK override, no second model stack and no billing decisions. A choice of local or remote here describes machine placement, not an obligation to share a Java process. |
| Release | Java gate in isolation, Gradle daemon in its compatible toolchain, protected signer and publisher separately | A verification result cannot issue credentials. Main artifacts never load the verification plugin. |
| Search | Headless parsers in a bounded process, index application in its own authority domain | An index hit must pass document/version checks at disclosure time and again before external retrieval. |

Reviewed request versions matter even when the Gradle resolver would automatically choose a higher one. For example MXC uses Jackson Core 3.3.0, the separate gateway design requests 3.1.8, and the MCP adapter must reconcile SDK requests for 3.1.9 against the NetworkNT request for 3.2.1. Its reviewed target is 3.2.1 with annotations 2.22. Require the MX05 parity test before use. A request is not proof of final selection. Record requested and selected versions across all Jackson modules, Kotlin, logging, Reactor, Netty, protobuf, Google and MCP dependencies. Do not infer compatibility from matching package names.

Default linked deployment for unproven combinations uses an external boundary. A gateway forwards bounded versioned Device envelopes. An MCP worker uses the MCP protocol at its outer edge and a host port to a separately bound worker. Where bridging to isolated execution, a host can implement the approved service port over the execution-device protocol in a separate connector process. For model tools, keep ADK's SDK graph in the model process. Register a narrow host tool relay using the approved Device method or an isolated local handler. Authenticate both ends and bind grants to the selected target, policy version and digest. Never relay bearer strings from the previous hop, serialize a Java service object, or open a general command relay. If no authorized compatible relay exists, reject that combination with no execution. A separate OS process is still subject to compatibility, authorization and cancellation tests.

**Opt-in alignment experiment.** Freeze known-good separate graphs. Run a single change per trial. For the Device gateway test a reviewed Jackson 3.3 family in its own Boot fixture. For MCP test matching reviewed Jackson modules with SDK 2.2.1. For ADK test the newer Gen AI version alone, then reset and test MCP 2.2.1 alone. Test a proposed combined graph only after individual trials. Check first linkage and cold/error paths, deterministic codecs and nulls, OAuth, proxy generation, loader isolation, shutdown, both MCP generations, duplicate and concurrent usage, actual tool results, native eligibility and clean consumer dependency graphs. Any missing proof preserves the isolated baseline. Never ship a global version force or shade a second SDK.

## Identities from request to receipt

| Boundary | Stable mapping | Fencing and replay |
| --- | --- | --- |
| Host → device | Authenticated subject plus authority domain, device, application, instance, method/version and canonical operation digest | Bind current connection epoch and deadline. Replacement connection never inherits a permit for new work. |
| Tool → execution | Use (authority domain, subjectRef, operationId) with a namespaced subject. Bind tool revision, target, recipe and exact argument bytes in requestDigest. Invocation IDs are audit fields only. Store chosen execution ID and exact approved spec hash before submission. | A replay supplies the same key or explicitly creates a new, independently authorized request. A different spec under the same key conflicts. |
| Device → workspace | Derive target from the validated route. Require equality with the target inside every WorkspaceRef. | Workspace generation and connection epoch are different counters. Neither can substitute for a live lease. |
| Execution → artifact | Receipt ID and revision, artifact ID and version, length and content digest | A digest proves bytes, never permission. Recheck at open, resume, export and model egress. |
| Agent → provider | Run, invocation, logical call, unique attempt and provider identity where available | Duplicate stream frames and dispatch retries must not create new facts. A distinct provider attempt is independent. |
| CI → release | Job and retry, immutable input and report hashes, authenticated producer, candidate and policy digests | Unclean host, uncertain completion or stale evidence cannot unlock signing. |

Use distinct public DTOs at domain boundaries. No universal context artifact. At each call rebuild authority from a verified host session, intersect all grants, narrow the deadline to the earliest permitted bound, allocate a new traceable request identity and forward a stable effect key. Preserve backreferences only under authorized audit. Convert wall-clock remaining time once to a bounded monotonic budget at each receiver. Reject an expired or ambiguous grant. Never concatenate identifiers into a path or use display names as routing keys.

## Join, crash and cleanup

1. Before reserving any effect, check scope, schema, target, current lease, policy and effective digest. Use the same local transaction for uniqueness, state transition and its event or outbox record. Never hold that transaction across network I/O. Readers of a replica cannot grant an operation. Either use a linearizable store for ownership or a single authority. During authority loss stop new effects. A read-only stale view is explicitly marked and filtered again.
2. Record intent before an external effect. After a disconnect, first inspect the target's durable evidence using the original identity. Lost acknowledgement permits retransmission of the same report. An uncertain OS launch, stdin write, provider attempt or remote effect admits inspection and reconciliation only. A later observation with valid authority can close uncertainty. Conflicting final facts quarantine the aggregate for review.
3. On shutdown seal admissions, stop delivery to revoked subscribers, drain admitted effects within the configured budget, request stop, verify target quiescence, collect immutable outputs and receipts, release only owned resources and flush reports. Termination of an observer cannot convert a running job into cancellation. A successful process may still have pending cleanup. Keep that distinction through every adapter.
4. Recover in dependency order, starting with the authority/fencing store, then per-target logs and unresolved intent, then outboxes, artifacts, observer progress and consumers. Hold each unresolved generation off the free list. Expiry governs access, not destruction of the only proof required for reconciliation. A signed operator resolution may record an unresolvable effect without inventing a success. The next authorized cycle uses a fresh ID.

## Operations and evolution

Emit counts by bounded component/operation/result enums, latency and queue histograms, pending cleanup, oldest unresolved age, lease failures, replay conflicts, denied egress, provider coverage gaps and missing verification evidence. Require no identifiers in metric labels. Audit use of a protected operation with UTC, coarse operation, pseudonymous actor and target, policy revision, decision, reason, digest reference and trace reference. Store raw payloads only with independent restricted permission. Sanitize nested errors, headers, paths, exception messages, prompts, job variables, trace baggage and structured attachments before any public report.

Record compatibility independently for Java source, binary, wire, event interpretation, persistence, native metadata and host configuration. Upgrade readers first, dual-read the known older revision, switch writers only after verifying the oldest active reader. A new mandatory term needs negotiation. Rebuild incompatible derived indexes from verified inputs. For durable authority or usage data perform an isolated restore, compare keys, revision maxima and digests under stopped writers and then change the active store by compare-and-set. Keep the previous reader for reconciliation until pending generations close. No destructive in-place migration or silent downgrade.

## Implementation decisions

### Composition of independently qualified hosts

The release unit remains one public coordinate. The integration unit is a host process graph with exact versions, reviewed roots, policy revision and observed target capabilities. Use separate JVMs or native executables for incompatible dependency sets. On every connection reauthenticate, reconstruct the local caller, intersect permissions and narrow the expiry. A journal, claim or SDK object may never be shared by classpath coincidence. Host behavior has exactly one owner at each boundary.

| Boundary | Writer and durable evidence | On incomplete delivery |
| --- | --- | --- |
| Original model call → approval | Run writer stores invocation and function IDs, confirmation ID, normalized arguments digest, target, prepared generation, scope digest and consumed revision | Reopen the exact row. No request to confirm a newly discovered same-name tool. Never reuse an expired decision. |
| Approval → worker | Submission owner stores stable execution ID and intent before transport. Each relay binds upstream identity to its own request ID and delegated authority. | A response lost after send triggers read-only reconciliation on that execution ID. A transport retry cannot create a new intent. |
| Worker → OS | Target authority persists reservation with exact spec and writer epoch before handing the single launch right to its worker | Death between intent and authoritative receipt leaves an uncertain outcome. Quarantine the generation. PID alone is insufficient. Never recycle the launch right. |
| OS → tool result | Target records actual exit and output watermarks, artifact digest and cleanup state. The host saves the highest verified receipt revision. | Coalesce same-revision identical evidence only. A conflict or regression stops propagation. Terminal outcome remains separate from cleanup completion. |
| Journal → visible answer | Projection writes a durable proof, sequence and outcome before ACK. Reauthorize every artifact and tool return independently. | Repeat the same projection if absent. Never repeat the original model request or tool call to regenerate lost output. |
| Job → release | Release gate verifies the exact candidate digest, evidence set, authority and clean host before promotion | Missing evidence is incomplete. An observed failure remains a failure even when a later run succeeds. Retry under a new run identity. |

Use monotonic budgets for waiting and absolute UTC expiries for persisted decisions. For each receiving process calculate remaining = min(inbound lifetime, local policy bound, grant expiry minus receiver UTC, lease expiry minus receiver UTC). Reject values ≤0 before admission. Never extend a running timer when a heartbeat renews the transport lease. Queue time is charged to the same budget. Cancellation and revocation stop future crossings without erasing already-committed facts. A pending clean shutdown is an outstanding obligation.

### One-effect reference model

Use the following finite model for the sandbox-required **success** path, including transport loss, revocation and uncertainty. It spans one effect ID and one generation, with initially empty facts. Each row is [name, all required, all forbidden, add, remove]. Apply atomically if all required facts are present and all forbidden facts absent. Facts not added or removed persist. sendRight and launchRight are volatile, single-use rights. The host process and target process can each die once. An already-sent request can still reach the target. Revoke represents authority already changed at the enforcement point. Inspect here means trusted reconciliation of restricted evidence, never a disclosure to a revoked caller. A valid receipt is a verified success observation in this model. Failed exits, late proof by an operator, retry scheduling and arbitrary repeated faults are separate runtime vectors. Losing proof is absorbing for automatic success in this abstraction.

```json
{
  "model": "int-effect-1",
  "steps": [
    ["reserve", [], ["reserved","revoked"], ["reserved"], []],
    ["approve", ["reserved"], ["approved","revoked"], ["approved"], []],
    ["consume", ["approved"], ["intent","revoked"], ["intent","sendRight"], []],
    ["submit", ["sendRight","intent"], ["revoked"], ["sent","inFlight"], ["sendRight"]],
    ["admit", ["inFlight"], ["revoked","targetIntent"], ["targetIntent","launchRight"], ["inFlight"]],
    ["launch", ["targetIntent","launchRight"], ["revoked"], ["launched"], ["launchRight"]],
    ["record", ["launched"], ["receipt","lostProof"], ["receipt"], []],
    ["clean", ["receipt"], ["cleaned"], ["cleaned"], []],
    ["inspect", ["sent","receipt"], ["projected"], ["projected"], []],
    ["finish", ["projected","cleaned"], ["accepted","revoked"], ["accepted"], []],
    ["revoke", [], ["revoked"], ["revoked"], ["sendRight","launchRight"]],
    ["hostCrash", ["intent"], ["hostLost"], ["hostLost"], ["sendRight"]],
    ["drop", ["inFlight"], [], ["dropped"], ["inFlight"]],
    ["targetCrash", ["targetIntent"], ["targetLost","receipt"], ["targetLost","lostProof"], ["launchRight"]]
  ]
}
```

Breadth-first search over canonical sets of facts reaches 54 states and 93 enabled transitions. For each enabled edge check consume, submit and launch cannot repeat under the same ID or occur under revocation. Check order from reservation through approval and intent to target intent, execution, receipt, then both projection and cleanup in either order, then acceptance. Require witnesses for a success, a dropped request and target death both before and after a physical launch. A fabricated receipt after lost proof, revived send or launch rights after restart, or acceptance without cleanup is a counterexample even when the final flags look normal. Keep a shortest action trace for diagnosis. This model is a CI-checked statement of safety conditions. It provides no liveness, interprocess atomicity or runtime qualification guarantee.

### Integration verifier and recovery journal

Assign one verifier per (claim, graph hash, seed, role deployment, OS pair, runtime pair, protocol, direction, fault). It owns a private local O_EXCL-equivalent output path. Host agents send authenticated observations tagged with role, per-role contiguous counter, event kind, opaque correlation ID, source record SHA-256, causal predecessor IDs and a bounded redacted observation. No global timestamp order. A duplicate with matching counter and bytes is transport redelivery. A changed value at the same counter, missing predecessor at close, cycle, second owner of a one-writer fact or gap fails that cell.

Store the verifier trace as append-only frames of four-byte big-endian body length (1 through 65536), canonical UTF-8 JSON body and 32-byte SHA-256 of prior frame digest followed by the four length bytes and body. Initial predecessor is 32 zero bytes. First frame carries version 1, protected assignment digest and run ID. Later frame fields are role, seq (positive safe integer), kind, id, sourceDigest, parents and observed. Keep a map of (role,seq) to digest and an ID to frame-offset index, rebuilt in order on reopening. Serialize writes per verifier. Flush and synchronize before reporting a checkpoint. Refuse unknown version, changed assignment or truncated final frame as INCOMPLETE. Quarantine the trace and replay from a new fixture. Never truncate a failed trace into a successful one. A complete trace ends with one verifier-owned terminal frame recording expected count, received count and computed verdict. Bind the terminal digest in the independent REL report. Store signatures independently. A hash chain alone cannot authenticate evidence.

At close, increment an indegree per unique causal predecessor. Consume zero-indegree IDs in lexicographic order, decrement successors and check each event against durable evidence. Require all IDs visited and all expected effects covered. Count launches and consumed approvals by stable effect key across all roles, even if a transport used a new ID. Assert each physical launch has its own earlier approval, target intent and exact bound digest in its ancestor set. Check every successful terminal effect projection descends from a verified receipt. ACCEPTED needs durable admission, ACTIVE a current authorized snapshot and CANCEL_REQUESTED the corresponding journaled request. None proves physical completion. Require cleanup evidence before the corresponding publication or reuse, plus current grant at every disclosure. Reject simultaneous unrelated events claiming different target identities for the same effect. Include every confirmed external effect in the accounting, including the ones followed by process failure.

For fixture metrics use monotonic local intervals only. Define p95 and p99 by sorting durations and selecting one-based ceil(p*n). Count deadline failures separately and include full observed timeout duration in the latency vector. Compare five paired runs alternating order, same host and seed, against the stored approved baseline. Require at least 1000 observations per pair for a p99 claim. In four of five pairs require p95 and p99 no more than 1.20 times the corresponding baseline and peak RSS no more than 1.15 times baseline. Every pair requires zero unaccounted effects and no deadline, quota or correctness failure. A stricter module or host budget wins. On first qualification record five clean reference observations with their host manifest separately, then compare five independent candidate runs. Mark this as a startup baseline, never a speedup claim. Changed host class, clock source or benchmark inputs invalidate comparisons.


## Rehearsal decisions

### Close the claim without a dependency cycle

There are three distinct inventories. C is the transitive compile/runtime input set. Q is C plus the direct external acceptance roots of this candidate and their ordinary runtime inputs. Never import another root's acceptance-only peers. The host inventory for an integration claim instead starts from every explicitly selected **public** component and follows ordinary runtime inputs. Bind GAV, classifier, artifact and metadata SHA-256 at every step. An ID-only simulation assumes those checks passed. A missing byte, owner or result must block the corresponding real claim.

Keep one candidate in each test run. For an interface referencing downstream behavior use its exact public types and an independent, locally owned scripted host in the candidate test. For the subsequent public join replace that host with the required public implementation. Examples include ML02 and MS01 as core contract assertions, S-02 and S-06 as search record checks and AD-S as ADK policy and recovery using typed ports. Require the full behavior again on the real transports, databases and isolated worker under their own obligations. A scripted peer can never discharge an explicit real-host Q input or a later integration case. No downstream claim is an input to its own producer.

Preserve a stable left and right machine identity through an assignment, including equal OS combinations. Connect each endpoint through its own authenticated session to the same two independent gateway processes. Direction L→R means L submits to the addressed worker R. R→L keeps OS, runtime, credentials, routing topology and physical identity attached to their original sides, then submits from R with a separate authorization to L. Do not reorder hosts after direction is chosen. The fixed gateway pair is a separate deployment dimension. The roles of caller and target can be reversed without reversing a TCP connection. For tools swap application roles using a newly negotiated session. For every active process select its graph's maximum release floor, JVM 27 or a matching compiled native consumer. Keep Java-only orchestrators in JVM lanes. SDK-bearing processes, gateways and isolated workers keep separate classpaths. Run each supported protocol as a different profile.

### Journal byte fixture and ordering

For verifier v1 use UTF-8 without BOM or trailing newline. Canonicalize this restricted object with ASCII key order, no whitespace, no floats, safe unsigned decimal integers with no leading zero and only printable unescaped ASCII token values matching `[A-Za-z0-9._-]{1,128}`. No free text, raw argument or secret field. The observed object maps registered measurement names to token, integer or boolean values. Reject unknown keys and duplicate names before building maps. Digests are 64 lowercase hex characters. Parents is a strictly increasing array of earlier causal IDs by ASCII bytes. They may arrive later on the wire. The headers and trailer have exactly the fields in this fixture. Body sizes omit length and digest overhead. Recompute hashes over the binary prior digest, big-endian length and literal body. This two-event trace tests framing and causal order only. Its assignment is synthetic.

```jsonl
{"assignment":"1111111111111111111111111111111111111111111111111111111111111111","run":"q1","version":1}
{"id":"b","kind":"inspect","observed":{"revision":1},"parents":["a"],"role":"reader","seq":1,"sourceDigest":"2222222222222222222222222222222222222222222222222222222222222222"}
{"id":"a","kind":"receipt","observed":{"revision":1},"parents":[],"role":"writer","seq":1,"sourceDigest":"3333333333333333333333333333333333333333333333333333333333333333"}
{"expected":2,"received":2,"verdict":"PASS"}
```

Journal body bytes `104,175,172,44`. Total bytes `639`. Terminal SHA-256 `e744381186babf54047874c16edeff95c842bc2e7ad4f13212f5efed6e9dbb15`. Replay order `a,b`.

At ingest reserve both ID and (role,seq) in one verifier-owned index after authorization. Coalesce exactly identical **body bytes** at the same coordinates before appending. Comparing the chained frame digest instead is incorrect because the previous frame may have changed. Any changed body, reused ID at a different coordinate or missing role fails. At close require per-role sequences 1 through count with no holes. Add edges from each role's preceding event and declared parents once, even if both express the same dependency. Reject self edges and unknown parents. Run the stable topological pass. Check the trailer against independent counts, recomputed result and externally pinned digest. Never trust the trailer as its own proof. Quarantine a truncated file as incomplete. A complete conflicting frame is a failure.

For a real claim sign the protected assignment separately from observations. Derive its identity as SHA-256 of the ordered fields `int-1`, claim, graph digest, roster digest, seed, left host, right host, left runtime, right runtime, gateway profile, protocol, direction, fault, attempt and policy digest. Each field uses four-byte big-endian UTF-8 length followed by its bytes, including zero length for an inapplicable dimension. Use unsigned minimal decimal for counts and seed. Use opaque ASCII manifest IDs for hosts and variants. The evidence roster digest covers all expected keys as sorted length-prefixed UTF-8 tokens, not their raw concatenation. A retry changes the attempt and preserves the earlier decision in the protected history. Before launch split each homogeneous REL-1 matrix by sorted required keys into contiguous groups of at most floor(10000 / producer count) keys, retaining all producers per group. Reject zero or more than 10000 producers. Never split by observed output or omit an empty shard from adjudication.

### Independent negative evidence

Judge the observed assignment as a set and the reports as a sequence. Reject a wrong identity, duplicate, unexpected key, failed assertion, failed cleanup or different public bytes even if another key is absent. Otherwise missing, skipped, unknown, pending cleanup or unconfirmed readback remains INCOMPLETE. Only the exact unique complete set with clean disposal and matching public bytes closes a public claim. Before any publication apply the same rule to sealed candidate identity and evidence without requiring a future public copy. An independently authorized publisher may then advance one immutable candidate. Its public readback unlocks downstream work. The offline schedule folds these steps into one **hypothetical** readback. Neither that schedule nor a mock success can authorize real publication.
