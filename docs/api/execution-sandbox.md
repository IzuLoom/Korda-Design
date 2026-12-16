# execution-sandbox public Java declarations

Candidate API revision 1. Java 25, compiled with JDK 27. Each Java fence is one source unit for an isolated declaration check. Throwing bodies only make signatures compilable. They describe no runtime path. Implement only the public surface specified here and the corresponding behavior in the design contract.

Use the execution-sandbox section together with the execution-api coordinator and Sandbox lifecycle contracts. Compile against public workspace, sandbox and execution-api only. Select the concrete provider in the host. Reject null arguments and components with NullPointerException and invalid shapes with IllegalArgumentException. Run all host callbacks on the bounded I/O worker. Surface operational failures through the execution-domain ExecutionException.of factory, preserving stable denial or uncertainty codes. No default grants, implicit backend, automatic retry of a possible launch or fallback to local execution.

For each type, the text immediately below its heading is the Javadoc obligation and maps the named members and compiler-generated record or enum members to the indicated acceptance scenarios. A public record declares its public canonical constructor with exactly the component list, a public zero-argument accessor of the declared type for each component, and value equality, hash and string rendering. Compare binary components by contents. Render records as the simple type name plus `[redacted]`. Use normal enum `values()` and `valueOf(String)`. Persist exact names, never ordinals. No additional overloads, setters, builders or checked exceptions. Utility constructors are private.

## SandboxBindings

`prepare` (XS-A) synchronously verifies the execution and live workspace and constructs a binding with exact grants and all requested resource flags. Require the same approved tool, ordered tokens, script, environment refs, cwd, deadline and policy, with no extra capabilities. `record` (XS-B) forces the unique intent-to-sandbox association before start. Repeat of the same pair is idempotent. On conflict throw IDEMPOTENCY_CONFLICT, compensate the newly reserved lease and do not launch. `recover` (XS-B/C) observes the recorded association and authoritative journal only, never starts a job. If identity, exit or release cannot be confirmed, preserve UNKNOWN or CLEANUP_PENDING as applicable and fence the slot.

```java
package io.github.izuloom.korda.execution.sandbox;

import io.github.izuloom.korda.execution.CallContext;
import io.github.izuloom.korda.execution.ExecutionSpec;
import io.github.izuloom.korda.execution.Recovery;
import io.github.izuloom.korda.workspace.WorkspaceLease;

public interface SandboxBindings {
    public Binding prepare(ExecutionSpec spec, WorkspaceLease lease, CallContext ctx);
    public void record(String intentId, String sandboxId);
    public Recovery recover(String intentId);
}
```

## Binding

XS-A. Immutable one-shot pairing of the exact sandbox specification and the approved launch. Require matching workspace including generation, tool ID, tool digest, environment key allowlist and launch digest. Reject any unregistered substitution, mode other than ONE_SHOT or launch timeout longer than the lease. A valid record is still subject to independent evaluation before launch.

```java
package io.github.izuloom.korda.execution.sandbox;

import io.github.izuloom.korda.sandbox.Launch;
import io.github.izuloom.korda.sandbox.SandboxSpec;

public record Binding(SandboxSpec spec, Launch launch) {}
```

## SandboxExecution

`open` (XS-A/B/C) constructs and returns an owned ExecutionRuntime with only a SANDBOX_REQUIRED backend. Borrow all dependencies. Recover before admitting launches. Preserve every resource and required flag. Reevaluate binding, reserve, record, start, execute and drain under the pinned state machine. All post-create failures compensate the exact owned lease. No process launch in the factory. Runtime closure must not close the provider or delete the caller's workspace.

```java
package io.github.izuloom.korda.execution.sandbox;

import io.github.izuloom.korda.execution.ExecutionRuntime;
import io.github.izuloom.korda.execution.HostServices;
import io.github.izuloom.korda.sandbox.SandboxProvider;

public final class SandboxExecution {
    private SandboxExecution() { throw new UnsupportedOperationException(); }
    public static ExecutionRuntime open(HostServices host, SandboxProvider provider,
                                        SandboxBindings bindings) { throw new UnsupportedOperationException(); }
}
```
