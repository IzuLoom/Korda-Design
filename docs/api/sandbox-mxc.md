# sandbox-mxc public Java declarations

Candidate API revision 2. Java 25, compiled with JDK 27. Each Java fence is one source unit for an isolated declaration check. Throwing bodies only make signatures compilable. They describe no runtime path. Implement only the public surface specified here and the corresponding behavior in the design contract.

This catalog specifies the sandbox-mxc adapter section of the Sandbox contract. Compile against the public workspace and sandbox artifacts. Only internal implementation code uses the published mxc artifact. No native handle, MXC client, process pointer or Dev type crosses this API. Apply exactly the sandbox admission, state, clock and failure semantics. Require non-null fields, arguments and collection elements. Throw NullPointerException for null and IllegalArgumentException for invalid shapes. Copy inputs defensively. Never supply default host controls, authority, environment or launcher.

For each type, the text immediately below its heading is the Javadoc obligation and maps the named members and compiler-generated record or enum members to the indicated acceptance scenarios. A public record declares its public canonical constructor with exactly the component list, a public zero-argument accessor of the declared type for each component, and value equality, hash and string rendering. Compare binary components by contents. Render records as the simple type name plus `[redacted]`. Use normal enum `values()` and `valueOf(String)`. Persist exact names, never ordinals. No additional overloads, setters, builders or checked exceptions. Utility constructors are private.

## LaunchRegistry

`bind` (SM-A/B/E) is a synchronous trusted host callback during the mutation fence. Require a READY reservation, confirmed ownership, no prior intent and an exact group. SM-I verifies these constraints. Match immutable command identity, ordered tokens, optional script and parser version against the catalog. Resolve only approved local paths from the supplied pin. Return a fresh verified binding. Throw SandboxException with ARGUMENTS_UNREPRESENTABLE on unproved argument semantics or POLICY_REJECTED on unauthorized paths, script, environment or tool. Never retain the borrowed pin, mutable credentials or any raw command in diagnostics.

```java
package io.github.izuloom.korda.sandbox.mxc;

import io.github.izuloom.korda.sandbox.Launch;
import io.github.izuloom.korda.sandbox.LeaseEntry;
import io.github.izuloom.korda.sandbox.SandboxSpec;
import io.github.izuloom.korda.workspace.RootPin;

public interface LaunchRegistry {
    public LaunchBinding bind(LeaseEntry reservation, SandboxSpec spec, Launch launch, RootPin pin);
}
```

## LaunchBinding

SM-B/E. Require one nonempty NUL-free command line approved for this backend, absolute cwd, duplicate-free absolute paths validated while pinned, a replacement environment and a 64-character lowercase SHA-256 proof. No path can be assigned conflicting direct grants. A narrower denial always prevails. Refuse any backend unable to enforce the exact overlap. Resolve sealed secret references only during binding. Treat command, paths and environment as sensitive process-local values and discard after dispatch. Accessors expose immutable snapshots only to the trusted adapter.

```java
package io.github.izuloom.korda.sandbox.mxc;

import java.nio.file.Path;
import java.util.List;
import java.util.Map;

public record LaunchBinding(String commandLine, Path cwd, List<Path> readOnly,
                     List<Path> writable, List<Path> denied,
                     Map<String,String> environment, String proofDigest) {}
```

## MxcSandboxes

`open` (SM-A–E) returns a thread-safe SandboxProvider bound to one authenticated workspace authority. Create runtime clients on the borrowed worker only. Borrow all factory arguments. Never close injected resources. Apply the platform mapping and error table in the Sandbox adapter contract. Require a fresh proof for each execution, set ONE_SHOT and use three distinct pipes. Reject REUSABLE before user launch. On close, await all owned operations and native release reports. Preserve any unproven group through the durable journal.

```java
package io.github.izuloom.korda.sandbox.mxc;

import io.github.izuloom.korda.sandbox.HostControls;
import io.github.izuloom.korda.sandbox.LeaseJournal;
import io.github.izuloom.korda.sandbox.SandboxProvider;
import io.github.izuloom.korda.workspace.CallContext;
import io.github.izuloom.korda.workspace.LocalWorkspaceResolver;
import java.time.Clock;
import java.util.concurrent.Executor;
import java.util.function.LongSupplier;

public final class MxcSandboxes {
    private MxcSandboxes() { throw new UnsupportedOperationException(); }
    public static SandboxProvider open(LocalWorkspaceResolver resolver, CallContext authority,
                                       LeaseJournal journal, HostControls controls, LaunchRegistry registry,
                                       Clock utc, LongSupplier tickerNanos, Executor io) { throw new UnsupportedOperationException(); }
}
```
