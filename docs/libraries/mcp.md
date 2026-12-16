# MCP protocol, directory and gateway

**MCP-01 · revision 3 · documented candidate**. This contract governs three independent Java libraries. The protocol is usable in a plain command-line process. No UI, Spring AI, ADK, device runtime, native sandbox, database, browser, hosted service or account system is required. One target is a small server with a single echo tool. Another is a host composing explicitly granted external tools. A public tool name is never authority.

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

Package `io.github.izuloom.korda.mcp`. Central dependencies for the internal codec and offline validators are the four selected Jackson coordinates above plus `com.networknt:json-schema-validator:3.0.8` and `org.slf4j:slf4j-api:2.0.20`. No protocol transport dependency. All three libraries use public declarations below. Type lists in declarations are package imports from the JDK and the stated public dependency only. Each top-level type occupies its own file. Records expose the canonical constructor and components. Interfaces shown with compact member signatures imply public methods. Every method and constructor must document the contract, relevant rejection, ownership and timing at its declaration.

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

Factory is thread-safe. New peer for each `(origin,profile,domain,subject,scope set,epoch,credential reference)`. Validate profile and an allowlisted immutable endpoint or approved child before I/O. Timeout must be positive and ≤120 seconds. Sample sets 20 seconds. Bound connection establishment to min(5 seconds, remaining). Each operation uses the earliest of identity expiry, supplied deadline and configured timeout, enforced with a monotonic timer including credential lookup, every protocol round and queuing. Use a private semaphore with 16 concurrent calls per peer, no pending queue. Reserve at entry before any dispatch revalidation I/O. This is independent of server-side permits. Reject excess before any write. Run host calls on the injected executor, never block the SDK callback thread. Do not shut down injected services.

**Directory fencing.** `directoryRevision()` is a nonblocking snapshot of an opaque case-sensitive token generated from 192 fresh random bits in unpadded base64url. Never reuse it across peers, credential partitions, reconnections or successive observed catalog revisions. Create it at peer construction. Rotate atomically and invalidate all cursors and cached definitions on a tools-list invalidation, changed metadata or schema for a known key, detected addition/removal relative to a completed listing, credential or policy change, drain or close. Never derive this token from an external server alone. A normal additional page of the initial discovery does not rotate it. Capture the token before the first page and compare before and after each page and before committing the complete snapshot. A change discards all partial results and returns BAD_CURSOR. Serialize invalidation and admission using one peer-local revision fence, without holding it through remote I/O. The two-argument call rejects a stale expected token as REFUSED before dispatch. The one-argument form snapshots the current token at entry. Both revalidate the exact definition and authorization after asynchronous checks, then compare the original token and enqueue exactly once in the same critical section. Also invalidate any unsent entries on a later rotation. Changes after a possible write require reconciliation, never replay.

The v1 peers do not negotiate reliable change subscriptions. Make a second bounded, uncached traversal before committing discovery and perform one new uncached traversal against that committed snapshot before dispatch. Compare sorted keys, exact definitions and visible set, never transport cursor identity. Changing or non-repeatable pages invalidate the token. No remote atomic snapshot guarantee follows from a local token. If the trusted policy requires remote atomicity, insist on version-bound operations verified at the target or refuse that route. Harness consumers store this token with each binding and pass it to the two-argument call.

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

A plain JVM consumer and a separately built GraalVM Native Image consumer MUST execute the same positive and negative cases for every advertised profile and platform. Include the HTTP servlet in an isolated embedded container consumer as well as no-Servlet stdio. Register JSON mapper/validator providers, records, conditional resources, trust material loading and SDK-specific reflection precisely. The inspected SDK core JAR had no bundled `META-INF/native-image` entries. Avoid image-build secrets and eager HTTP clients. Unsupported combinations remain blocked without a JVM fallback passing the native gate. Version any change to the allowed schema subset, alias resolution, visibility, deadlines or error semantics. Run old-consumer fixtures on upgrades and invalidate cached cursors on a policy/schema change. Required case families are MC01–MC09, ML01–ML12, MS01–MS13 and MX01–MX05 in their assigned phases. MX04 is a public integration claim. For standalone core use an independent peer double where a transport scenario supplies an assertion. Only SDK-bearing hosts require an SDK provider.

## Implementation decisions

The following choices fix the internal execution order of MCP-01. The three public catalogs determine signatures. A method named here without a public declaration is a private implementation detail. Apply all seven decisions before exposing the first accepting endpoint.

### 1. Lock the actual graph and reproduce the boundary

**mechanism_verified on 2026-12-16.** Linux x86_64 kernel 6.12.63, Oracle JDK 27.0.1.1, javac targeting release 25, Maven 3.10.2, dependency plugin 3.9.0. Resolve fresh Central classpaths in a temporary Maven project using `mvn -B -ntp -f fixture.xml org.apache.maven.plugins:maven-dependency-plugin:3.9.0:build-classpath -Dmdep.outputFile=fixture.cp`. Use a private initially empty local repository. Record each path as GAV and SHA-256. No candidate Korda JAR was available. The following probes used only external libraries.

| Fixture POM in declaration order | Actual runtime selection |
| --- | --- |
| SDK mcp 2.2.1 only | Jackson core/databind 3.1.9, YAML 3.2.1, annotations 2.21, SLF4J 2.0.20 |
| SDK, the four reviewed Jackson entries, direct NetworkNT 3.0.8 | Jackson aligned at 3.2.1 and annotations 2.22, SLF4J changed to 2.0.19 under Maven mediation |
| Same POM plus direct org.slf4j:slf4j-api:2.0.20 | Jackson aligned, SLF4J 2.0.20, SDK bundle/core/JSON 2.2.1, jspecify 1.0.1, reactor-core 3.9.0, reactive-streams 1.0.4, snakeyaml-engine 3.0.1, itu 1.14.0, NetworkNT 3.0.8 |

This refines the earlier dependency list. Declare `org.slf4j:slf4j-api:2.0.20` as an additional exact implementation dependency of each of the three Korda artifacts. Do not install a logging provider. The first two rows are diagnostic controls. Enforce row three on the SDK consumer. The pure core retains only the codec/validator and logging closure and must omit SDK and Reactor. Check both publication formats. The relative depth of a transitive request matters even when both versions load.

Two temporary Java servers bound the [modern SDK request manager](https://github.com/modelcontextprotocol/java-sdk/blob/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol/modern/server/McpServer.java) and the [legacy async builder](https://github.com/modelcontextprotocol/java-sdk/blob/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol/server/McpServer.java) to separate standard streams. Set serverInfo to fixture/1. Register the one schema below. Each call increments a private counter and echoes only text. An independent line driver used five-second reads, one process per graph and profile, sending seven modern requests and six legacy requests plus the initialized notification. Compare parsed JSON trees between the first and third graph rows. **26 responses, all 13 pairs equal, one handler entry in each of four processes.** Both accepted a valid four-character-bounded argument, produced a tool error for five characters, treated explicit null as an absent argument and leaked different diagnostics for an unknown name. This establishes the need for pre-decode null rejection and final error projection. The first graph's success is insufficient compatibility evidence for aligned releases.

A second probe used the third graph and actual async SDK clients against these Java subprocesses. Modern `discover().block` returned supported revision 2026-07-28, tools, private cache scope, TTL zero and server info in metadata. Legacy `initialize()` returned 2025-11-25. Both listed echo and returned a text block with ok. The legacy stock launcher was used only as an external control. The test harness terminated its synthetic processes after the observations. Neither probe verifies Korda supervision, process cleanup, an authenticated network, Native Image or any third-party account.

### 2. Golden transcripts and stable schema identity

Use [stdio framing](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio) and [legacy initialization](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle). A replay file contains exactly one object per UTF-8 line and one LF after each object, no BOM. The first two lines below are modern request and response. The next four are legacy initialization request, initialized notification sent only after the matching successful initialize response, request and response. The driver checks that the omitted intermediate response carries result.protocolVersion 2025-11-25, serverInfo fixture/1 and tools.listChanged false.

```jsonl
{"jsonrpc":"2.0","id":"7","method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"echo","arguments":{"text":"ok"}}}
{"jsonrpc":"2.0","id":"7","result":{"content":[{"type":"text","text":"ok"}],"isError":false,"resultType":"complete","_meta":{"io.modelcontextprotocol/serverInfo":{"name":"fixture","version":"1"}}}}
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"peer","version":"1"}}}
{"jsonrpc":"2.0","method":"notifications/initialized","params":{}}
{"jsonrpc":"2.0","id":"7","method":"tools/call","params":{"name":"echo","arguments":{"text":"ok"}}}
{"jsonrpc":"2.0","id":"7","result":{"content":[{"type":"text","text":"ok"}],"isError":false}}
```

| Literal file line including LF | Bytes | SHA-256 |
| --- | --- | --- |
| 1 | 213 | cbb739b78f4bf761c111eafaf107746915ffa2326152a87af87d465327ac3bea |
| 2 | 198 | a6c3180bf4eefd1b51d6ef58cc550dac801e4691d647b1e9a80df6f00c5dbc27 |
| 3 | 150 | ebe18b73d06a6be074b9fa1d96421a1d99eefeef9fd8d7dfedfb5d9fa114fed3 |
| 4 | 67 | 450e643eb7e4b12bdbc1751b4260b4d00fff686b36f67d6bbea0b22c897bed56 |
| 5 | 100 | b733e765f377fb7513d2e15d1149b3a3be689ed28e9e27ad81c1b90682319f68 |
| 6 | 94 | 7318480eed2926411d3c8d188521563cf9850413954f7e6763d862c806569d14 |

Hash fixture bytes before replay. Compare runtime JSON structurally with typed IDs retained. Object member order has no protocol significance. Hash schema identity independently from transport framing. The exact input schema `{"type":"object","properties":{"text":{"type":"string","maxLength":4}},"required":["text"],"additionalProperties":false}` is 120 bytes. With no output schema the digest input is four-byte big-endian 120, those 120 bytes, then four zero bytes. Expected version `5bf0ba72773bd5e1403e1a2d68e233b249ee2c26191605f1477727621f2c3115`.

A local declaration retains its supplied schema bytes. The remote wire has schema objects. Preserve the raw UTF-8 span from the opening object delimiter to the matching close when receiving a definition. Associate spans with the verified envelope and page index before SDK conversion. Never derive the key from iteration order of an SDK map. If an SDK transport discards those spans, supply the bounded token-capturing mapper described below. Project a new key only from an authenticated origin, exact reported name and version digest. Reject duplicates with differing bytes in one listing. Removed names invalidate that listing even when a replacement appears with an identical schema.

### 3. Core decoder and bounded validator

Implement a streaming preflight over a strict UTF-8 decoder with malformed and unmappable actions REPORT. Use [Jackson Core 3.2.1](https://repo.maven.apache.org/maven2/tools/jackson/core/jackson-core/3.2.1/) `JsonFactory.builder()` and `StreamReadFeature.STRICT_DUPLICATE_DETECTION` with read constraints, followed by explicit token accounting. Do not enable relaxed syntax, coercion or polymorphic binding. Keep no mutable mapper configuration after publication. Reject decoded strings containing an unpaired surrogate. Count the root as depth one. Each object, array and scalar contributes one node. A field name consumes UTF-8 string quota, does not add a value node and may not repeat within its object. Limit number token length before parsing. Use mathematical integers for integral tokens and exact decimal parsing for fractional tokens. Keep scalar numbers finite. No generic mapping of strings into numbers.

The entry preflight rejects a JSON-RPC batch, wrong version, invalid ID, missing request method, duplicate member, explicit null arguments, overlong line or trailing root before a typed SDK handler sees it. A missing tool arguments member becomes an empty object only at the operation boundary. A null block or result is never equivalent to absence. Enforce the protocol frame limit separately from the payload limits. Per-page and content accounting includes all escaping and multibyte UTF-8.

1. Parse each schema into an immutable validated node. Permit only `type`, `properties`, `required`, `items`, `enum`, `const`, `minimum`, `maximum`, `minLength`, `maxLength`, `minItems`, `maxItems`, `additionalProperties` and `description`. Require a single type string from object, array, integer, number, boolean or string. Allow arbitrary property names as map keys only under properties. Treat nested schema values recursively. A schema node must have one declared type. The root of both tool schemas is object. Reject duplicate required names, undeclared required keys, negative length, contradictory bounds, unknown keywords, network resolution, arbitrary formats and patterns. Owned object schemas at every level require additionalProperties false. Validate argument values against the exact output of this preflight.
2. Build `SchemaRegistry.withDefaultDialect(SpecificationVersion.DRAFT_2020_12)` and use `getSchema(JsonNode)` and `Schema.validate(JsonNode)` from [NetworkNT 3.0.8](https://repo.maven.apache.org/maven2/com/networknt/json-schema-validator/3.0.8/). No schema location, YAML input or direct resource loader path. Compile only after the vocabulary walk. Cache 256 immutable validators per defining class loader in an access-ordered map keyed by framed schema digest and direction. Compile outside its lock, recheck inside, evict eldest after insertion. Never keep argument values or host metadata in this cache.
3. Fail schema validation with one stable code and trace. Do not return NetworkNT paths, external descriptions, validation text or an exception cause to the peer. Project text blocks to type/text only. Resource links retain authorized URI, name and optional MIME type as inert metadata. Reject other content types. For control errors use a single bounded text block with the safe code. Enforce the serialized total before returning any prefix. Use the exact logical representation in the rehearsal for the shared 256 KiB limit. Invalid post-write success always goes through uncertainty classification.

### 4. SDK adapters and transport ownership

Resolve generated schema classes in the selected SDK namespace. Modern entries below use `io.modelcontextprotocol.modern` and legacy entries use `io.modelcontextprotocol`. Keep these adapter packages distinct. The SDK owns MCP message interpretation. Korda owns the preflight, identity, bounds, directory revision and result policy.

| Surface | Required adapter path |
| --- | --- |
| Modern client | Bind `client.McpClient.async(transport).jsonMapper(mapper).roundTimeout(remaining).callTimeout(remaining).build()`. Read `discover().supportedVersions()` on the resolved result. Use `tools().cursor(c).list()`, `resources().cursor(c).list()` and `prompts().cursor(c).list()` for one page. Use `tool(definition).arguments(map).progress(listener).callOnce()`, `resource(uri).readOnce()` and `prompt(name).arguments(map).getOnce()`. Reject input-required outcomes. No implicit continuation or full-list cache. |
| Modern server | Register `server.McpServer.builder().supportedVersions(List.of("2026-07-28"))` with server info and explicit mapper. Use `server.feature.ToolsFeature.ofAsync` over `McpAsyncToolRepository.list/find` and `McpAsyncTool.of`. Apply `ResourcesFeature.ofAsync` over `McpAsyncResourceRepository.list/find` and `McpAsyncResource.of`, `PromptsFeature.ofAsync` over `McpAsyncPromptRepository.list/find` and `McpAsyncPrompt.of`. Empty lookup yields no handler. Use `ToolsPage`, `ResourcesPage` and `PromptsPage` with private scope and zero TTL. Return `McpAsyncResponse.result` or one `streaming` response with bounded progress via `McpAsyncNotifier.progress`. |
| Modern transport | Stdout input uses `StdioMcpClientTransport.builder(fromServer,toServer).inputMaxSize(1048576).start()`. Server uses `new StdioMcpTransport(manager,mapper,in,out,1048576)`. Subscribe once to start and retain that lifetime subscription. Use `HttpClientMcpTransport.builder(endpoint).requestCustomizer(...).maxResponseSize(1048576)` with redirects disabled. Set only the scoped Authorization value with `McpHttpRequestHeaders.set`. Register `HttpServletMcpTransport.builder(manager).endpoint(path).contextExtractor(...).maxRequestSize(1048576)`. |
| Legacy client | Use `client.McpClient.async(transport).enableCallToolSchemaCaching(false).initializationTimeout(remaining).requestTimeout(remaining).build()`. Verify `initialize()` before requests. Use `listTools(c)`, `listResources(c)`, `listPrompts(c)`, `callTool(CallToolRequest.builder().name(name).arguments(map).progressToken(token).build())`, `readResource(new ReadResourceRequest(uri))` and `getPrompt(new GetPromptRequest(name,args))`. Bind `spec.McpSchema` request types, with a copied Map of string keys and object values for prompt arguments. |
| Legacy server | Register `server.McpServer.async(provider).validateToolInputs(true).addToolFilter(...).toolCall(...).build()` with explicit server info and features. `McpAsyncListFilter.isVisible` is request-local. Reinforce it in the handler. Use `resources` and `prompts` with `McpServerFeatures.AsyncResourceSpecification` and `AsyncPromptSpecification` only for partition-isolated mounts. Add/remove through `McpAsyncServer.addTool/removeTool` and corresponding resource and prompt operations while admissions are sealed. Reject reconfiguration if an atomic visibility transition cannot be guaranteed. |
| Legacy transport | Set `HttpClientStreamableHttpTransport.builder(baseUri).endpoint(path).supportedProtocolVersions(List.of("2025-11-25")).resumableStreams(false).openConnectionOnStartup(false)` with scoped authorization customizer and bounded response. Server uses `HttpServletStreamableServerTransportProvider.builder().mcpEndpoint(path).contextExtractor(...).maxRequestSize(1048576)` or `StdioServerTransportProvider(mapper,in,out,1048576)`. Reject all other handshake versions before SDK dispatch. |

All adapters select exactly one mapper supplier and one validator supplier via the SDK service descriptors. Wrap the obtained `McpJsonMapper` once per transport to preflight raw bytes and record definition spans. For decoded input paths lacking original bytes intercept the stream before the mapper. The mandatory raw HTTP byte guard described in the rehearsal applies even when the SDK has a size cap. Reject duplicate providers and fail startup if a raw ingress boundary cannot be established. Never invoke an owned effect while still validating its frame. For HTTP servers use an async-capable request wrapper providing a bounded replayable body and response wrapper applying the final error projection before commit. Handle one SSE event at a time. Keep transport-specific version errors intact.

The [legacy transport SPI](https://github.com/modelcontextprotocol/java-sdk/blob/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol/spec/McpClientTransport.java) requires a supervised stream adapter. `connect(handler)` installs one read pump, then completes readiness. `sendMessage` serializes one validated JSON-RPC object with LF through the single writer and completes only at flush. `unmarshalFrom` delegates to the SDK mapper with its TypeRef. `protocolVersions` returns only 2025-11-25. On errors notify `setExceptionHandler` once and fail outstanding sends. `closeGracefully` seals writes, closes input to the child and joins read and stop completion within the supervisor budget. The adapter never constructs a new process.

### 5. Authorization, catalog transactions and cursor algorithm

Before any body parsing, enforce host-provided TLS chain/hostname verification and an exact origin allowlist. Strip no untrusted authorization fields into the next hop. Check the audience for the exact effective endpoint, issuer against the configured trust relationship, current expiration and scope. One verified identity per HTTP operation. Resolve the authenticated context before creating the SDK exchange and place the immutable identity under an internal transport-context key. Never store it in a ThreadLocal. All credentials stay in the host. Bind stdio to a single host identity, terminate on expiry and use a new process after renewal. The pre-dispatch policy is independent from endpoint authorization and catalog visibility.

For [modern HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http), use only POST and a response scoped to that request. The [Servlet transport](https://github.com/modelcontextprotocol/java-sdk/blob/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol/modern/server/transport/HttpServletMcpTransport.java) compares Mcp-Method and MCP-Protocol-Version to the body, and Mcp-Name to the tool name, prompt name or resource URI as applicable. Reject multiple header values and mismatches. Return HTTP 400 with -32020 on this error. No legacy session on this path. Legacy HTTP binds the session to the authenticated partition. A changed subject cannot reuse a session. After removal or expiry invalidate it and return 404 to a formerly authorized stale session. Do not issue an implicit retry for an effectful request.

The endpoint owns the following volatile indexes. No persistent schema or background catalog synchronization exists. All entries are process-local and deleted on drain. The host owns durable effect audit and policy revisions.

| Index | Identity | Fields and update discipline |
| --- | --- | --- |
| Catalog | endpoint, kind, name or exact URI | Immutable entry token, pinned definition, original key, handler and reference count. Publish a new map and revision in one write-locked transition. An old registration can remove only its own token. |
| Cursor | 24 random bytes, base64url without padding | Endpoint ID, operation, identity domain, subject, sorted scopes, policy epoch, catalog revision, next visible index, earlier of expiry and now +60 seconds. Fixed 1024-entry LRU. Compare all values, never cursor possession alone. |
| Request | generation, direction, typed wire ID | Reference, grant epoch, deadline and terminal state. Preserve integer zero. String "7" and integer 7 are distinct. Require an integer in the exactly interoperable signed range ±9007199254740991 or a nonempty string ≤128 UTF-8 bytes. In HTTP modern, generation includes exchange identity. |
| Limiter | endpoint, authenticated subject or exact alias | Acquire all three counters or none under the short admission lock. Release after the single terminal transition. Keep independent cancellation and error capacity when invocation permits are exhausted. |

```text
page(identity, kind, cursor)
  verify live identity, copy immutable catalog and policy revision
  if cursor absent begin at index zero, else verify and consume it or fail BAD_CURSOR
  call visibility outside locks, omit hidden entries, sort visible keys
  encode entries in order until the next entry breaches either page limit
  recheck identity, policy and catalog revisions under the publication lock
  if changed, discard the whole page and fail BAD_CURSOR
  if more visible entries exist, store a partition-bound random next cursor
  return the immutable list and optional next cursor

guardedCall(request, expectedRevision)
  freeze exact input, verify deadline, resolve visible pinned key and schema
  await authorization and audit admission outside all catalog locks
  under admission lock require live policy, unexpired identity and active entry token
  compare expected directory revision, verify held client permit or reserve server counters, install waiter once
  enqueue exactly one operation then release the lock
  writer verifies queued generation and admission token immediately before handoff
  stale unsent entry resolves REFUSED and consumes no side effect
  any ambiguous post-handoff loss resolves UNKNOWN and requires external inquiry
```

For a new first page no cursor validation is needed. Snapshot policy must return consistent decisions for a given epoch. A host whose material grants change must advance the epoch before accepting new work. No callback I/O under locks. Client cursor records additionally bind the opaque upstream continuation token to a local token and reject repetition in the same traversal. Compare the complete ordered key, schema and description set before activating a new snapshot. Atomic version comparison is local. A peer requiring atomic remote schema binding must offer an independently authorized version-bound operation or that route remains closed.

### 6. Cancellation, pressure and terminal decisions

Resolve each waiter using a single atomic phase. The writer is the unique transition owner for queued to handed-off. Cancellation that wins before this transition removes the entry and settles CANCELLED. Cancellation after this transition sends at most one cancellation through the selected transport. Modern stdio uses the SDK subscription disposal path and request-specific cancellation. Modern HTTP terminates that exchange. Legacy sends a supported notifications/cancelled for the original ID or reports UNSUPPORTED. Never infer remote rollback from disconnect or local subscriber disposal.

```text
finish(waiter, signal)
  atomically mark terminal only if still open, else retain late evidence separately
  remove waiter only if the map still points to its exact generation and token
  disarm deadline, release acquired permit set once, release registry lease
  drop undemanded progress, signal terminal to the authorized observer
  resolve one read-only result stage, preserving uncertainty after a possible write
```

Keep one pending sample per call, replace only with a larger sequence and increasing valid value. Saturate demand at Long.MAX_VALUE. One worker drains demand and serializes callbacks. A progress stream with no demand must not stall a terminal signal. Reserve a separate control queue of 64 frames per endpoint. One pending data frame per active call plus the coalesced progress slot bounds memory. If a control frame cannot be enqueued, abort the impacted channel and classify its waiters by the write boundary. An interrupted observation releases local state, never proof of business cancellation. A target operation with an external effect must have a durable host owner independent of the SDK subscription.

| Condition | Protocol or transport result | Local result and recovery |
| --- | --- | --- |
| Invalid JSON / malformed envelope | -32700 / -32600 if a response is legal | PROTOCOL, zero handler entries. No response for valid notifications. |
| Invalid modern revision / missing metadata / unknown method | -32022 / -32602 / -32601 | Fail the profile without fallback. Keep supported revision hint only on version errors. |
| Duplicate in-flight ID, explicitly null arguments, hidden or unknown tool | -32602, constant invalid-params message, no upstream data | Pre-dispatch refusal. Do not disturb a prior valid waiter. |
| Invalid schema input / business error / output violation | Bounded tool error BAD_INPUT / bounded tool error / -32603 | No input dispatch, known TOOL_ERROR or post-write UNKNOWN respectively. |
| Missing auth / insufficient scope or bad Origin / request over budget | HTTP 401 with discovery challenge / 403 / 413 | Zero dispatches. Reauthorize only for an explicit new operation. |
| Provider, timer or principal lost before send / reply lost after send | Cleanly reject / terminate invalid exchange | REFUSED / UNKNOWN. Never treat an error string as a verified receipt. |

### 7. Restart, upgrade and native constraints

Cold start generates fresh endpoint, directory and peer tokens, starts with no credentials or subscriptions and rebuilds the explicit host catalog. No session, permit or cursor survives. A surviving host journal must reconcile ambiguous effects before re-admission. Never use a local cursor as a distributed execution checkpoint. A rolling update drains the old endpoint, starts a new one on its explicitly selected version, verifies the two profile probes and moves traffic only after positive authorization and a negative cross-identity test. On failure return routing to the prior verified GAV, regenerate ephemeral identities, reauthorize and rerun both probes. No mutation of a published artifact.

The image must include both service descriptors `io.modelcontextprotocol.json.McpJsonMapperSupplier` and `io.modelcontextprotocol.json.schema.JsonSchemaValidatorSupplier` under `META-INF/services/`. Verified provider classes in the published mapper JAR are `io.modelcontextprotocol.json.jackson3.JacksonMcpJsonMapperSupplier` and `io.modelcontextprotocol.json.schema.jackson3.JacksonJsonSchemaValidatorSupplier`. Require exactly one of each only for the transport artifacts. Generate reachability entries for actual encoded SDK records, validator data and conditional Servlet classes. Do not embed random cursor state, host trust configuration, live credentials or network resources during the image build. The pure core must validate offline without the SDK. Require separate no-Servlet and authenticated Servlet image fixtures.

## Rehearsal decisions

### Exact content, argument identity and budget

Keep a raw-frame side record keyed by endpoint generation, exchange, direction and typed request ID. Scan the received UTF-8 bytes before SDK coercion. Store the exact JSON spans of schema objects, the arguments object and structured output, from the opening brace through the matching closing brace inclusive. Use byte offsets from a byte parser, never character offsets. A missing arguments field synthesizes `{}`. Retain inner whitespace and member order even where the SDK uses a map. Delete the record on terminal, cancellation or connection loss. For inbound tool dispatch pass the original span to ToolRequest and validate it against the frozen selected definition. This is essential to the operation digest in MCP-02. An ordinary MCP client may reserialize maps, so remote callers needing a byte-identical authorization must compare the actual final request span before handoff or refuse that route. Local object equality cannot prove remote byte identity. A gateway may not silently change an approved digest.

Parse numbers into BigInteger or BigDecimal from the token text. Reject a decimal exponent with magnitude above 1024 before conversion. Compare number constraints mathematically, with 1, 1.0 and 1e0 equal. Require a nonempty enum with no mathematically duplicate entries. Require integer bounds for size constraints, count Unicode scalar values for string length, require an items schema for arrays and reject constraints of the wrong type. The SDK map boundary needs an additional round-trip check. For a fractional or exponent token require a finite double and `BigDecimal.valueOf(doubleValue).compareTo(exact) == 0` before handing a typed map to the SDK. A nonzero number that would become zero fails. For integer tokens require exact integer equality after SDK conversion. Preserve the authorized raw span separately even when numeric equality holds. Fail data-dependent loss with BAD_INPUT / BAD_OUTPUT, unrepresentable definition constraints with BAD_SCHEMA and no effects. No numeric strings as substitutes.

Measure original blocks and structured data before any projection. Charge the complete shared ToolResult as UTF-8 of one compact object, with keys in order `outcome` (enum name), `content` (array of Block.json values as JSON objects, no extra wrapper), `structuredJson` (if present, raw validated object), `receiptId` (if present, JSON string). Zero spaces outside the retained raw values. Insert raw values once with their original internal and edge whitespace charged, no double string encoding. Never include a Java class name or outer RPC ID in this meter. Also check the actual encoded MCP result object against 262144 bytes before disclosure, and the full enclosing protocol frame against 1048576. Server pages similarly count the serialized list result including cursor when present. Test page size with the actual candidate cursor, retreat one entry at a time if a cursor does not fit, and fail LIMIT if no forward progress. Use the tighter cap at every adapter.

Synthetic prompt blocks encode first the object with keys role and text, then place its compact JSON string in a block with keys type (text) and text. For generated JSON escape quote and backslash, use named escapes for backspace, tab, LF, form feed and CR, other C0 as lower-case four-digit Unicode escapes, all remaining scalar values literally as UTF-8. Filter textual URI reads using the exact registered ASCII URI, with no percent-decoding, case folding or URI.equals alias matching. Resource policy receives arguments `{"uri":"korda:sample"}` for that read. Prompt policy receives the exact named string map sorted by ASCII argument name. Identity and synthetic full key identify the target.

### Strict ingress before an irreversible decode

The [SDK 2.2.1 response decoders](https://github.com/modelcontextprotocol/java-sdk/blob/5f2470ecf80b56a11eed7bbdcfc16c6bfa38f8f4/mcp-core/src/main/java/io/modelcontextprotocol/client/transport/ResponseBodyHandlers.java) can replace malformed bytes before a mapper sees text. Supply a private delegating JDK HttpClient.Builder through each SDK transport's clientBuilder. Its build returns a forwarding HttpClient wrapping the configured client. Wrap the BodyHandler given to sendAsync so its subscriber validates the byte stream **before** onNext reaches the SDK subscriber. Apply the same policy to both sendAsync overloads and any enabled synchronous send. Do not allow push responses, content encoding other than identity, request redirects or retries.

Use one CharsetDecoder in REPORT mode per response, ordered callbacks and a duplicate ByteBuffer per incoming slice. Preserve at most three trailing octets from underflow across any slice or list boundary. Never alter a downstream buffer position. At EOF signal endOfInput and flush once. Malformed or incomplete UTF-8 cancels upstream, ends the body with one error, clears the unfinished record and never passes a replacement string. Use a separately bounded independent scanner for aggregate JSON and each SSE data event before SDK conversion. The aggregate byte bound and per-event byte bound apply during accumulation. No completed value may cross admission before the whole corresponding message validates. For SSE combine successive data fields with LF, strip one optional space after each colon, strip the last inserted LF at dispatch, ignore comments and reject an unfinished data event on EOF. On malformed input after a committed earlier event retain the earlier facts only. Apply the same strict decoder before stdio text conversion or reading servlet characters. A literal encoded U+FFFD is valid. Scanning decoded strings for that character would wrongly reject legitimate input.

### Directory and invocation state machine

1. At READY give each listing kind an empty snapshot and traversal map. A page token has exactly one consumer. A wrong partition or kind fails before token removal or LRU refresh. Under the lock a correct owner consumes the token once even if the subsequent read fails. A fresh call with no cursor starts a new traversal. Verify the generation before and after I/O. Check the upstream next token against that traversal's seen set, reject repeated names even with identical definitions, require finite nonempty pages when a next token exists. Count all pages and entries including filtered ones. No partial traversal authorizes a call.
2. The first complete traversal and a second bounded independent traversal must agree as sets of sorted tuples before activation. For tools compare origin, name, raw input and optional output schema, hint and description. For resources compare raw URI, name and MIME. For prompts compare name, description and sorted argument descriptors. Ignore only page cuts and transport cursor values. If a known snapshot changes, atomically invalidate it, rotate the directory token once for the observed generation, clear the baseline and fail BAD_CURSOR. A stale concurrent completion cannot rotate a newer generation. A new matching pair under the fresh token establishes the next baseline. The final public page waits for that internal comparison. The internal scan never calls the public listing recursively.
3. A client submitting without a complete matching snapshot gets REFUSED. For a fresh call, reserve the client permit, compare the committed snapshot with one complete uncached traversal and recheck the original directory token under the same fence as the outbound queue. Discovery reads may be needed. A refusal guarantees zero **tool requests**, not necessarily zero discovery reads. On an invalidated queued operation retain no stale outbound frame. For server lookup resolve only the current captured registration. Missing or changed authorization before returning a completed effect suppresses disclosure. Record the fact privately, return a generic internal error and require reconciliation. The existing handler lease is sufficient only while its exact grant is still valid.
4. Use the modern ToolSpec.progress callback and the legacy CallToolRequest.Builder.progressToken plus AsyncSpec.progressConsumer. In legacy use one fresh random 128-bit lower-hex token per active request, keyed by peer generation. Reject unmatched token types. Assign local sequences only to accepted, increasing observations. A pending observer may not block the SDK callback. Drop progress after a final outcome or lost grant. No listener means no implicit token reuse. For legacy cancellation send one supported notification only if the adapter knows the original typed wire ID and generation. Otherwise report UNSUPPORTED.
5. For a client ToolCall allocate the admission token before any asynchronous operation. Cancellation winning the transition before writer handoff resolves CANCELLED with no write. An observed cancellation after handoff may request stop but cannot manufacture verification. A response which is ambiguous after a write resolves UNKNOWN. Incoming wire IDs, including 0, are correlation values only. Generate requestRef, traceId, toolCallId and default idempotencyKey from independent 16-byte draws encoded as 32 lower-case hexadecimal characters. Never incorporate a caller identity into those IDs. For server-issued invocations use the earlier of the identity expiry and 120 s from receipt. A trusted narrower bound wins. No caller-supplied wall clock can extend it.

### Observed upstream controls

Linux x64 JDK 27.0.1.1, aligned graph above. Using the actual SDK default mapper, read raw Map values and write them back. The fractional value 0.12345678901234567891 became 0.12345678901234568 and 1e309 emerged as a string Infinity. Jackson's ordinary tree read of 1e-999 produced 0.0, accepted by NetworkNT as an integer. ResponseBodyHandlers.decodeAggregateResponse and decodeLines each produced the same replacement character and parenthesis for distinct octet inputs in ML10. These controls motivate the preflight. This probe did not execute any future Korda transport.
