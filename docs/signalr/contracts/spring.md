# Spring MVC and Servlet transport adapter

**SR-SPRING · revision 1 · candidate** · Target [ASP.NET Core SignalR v11.0.1](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/Internal/HttpConnectionDispatcher.cs) at `eaa350d1b3433cb72cdc1c80529274914e73374e`. The adapter converts a Servlet request into one authenticated [Exchange](../api/java.md#host-bridge), converts the output to HTTP or WebSocket operations and owns container cleanup. [SR-HTTP](transports.md) owns the connection table, statuses, deadlines, SSE framing and long-poll arbitration. [SR-RUN](runtime.md) owns dispatch. There is no second implementation of the hub protocol in Spring.

## Artifact and tested input versions

One artifact `io.github.izuloom.korda:signalr-spring`, Gradle `:signalr-spring`, directory `modules/signalr-spring`. Build with JDK 25 and `--release 17`. Publish the Boot starter integration and plain MVC configuration together. Expose the exact matching `signalr` library and Spring MVC. Keep container APIs host-provided, Boot auto-configuration optional at runtime, and Security optional and host-owned. Avoid an embedded container, a Boot application plugin, repackaging or a second starter coordinate in the published library. The Boot host supplies `spring-boot-starter-websocket`. The plain MVC host supplies Spring MVC plus Servlet and Jakarta WebSocket container integration. A missing Boot class MUST NOT affect ordinary MVC import. Core must load on a classpath without any of these dependencies.

`source_audited` · The [Boot 4.2.0 BOM](https://repo.maven.apache.org/maven2/org/springframework/boot/spring-boot-dependencies/4.2.0/spring-boot-dependencies-4.2.0.pom) imports the [Framework 7.1.0 BOM](https://repo.maven.apache.org/maven2/org/springframework/spring-framework-bom/7.1.0/spring-framework-bom-7.1.0.pom) and [Jackson 3.1.8 BOM](https://repo.maven.apache.org/maven2/tools/jackson/jackson-bom/3.1.8/jackson-bom-3.1.8.pom). Pin `spring-webmvc`, `spring-core` and host `spring-websocket` to 7.1.0, `tools.jackson.core:jackson-core` to 3.1.8, Security integration tests to 7.2.0, Tomcat embedded core and WebSocket to 11.0.27, [Servlet](https://jakarta.ee/specifications/servlet/6.1/) to 6.1.0 and [Jakarta WebSocket](https://jakarta.ee/specifications/websocket/2.2/) to 2.2.0. Use one provider of each API in the running container. These are exact qualification inputs. Additional combinations require separate evidence. See [Boot system requirements](https://docs.spring.io/spring-boot/4.2/system-requirements.html).

## Public entry points

All types below are in `io.github.izuloom.korda.signalr.spring`. [SR-API declaration rules](../api/java.md#declaration-rules) apply with `jakarta.servlet.http.HttpServletRequest` and the listed Spring annotations. One file per public type. The integration entry points have public no-argument constructors. Configuration methods are package-private. No public starter properties class or automatic scanning of application packages.

```java
@Configuration(proxyBeanMethods = false)
public class SignalRMvcConfiguration {
    public SignalRMvcConfiguration();
}
@AutoConfiguration
@Import(SignalRMvcConfiguration.class)
public class SignalRAutoConfiguration {
    public SignalRAutoConfiguration();
}
public record SignalRSecurity(Set<String> allowedOrigins, boolean allowCredentials,
    boolean allowQueryAccessToken) {}
public interface SignalRIdentityResolver {
    Optional<HubIdentity> resolve(HttpServletRequest request, Optional<String> queryAccessToken);
}
```

The following conditions on `SignalRAutoConfiguration` are mandatory in addition to its two annotations. Use [Boot's imports mechanism](https://docs.spring.io/spring-boot/4.2/reference/features/developing-auto-configuration.html). Put its fully qualified name alone in `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`. Never import a Boot type from `SignalRMvcConfiguration` or shared implementation classes.

1. Require `@ConditionalOnWebApplication(type = SERVLET)` and `@ConditionalOnClass` by name for `org.springframework.web.servlet.DispatcherServlet`, `jakarta.servlet.AsyncContext` and `io.github.izuloom.korda.signalr.SignalRServer`. Require `@ConditionalOnBean(HubEndpoint.class)` and `@ConditionalOnMissingBean({SignalRServer.class, SignalRMvcConfiguration.class})`. Use `@ConditionalOnProperty(prefix = "korda.signalr", name = "enabled", havingValue = "true", matchIfMissing = true)`. A false switch disables automatic registration. An explicit import is an independent opt-in. A preexisting server or manual configuration wins, without duplicate workers or routes. The host owns wiring for its own preexisting server.
2. Plain MVC imports `SignalRMvcConfiguration` in an existing `@EnableWebMvc` application. Boot uses its normal MVC setup. The library never adds `@EnableWebMvc`. Both paths collect all `HubEndpoint` beans eagerly, sort by path and fail startup for zero endpoints after explicit import, duplicates, reserved child collisions or an existing exact MVC handler for a reserved path. Reserve the routes for this mapping before fallback resource and wildcard handlers. No wildcard expansion, trailing slash aliases or suffix matching. Reject bean-name collisions rather than replacing host beans.
3. Select at most one bean each of `ServerOptions`, `SignalRSecurity` and `SignalRIdentityResolver`. Multiple candidates fail initialization. Defaults are `ServerOptions.defaults()`, `new SignalRSecurity(Set.of(), false, false)` and a resolver returning empty on every request. Fail closed for absent credentials. Anonymous admission requires a host resolver deliberately returning `Optional.of(HubIdentity.anonymous())` plus endpoint approval. Require a custom resolver for query token mode.
4. Create `signalRServer` of type `SignalRServer` and `signalRHandlerMapping` of type `HandlerMapping`. A private lifecycle component owns fixed-size application workers (`max(2, min(32, availableProcessors))` threads, 1,024 queued tasks, abort policy), a separate two-thread scheduler with removal on cancellation and a bounded I/O executor for blocking container flush and close (eight threads, 256 slots). Never use the application common pool, an unrelated host executor or caller-runs. Reject capacity before committing with 503, otherwise abort the affected exchange.
5. One owner starts admission only after validation and stops it before context destruction. Call `shutdown()` once, wait on the lifecycle thread for at most 30 s, then abort any surviving exchanges, cancel owned registrations and shut down the three pools. Allow five seconds total for termination, then interrupt remaining owned tasks and report incomplete cleanup. Destroy on partial initialization in reverse order. Keep host filters, credentials, endpoints, container and scheduler of any user-supplied server untouched. Never store application contexts or request references in static fields.

## Mounting a hub

Use the `chat()` factory from [SR-API](../api/java.md#independent-examples). In a Boot servlet application expose these methods on a user configuration. In plain MVC add `@Import(SignalRMvcConfiguration.class)` to that configuration. The sample assumes a trusted host filter has already validated the credential, expiration, issuer and tenant and stored an immutable `HubIdentity` in a server-only request attribute. A missing attribute denies the request.

```java
@Bean HubEndpoint chatHub() { return chat(); }

@Bean SignalRIdentityResolver identities() {
    return (request, token) -> {
        Object value = request.getAttribute(HubIdentity.class.getName());
        return token.isEmpty() && value instanceof HubIdentity id
            ? Optional.of(id) : Optional.empty();
    };
}

@Bean SignalRSecurity browserPolicy() {
    return new SignalRSecurity(Set.of("https://chat.example.org"), true, false);
}
```

Inject `SignalRServer` into application services to call `clients("/chat")` or `groups("/chat")`. Do not create a second server for outbound calls. Avoid circular dependencies by keeping endpoint factories independent of the server bean.

## Routing, credentials and origin

Use an exact `HandlerMapping` of order −1 returning a `HandlerExecutionChain` with one `HttpRequestHandler` per endpoint, dispatched by MVC's `HttpRequestHandlerAdapter`. Match the raw application path after removing the exact context path, with `DispatcherServlet` mapped to `/`. Match `P`, `P/negotiate` and only enabled `P/refresh`. The host MUST keep security filters in front of this mapping and enable asynchronous operation on the servlet and every participating filter. No SockJS, STOMP, WebFlux routes, MVC response conversion or form body binding. Do not forward an invalid SignalR request to a different handler.

| Phase | Required behavior |
| --- | --- |
| Parse | Reject ambiguous paths, encoded slash, backslash, traversal, matrix suffix, malformed UTF-8, duplicate reserved parameters, invalid percent escapes and multiple authorization values before allocation. Read the raw query once, preserving empty values and duplicates. Never invoke form parsing. Only validated `Upgrade: websocket` and the associated HTTP/1.1 handshake fields identify a WebSocket. An unrelated `h2c` offer alone stays ordinary HTTP. Reject a malformed WS attempt with 400 before creating a poll. |
| Origins | Parse each allowed origin at configuration time as an exact HTTP(S) scheme, ASCII DNS name or IP literal, and effective port. Reject wildcards, user info, paths, query, fragment, opaque origins and canonical duplicates. Lowercase scheme and host, normalize default ports, require a single matching Origin when present, including WS. Missing Origin grants no privileges. Default empty set denies every request carrying Origin. Invalid or disallowed origin returns 403. Require TLS in production and accept forwarded host and scheme only through trusted proxy configuration. |
| Preflight | For a permitted origin and a route-valid requested method, accept only case-insensitive `authorization`, `content-type`, `x-requested-with`, `x-signalr-user-agent`, `x-csrf-token` or `x-xsrf-token` header names. Return 204, the exact allowed origin, allowed method and validated requested headers. Include `Vary` on Origin, requested method and requested headers. Reject forbidden combinations with 403. Never look up a connection. Send the exact allowed origin and `Vary: Origin` also on actual browser HTTP responses. Emit credential allowance only when configured. Configure a single CORS owner, including any container or Security filter. |
| Credentials | Host filters enforce authentication and CSRF, including preflight ordering and protection for cookie-backed POST and DELETE. Never disable CSRF globally. Missing or invalid CSRF proof for ambient credentials returns 403. The origin flag is a CORS setting, never an authentication mechanism. Use stateless, independently verified bearer credentials where ambient cookies are unnecessary. No automatic login redirect or session creation. |
| Query token | Only when explicitly enabled, allow one nonempty `access_token` for browser WebSocket or SSE GET on `P` over TLS. Reject every other occurrence, a competing Authorization header or competing ambient identity. The resolver receives the value once, MUST authenticate it and MUST NOT fall back on an invalid token. Never send query credentials in negotiated payloads, logs, redirects or error responses. Configure upstream and access logs to omit queries before opening this mode. |
| Principal | Call the synchronous resolver once on the request thread after syntactic checks. It MUST read only verified request-scoped identity or validate the permitted credential, avoid blocking calls, body access and request retention, and never rely on later thread-local Security context. Empty returns 401. Unexpected resolver failure returns sanitized 500. Denied policy returns 403. Strip secrets before `handle` and apply [owner and refresh checks](transports.md) to every request. No buffering, caching or compression of SignalR routes at a proxy. |

## Servlet exchanges

Ordinary requests enter `startAsync(request, response)` once before `handle`. Set the Servlet timeout to zero and apply the explicit SR-HTTP timers. Register `AsyncListener` before admission. Re-register on `onStartAsync` if the container starts another cycle. Handle error, timeout, completion and disconnect through one atomic terminal transition. Complete the async context exactly once after the final write or error. Never touch a recycled request. A servlet may first detect disconnect on its next write. No transport worker waits on `Future.get`, a monitor held by its caller or a blocking request read.

* **Input.** Attach a single `ReadListener` on the first `readBody`. Check declared length, read while `isReady()`, check EOF and actual accumulated length including chunked requests. Reject compressed bodies and ambiguous framing. At 65,537 bytes fail a 65,536-byte request with 413 before admitting a prefix. Dispose the input on cancellation. Never infer a complete hub message from a single read.
* **Output.** `start` sets status and trusted response headers including `Cache-Control: no-store`. Use `setStatus` without a container-generated HTML error page. One `WriteListener` owns output. Pump bounded queued byte ranges while ready, retain offsets across callbacks, and schedule another serialized drain when the queue changes while ready. If readiness is false, wait for `onWritePossible`. Serialize explicit flushes on the I/O executor under the same permit. Complete each write only after its requested flush succeeds. A committed response cannot be replaced by an error status. Abort and fail outstanding stages on timeout, closure or rejected execution.
* **SSE.** Set `text/event-stream`, disable compression and buffering, and promptly flush the opening comment and every event. The engine supplies complete formatted bytes including CR/LF and blank lines. Send them unchanged. Never use a second SSE serializer, heartbeat, event ID or reconnection log. POST supplies inbound data separately.
* **Long Polling.** Retain one async exchange per poll until the engine selects status and bytes. Write precisely the supplied binary or text batch, including an empty initial response. Keep the 90-second poll distinct from session and send deadlines. Overlap, DELETE and disconnect compete using the engine's generation. Only the winning exchange may take the batch. Never append bytes or a content length to 204.

### Native WebSocket

Use a separate, conditionally loaded helper for Jakarta WebSocket classes. Check the servlet context attribute `jakarta.websocket.server.ServerContainer`. Without the API or container, advertise no WebSockets and refuse explicit WS upgrades without downgrading them to LP. Never start Servlet async for a WS upgrade. On the request thread, complete the admission checks and call `ServerContainer.upgradeHttpToWebSocket` with a per-request `ServerEndpointConfig`, an empty path-parameter map and a programmatic `Endpoint`. A private configurator returns that exact endpoint instance, rechecks the approved origin, negotiates no extension or subprotocol, and never stores the token. Decline compression even when the client offers it. Validate version 13, key, method, connection tokens and empty entity before attempting the upgrade. Before HTTP commit a refusal can return a status. After switching protocols only the socket can signal failure.

Register typed partial `String` and `ByteBuffer` handlers, preserving type and final-fragment flag. Encode text as strict UTF-8, handling a split surrogate pair across callbacks and rejecting an unfinished pair at message end. Copy pooled bytes before returning. Serialize callbacks per socket, initialize all dispatch state before allowing reentrant `onOpen`, stamp each callback with its physical epoch and reject stale writers. Queue one `RemoteEndpoint.Async` send at a time, using text for UTF-8 text and binary for raw bytes. Configure a 10-second send timeout, observe the callback and close the session on write failure. Perform close on the bounded I/O executor with the five-second grace in SR-HTTP. A physical loss only detaches the eligible session under [SR-ACK](reconnect.md).

## Evidence and required gates

**mechanism_verified** · macOS 27.2.1 arm64, Oracle GraalVM JDK 25.0.5.1, `javac --release 17`. A temporary embedded Tomcat 11.0.27 loopback harness registered `WsSci` and an async `DispatcherServlet`. Plain Spring 7.1.0 `@EnableWebMvc` with `@Import` and a classpath lacking Boot passed. Adding only Boot core and autoconfigure 4.2.0, using `@EnableAutoConfiguration`, an imports entry and a servlet and bean condition also passed. Each loaded one configuration, returned HTTP 200 and byte 65 from an async handler, and echoed `echo` over a real programmatic Jakarta WebSocket on the same path. The initial probe treated any Upgrade header as WS and returned 426 for a JDK client offering h2c. Matching the WebSocket token corrected both executions.

To reproduce, compile a standalone `probe.Probe` with `javac -proc:none --release 17 -cp "$MVC" -d classes Probe.java` and a separate `probe.Boot` with the Boot additions. Use a loopback ephemeral port, one `/probe` mapping with a synthetic `HttpRequestHandler`, `AsyncContext.start` for the one-byte response and a partial string handler for the echo. Run `java -cp "classes:$MVC" probe.Probe` and `java -cp "classes:$BOOT" probe.Probe boot`. Assert absence of `SpringApplication` in the first run. This experiment used no product or SignalR codec. Real product acceptance remains `not_run`.

| Gate | Required executable evidence |
| --- | --- |
| SPR-01 | Consume packaged artifacts from independent Boot and unmodified plain MVC applications at Java 17 and 25. Exercise zero, one and multiple hubs, disabled auto-configuration, manual precedence, missing Boot, WebSocket-unavailable and non-servlet negatives, duplicate paths, conflicting beans, non-root context and shutdown during I/O. Verify exactly one server and no leaked workers. |
| SPR-02 | Use real pinned clients and Tomcat sockets for negotiation, direct WS, WS text and binary fragmentation, SSE and LP, handshake plus invocation, upload/download, reverse results, stateful recovery, refresh and unsupported combinations. Assert committed status, bytes, headers, callbacks, flow limits and cleanup under slow clients, lost poll, aborted POST and expired credentials. Run the full [lab matrix](lab.md). |
| SPR-03 | Run with host Security filters. Check owner substitution, failed audience and issuer validation, denied invocation, query-token restrictions, duplicate headers, absent and hostile Origin, CSRF failure, preflight, proxy trust and log redaction. Negative assertions require no invocation, reservation, stale reader eviction or secret exposure. |
| SPR-04 | Optional AOT qualification requires executing the actual Boot app after AOT processing and, for native claims, building and running a real native image with reviewed narrow hints. Repeat real network and refusal tests. JVM success, runtime proxies or compiler completion alone give no native compatibility claim. |

Changing the import name, bean conditions, host SPI, dependency floors, defaults, path ownership or security model requires a new review and replay of the applicable gates. Propagate changed inputs to Plan. Do not change the framework-free core's public contracts implicitly.
