# MCP protocol, directory and gateway

**MCP-01 · revision 1 · documented candidate**. This contract governs three independent Java libraries. The protocol is usable in a plain command-line process. No UI, Spring AI, ADK, device runtime, native sandbox, database, browser, hosted service or account system is required. One target is a small server with a single echo tool. Another is a host composing explicitly granted external tools. A public tool name is never authority.

## Evidence and baseline

On 2026-12-16 the Linux x86_64 research host fetched the Central [core](https://repo.maven.apache.org/maven2/io/modelcontextprotocol/sdk/mcp-core/2.2.1/), [bundle](https://repo.maven.apache.org/maven2/io/modelcontextprotocol/sdk/mcp/2.2.1/mcp-2.2.1.pom) and [JSON](https://repo.maven.apache.org/maven2/io/modelcontextprotocol/sdk/mcp-json-jackson3/2.2.1/mcp-json-jackson3-2.2.1.pom) inputs. **source_audited** at [SDK commit](https://github.com/modelcontextprotocol/java-sdk/tree/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol) and the published source JAR. Reproduce with `curl -fsSLO https://repo.maven.apache.org/maven2/io/modelcontextprotocol/sdk/mcp-core/2.2.1/mcp-core-2.2.1-sources.jar` and `sha256sum mcp-core-2.2.1-sources.jar`. Source digest `e576ca516f9f59feedd8bb6dc8c994e5248a4980c6959f3511103415009cd38a`, binary digest `57c2a2e55c570e79e2c38d4547bd2e6c82d8b3e9d9cc8b21849d48ed42ceeadd`. MIT SDK. Recheck notices for each actual runtime dependency.

| Observation | Product consequence |
| --- | --- |
| [Request metadata](https://github.com/modelcontextprotocol/java-sdk/blob/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol/modern/client/RequestMeta.java) protects its protocol namespace. [Modern client](https://github.com/modelcontextprotocol/java-sdk/blob/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol/modern/client/McpAsyncClient.java) can retain discovery and complete listings. | Use SDK metadata and single-page operations. One SDK client per security partition. Never depend on the kept listing to authorize a call. |
| [ToolsFeature](https://github.com/modelcontextprotocol/java-sdk/blob/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol/modern/server/feature/ToolsFeature.java) validates mirrored headers, input and output. [Legacy filters](https://github.com/modelcontextprotocol/java-sdk/blob/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol/server/McpServer.java) constrain listings. | Filter before pagination. Reauthorize all invocations and redact validation failures. Keep the 2.2.1 listing concurrency regression in the suite. |
| [Modern stdio](https://github.com/modelcontextprotocol/java-sdk/blob/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol/modern/client/transport/StdioMcpClientTransport.java) accepts streams. [Legacy stdio client](https://github.com/modelcontextprotocol/java-sdk/blob/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol/client/transport/StdioClientTransport.java) accepts process parameters. | Bind only supervised streams. Legacy client needs a transport adapter for supervised input/output. Never launch a second child behind the supervisor. |

`io.modelcontextprotocol.sdk:mcp:2.2.1` resolves `mcp-core` plus `mcp-json-jackson3`. The SDK POMs request Jackson databind 3.1.9, annotations 2.21, Reactor 3.9.0, NetworkNT 3.0.8, SLF4J 2.0.20 and provided Jakarta Servlet 6.1.0. These are source facts. Actual resolving, interoperation, Java/Kotlin compilation and Native Image are **not_run** until product candidates exist. Lock the SDK family to 2.2.1 and test the resolved graph. Use one JSON provider per process. Never import a second MCP BOM through an AI library or replace a locked SDK transitively. Reject unresolved graph conflicts at startup or run the gateway independently.

### Exact Jackson resolution

[NetworkNT 3.0.8](https://repo.maven.apache.org/maven2/com/networknt/json-schema-validator/3.0.8/json-schema-validator-3.0.8.pom) requests both databind and YAML 3.2.1. The [Jackson 3.2.1 BOM](https://repo.maven.apache.org/maven2/tools/jackson/jackson-bom/3.2.1/jackson-bom-3.2.1.pom) sets core to 3.2.1 and annotations to 2.22. Central POM SHA-256 respectively `49771cfe401dba1c7348aad0db5a7c827a736227211f066a1a46f8fa983f1930` and `65e3edbe23705040cf52ae9c5d9f16bfe680f59781b7ed1d4e2c1f3a52e1ab8f`. Check the actual files with `sha256sum`. The table distinguishes requests from the one approved selection for the standalone MCP process, including harness-mcp and the two bridges.

| Coordinate | Upstream request | Mandatory selection | Selected POM SHA-256 checked on Central |
| --- | --- | --- | --- |
| `tools.jackson.core:jackson-core` | Via databind | 3.2.1 | `f927d4f4d318643eb8fc201636d6abda994fc1225f55d9dac17b7273adf789aa` |
| `tools.jackson.core:jackson-databind` | SDK 3.1.9, NetworkNT 3.2.1 | 3.2.1 | `b50ec5330e84fb64ba53bc260b65b0e0bf26bc0f06a2daa33c6f778d40f7f9ae` |
| `tools.jackson.dataformat:jackson-dataformat-yaml` | NetworkNT 3.2.1 | 3.2.1 | `5d1b5ed385a40708e47ebf9c8e631c13f1f42b72293f775edd2a0e31dc8aa3d8` |
| `com.fasterxml.jackson.core:jackson-annotations` | SDK 2.21, BOM 2.22 | 2.22 | `38c3ba52a0eade3e3eacc5b13499d56e1038ccbad8ec4bb79426dc21432b46d0` |

Publish these four exact implementation dependencies on each of the three MCP artifacts so Maven nearest-definition and Gradle resolution converge, including the SDK's shorter annotations path. The dedicated parity gate below is required before accepting this reviewed upgrade. Expose no Jackson type in Korda interfaces. The BOM supplies evidence only. No enforced consumer platform or repository-wide force. Keep YAML inaccessible to the public parser, reject any unreviewed additional Jackson module and isolate other hosts if their graph differs.

## mcp-core

Package `io.github.izuloom.korda.mcp`. Central dependencies for the internal codec and offline validators are the four selected Jackson coordinates above plus `com.networknt:json-schema-validator:3.0.8`. No protocol transport dependency. All three libraries use public declarations below. Type lists in declarations are package imports from the JDK and the stated public dependency only. Each top-level type occupies its own file. Records expose the canonical constructor and components. Interfaces shown with compact member signatures imply public methods. Every method and constructor must document the contract, relevant rejection, ownership and timing at its declaration.

```java
public enum Profile { MODERN_20260728, LEGACY_20251125 }
public enum Outcome { SUCCESS, TOOL_ERROR, REFUSED, CANCELLED, UNKNOWN }
public enum CancelStatus { REQUESTED, UNSUPPORTED, ALREADY_TERMINAL, UNKNOWN }
public enum Decision { ALLOW, DENY, APPROVAL_REQUIRED }
public record Identity(String domain, String subjectRef, Set<String> scopes,
                       long policyEpoch, Instant expiresAt) {}
public record ToolKey(String origin, String name, String version) {}
public record ToolDef(ToolKey key, String description, String inputSchemaJson,
                      Optional<String> outputSchemaJson, boolean readOnlyHint) {}
public record ToolRequest(ToolKey key, String argumentsJson, String toolCallId,
                          String idempotencyKey, Instant deadline) {}
public record Invocation(Identity identity, String requestRef, String traceId,
                         ToolRequest request) {}
public record Page<T>(List<T> items, Optional<String> next) {}
public record Block(String type, String json) {}
public record ToolResult(Outcome outcome, List<Block> content,
                         Optional<String> structuredJson, Optional<String> receiptId) {}
public record Progress(long sequence, double value, Optional<Double> total,
                       Optional<String> message) {}
public interface ToolCall {
    CompletionStage<ToolResult> result();
    Flow.Publisher<Progress> progress();
    CompletionStage<CancelStatus> cancel();
}
public interface ToolHandler { ToolCall invoke(Invocation invocation); }
public interface ToolPolicy {
    boolean visible(Identity identity, ToolKey key);
    CompletionStage<Decision> authorize(Invocation invocation);
}
public interface ToolDirectory {
    Page<ToolDef> listFor(Identity identity, Optional<String> cursor);
    Optional<ToolDef> resolve(Identity identity, ToolKey key);
}
public final class McpFailure extends RuntimeException {
    public McpFailure(String code, String traceId);
    public String code();
    public String traceId();
}
public final class McpValidation {
    public static void definition(ToolDef def);
    public static void arguments(ToolDef def, ToolRequest request);
    public static void result(ToolDef def, ToolResult result);
}
```

* Values are non-null, deeply immutable, defensively copied on input. Scope and name comparisons use exact case. No trimming, lowercasing or locale conversion. IDs are ASCII `[A-Za-z0-9_-]{1,128}` except names `[A-Za-z0-9_.-]{1,128}` and scopes `[A-Za-z0-9:._/-]{1,128}`, maximum 64 scopes. Epoch is nonnegative. `requestRef` is a generated opaque local reference, including when an external ID has another type. Blank versions are prohibited. For unversioned remote definitions use lowercase SHA-256 of the exact UTF-8 schema pair with unsigned 32-bit big-endian length prefixes, missing output length zero. A byte change invalidates old mappings. Never resolve by name alone.
* `McpValidation` is non-instantiable. Reject null synchronously with `NullPointerException` and malformed value construction with `IllegalArgumentException`. Validation methods throw `McpFailure` carrying `BAD_SCHEMA`, `BAD_INPUT`, `BAD_OUTPUT` or `VERSION`, trace `local` before dispatch. Failures never carry arguments, raw responses or tokens. Any omitted optional field uses `Optional.empty()`. Drop unknown optional response metadata. Refuse unrecognized required capabilities and outcome values. Keep JDK signatures, enum meaning and binary compatibility across minor releases.
* Parse strict UTF-8 JSON once at the trust boundary, reject duplicate keys at every depth, nonfinite numbers, unpaired surrogates and trailing data. Depth ≤32, numeric tokens ≤64 characters, 4096 nodes, string fields ≤64 KiB. Request arguments must be an object of ≤64 KiB. A missing arguments field maps to `{}`. Reject explicit null at ingress. Validate against a local JSON Schema 2020-12 object, ≤32 KiB per schema. Use a bounded subset of types, properties, required, items, enum, const, minimum/maximum, min/maxLength, min/maxItems, additionalProperties and descriptions. Require closed objects on owned tools. Disable external resolution. Refuse unsupported schemas, references, regexes and `x-mcp-header` before advertisement or transport. Avoid implicit argument or header disclosure. Descriptions ≤2048 UTF-8 bytes. No remote schemas are loaded during image construction.
* Block is an opaque validated SDK content object re-encoded in JSON. Require a matching `type`. Initial allowlist is `text` and `resource_link`. Keep links inert, never dereference automatically. Limit combined result to 256 KiB and 64 blocks. A declared output schema requires structured object content on success. Untrusted hints, links, prompt text, tool responses and roots never change permissions or policy. Enforce limits before and after transforms.
* Start an invocation once. `result()` is a shared read-only stage. Application failure resolves normally as `TOOL_ERROR`. Policy, stale mapping, capacity and deadline refusal before dispatch resolve `REFUSED`. An acknowledged stop before effect resolves `CANCELLED`. An uncertain side effect resolves `UNKNOWN`. Fail a discovery, setup or pure read stage exceptionally with `McpFailure` code `AUTH`, `DEADLINE`, `CLOSED`, `UNAVAILABLE`, `BAD_CURSOR`, `PROTOCOL`, `LIMIT` or the validation code. Programming errors must not start I/O.
* One progress subscriber, demand enforced, latest value retained under pressure. Sequence starts at 1 and increases, observable gaps allowed. Values finite, nonnegative, increasing, bounded by a positive total when given. Message ≤256 bytes. Ignore invalid progress with a counter. Terminate independently of demand after terminal delivery, discarding an undemanded sample. Second subscriber or nonpositive demand receives the Flow error signal. Cancelling observation leaves the call active. `cancel()` requests a stop at most once. Later calls share the same acknowledgement until terminal, then return `ALREADY_TERMINAL`. A cancellation acknowledgement supplies no evidence of rollback.

## mcp-client

Package `io.github.izuloom.korda.mcp.client`. API dependency on the released Korda `mcp-core`. Implementation dependency on the official `mcp:2.2.1` bundle. Host provides outbound identity, egress policy and any process supervisor.

```java
public sealed interface Transport permits HttpTarget, ChildTarget {}
public record HttpTarget(URI endpoint, String credentialRef) implements Transport {}
public record ChildTarget(String approvedSpecId) implements Transport {}
public record ServerSpec(String origin, Profile profile, Transport transport,
                         Identity identity, Duration timeout) {}
public record Capabilities(Profile profile, Set<String> methods) {}
public interface CredentialSource {
    CompletionStage<String> bearer(Identity identity, URI resource, String credentialRef);
}
public interface McpProcessSupervisor {
    CompletionStage<Child> start(Identity identity, String approvedSpecId, Instant deadline);
}
public interface Child extends AutoCloseable {
    InputStream stdout();
    OutputStream stdin();
    CompletionStage<Integer> exit();
    CompletionStage<Boolean> stop(Instant deadline);
    void close();
}
public final class McpClientFactory {
    public McpClientFactory(CredentialSource credentials, Optional<McpProcessSupervisor> processes,
                            ToolPolicy policy, Executor executor, Clock clock);
    public CompletionStage<McpPeer> connect(ServerSpec server);
}
public interface McpPeer extends AutoCloseable {
    Capabilities capabilities();
    String directoryRevision();
    CompletionStage<Page<ToolDef>> listTools(Optional<String> cursor);
    CompletionStage<Page<URI>> listResources(Optional<String> cursor);
    CompletionStage<List<Block>> readResource(URI uri);
    CompletionStage<Page<String>> listPrompts(Optional<String> cursor);
    CompletionStage<List<Block>> getPrompt(String name, Map<String,String> arguments);
    ToolCall call(ToolRequest request);
    ToolCall call(ToolRequest request, String expectedDirectoryRevision);
    CompletionStage<Void> drain(Instant deadline);
    void close();
}
```

Factory is thread-safe. New peer for each `(origin,profile,domain,subject,scope set,epoch,credential reference)`. Validate profile and an allowlisted immutable endpoint or approved child before I/O. Timeout must be positive and ≤120 seconds. Sample sets 20 seconds. Bound connection establishment to min(5 seconds, remaining). Each operation uses the earliest of identity expiry, supplied deadline and configured timeout, enforced with a monotonic timer including credential lookup, every protocol round and queuing. Use a private semaphore with 16 concurrent calls per peer, no pending queue. Reject excess before any write. Run host calls on the injected executor, never block the SDK callback thread. Do not shut down injected services.

**Directory fencing.** `directoryRevision()` is a nonblocking snapshot of an opaque case-sensitive token generated from 192 fresh random bits in unpadded base64url. Never reuse it across peers, credential partitions, reconnections or successive observed catalog revisions. Create it at peer construction. Rotate atomically and invalidate all cursors and cached definitions on a tools-list invalidation, changed metadata or schema for a known key, detected addition/removal relative to a completed listing, credential or policy change, drain or close. Never derive this token from an external server alone. A normal additional page of the initial discovery does not rotate it. Capture the token before the first page and compare before and after each page and before committing the complete snapshot. A change discards all partial results and returns BAD_CURSOR. Serialize invalidation and admission using one peer-local revision fence, without holding it through remote I/O. The two-argument call rejects a stale expected token as REFUSED before dispatch. The one-argument form snapshots the current token at entry. Both revalidate the exact definition and authorization after asynchronous checks, then compare the original token and enqueue exactly once in the same critical section. Also invalidate any unsent entries on a later rotation. Changes after a possible write require reconciliation, never replay.

For peers lacking reliable invalidation, make a second bounded, uncached traversal before committing discovery and repeat the comparison before dispatch. Compare sorted keys, exact definitions and visible set, never transport cursor identity. Changing or non-repeatable pages invalidate the token. No remote atomic snapshot guarantee follows from a local token. If the trusted policy requires remote atomicity, insist on version-bound operations verified at the target or refuse that route. Harness consumers store this token with each binding and pass it to the two-argument call.

1. `NEW → OPENING → READY` after authenticated discovery and capability verification. Any setup failure closes owned resources before completing exceptionally. `READY → DRAINING → CLOSED` rejects new work, waits to the supplied deadline, requests cancellation and resolves outstanding ambiguous work as `UNKNOWN`. `close` starts a nonblocking idempotent drain with a five-second cap. Await `drain` for proof. Surface cleanup failure as `UNAVAILABLE` and mark supervisor health degraded.
2. Modern uses `modern.client.McpClient.async(transport)`, `discover()`, `tools().cursor(...).list()` and `tool(definition).arguments(...).callOnce()`. Single-shot input-required responses are refused, no automated input or sampling. Fetch resources via `resources()` and `resource(uri).readOnce()`, prompts via `prompts()` and `prompt(name).arguments(...).getOnce()`. Keep discovery and listing hints inside their partition. Implement local opaque cursors with a bounded table, never expose the remote cursor. Refuse looping cursors, >64 pages or >4096 entries. Require a fresh matching listing and policy allow before tool dispatch. Pure reads use a synthetic key (`resource_read` or `prompt_get`, version derived below), with URI/name and arguments validated against the host allowlist. For each list entry the synthetic key origin is the local configured origin, name is the synthetic operation and version is the lowercase SHA-256 of the exact UTF-8 URI or prompt name prefixed with ASCII v1 and a zero octet. Return UTF-8 text resource contents as text blocks. Wrap each textual prompt message as a text block containing JSON `{"role":"user","text":"..."}` or its assistant equivalent. Reject unsupported media.
3. Modern HTTPS uses `HttpClientMcpTransport` with request-scoped credentials, redirects disabled and max response 1 MiB. Use environment-independent host egress controls restricting resolved addresses, ports and origins, including after DNS refresh. No URL userinfo, token in query or forwarded caller headers. Use issuer-discovered short bearer credentials for the exact resource. Disable automatic authorization retries, redirect and POST replay. Refresh only for a new operation. Modern stdio uses `StdioMcpClientTransport.builder(child.stdout(), child.stdin()).start()`. Legacy uses `client.McpClient.async`, `initialize`, `listTools(cursor)`, `callTool` and `HttpClientStreamableHttpTransport` with explicit versions, no stream resumption and no automatic reconnect on a mutating call. For legacy supervised streams implement only the SDK `McpClientTransport` I/O adapter with the official JSON mapper and a single writer. The SDK retains protocol state. The modern HTTP transport has no public close method at this revision. Cancel outstanding subscriptions, drop partition references and bound live peers. For long-lived shared transport needs use a host-owned pooled HTTP adapter implementing official exchange semantics, with explicit close at host shutdown.
4. Supervisor resolves a trusted descriptor by ID. Require executable digest, absolute argv, permitted working directory, isolated environment and backend evidence for any required isolation. No shell command, fallback child, inherited credential set or free-form classpath. Always consume stderr separately, cap retained sanitized diagnostics at 8192 bytes, then count dropped bytes while continuing to drain. Reserve stdout exclusively for UTF-8 protocol lines. Reject malformed or over-1-MiB frames before handing them to an SDK that might skip a line. On EOF stop writes, classify unresolved calls, close stdin, wait at most two seconds, then stop the owned process tree and verify exit within three seconds. On restart allocate a new peer generation. Reconnect never resubmits effects.
5. Where no peer cancellation mechanism exists, end local observation on deadline and report `UNSUPPORTED` or `UNKNOWN` for the request to stop. Never report `CANCELLED` solely because a subscription disappeared. No mandatory extension for long-running calls. An application may register an independently authorized status tool. `receiptId` is populated only by a trusted mapping of an agreed structured field. An arbitrary remote string cannot authorize a follow-up.

## mcp-server

Package `io.github.izuloom.korda.mcp.server` with `api` dependency on published Korda `mcp-core` and internal official `mcp:2.2.1`. HTTP-only class `ServletMount` is the sole public class linking `jakarta.servlet:jakarta.servlet-api:6.1.0` (compile-only API, Maven provided). Plain stdio must load without Servlet classes. Never auto-start a network listener.

```java
public record ResourceDef(URI uri, String name, String mediaType) {}
public record PromptDef(String name, String description, Set<String> requiredArguments) {}
public record Message(String role, String text) {}
public interface ResourceReader {
    CompletionStage<String> read(Identity identity, URI uri);
}
public interface PromptProvider {
    CompletionStage<List<Message>> get(Identity identity, Map<String,String> arguments);
}
public interface Registration extends AutoCloseable {
    boolean unregister();
    void close();
}
public interface RunningServer extends AutoCloseable {
    ToolDirectory directory();
    CompletionStage<Void> drain(Instant deadline);
    void close();
}
public final class McpServerBuilder {
    public McpServerBuilder(ToolPolicy policy, Executor executor, Clock clock);
    public Registration tool(ToolDef definition, ToolHandler handler);
    public Registration resource(ResourceDef definition, ResourceReader reader);
    public Registration prompt(PromptDef definition, PromptProvider provider);
    public RunningServer serve(Profile profile, Identity identity, InputStream in, OutputStream out);
}
public final class ServletMount {
    public static RunningServer mount(McpServerBuilder builder, Profile profile, String path,
        jakarta.servlet.ServletContext context,
        Function<jakarta.servlet.http.HttpServletRequest,Identity> authenticatedIdentity);
}
public final class McpGateway {
    public McpGateway(McpServerBuilder builder);
    public Registration expose(String alias, ToolDef upstream, ToolHandler route);
}
```

`ServletMount` is non-instantiable. Mount once per builder, before Servlet context initialization, with exact path (default example `/mcp/2026` or `/mcp/2025`), async dispatch enabled. Register SDK `HttpServletMcpTransport` or `HttpServletStreamableServerTransportProvider` via host container, no Spring starter required. On setup failure fail startup and leave no accepting handler. Pass the trusted identity via transport context for each request. Reject inactive mode, absent policy, absent verifier or duplicate route. Require TLS, strict Host validation and an explicit allowed Origin list for browser-originated requests. Reject any unapproved present Origin before parsing. Host authenticates every HTTP operation, binds issuer, audience, scopes and expiration to the target resource, follows [MCP authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) with protected resource metadata, and rejects upstream bearer reuse. Return 401 and an appropriate discovery challenge for missing/invalid credentials, 403 for insufficient scopes. Default deny at every protected boundary. Session IDs confer no access. Require server-side binding to the original identity on each legacy request. Enforce ingress limits before SDK buffering.

* `serve` starts exactly one stdio endpoint per builder on the host executor with a fixed verified identity. The host grants exclusive use and transfers stream ownership until drain. For process-global streams the host must pass non-closing wrappers and supply a read-unblock mechanism on shutdown. Callbacks and registration are concurrent. Use one ordered writer, at most 32 active invocations per server, 8 per principal, 4 per alias, no waiting queue, plus reserved responses for cancellation and errors. Reject saturated work before entering handlers. Drain shares client semantics, closes closeable SDK transports and owned resources, leaves host executors, Servlet container and injected handlers untouched.
* Use a copy-on-write registry of immutable snapshots. Every register/unregister moves its revision. Reject duplicates atomically without replacement. Registration captures the actual entry token. `unregister()` returns true only for the successful removal, then false. `close()` unregisters once. Hold a lease on the selected entry per in-flight call. Removal prevents new calls immediately, independent of old cursors. Recheck revocation before accepting a result for disclosure. In the gateway map an alias to precisely one original key. After authorization rewrite only the alias to that stored key, preserve immutable request identifiers, invoke the injected handler and redact unauthorized output. Aggregation is explicit, no dependency on Korda's client. A host may supply a handler wrapping an authenticated peer.
* `ToolDirectory` uses authenticated identity plus endpoint, profile, visible scopes, policy epoch and registry revision. Sort authorized names by ASCII bytes. Page after filtering, up to 64 entries and 256 KiB serialized, whichever comes first. A definition too large for one page fails registration. Use 192-bit random opaque cursors in an LRU table of 1024 per endpoint, expire after 60 seconds or earlier identity expiration. Bind to the full partition, operation, next index and catalog version. Stale, crossed, malformed or evicted cursors return `BAD_CURSOR` without revealing existence. Never cache shared authenticated listings. Use private TTL zero. A callback failure denies access. The local configured origin for server synthetic keys is the fixed token server. External peers keep their own configured origin. Resource URI must be an explicitly registered absolute `korda:` URI without fragment or userinfo, media type `text/plain`, prompt roles `user` and `assistant` only. At most 16 named string arguments of 1024 bytes each, exact required keys. Use the same synthetic keys as client for resource and prompt authorization, checking visibility for each specific target before lists and at invocation.
* Modern uses `McpServer.builder()`, `ToolsFeature.ofAsync`, `McpAsyncToolRepository.list/find`, `ResourcesFeature`, `PromptsFeature` and request-bound transport context. Legacy uses `server.McpServer.async` with `addToolFilter` and authorization in handlers. The inspected legacy builder exposes tool listing filters only. Mount a separate legacy catalog per security partition with only its pre-authorized resources and prompts. For shared HTTP mounts without partition isolation refuse resource and prompt registration before startup. Drain and rebuild any affected partition on policy changes. Deliver exactly one bounded legacy listing or fail registration if a configured legacy catalog exceeds 64 entries or 256 KiB. Do not truncate. Offer no unverified change subscriptions. For dynamic changes synchronize SDK registration and visibility, deny stale direct calls, and rebuild a drained legacy endpoint if an atomic update cannot be represented.
* Every invoke validates the wire shape and selected version, resolves the alias in the visible snapshot, checks schema and current identity, authorizes the exact arguments and route, acquires capacity, checks revision and expiry again, dispatches once, validates output, audits, then releases the entry and capacity in all paths. Missing decisions deny access. Install a guarded ToolHandler decorator at registration for mandatory host audit or refuse the protected registration. `APPROVAL_REQUIRED` cannot self-approve. Receive a newly authorized request after host approval. External request IDs preserve string/integer distinction, including numeric zero, within the transport generation. Reject colliding in-flight IDs. Generate local request and call IDs from fresh random 128-bit values, using the same value as the default idempotency key only within one attempt. A stable retry across requests requires a separately validated application operation ID. JSON-RPC IDs alone give no durable deduplication guarantee.

## Wire and failure contract

Follow [modern transport](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http) and [legacy lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle). Distinct endpoint per profile, no automatic downgrade or shared SDK session. Modern has request-scoped metadata, no initialize. Example modern POST with `Content-Type: application/json`, `Accept: application/json, text/event-stream`, `Mcp-Method: tools/call`, `Mcp-Name: echo` and `MCP-Protocol-Version: 2026-07-28` follows. Use SDK serialization for all production traffic.

```json
{"jsonrpc":"2.0","id":"7","method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"echo","arguments":{"text":"ok"}}}
```

Require matching response id and `result.content[0]={"type":"text","text":"ok"}` with no true `isError`. Legacy first sends `initialize` with `protocolVersion="2025-11-25"`, empty capabilities and required clientInfo, verifies the exact result revision, then sends `notifications/initialized` before `tools/list`. Restrict the SDK transport's broader version list. Legacy stdio is one process per connection. Legacy stateful HTTP additionally binds the issued session ID to identity and expiry, rejects invalid sessions, terminates them on drain and refuses new sessions above 128 per endpoint. Cap inactivity at five minutes. Neither profile enables deprecated standalone SSE, roots-based authorization, sampling, automatic elicitation or the optional Tasks extension.

| Trigger | Required observation |
| --- | --- |
| Invalid JSON / envelope / unknown method / invalid parameters | SDK JSON-RPC errors -32700 / -32600 / -32601 / -32602 where a response is possible. Do not reply to notifications. Reject invalid ingress before dispatch. |
| Invisible or unknown tool | Same generic invalid-params error and zero handler calls. No disclosure via counts, cache, errors or log text. |
| Input fails a tool schema / tool returns a business failure | `isError=true` and sanitized repairable error, no unexpected exception content. A structured output contract violation becomes internal error -32603. |
| Approval needed, denied or exhausted capacity after resolution | Return a bounded tool error with stable code `APPROVAL_REQUIRED`, `REFUSED` or `BUSY`. Never classify an untrusted peer's error text as an authoritative decision. |
| Response lost after possible write, malformed success, or late cancel | `UNKNOWN` plus any independently checked receipt reference. Log a terminal uncertainty. Query separately under fresh authorization. Do not send a second invocation. |

Record trace, opaque request reference, profile, method class, catalog revision, policy epoch, latency, byte counts, outcome, cleanup and reason. Do not emit headers, arguments, raw metadata, credential references, user labels, cursor values or returned text. Keep metric labels bounded to profile, transport, operation class and outcome. Missing durable admission audit for a protected effect refuses dispatch. A post-effect audit failure is recorded as pending reconciliation.

## Qualification and evolution

A plain JVM consumer and a separately built GraalVM Native Image consumer MUST execute the same positive and negative cases for every advertised profile and platform. Include the HTTP servlet in an isolated embedded container consumer as well as no-Servlet stdio. Register JSON mapper/validator providers, records, conditional resources, trust material loading and SDK-specific reflection precisely. The inspected SDK core JAR had no bundled `META-INF/native-image` entries. Avoid image-build secrets and eager HTTP clients. Unsupported combinations remain blocked without a JVM fallback passing the native gate. Version any change to the allowed schema subset, alias resolution, visibility, deadlines or error semantics. Run old-consumer fixtures on upgrades and invalidate cached cursors on a policy/schema change. Required case families are MC01–MC04, ML01–ML06, MS01–MS06 and MX01–MX05 in the implementation plan.
