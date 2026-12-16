# mcp-execution public Java declarations

MCP-02 · H1 revision 1. One Java unit per public type. Bodies mark the declaration probe only. The prose fixes Javadoc, ownership and test obligations. Public records have canonical constructors, component accessors and component equality and hash. Snapshot lists, sets and maps, including their elements, and expose immutable collections. Diagnostic text is limited to type names and safe codes. Require non-null references, elements and completion values except the null success value of Void. Omissions use Optional.empty(). Null is a synchronous NullPointerException. Invalid shape or range is an IllegalArgumentException before I/O. Use the MCP-01 case-sensitive identifiers and strict UTF-8 byte limits. Record instants denote exclusive UTC deadlines or expiries. Concurrent operations use monotonic remaining time. No callback thread blocks. Injected services and executors remain host-owned. The first drain seals admission and creates a shared stage. Subsequent drain calls observe that stage. close initiates one nonblocking drain with a five-second ceiling. Require a successful drain stage for cleanup proof, with McpFailure UNAVAILABLE on missing proof. JVM and Native Image must agree for every applicable case.

This adapter depends on the public MCP core, execution-api and workspace. It has no backend or automatic route. Use the execution package's CallContext. All operation IDs consist of exactly 32 lowercase hex characters. Generate 128 random bits for a new operation. Digests in this artifact are lowercase SHA-256 hex strings. Each created handler must preserve source identity and exact authority. All calls are safe under concurrency. The host keeps the authorization and durable index services live through drain. ME01–ME07, MB01 and MB03 supply the mandatory acceptance cases.

## ExecutionRoute

ME01–ME03. Pin an explicitly approved closed schema, target and positive workspace generation, immutable recipe ID and digest. The digest binds a tool, input version, argv transformation, allowed environment, working directory, resources and artifact policy. detached selects durable acceptance semantics. No automatic default. A grant cannot move to a different target or recipe.

```java
package io.github.izuloom.korda.mcp.execution;

import io.github.izuloom.korda.mcp.ToolDef;
import io.github.izuloom.korda.workspace.WorkspaceRef;

public record ExecutionRoute(ToolDef definition, WorkspaceRef workspace, String recipeId,
                             String recipeDigest, boolean detached) {}
```

## Action

ME02–ME03, ME06–ME07. INVOKE authorizes admission, INSPECT current observation, RECONCILE verification of uncertain state, CANCEL a stop request and DISCLOSE the result projection. Each action requires an independent live decision. Standard enum names and values are case-sensitive. Never encode ordinal values.

```java
package io.github.izuloom.korda.mcp.execution;

public enum Action { INVOKE, INSPECT, RECONCILE, CANCEL, DISCLOSE }
```

## Stage

ME04–ME07. RESERVED identifies an unconsumed claim. DENIED records a sealed pre-submit refusal. SUBMITTING is the durable boundary preceding the sole submit. ATTACHED records confirmed admission. RECORDED binds a verified final receipt. UNCERTAIN permits reconciliation only. Use enum names and standard Java lookup. No ordinal persistence.

```java
package io.github.izuloom.korda.mcp.execution;

public enum Stage { RESERVED, DENIED, SUBMITTING, ATTACHED, RECORDED, UNCERTAIN }
```

## Binding

ME04–ME05, ME07. A binding ties a single reserved execution to its operation and framed request digest. Positive revision starts at one. Require specDigest from SUBMITTING onward, including UNCERTAIN. Reserve receiptId for RECORDED and require it there. RESERVED and DENIED have neither optional field. Retain the authorized workspace, route, subject and policy evidence separately in the trusted host record. A binding grants no permission.

```java
package io.github.izuloom.korda.mcp.execution;

import io.github.izuloom.korda.execution.ExecutionId;
import java.util.Optional;

public record Binding(ExecutionId execution, String operationId, String requestDigest,
                      long revision, Stage stage, Optional<String> specDigest,
                      Optional<String> receiptId) {}
```

## Claim

ME04–ME05. A true created flag is returned only to the winner of the initial RESERVED revision-one transaction. A false flag permits fresh authorized observation only. Creating a Java value cannot confer ownership. Verify the durable index and revision before any admission.

```java
package io.github.izuloom.korda.mcp.execution;

public record Claim(Binding binding, boolean created) {}
```

## ExecutionAuthority

ME01–ME03, ME06–ME07. authorize validates identity, live scopes, operation binding, selected route and exact action before lookup or disclosure. Construct the execution context from a namespaced authenticated subject, narrowed grants and earlier deadline. Use a fresh request ID and operationId as effect key. materialize runs only for the creator of a claim. Resolve the approved recipe under that context and return its immutable spec, matching the reserved ID and workspace exactly. Require SANDBOX_REQUIRED, closed stdin, no script and bounded resources. The host and execution boundary each enforce the allowlist. Expired or unauthorized decisions fail with McpFailure AUTH. Failure cannot produce a launch.

```java
package io.github.izuloom.korda.mcp.execution;

import io.github.izuloom.korda.execution.CallContext;
import io.github.izuloom.korda.execution.ExecutionId;
import io.github.izuloom.korda.execution.ExecutionSpec;
import io.github.izuloom.korda.mcp.Invocation;
import java.util.concurrent.CompletionStage;

public interface ExecutionAuthority {
    public CompletionStage<CallContext> authorize(Invocation invocation, ExecutionRoute route,
                                                   Action action, String operationId);
    public CompletionStage<ExecutionSpec> materialize(ExecutionRoute route, Invocation invocation,
                                                       ExecutionId id, CallContext context);
}
```

## EffectIndex

ME04–ME07. A concurrent durable SPI. claim serializes new allocations by namespaced subject and operation ID. Generate a fresh execution ID only for the creator. Return an equal existing claim with created=false for an identical digest. Reject conflicting bytes before submit with McpFailure BAD_INPUT. find requires fresh scope before returning a binding. Missing or inaccessible entries fail with indistinguishable McpFailure AUTH. advance compares the complete expected binding and enforces the immutable fields, stage and next revision. True commits once. False means stale expectation and requires observation of the winner. Illegal transitions are rejected, never retried. Storage failure yields McpFailure UNAVAILABLE. Never silently treat an outage as a missing row. ME13 requires recordRevision under a fresh DISCLOSE context for the same recorded binding. Verify the receipt against immutable host evidence. Commit a newer verified settlement without changing the binding. Return true for that commit or an identical current replay, false for stale binding or older revision. Conflicting evidence fails with McpFailure PROTOCOL. Missing authority fails with McpFailure AUTH and a storage failure with McpFailure UNAVAILABLE.

```java
package io.github.izuloom.korda.mcp.execution;

import io.github.izuloom.korda.execution.CallContext;
import io.github.izuloom.korda.execution.ExecutionReceipt;
import java.util.concurrent.CompletionStage;

public interface EffectIndex {
    public CompletionStage<Claim> claim(CallContext context, String operationId,
                                        String requestDigest);
    public CompletionStage<Binding> find(CallContext context, String operationId);
    public CompletionStage<Boolean> advance(CallContext context, Binding expected,
                                            Binding replacement);
    public CompletionStage<Boolean> recordRevision(CallContext context, Binding recorded,
                                                   ExecutionReceipt receipt);
}
```

## McpExecutionBridge

ME01–ME07, MB03. The constructor borrows the execution service, trusted approval port, authority, durable effect index, bounded worker, timer and clock. It performs no I/O or implicit approval. Each method below must document ownership, exact preconditions and failure outcomes. Reject handler assembly after closure with McpFailure CLOSED.

```java
package io.github.izuloom.korda.mcp.execution;

import io.github.izuloom.korda.execution.ApprovalPort;
import io.github.izuloom.korda.execution.ExecutionService;
import io.github.izuloom.korda.mcp.ToolDef;
import io.github.izuloom.korda.mcp.ToolHandler;
import java.time.Clock;
import java.time.Instant;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;
import java.util.concurrent.ScheduledExecutorService;

public final class McpExecutionBridge implements AutoCloseable {
    public McpExecutionBridge(ExecutionService execution, ApprovalPort approval,
                              ExecutionAuthority authority, EffectIndex effects,
                              Executor worker, ScheduledExecutorService timer, Clock clock) { throw new UnsupportedOperationException(); }
    public ToolHandler expose(ExecutionRoute route) { throw new UnsupportedOperationException(); }
    public ToolHandler status(ExecutionRoute route, ToolDef statusDefinition) { throw new UnsupportedOperationException(); }
    public ToolHandler cancel(ExecutionRoute route, ToolDef cancelDefinition) { throw new UnsupportedOperationException(); }
    public CompletionStage<Void> drain(Instant deadline) { throw new UnsupportedOperationException(); }
    public void close() { throw new UnsupportedOperationException(); }
}
```

### McpExecutionBridge member obligations

| Member | Exact observable contract | Cases |
| --- | --- | --- |
| expose | Validate closed input and output schemas. Return the invocation handler for one immutable route. Require operationId and recipe-specific fields only. Authorize first, reserve by identity and digest, plan and approve the exact spec. Recheck ID, target, generation, grant, recipe, policy, expiry and evidence before the single submission. Reject before reservation above 16 active operations per bridge or 4 per identity. | ME01–ME04 |
| status | Return a separately named handler whose closed input accepts only operationId. Authorize INSPECT before find. Observe RESERVED as UNKNOWN, DENIED as REFUSED. For SUBMITTING or UNCERTAIN require fresh RECONCILE and call reconcile. Otherwise inspect. Revalidate DISCLOSE before projection. A successful status read makes no statement of process success. | ME01, ME05, ME07 |
| cancel | Return a separately named handler with only operationId. Require fresh CANCEL permission. A winning reservation cancellation commits DENIED and prevents submit. During SUBMITTING reconcile before claiming success. For an admitted operation issue one caller-cancel request with reason CALLER_CANCEL and two-second grace. Accepted stop requests alone can report CANCEL_REQUESTED. A late cancellation preserves the recorded natural outcome. | ME03, ME06 |
| drain | Seal admission, await active handlers to the requested deadline, end observers and persist uncertain post-submit calls. Do not stop detached work because an observer vanished. The host retains responsibility for durable work and its cleanup. | ME05–ME06 |
| close | Start the common drain once. Previously returned handlers reject new work. No implicit shutdown of any injected service. | ME06, MB01 |

### State and result tests

The only durable transitions are RESERVED → DENIED or SUBMITTING, SUBMITTING → ATTACHED or UNCERTAIN, ATTACHED → RECORDED or UNCERTAIN and UNCERTAIN → RECORDED. Advance exactly one revision per successful transition and reject overflow. Preserve the execution ID, operation ID, request digest and any committed spec digest. Never move from SUBMITTING or later back to eligibility. Keep terminal rows at least seven days and through the configured retry horizon. Keep permanent ID tombstones and never expire unsettled effects. Verify crash recovery and stale compare loss in ME04–ME05.

Lookup and cancellation tool definitions must declare the same closed result shape as the invocation tool. Required operationId and state are strings. Optional receiptId and cleanup appear only for verified terminal receipts. Allowed states are ACCEPTED, ACTIVE, CANCEL_REQUESTED, SUCCEEDED, FAILED, TIMED_OUT, CANCELLED and UNKNOWN. Emit only the approved state text block and structured projection. Do not include channel data, source paths or artifact bytes.

For the invocation handler only verified clean success or a matching durable detached admission can resolve SUCCESS. Report the latter explicitly as ACCEPTED. Known failures, timeouts and nominal successes with CLEANUP_PENDING resolve TOOL_ERROR. Confirmed cancellation yields CANCELLED. Denial before possible execution yields REFUSED and an ambiguous effect yields UNKNOWN. Verify receipt identity, origin, policy, workspace, spec digest and revision before projection. ME01 and ME07 verify that access and cleanup remain independent from process outcome.
