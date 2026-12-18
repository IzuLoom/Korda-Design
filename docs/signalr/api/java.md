# Java server API

**SR-API · revision 1 · candidate** · ASP.NET Core [v11.0.1](https://github.com/dotnet/aspnetcore/tree/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/server/Core/src). This contract defines the exported declarations, ownership and behavior of `io.github.izuloom.korda:signalr` in `modules/signalr`. [Spring MVC](../contracts/spring.md) is a separate consumer. A host supplies authenticated HTTP exchanges, endpoint definitions and executors. The server produces HTTP or socket writes, typed callbacks and local completion stages.

`source_audited` covers [defaults](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/server/Core/src/HubOptionsSetup.cs), [caller context](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/server/Core/src/HubCallerContext.cs), [single-client results](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/server/Core/src/ISingleClientProxy.cs) and [groups](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/server/Core/src/IGroupManager.cs). Java signatures, local limits and explicit registration are Korda decisions. Runtime verification is `not_run` until implementation.

## Declaration rules

Use the Java 25 toolchain with `--release 17`. Unless a section specifies otherwise, the package is `io.github.izuloom.korda.signalr`. Each public top-level declaration has its own file. Blocks use Java signature notation with bodies omitted. Class constructors are private unless listed. Interface methods are public abstract unless marked `default` or `static`. Nested interfaces, records and enums are public static. Standard record canonical constructors, accessors, value equality, hash and string methods and enum `values()` and `valueOf(String)` are included. No public fields or additional overloads. Types resolve to `java.lang`, `java.util`, `java.util.concurrent`, `java.time`, `java.math`, `java.nio.ByteBuffer`, this package and its `spi` subpackage.

All references, collection entries, stages and emitted values MUST be non-null except the successful value of `CompletionStage<Void>`. Use `Optional.empty()` for absence. Reject null synchronously with `NullPointerException`, malformed arguments with `IllegalArgumentException` and invalid local lifecycle transitions with `IllegalStateException` before changing state. A server-side asynchronous failure completes its returned [CompletionStage](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/concurrent/CompletionStage.html) exceptionally with `HubFailure`. Return observation-only stages. Mutating or cancelling a derived future MUST NOT affect the operation. Use the explicit cancellation or abort API. No checked exceptions.

Copy nested collections and arrays on entry, return immutable snapshots and clone array results. Copy in iteration order for lists and maps. Compare keys by exact Java string equality unless specified. Strings contain only Unicode scalar values. Redact payloads, claims, credentials, headers, identifiers and exception details in diagnostics and all record string representations. Record equality includes every component, using content for binary data. No implicit object mapping, reflective method discovery, service injection into wire arguments, native handles, Spring, Jackson or MessagePack classes in this API. Core package `internal` and all descendants are private to the artifact.

## Values and explicit codecs

```java
public sealed interface HubValue {
    enum Null implements HubValue { INSTANCE }
    record Bool(boolean value) implements HubValue {}
    record Text(String value) implements HubValue {}
    record Int(BigInteger value) implements HubValue {}
    record Decimal(BigDecimal value) implements HubValue {}
    record Binary(byte[] value) implements HubValue {}
    record Sequence(List<HubValue> values) implements HubValue {}
    record ObjectValue(Map<String, HubValue> fields) implements HubValue {}
}
public interface HubCodec<T> {
    T decode(HubValue value);
    HubValue encode(T value);
}
public final class HubCodecs {
    public static HubCodec<HubValue> value();
    public static HubCodec<String> text();
    public static HubCodec<Boolean> bool();
    public static HubCodec<Integer> int32();
    public static HubCodec<Long> int64();
    public static HubCodec<byte[]> binary();
    public static <T> HubCodec<Optional<T>> nullable(HubCodec<T> element);
    public static <T> HubCodec<List<T>> list(HubCodec<T> element);
}
```

* `value()` preserves even explicit `Null.INSTANCE`. `text` and `bool` accept only their matching variant. Integer codecs require `Int` and an exact signed conversion in range. They encode to `Int`. `binary` copies a binary value or strictly decodes canonical standard padded Base64 text, verifies by re-encoding, and produces `Binary` on encode. `nullable` maps only explicit null to empty and rejects ambiguous nested null encodings. `list` maps `Sequence` element by element in order, including empty lists. A wrong kind, invalid range, ill-formed text or invalid custom DTO throws `IllegalArgumentException` without partial return.
* Distinguish explicit null, absent object field and no result. `ObjectValue` has unique string keys, rejects invalid keys, and preserves their exact spelling. Reject duplicate wire keys before conversion to a map. Custom codecs MUST specify required and optional fields, unknown-field policy, bounds, copy behavior and null encoding. Never instantiate a type named by a peer.
* [SR-WIRE](../contracts/wire.md) governs token size, nesting, exact numbers, UTF-8, binary conversion and per-format failures. Validate the entire outgoing frame before admission, including envelope depth. An unrepresentable number MUST fail without truncation. Instantiate no unbounded data-binding tree. Map only bounded payload nodes to values. Codecs are synchronous, reusable, thread-safe and free of blocking or side effects. Never hold a pooled input slice across a callback.

## Registration and ownership

```java
public record ServerOptions(Duration handshakeTimeout, Duration keepAliveInterval,
    Duration clientTimeout, int maximumReceiveMessageBytes,
    int maximumParallelInvocationsPerClient, int streamBufferCapacity,
    int statefulReconnectBufferBytes) {
    public static ServerOptions defaults();
}
public final class SignalRServer implements AutoCloseable {
    public static SignalRServer create(List<HubEndpoint> endpoints, ServerOptions options,
        Executor applicationExecutor, ScheduledExecutorService scheduler);
    public CompletionStage<Void> handle(Exchange exchange);
    public HubClients clients(String path);
    public HubGroups groups(String path);
    public CompletionStage<Void> shutdown();
    public void close();
}
public final class HubEndpoint {
    public static Builder builder(String path, HubAccess access);
    public String path();
    public boolean statefulReconnect();
    public boolean authenticationRefresh();
    public boolean closeOnAuthenticationExpiration();
    public static final class Builder {
        public Builder statefulReconnect(boolean enabled);
        public Builder authenticationRefresh(boolean enabled);
        public Builder closeOnAuthenticationExpiration(boolean enabled);
        public Builder lifecycle(HubLifecycle lifecycle);
        public <A,R> Builder method(String target, Arguments<A> args,
            HubCodec<R> result, HubMethod<A,R> method);
        public <A> Builder action(String target, Arguments<A> args, HubMethod<A,Void> method);
        public <A,T> Builder stream(String target, Arguments<A> args,
            HubCodec<T> element, HubStream<A,T> method);
        public HubEndpoint build();
    }
}
```

| Constructor field | Default | Accepted |
| --- | --- | --- |
| handshakeTimeout, keepAliveInterval, clientTimeout | 15 s, 15 s, 30 s | Each an integral 1…86,400,000 ms. Client timeout at least twice keep-alive. |
| maximumReceiveMessageBytes | 32,768 | 1…1,048,576 including framing |
| maximumParallelInvocationsPerClient | 1 | 1…64 ordinary calls |
| streamBufferCapacity | 10 | 1…1,024 items per upload |
| statefulReconnectBufferBytes | 100,000 | 1…16,777,216. Only used on negotiated reconnect. |

The builder is thread-confined. Setters replace the prior value and return this builder. Flags default false. Lifecycle defaults to completed no-ops. Registration adds a target permanently to that builder. Accept ASCII names matching `[A-Za-z_][A-Za-z0-9_.-]{0,127}`, fold only ASCII capitals for matching and reject a second registration even across method kinds. Reject malformed registrations immediately. `build()` takes an immutable independent snapshot. A hub used only for push MAY have no targets.

`create` snapshots a nonempty list, checks all path collisions including reserved subroutes, and activates every endpoint atomically. Require an absolute application-relative path consisting of one or more slash-separated ASCII segments matching `[A-Za-z0-9_-]+`, beginning with a single slash, no trailing slash. Match exact case. Unknown paths to `clients` or `groups` are invalid arguments. Each server has independent per-path connection and routing tables. Both hub protocols are enabled subject to transport compatibility. Flags select [replay](../contracts/reconnect.md) and [authentication behavior](../contracts/transports.md).

The server owns its sessions, queues, timer registrations and subscriptions. Borrow the references to callbacks and both executors for its entire lifetime. The host MUST supply a bounded asynchronous application executor without caller-runs fallback, a separate live scheduler and thread-safe callbacks. Never block the scheduler, connection actor or servlet I/O on user code. Dispatch handlers, lifecycle, data codecs and stream consumption on workers outside locks. Synchronous admission guards run inline and MUST be bounded and nonblocking. Rejection fails the affected work with `OVERLOADED` and releases resources. Stage continuations may run inline. Users schedule expensive continuations themselves.

`handle` dispatches one host exchange under [Host bridge](#host-bridge). `shutdown` closes admissions, terminates active and suspended connections, cancels timers, streams and pending results, and completes after disconnect notifications and transport cleanup. Return the same terminal outcome on repeats. `close` initiates this same operation without waiting. Await `shutdown` off the worker threads before stopping borrowed executors. After shutdown starts, new handles, sends and requests fail with `DISCONNECTED`. Old callbacks cannot revive a session.

## Identity, access and calls

```java
public record HubIdentity(boolean authenticated, String issuer, String tenant, String subject,
    Optional<String> userId, Map<String,List<String>> claims, Optional<Instant> expiresAt) {
    public static HubIdentity anonymous();
}
public interface HubAccess {
    boolean allowConnection(String path, HubIdentity identity);
    boolean allowInvocation(HubCall call, String target);
    default boolean allowRefresh(String path, HubIdentity previous, HubIdentity proposed);
}
public interface HubLifecycle {
    CompletionStage<Void> connected(HubConnection connection);
    CompletionStage<Void> disconnected(HubConnection connection, Optional<HubFailure> reason);
}
public interface HubConnection {
    String path();
    String connectionId();
    HubIdentity identity();
    CancellationToken aborted();
    HubClients clients();
    HubGroups groups();
    void abort();
}
public interface HubCall {
    HubConnection connection();
    HubIdentity identity();
    Optional<String> invocationId();
    Map<String,String> headers();
    CancellationToken cancellation();
}
public interface Arguments<A> {
    A decode(HubArguments args);
}
public interface HubArguments {
    <T> T next(HubCodec<T> codec);
    <T> Flow.Publisher<T> upload(HubCodec<T> codec);
}
public interface HubMethod<A,R> {
    CompletionStage<R> invoke(HubCall call, A arguments);
}
public interface HubStream<A,T> {
    Flow.Publisher<T> invoke(HubCall call, A arguments);
}
public interface CancellationToken {
    boolean isCancelled();
    Registration onCancel(Runnable callback);
    interface Registration extends AutoCloseable {
        void close();
    }
}
public final class CancellationSource implements AutoCloseable {
    public CancellationSource();
    public CancellationToken token();
    public boolean cancel();
    public void close();
}
```

1. The host authenticates outside the core. `anonymous()` means false, three empty strings, absent user and expiry, empty claims. This is the only legal unauthenticated combination. Authenticated identities require nonempty issuer and subject. Empty tenant denotes a single realm. Each claim name is nonempty and maps to a nonempty list. Never copy secrets. Require globally unique routing IDs across issuers and tenants within a path. No fallback to display names. Caller-supplied arguments, headers and tokens cannot establish identity.
2. The host invokes the core with a verified identity on every request. Reject expired credentials. Require `allowConnection` for admission and revalidate owner and authorization before attaching a transport. On opt-in refresh, require the authenticated owner tuple to match, rerun admission, then `allowRefresh`. Its default requires equal user IDs and claims. Apply a successful update atomically. Preserve the initially captured routing key. `connection.identity()` reads the current principal, `call.identity()` is a snapshot at authorization. A false result or thrown policy exception denies access. Nothing grants access implicitly. Use connection-scoped state in the application and drop it on disconnect.
3. Deliver lifecycle notifications per [SR-RUN](../contracts/runtime.md) on the logical connection. A successful handshake precedes `connected`. Await it before application dispatch. A reconnect within the window retains connection ID, callbacks and groups. `aborted` is cancelled once on terminal teardown. `abort` triggers idempotent terminal closure. `disconnected` receives an empty reason for orderly closure. Do not block a lifecycle callback on a reverse result.
4. Require `allowInvocation` for the registered canonical target before binding or invoking. `headers` are untrusted invocation metadata. `invocationId` is empty for a notification. `Arguments.decode` is a single-pass synchronous cursor operation. `next` consumes the next ordinary argument, `upload` consumes the next stream ID and returns a typed publisher. Their indices are independent. Validate both arities, all IDs and kinds before exposing any stream or running handler code. Invalid count, codec failure or surplus inputs fail binding and dispose unclaimed streams. A retained cursor fails after return. For zero arguments return a non-null marker, e.g. `args -> Boolean.TRUE`.
5. `method` produces a typed result, `action` a void completion, `stream` an ordered item sequence and terminal completion. A notification emits no completion. Synchronous throws, failed stages, publisher failures and encoding failures share the terminal race. Observe every stage, including notifications. Never serialize a Java null as an implicit result. [SR-RUN](../contracts/runtime.md) decides invocation kind mismatches, quotas, failure messages and late signals.
6. Follow [JDK 17 Flow](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/concurrent/Flow.html). Upload publishers allow one subscriber per ID. A second gets a no-op subscription then `onError(IllegalStateException)`. Saturate demand at `Long.MAX_VALUE`. Nonpositive demand terminates that subscription with `IllegalArgumentException`. Preserve item order, never emit without demand, signal at most one terminal event, never block the reader waiting for demand. A cancelled subscription drops buffered items and suppresses future signals. Request output items only with available credits. Reject unsolicited, null or concurrent items. On termination cancel outstanding subscriptions and release credits, including partial binding and cancellation before `onSubscribe`.
7. Tokens begin live. The first `cancel` atomically marks cancelled and returns true. Later calls return false. Source close cancels. Registration after cancellation runs immediately. Exactly one of removal or notification wins per registration. Registration close is idempotent and cannot interrupt a running callback. Invoke notifications once outside locks on the cancelling or registering thread, isolate callback failures and release references. Handlers SHOULD release external resources on cancellation. Connection loss past recovery, abort, stream cancellation and shutdown notify affected work. An arbitrary application stage cannot be forcibly stopped. Ignore late results and terminate uploads on call completion.

## Routing and errors

```java
public record HubAudience(Kind kind, Set<String> ids, Set<String> excludedConnectionIds) {
    public enum Kind { ALL, CONNECTIONS, USERS, GROUPS }
}
public interface HubClients {
    CompletionStage<Void> send(HubAudience audience, String target, List<HubValue> arguments);
    <R> CompletionStage<R> invoke(String connectionId, String target, List<HubValue> arguments,
        HubCodec<R> result, Duration timeout, CancellationToken cancellation);
}
public interface HubGroups {
    CompletionStage<Void> add(String connectionId, String group);
    CompletionStage<Void> remove(String connectionId, String group);
}
public final class HubException extends RuntimeException {
    public HubException(String safeMessage);
}
public final class HubFailure extends RuntimeException {
    public enum Code { INVALID_ARGUMENT, UNAUTHORIZED, NOT_CONNECTED, DISCONNECTED,
        TIMEOUT, CANCELLED, OVERLOADED, PROTOCOL, CLIENT_ERROR, BINDING, INTERNAL }
    public Code code();
}
```

* Audience IDs MUST be empty exactly for `ALL`. Other kinds select the union of matching connections, exact user IDs or exact groups. Exclude by connection ID after selection. A recipient receives at most one copy. For caller use its singleton connection ID, for others select all and exclude it. Group and user IDs are 1…256 UTF-8 bytes without control characters. Connection IDs are opaque nonempty strings. Mutations are idempotent, scoped to this path and removed on final disconnect. Group membership conveys no authority. Access to these objects is trusted server capability. Validate application ACLs before using peer input as any routing key.
* `send` accepts a nonempty client target, snapshots arguments, and reports local delivery progress per SR-RUN. Empty selection succeeds. No end-user acknowledgement is implied. A failed fan-out may have reached a subset. Never retry the whole operation implicitly. `invoke` requests one result from one live connection. Use the call-scoped `call.connection().clients()` inside a handler to participate in slot release. The timeout is 1…86,400,000 integral milliseconds. No reverse results from `connected`. A completion must match both the owner and server-generated ID. Cancellation removes the waiter and does not claim to stop an external effect.
* `HubException` explicitly permits sending a safe, nonempty single-line public message. Never expose any other exception text or client-provided error details. `HubFailure` is server-created. Its code identifies invalid input, denied policy, absent target or premature invocation, terminated session, deadline, cancellation, capacity, malformed protocol, client-declared error, codec mismatch or unexpected internal fault respectively. Details remain disabled. `TIMEOUT`, `CANCELLED`, `CLIENT_ERROR`, `BINDING` and `DISCONNECTED` complete a pending result once. Never interpret an arbitrary peer error as a trusted `HubException`.

## Host bridge

Package `io.github.izuloom.korda.signalr.spi`. This is the only cross-JAR transport interface. The adapter implements `Exchange` and `SocketWriter`. The server supplies `SocketListener`. A transport adapter is a trusted server component. Never accept a peer-supplied `HubIdentity`. The [HTTP contract](../contracts/transports.md) defines routing, quotas, deadlines and status codes.

```java
public record TransportRequest(String method, String httpVersion, String path,
    Map<String,List<String>> query, Map<String,List<String>> headers,
    boolean webSocketAvailable, boolean webSocketUpgrade, HubIdentity identity) {}
public interface Exchange {
    TransportRequest request();
    CompletionStage<ByteBuffer> readBody(int limit);
    CompletionStage<Void> start(int status, Map<String,String> headers);
    CompletionStage<Void> write(ByteBuffer bytes, boolean flush);
    CompletionStage<SocketWriter> upgrade(SocketListener listener);
    CompletionStage<Void> disconnected();
    void abort();
}
public enum Format { TEXT, BINARY }
public interface SocketListener {
    void onOpen(SocketWriter writer);
    void onFragment(Format format, ByteBuffer bytes, boolean last);
    void onClose(int code, String reason);
    void onError(Throwable failure);
}
public interface SocketWriter {
    CompletionStage<Void> send(Format format, ByteBuffer bytes);
    CompletionStage<Void> close(int code, String reason);
}
public final class BodyTooLargeException extends RuntimeException {
    public BodyTooLargeException();
}
```

1. Return one immutable snapshot per request. Method is the exact HTTP token, version the servlet protocol string, path the canonical application path. Header and query names are ASCII-lowercased. Keep order within each value list. Strip secrets and unrelated fields. Include only `accept` and `content-type` headers and `id`, `negotiateversion` and `usestatefulreconnect` query inputs after validation. Availability describes host capability independently of a validated HTTP/1.1 upgrade request.
2. Read at most once before starting output. A positive limit counts octets of the complete body. Return a read-only buffer at position zero, empty for an empty body. Fail over-limit with `BodyTooLargeException` before releasing any bytes to the core. Propagate I/O failures exceptionally. `start` sets status and headers once. Chain writes in order with at most one in flight. Empty writes with flush true MUST flush. Complete writes after container acceptance and requested flush. Completion of `handle` ends the HTTP response, including no-body responses. `disconnected` completes normally on detected peer loss or abort. On clean completion unregister its observers. `abort` is idempotent, fails pending operations and disposes the transport.
3. A successful upgrade excludes body and HTTP response operations. Invoke upgrade on the original request thread before returning from `handle`. Signal `onOpen` once and complete the upgrade stage with the same writer. This may happen reentrantly. The exchange stage tracks the physical socket. Deliver serialized fragments, preserving type until `last`. Text bytes encode UTF-8. Fragment boundaries have no hub framing meaning. Socket sends each represent one complete WS message. Borrow only the remaining buffer range, never mutate position or contents, and copy before returning from an inbound callback or retaining past an outbound stage. The engine MUST reserve bounded capacity before copying.
4. The first terminal event wins. Fail upgrade before open via its stage, signal post-open failure via `onError` and normal peer close via `onClose`. Ignore late callbacks. A writer serializes sends, rejects sends after closure and shares the first close outcome. Use a legal WebSocket close code and at most 123 UTF-8 bytes of public reason. Timeouts or I/O failures abort that transport. Never log the peer reason verbatim.

## Independent examples

Compile as separate methods in an application importing the core package, `java.util.*`, `java.time.Duration` and `java.util.concurrent.*`. This demo requires a verified principal and a host-assigned claim. Its typed echo consumes a client upload as the server result stream.

```java
static HubEndpoint chat() {
    HubAccess policy = new HubAccess() {
        public boolean allowConnection(String path, HubIdentity id) {
            return id.authenticated();
        }
        public boolean allowInvocation(HubCall call, String target) {
            return call.identity().claims().getOrDefault("scope", List.of()).contains("chat");
        }
    };
    HubCodec<String> text = HubCodecs.text();
    return HubEndpoint.builder("/chat", policy)
        .method("Echo", a -> a.next(text), text,
                (call, s) -> CompletableFuture.completedFuture(s))
        .stream("Mirror", a -> a.upload(text), text, (call, input) -> input)
        .build();
}
static CompletionStage<String> requestName(HubCall call) {
    HubConnection c = call.connection();
    return c.clients().invoke(c.connectionId(), "Name", List.of(),
        HubCodecs.text(), Duration.ofSeconds(5), call.cancellation());
}
static CompletionStage<Void> announce(SignalRServer server, String connectionId) {
    HubAudience room = new HubAudience(HubAudience.Kind.GROUPS, Set.of("room"), Set.of());
    return server.groups("/chat").add(connectionId, "room").thenCompose(ignored ->
        server.clients("/chat").send(room, "Notice", List.of(new HubValue.Text("ready"))));
}
```

## Acceptance and evolution

* **API-01** Generate Javadoc with all warnings fatal. Document purpose, restrictions, defaults, nullability, exceptions, callbacks, thread safety, ownership and cancellation at each handwritten declaration. Compare `javap -public -s` plus generic signatures, enum order, permitted types, record components and checked exceptions to this inventory. Compile independent Java 17, Java 25 and pinned Kotlin callers against the packaged JAR. Verify invalid generic handler, mutable array alias, missing field, fractional integer, null and duplicate registration controls.
* **API-02** Execute the examples with real JSON and MessagePack clients. Include cancellation before subscription, upload failure, pressure, synchronous callback completion, late result, peer error, unexpected result type, denied claims, absent user, group removal and reconnect. Verify exact output, callback counts, disposal and no cross-path delivery. Test the bridge with partial input, slow writes, close races, executor rejection and a failed upgrade. Run the [interoperability gates](../contracts/lab.md) independently.
* **API-03** Freeze source, binary and behavioral baselines separately. Review any additional public member, changed option, exception, timing, encoding or authorization semantics against old compiled and recompiled consumers. Keep protocol extensions internal until their public mapping and negative cases have a reviewed revision.
