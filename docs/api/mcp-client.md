# mcp-client public Java declarations

MCP-01 · H1 revision 1. One Java unit per public type. Bodies mark the declaration probe only. The prose fixes Javadoc, ownership and test obligations. Public records have canonical constructors, component accessors and component equality and hash. Snapshot lists, sets and maps, including their elements, and expose immutable collections. Diagnostic text is limited to type names and safe codes. Require non-null references, elements and completion values except the null success value of Void. Omissions use Optional.empty(). Null is a synchronous NullPointerException. Invalid shape or range is an IllegalArgumentException before I/O. Use the MCP-01 case-sensitive identifiers and strict UTF-8 byte limits. Record instants denote exclusive UTC deadlines or expiries. Concurrent operations use monotonic remaining time. No callback thread blocks. Injected services and executors remain host-owned. The first drain seals admission and creates a shared stage. Subsequent drain calls observe that stage. close initiates one nonblocking drain with a five-second ceiling. Require a successful drain stage for cleanup proof, with McpFailure UNAVAILABLE on missing proof. JVM and Native Image must agree for every applicable case.

Configure no default server, profile, provider, identity or credential. The exact SDK and selected JSON closure are private. Complete discovery and read stages exceptionally with McpFailure AUTH, DEADLINE, CLOSED, UNAVAILABLE, BAD_CURSOR, PROTOCOL, LIMIT or a specific validation code. Preserve operational tool outcomes, including uncertain effects. Case IDs ML01–ML06, MX01–MX05 and the cross-consumer HM-T02 apply.

## Transport

ML01, ML04. Closed set of caller-selected endpoint alternatives. No automatic fallback between them. A new permitted subtype requires API compatibility review.

```java
package io.github.izuloom.korda.mcp.client;

public sealed interface Transport permits HttpTarget, ChildTarget {}
```

## HttpTarget

ML01, ML03. Require an approved absolute HTTPS origin and path with host, no fragment, userinfo or credential query. The credential reference is an opaque local lookup key. The host verifies destinations after resolution. Disable redirects, ambient credentials, replay and automatic authorization retries.

```java
package io.github.izuloom.korda.mcp.client;

import java.net.URI;

public record HttpTarget(URI endpoint, String credentialRef) implements Transport {}
```

## ChildTarget

ML04. Opaque preapproved descriptor ID, no path or command string. Only the injected supervisor resolves the approved executable, arguments, limits and isolation. No supervisor means refusal before launch.

```java
package io.github.izuloom.korda.mcp.client;

public record ChildTarget(String approvedSpecId) implements Transport {}
```

## ServerSpec

ML01–ML04. Pin the exact authenticated partition. Require positive timeout ≤120 seconds, including setup and all rounds. Use the earliest of this limit, identity expiry and a narrower supplied deadline. Connection establishment has a separate five-second ceiling. Twenty seconds is a sample, never an injected value.

```java
package io.github.izuloom.korda.mcp.client;

import io.github.izuloom.korda.mcp.Identity;
import io.github.izuloom.korda.mcp.Profile;
import java.time.Duration;

public record ServerSpec(String origin, Profile profile, Transport transport,
                         Identity identity, Duration timeout) {}
```

## Capabilities

ML01, ML05. Snapshot the negotiated profile and supported exact wire method names in an immutable set. Unknown optional methods do not grant access. Unrecognized required capabilities fail setup. An empty set allows no feature calls.

```java
package io.github.izuloom.korda.mcp.client;

import io.github.izuloom.korda.mcp.Profile;
import java.util.Set;

public record Capabilities(Profile profile, Set<String> methods) {}
```

## CredentialSource

ML03, MS04. Resolve an opaque short-lived bearer value without the header prefix, for the authenticated identity and exact resource URI. Reject empty, control-containing, expired or unbound tokens as AUTH. Do not persist or log it. A fresh invocation can request fresh credentials. Never replay a mutating request on a new token.

```java
package io.github.izuloom.korda.mcp.client;

import io.github.izuloom.korda.mcp.Identity;
import java.net.URI;
import java.util.concurrent.CompletionStage;

public interface CredentialSource {
    public CompletionStage<String> bearer(Identity identity, URI resource, String credentialRef);
}
```

## McpProcessSupervisor

ML04. Verify the live grant, executable digest, environment, workspace and all required enforcement before starting exactly one owned child. Drain stderr separately with 8192 retained sanitized bytes. On failure stop and reap any partially launched child before exceptional completion. Deadline includes authorization. Never silently substitute a less restrictive process.

```java
package io.github.izuloom.korda.mcp.client;

import io.github.izuloom.korda.mcp.Identity;
import java.time.Instant;
import java.util.concurrent.CompletionStage;

public interface McpProcessSupervisor {
    public CompletionStage<Child> start(Identity identity, String approvedSpecId, Instant deadline);
}
```

## Child

ML04. stdout and stdin expose the same exclusively borrowed binary streams to one reader and one ordered writer. Separate stderr never appears on either. exit shares the actual process exit code, exceptional on unavailable evidence. stop is idempotent, closes input and returns true only when the complete owned process tree is confirmed stopped by the deadline. False requires degraded health. close requests stop with five seconds, allowing at most two seconds for EOF and remaining time for forced cleanup. Repeated closure is harmless. No raw stream is reusable across generations.

```java
package io.github.izuloom.korda.mcp.client;

import java.io.InputStream;
import java.io.OutputStream;
import java.time.Instant;
import java.util.concurrent.CompletionStage;

public interface Child extends AutoCloseable {
    public InputStream stdout();
    public OutputStream stdin();
    public CompletionStage<Integer> exit();
    public CompletionStage<Boolean> stop(Instant deadline);
    public void close();
}
```

## McpClientFactory

ML01–ML05. The constructor binds collaborators without I/O. An absent supervisor disables child transport. connect validates the allowlist, opens the chosen transport once, negotiates the exact profile, verifies identity and discovers capabilities before yielding a fresh caller-owned READY peer. Concurrent connects have distinct security partitions and revision tokens. Release all owned resources before reporting a setup failure.

```java
package io.github.izuloom.korda.mcp.client;

import io.github.izuloom.korda.mcp.ToolPolicy;
import java.time.Clock;
import java.util.Optional;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;

public final class McpClientFactory {
    public McpClientFactory(CredentialSource credentials, Optional<McpProcessSupervisor> processes,
                            ToolPolicy policy, Executor executor, Clock clock) { throw new UnsupportedOperationException(); }
    public CompletionStage<McpPeer> connect(ServerSpec server) { throw new UnsupportedOperationException(); }
}
```

## McpPeer

ML01–ML06, HM-T02. This is the thread-safe authenticated session owner. Its public methods obey the member table below. The host must not share it across identities.

```java
package io.github.izuloom.korda.mcp.client;

import io.github.izuloom.korda.mcp.Block;
import io.github.izuloom.korda.mcp.Page;
import io.github.izuloom.korda.mcp.ToolCall;
import io.github.izuloom.korda.mcp.ToolDef;
import io.github.izuloom.korda.mcp.ToolRequest;
import java.net.URI;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.CompletionStage;

public interface McpPeer extends AutoCloseable {
    public Capabilities capabilities();
    public String directoryRevision();
    public CompletionStage<Page<ToolDef>> listTools(Optional<String> cursor);
    public CompletionStage<Page<URI>> listResources(Optional<String> cursor);
    public CompletionStage<List<Block>> readResource(URI uri);
    public CompletionStage<Page<String>> listPrompts(Optional<String> cursor);
    public CompletionStage<List<Block>> getPrompt(String name, Map<String,String> arguments);
    public ToolCall call(ToolRequest request);
    public ToolCall call(ToolRequest request, String expectedDirectoryRevision);
    public CompletionStage<Void> drain(Instant deadline);
    public void close();
}
```

### McpPeer member obligations

| Member | Observable contract | Cases |
| --- | --- | --- |
| capabilities | Return the immutable verified capability snapshot without I/O, legal after close for diagnostics. | ML01 |
| directoryRevision | Atomically read the opaque 192-bit random unpadded base64url token. Rotate on replacement, invalidate, authority or observed listing change, drain and close. No reuse. A normal continuation page alone does not rotate it. | ML06 |
| listTools, listResources, listPrompts | Empty cursor starts, a present cursor continues the matching operation and authenticated snapshot only. At most 64 pages and 4096 entries. No automatic additional results. Fail loops, crossed epochs, invalidated pages and stale cursors with BAD_CURSOR. Compare revisions before and after each page and before committing a full listing. Without reliable invalidation perform a second bounded uncached comparison of the complete listing before committing and before dispatch. | ML01, ML03, ML05, ML06 |
| readResource | Require an explicitly visible, allowed URI, recheck read policy and return validated textual content blocks. Do not follow URLs. | ML05 |
| getPrompt | Snapshot exact named arguments, reauthorize and require the declared argument set. Return ordered text blocks carrying the validated role and text representation. No automated input round. | ML05 |
| call with one argument | Snapshot the current directory token and delegate once to the guarded overload. No hidden retries or effect from cancellation of an observer. | ML02, ML03 |
| call with two arguments | Check key, schema, authority, capabilities, deadline and expected revision. After asynchronous work, serialize the last revision comparison and admission with invalidation. Discard invalidated unsent work. A stale token, closed peer or 17th concurrent call resolves REFUSED without a write. Return an independent ToolCall. A response lost after a possible write yields UNKNOWN. | ML02, ML03, ML06 |
| drain, close | Stop new work. Allow current work to settle until the deadline, then request stops, classify ambiguity, release peer-owned streams, timers and subscriptions. Close externally supplied resources only where ownership explicitly transferred. | ML02, ML04, MX03 |
