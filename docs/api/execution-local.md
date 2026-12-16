# execution-local public Java declarations

Candidate API revision 2. Java 25, compiled with JDK 27. Each Java fence is one source unit for an isolated declaration check. Throwing bodies only make signatures compilable. They describe no runtime path. Implement only the public surface specified here and the corresponding behavior in the design contract.

Use the execution-local section and the execution-api coordinator contract. Only the published workspace and execution-api artifacts are direct Korda dependencies. No sandbox, native SDK or network client. Every parameter, component and collection entry is non-null. Reject null with NullPointerException and malformed shape with IllegalArgumentException. Defensively copy ordered lists and maps on construction, expose immutable views. Borrow workspace roots and invoke host callbacks on the bounded I/O executor. Operational failures use the public execution-domain ExecutionException.of factory. Do not grant default trust.

For each type, the text immediately below its heading is the Javadoc obligation and maps the named members and compiler-generated record or enum members to the indicated acceptance scenarios. A public record declares its public canonical constructor with exactly the component list, a public zero-argument accessor of the declared type for each component, and value equality, hash and string rendering. Compare binary components by contents. Render records as the simple type name plus `[redacted]`. Use normal enum `values()` and `valueOf(String)`. Persist exact names, never ordinals. No additional overloads, setters, builders or checked exceptions. Utility constructors are private.

## TrustedCommands

`authorize` (XL-A/B) is a synchronous trusted callback under a live workspace pin. Verify principal, explicit LOCAL_TRUSTED scope, executable and input digests, approved cwd, whole argument vector, script, environment and deadline. Refuse unsupported mandatory restrictions with LIMIT_UNENFORCEABLE or ISOLATION_UNAVAILABLE. Return a one-use local binding or throw an execution-domain refusal. Do not retain the pin. `record` (XL-F) durably binds the exact observed process and approved executable identity to the original intent under the independent host supervisor before returning. Duplicate identical proof is harmless. A competing binding, expired fence or unavailable proof excludes successful handoff. `quiescent` (XL-F) requires matching group, owner and proven empty membership. It returns false on absent proof and never initiates a launch or signal. `recover` (XL-C) inspects independent target-side launch evidence under the same intent. Return UNKNOWN and CLEANUP_PENDING for ambiguous identity or unproven group release. Never send a signal or launch a process from this callback.

```java
package io.github.izuloom.korda.execution.local;

import io.github.izuloom.korda.execution.CallContext;
import io.github.izuloom.korda.execution.ExecutionSpec;
import io.github.izuloom.korda.execution.Recovery;
import io.github.izuloom.korda.execution.ProcessView;
import io.github.izuloom.korda.workspace.RootPin;

public interface TrustedCommands {
    public LocalBinding authorize(ExecutionSpec spec, CallContext ctx, RootPin pin);
    public void record(String intentId, ProcessView observed, String bindingDigest);
    public boolean quiescent(String intentId, String processRef);
    public Recovery recover(String intentId);
}
```

## LocalBinding

XL-A/B. Require absolute target paths, a verified executable identity digest, the exact argv without executable prefix, a replacement environment and a matching pinned directory. Exclude ungranted host defaults. argv may be empty. Reject NUL, duplicate environment aliases, managed directory overrides and platform-inexpressible tokens before launch. Do not persist credentials, command line or native paths. The adapter is the only recipient and must discard the binding after use.

```java
package io.github.izuloom.korda.execution.local;

import java.nio.file.Path;
import java.util.List;
import java.util.Map;

public record LocalBinding(Path executable, Path cwd, List<String> argv,
                    Map<String,String> environment, String identityDigest) {}
```

## LocalExecution

`open` (XL-A/B/C) borrows all arguments. Build an ExecutionRuntime with one explicit LOCAL_TRUSTED backend, no provider lookup and no fallback. Perform no launch in the factory. Start recovery before accepting requests. Only trusted commands that pass the policy and pinned binding reach ProcessBuilder. Claim separate pipes, verify termination and wait for independent quiescence proof before eventual cleanup. Caller owns returned runtime and closes it using the execution-api lifecycle.

```java
package io.github.izuloom.korda.execution.local;

import io.github.izuloom.korda.execution.ExecutionRuntime;
import io.github.izuloom.korda.execution.HostServices;
import io.github.izuloom.korda.workspace.LocalWorkspaceResolver;

public final class LocalExecution {
    private LocalExecution() { throw new UnsupportedOperationException(); }
    public static ExecutionRuntime open(HostServices host, LocalWorkspaceResolver resolver,
                                         TrustedCommands commands) { throw new UnsupportedOperationException(); }
}
```
