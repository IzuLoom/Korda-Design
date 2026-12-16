# mcp-server public Java declarations

MCP-01 · H1 revision 1. One Java unit per public type. Bodies mark the declaration probe only. The prose fixes Javadoc, ownership and test obligations. Public records have canonical constructors, component accessors and component equality and hash. Snapshot lists, sets and maps, including their elements, and expose immutable collections. Diagnostic text is limited to type names and safe codes. Require non-null references, elements and completion values except the null success value of Void. Omissions use Optional.empty(). Null is a synchronous NullPointerException. Invalid shape or range is an IllegalArgumentException before I/O. Use the MCP-01 case-sensitive identifiers and strict UTF-8 byte limits. Record instants denote exclusive UTC deadlines or expiries. Concurrent operations use monotonic remaining time. No callback thread blocks. Injected services and executors remain host-owned. The first drain seals admission and creates a shared stage. Subsequent drain calls observe that stage. close initiates one nonblocking drain with a five-second ceiling. Require a successful drain stage for cleanup proof, with McpFailure UNAVAILABLE on missing proof. JVM and Native Image must agree for every applicable case.

No listener or server starts implicitly. Each builder has one endpoint lifetime. No client, device, execution or Spring dependency. The optional HTTP entry point alone links provided Jakarta Servlet API 6.1.0. The plain Java stdio consumer must load and run without Servlet classes. Apply MS01–MS06 and MX01–MX05 to each supported profile. Handler and provider failures are sanitized through MCP-01 wire rules. Duplicate names and invalid definitions fail before exposure. Closed registration owners reject new registration with McpFailure CLOSED.

## ResourceDef

MS01, MS04, ML05. Require a registered absolute korda URI without fragment or userinfo, an MCP name and exact text/plain media type. No path resolution, redirect or automatic fetch. The URI uniquely identifies a registration in its endpoint.

```java
package io.github.izuloom.korda.mcp.server;

import java.net.URI;

public record ResourceDef(URI uri, String name, String mediaType) {}
```

## PromptDef

MS01, ML05. Use a unique MCP name and up to 2048 UTF-8 bytes of description. Require at most 16 distinct MCP argument names. The empty set is legal. Calls must match the declared set exactly. Descriptive text grants no permission.

```java
package io.github.izuloom.korda.mcp.server;

import java.util.Set;

public record PromptDef(String name, String description, Set<String> requiredArguments) {}
```

## Message

ML05, MS03. Role equals user or assistant in lowercase. Text is untrusted UTF-8 plain text up to 65536 bytes before wire escaping and subject to the total response cap. No special instructions or executable metadata.

```java
package io.github.izuloom.korda.mcp.server;

public record Message(String role, String text) {}
```

## ResourceReader

MS01, ML05. Read only the explicitly registered URI for a freshly authorized identity. Return one bounded text value. Check authority again before disclosure. Denied or unresolvable targets disclose neither a value nor existence. Reads may overlap and must not depend on thread-local state.

```java
package io.github.izuloom.korda.mcp.server;

import io.github.izuloom.korda.mcp.Identity;
import java.net.URI;
import java.util.concurrent.CompletionStage;

public interface ResourceReader {
    public CompletionStage<String> read(Identity identity, URI uri);
}
```

## PromptProvider

MS01, ML05. Produce an immutable ordered message list using a current identity and a frozen map containing the exact named arguments. Bound each argument to 1024 UTF-8 bytes, at most 64 returned messages and 256 KiB aggregate serialized response. No automatic tool action, navigation or credential lookup. Refuse stale scope before release.

```java
package io.github.izuloom.korda.mcp.server;

import io.github.izuloom.korda.mcp.Identity;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletionStage;

public interface PromptProvider {
    public CompletionStage<List<Message>> get(Identity identity, Map<String,String> arguments);
}
```

## Registration

MS02, MS05. unregister atomically removes only the captured entry token. Return true to exactly one successful remover and false thereafter. close calls the same removal and ignores its boolean. Invalidate directory cursors immediately. Existing leases finish with fresh disclosure checks. A stale registration cannot remove a replacement.

```java
package io.github.izuloom.korda.mcp.server;

public interface Registration extends AutoCloseable {
    public boolean unregister();
    public void close();
}
```

## RunningServer

MS02, MS05, MX03. directory returns the same read-only identity-filtered directory for the lifetime of the endpoint. Reject use after closure as CLOSED. drain stops admission, releases subscriptions and transports, then completes only after owned resources have settled or failed visibly by the deadline. Mark unverified work uncertain. close schedules drain. The host retains its Servlet container, handlers, providers and executors.

```java
package io.github.izuloom.korda.mcp.server;

import io.github.izuloom.korda.mcp.ToolDirectory;
import java.time.Instant;
import java.util.concurrent.CompletionStage;

public interface RunningServer extends AutoCloseable {
    public ToolDirectory directory();
    public CompletionStage<Void> drain(Instant deadline);
    public void close();
}
```

## McpServerBuilder

MS01–MS06. The constructor requires a policy, bounded worker executor and UTC clock. It creates an empty copy-on-write catalog without I/O. Tool, resource and prompt registration and removal serialize immutable snapshot publication. See the method table for each operation. Never publish a method by scanning the classpath.

```java
package io.github.izuloom.korda.mcp.server;

import io.github.izuloom.korda.mcp.Identity;
import io.github.izuloom.korda.mcp.Profile;
import io.github.izuloom.korda.mcp.ToolDef;
import io.github.izuloom.korda.mcp.ToolHandler;
import io.github.izuloom.korda.mcp.ToolPolicy;
import java.io.InputStream;
import java.io.OutputStream;
import java.time.Clock;
import java.util.concurrent.Executor;

public final class McpServerBuilder {
    public McpServerBuilder(ToolPolicy policy, Executor executor, Clock clock) { throw new UnsupportedOperationException(); }
    public Registration tool(ToolDef definition, ToolHandler handler) { throw new UnsupportedOperationException(); }
    public Registration resource(ResourceDef definition, ResourceReader reader) { throw new UnsupportedOperationException(); }
    public Registration prompt(PromptDef definition, PromptProvider provider) { throw new UnsupportedOperationException(); }
    public RunningServer serve(Profile profile, Identity identity, InputStream in, OutputStream out) { throw new UnsupportedOperationException(); }
}
```

## ServletMount

MS01, MS04, MS05, MX03. Private constructor prevents instances. mount consumes an unused builder and registers one exact absolute path without wildcards, query or fragment before Servlet initialization. Enable async dispatch. No default path. Host checks TLS, Host, Origin, audience and request size before parsing. Resolve each request's authenticated identity separately, reject null or failure. Reject legacy identity/session mismatches. A duplicate route, already-used builder or started context throws IllegalStateException. Failure exposes no accepting endpoint. No ownership of the container or application request objects.

```java
package io.github.izuloom.korda.mcp.server;

import io.github.izuloom.korda.mcp.Identity;
import io.github.izuloom.korda.mcp.Profile;
import jakarta.servlet.ServletContext;
import jakarta.servlet.http.HttpServletRequest;
import java.util.function.Function;

public final class ServletMount {
    private ServletMount() { throw new UnsupportedOperationException(); }
    public static RunningServer mount(McpServerBuilder builder, Profile profile, String path,
        ServletContext context,
        Function<HttpServletRequest,Identity> authenticatedIdentity) { throw new UnsupportedOperationException(); }
}
```

## McpGateway

MS01, MS03, MS05, MX04. Bind one borrowed builder without I/O. expose registers exactly one validated alias in that builder. Alias obeys tool-name syntax and replaces only the discovery name. Bind origin and version to the immutable upstream definition. Reject collisions before mutation. On invoke resolve the alias in the visible revision, authorize and preserve the operation key and IDs, restore the stored upstream key, call the injected route once and validate response before disclosure. Return its registration. No automatic aggregation or transitive trust.

```java
package io.github.izuloom.korda.mcp.server;

import io.github.izuloom.korda.mcp.ToolDef;
import io.github.izuloom.korda.mcp.ToolHandler;

public final class McpGateway {
    public McpGateway(McpServerBuilder builder) { throw new UnsupportedOperationException(); }
    public Registration expose(String alias, ToolDef upstream, ToolHandler route) { throw new UnsupportedOperationException(); }
}
```

### McpServerBuilder member obligations

| Member | Input, side effect and failure | Cases |
| --- | --- | --- |
| tool | Validate schemas and name, reject malformed schemas as BAD_SCHEMA, reserve unique name and bind a handler. Every request repeats validation and exact-argument authorization before dispatch. Policy must deny on callback failure. | MS01, MS03, MS06 |
| resource | Reserve the explicit URI and reader. Filter by the synthetic resource key before advertising. Require read authorization and never expose a URI to a different partition. | MS01, MS04, ML05 |
| prompt | Reserve the exact prompt name and provider. Apply visibility and scope before listing or returning messages. Reject missing and extra arguments. | MS01, MS04, ML05 |
| All registrations | Atomically return one lease-like Registration on success. A duplicate key throws IllegalArgumentException and preserves the previous binding. A registration too large for a page or over the legacy single-page limit fails with LIMIT. Reject legacy resource and prompt registration without partition isolation. Every revision change invalidates prior cursors. | MS01, MS02, MS05 |
| serve | Consume one unused builder and the exclusively transferred streams. Open one authenticated stdio endpoint with the exact supplied profile. On reuse throw IllegalStateException. On setup failure close both streams and throw McpFailure UNAVAILABLE. Leave no partial server. Use a single ordered protocol writer, never diagnostic stdout. | MS03, MS05, MS06 |

For all handlers limit active invocations to 32 per server, 8 per principal and 4 per alias. Reject admission when any bound is met. No waiting queue. Reserve delivery capacity for errors and cancellation. Limit the cursor registry to 1024 entries per endpoint, each expiring by 60 seconds or earlier identity expiry. Restrict legacy stateful HTTP to 128 authorized sessions and five minutes of inactivity. These are library ceilings. Host policy may narrow access without widening the public contract.
