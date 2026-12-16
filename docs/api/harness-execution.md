# harness-execution · public declarations

HBT-01 revision 4. Declaration revision 2. This artifact projects a trusted, approved plan into a typed handler. Only public harness-api, execution-api and workspace classes enter the direct artifact graph. The local provider and remote host are independently assembled.

This catalog fixes the Java surface. Every fenced declaration is a separate compilation unit. Placeholder method bodies are solely for signature compilation. No SDK, consumer or runtime behavior is delivered here. All public record constructors, accessors, enum constants and interface operations are included in the section’s acceptance mapping. Each handwritten declaration must document its purpose, validation, concurrency, failure and ownership at the declaration site.

## Bound execution

Factories reject nulls and invalid shapes before I/O. Stages propagate the underlying domain problem with sanitized messages. Use exact workspace generation, canonical arguments and deadlines at every step. A ToolCall is the harness value. The selected WorkspaceRef and ExecutionId belong to their producer packages. Caller input uses the harness CallContext. GrantMapper returns the independent execution CallContext by value. No credentials, project types or ambient process capability cross the boundary.

**Consumer checks** HE-T01, HE-T02, HE-T03, HE-T04, HE-T05, HE-T06.

Pure deterministic materialization. Keep the supplied id and workspace unchanged. Select one host-approved immutable command template and explicit ceilings. Reject missing capabilities, unconstrained process modes and unsafe inputs. Never start a process from the template.

```java
package io.github.izuloom.korda.harness.execution;

import io.github.izuloom.korda.execution.ExecutionId;
import io.github.izuloom.korda.execution.ExecutionSpec;
import io.github.izuloom.korda.harness.ToolCall;
import io.github.izuloom.korda.workspace.WorkspaceRef;

public interface ExecutionTemplate<I> {
    ExecutionSpec materialize(ToolCall<I> call, ExecutionId id, WorkspaceRef workspace);
}
```

Intersect privileges and apply the earliest deadline. Propagate trusted subject, trace, request and the preallocated effect key. A missing grant fails before planning. Do not derive authority from tool arguments.

```java
package io.github.izuloom.korda.harness.execution;

import io.github.izuloom.korda.harness.CallContext;
import io.github.izuloom.korda.workspace.WorkspaceRef;
import java.time.Instant;

public interface GrantMapper {
    io.github.izuloom.korda.execution.CallContext map(CallContext caller, WorkspaceRef workspace, String effectKey, Instant deadline);
}
```

The toolCallId holds the primitive value of the harness ToolCallId. A prepared value must match the issuer’s ledger entry, target, spec, evidence, deadline and all digests. A public record constructor alone grants no permission.

```java
package io.github.izuloom.korda.harness.execution;

import io.github.izuloom.korda.execution.ExecutionId;
import io.github.izuloom.korda.execution.PlanDecision;

public record PreparedExecution(ExecutionId id, PlanDecision plan, String toolCallId, String argumentsDigest, String effectKey, String scopeDigest) {}
```

Prepare persists a new random execution identifier alongside the original run-issued tool effect key before planning, rejects a denied plan and stores immutable plan evidence. Handler retains a scoped binding and rechecks it on each invocation. Resolve the same consumed approval, then submit at most once. A lost response initiates inspection, never a second send. Cancellation requests one stop, preserving outstanding references. Reconcile is a freshly authorized observation. Preserve receipt version and pending cleanup, expose only a safe model projection.

```java
package io.github.izuloom.korda.harness.execution;

import io.github.izuloom.korda.execution.ExecutionId;
import io.github.izuloom.korda.execution.ExecutionReceipt;
import io.github.izuloom.korda.execution.Reconciliation;
import io.github.izuloom.korda.harness.CallContext;
import io.github.izuloom.korda.harness.ToolCall;
import io.github.izuloom.korda.harness.ToolHandler;
import io.github.izuloom.korda.workspace.WorkspaceRef;
import java.util.concurrent.CompletionStage;

public interface ExecutionBinding<I> {
    io.github.izuloom.korda.harness.RegisteredTool<I,ExecutionReceipt> registration(
        io.github.izuloom.korda.harness.ToolDefinition<I,ExecutionReceipt> definition);
    CompletionStage<PreparedExecution> prepare(ToolCall<I> call, WorkspaceRef workspace, CallContext caller);
    ToolHandler<I,ExecutionReceipt> handler(PreparedExecution prepared);
    CompletionStage<Reconciliation> reconcile(ExecutionId id, CallContext caller);
}
```

Bind a thread-safe service, approval port, materializer and grant mapper belonging to one trusted host. The supplied service and host retain lifecycle ownership. Release adapter-owned observations at terminal delivery without closing borrowed resources.

```java
package io.github.izuloom.korda.harness.execution;

import io.github.izuloom.korda.execution.ApprovalPort;
import io.github.izuloom.korda.execution.ExecutionService;

public final class ExecutionTools {
    private ExecutionTools() { throw new UnsupportedOperationException(); }
    public static <I> ExecutionBinding<I> bind(ExecutionService service, ApprovalPort approvals, ExecutionTemplate<I> template, GrantMapper grants, PreparationStore store) { throw new UnsupportedOperationException(); }
}
```

## Preparation store and dispatcher

**Consumer checks** HE-T07, AD-S03…AD-S08. Mandatory borrowed durable host port. Its store key comes from the trusted caller and immutable call. Use ToolCall.idempotencyKey reserved in the run tool row as effectKey. Do not use CallContext.idempotencyKey. Never let a model choose it. The store allocates the distinct execution ID exactly once. Use a unique constraint on (namespace, subject, runId, toolCallId). Recheck arguments digest, workspace, definition version, target, scope and effect key on every hit. Different contents fail with IDEMPOTENCY_CONFLICT. Missing authority denies without revealing existence. A permanent tombstone prevents ID reuse. Creating a reservation does not consume approval.

```java
package io.github.izuloom.korda.harness.execution;

import io.github.izuloom.korda.harness.RunId;
import io.github.izuloom.korda.harness.ToolCallId;
import io.github.izuloom.korda.harness.ToolKey;
import io.github.izuloom.korda.workspace.WorkspaceRef;

public record PreparationKey(String namespace, String subject, RunId runId, ToolCallId toolCallId,
                             ToolKey tool, WorkspaceRef workspace, String argumentsDigest,
                             String scopeDigest, String effectKey) {}
```

```java
package io.github.izuloom.korda.harness.execution;

import io.github.izuloom.korda.execution.ExecutionId;
import java.util.Optional;

public record PreparationRow(PreparationKey key, ExecutionId executionId, long revision,
                             Optional<PreparedExecution> prepared) {}
```

```java
package io.github.izuloom.korda.harness.execution;

import java.util.Optional;
import java.util.concurrent.CompletionStage;

public interface PreparationStore {
    CompletionStage<PreparationRow> reserve(PreparationKey key);
    CompletionStage<PreparationRow> commit(PreparationKey key, long expectedRevision, PreparedExecution plan);
    CompletionStage<Optional<PreparationRow>> find(PreparationKey key);
    CompletionStage<Optional<PreparationRow>> findByExecutionId(
            io.github.izuloom.korda.execution.ExecutionId id,
            io.github.izuloom.korda.harness.CallContext caller);
}
```

`reserve` returns the winning immutable row with revision 1 and no plan, or the already committed row. `commit` atomically stores the winning plan at revision 2 only for a matching reservation and execution ID. An identical replay returns the committed row. A different plan cannot replace it. A racing loser reloads the winner and compares all immutable inputs before use. `find` is read-only and strongly consistent. All operations run with the store's bound authority. Missing or expired plans cannot be recovered from the model transcript. Never delete pending state to re-enable dispatch.

`registration` requires one fixed EXECUTE definition with ONCE approval and the frozen template. Its planner reconstructs WorkspaceRef field-for-field from WorkspaceBinding after target comparison. It calls `prepare` and stores the result before returning a ToolProposal. Use planId as ref, specDigest as planDigest, the original policyDigest and expiry, input SHA-256s and the materialized numeric ceilings. The sanitized summary identifies only the approved template and workspace alias. Verify evidenceDigest independently on the retained PlanDecision. Its handler reconstructs the same PreparationKey, calls `find` and dispatches `handler(storedPlan)` only after live approval checks. Neither registration nor reconciliation calls submit. An effecting operation crosses the two stores in order, preparation first and run approval second. A crash between them leaves an inert preparation. A crash after effect intent invokes reconciliation only.

**Consumer checks** HE-R01, HE-R02. `findByExecutionId` uses the authenticated owner and fresh observation authority with the namespace/executionId uniqueness constraint. Return empty for unknown, foreign, unauthorized, uncommitted or retired operations. A storage failure fails the stage without a dispatch. A pending committed row remains queryable under current authorization past launch expiry. Reconcile uses this read-only route and its stored workspace and effect key. No new plan, approval or submission is permitted.
