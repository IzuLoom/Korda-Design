# Architecture and delivery boundaries

**SR-ARCH · revision 2 · candidate** · SignalR-Java-01 · `implementation_authorized: false`

The [baseline](../research/baseline.md) fixes the ASP.NET Core 11.0.1 source,
tools and observed reference behavior. The [registry](index.json) fixes every
contract revision. Capitalized requirements bind the Java implementation and
its tests. A passing documentation build validates references only.

## Product decision

An application hosts one or more ASP.NET Core SignalR compatible hub paths.
Its regular .NET client connects without a Korda client dependency. Support
negotiation 0 and 1, direct WebSockets, JSON and MessagePack Hub versions 1 and
2, calls and client results, upload and download streams, cancellation,
keep-alives, close, negotiated stateful WebSocket recovery and opt-in
authentication refresh. Support all five legal pairs in [SR-LAB](lab.md).
Implement users, groups, explicit application authorization and targeted
delivery inside one live process. The execution model is single-owner per
connection. A proxy in front of multiple instances MUST keep every HTTP
exchange for that connection on the initiating instance.

An application registers methods with typed functions and explicit codecs.
The framework MUST NOT discover hub methods by reflection, compile an
expression, generate a proxy at runtime, inspect Java parameter names or
deserialize type names from the network. This removes the need for an
annotation processor. The Spring container can use its normal bean machinery.
Expose the same transport SPI to a plain Java host. Spring MVC and Boot are
the two supplied host entry points. A reactive publisher at the API boundary
uses JDK Flow. No Reactor runtime, STOMP broker, SockJS endpoint, Netty server,
database, native library, Java device client or vendor SDK is required by core.

Keep business recovery separate. A message ACK only releases replay memory.
An application that may charge a card or start a job persists a command key
and a receipt under its own transaction rule. After a new connection it must
recheck access, query by that key and reconcile an uncertain effect before
retrying. Store no business command, shell access or tenant routing policy
in the library. No compatibility claim covers a provider's service redirects,
classic SignalR, cross-node connection recovery or future protocol versions.

## Java release policy

Support one Java feature release at a time, the latest generally available
JDK. This revision selects **JDK 27**. Use the same patched GA build for
the SignalR Gradle daemon, compiler, Javadoc, test forks, Spring hosts and
independent consumers within a run. Record its vendor and full build.
Reject early-access builds, preview features and a different feature
version. Never fall back to an older toolchain. When the next GA ships,
replace the selection in one reviewed change, update the class-file checks,
rerun the full matrix and rebind Plan. Do not add a compatibility lane.

## Binary and source layout

Use the existing [Korda wrapper and settings](https://github.com/IzuLoom/Korda/blob/4f124b9ea4c0015abdfe4a4ec412b696699fccd1/settings.gradle.kts).
Declare three additional Gradle projects. Leave the MXC plugin, module and
release selector intact. Add `signalrJava = "27"` to the version catalog.
Use `val feature = libs.versions.signalrJava.get().toInt()` for all three projects,
`java.toolchain.languageVersion.set(JavaLanguageVersion.of(feature))` and
`tasks.withType<JavaCompile>().configureEach { options.release.set(feature) }`.
Require `--release 27`, class-file version 71.0 and Gradle API and runtime
variants with `org.gradle.jvm.version=27`. Use UTF-8, `-parameters`, reproducible JAR ordering,
no timestamps, Gradle dependency locks and reviewed SHA-256 verification for
new inputs. Use Java for the entire library, fixtures and JUnit tests. Reserve
Kotlin for Gradle and CI logic inside the build. The isolated external
Kotlin consumer targets JVM 27. C# and TypeScript are isolated official-client
test consumers. Maintain accurate English Javadoc on every handwritten Java
method and constructor, including internal ones. Keep product documentation
in source. Place no prose, raw logs or upstream source mirrors in Korda.

| Project | Directory | Published surface or purpose |
| --- | --- | --- |
| `:signalr` | `modules/signalr` | `io.github.izuloom.korda:signalr` with public API and transport SPI |
| `:signalr-spring` | `modules/signalr-spring` | `io.github.izuloom.korda:signalr-spring` with an API dependency on core. One adapter JAR provides explicit MVC import and conditional Boot configuration. |
| `:signalr-lab` | `tests/signalr` | Test orchestrator, reference hosts and independent consumers. No publication. |

Both library projects use `java-library`, `maven-publish`, their own
`components["java"]`, source and Javadoc JARs and the same immutable local
version `0.1.0-sr.<full-lowercase-korda-sha>` for qualification. Use
`0-SNAPSHOT` only for normal developer builds. Keep the Gradle project names
equal to artifact IDs. Ship no shaded dependencies. POMs and Gradle metadata
must resolve in an unrelated checkout without the parent build. No signing
key, tag, Central upload or release number allocation is part of this scope.

Use dedicated aliases in the current catalog. Never move MXC's Jackson pin.

| Configuration | Exact inputs |
| --- | --- |
| Core implementation | `tools.jackson.core:jackson-core:3.1.8`, `org.msgpack:msgpack-core:0.9.12`. Streaming tokens only. |
| Spring | [SR-SPRING](spring.md) defines the scopes. Match Spring Framework 7.1.0 and Boot BOM 4.2.0 with Servlet 6.1, WebSocket 2.2, Tomcat 11.0.27. Boot must be absent in the MVC-only linkage test. |
| Both test suites | Existing JUnit BOM 6.1.3, Jupiter and Platform Launcher. Use JDK-provided time and concurrency interfaces. |
| Runtime | JDK 27 only. Measure Spring AOT on this JVM separately. Attempt Native Image only with a JDK 27 toolchain that accepts the same sealed JARs. Both measurements are optional. |

## Composition and file boundaries

Under `src/main/java/io/github/izuloom/korda/signalr/` place each named type
in its matching file. Mirror packages under `src/test/java/`. No package split
across JARs. Consumers access only the declarations in [SR-API](../api/java.md)
and [SR-SPRING](spring.md). Implementation types crossing internal package
boundaries can be public in Java and must be excluded from API signatures
and generated consumer Javadoc. Use no reflection to cross package boundaries.

| Owner | Surface | Responsibility |
| --- | --- | --- |
| API | Root declarations, `spi/`, `internal/binding/` | Validate immutable endpoint descriptors, codecs, access callbacks and arguments. Delegate lifecycle and I/O through a single server facade. |
| Wire | `internal/wire/` | [SR-WIRE](wire.md) incremental reader and encoder. Decodes owned values and complete boundaries, never calls handlers. |
| HTTP | `internal/transport/` | [SR-HTTP](transports.md) reservations, exchange validation, transport epochs, deadlines and byte I/O. |
| Hub | `internal/runtime/` excluding its replay subpackage | [SR-RUN](runtime.md) lifecycle, directory, method dispatch, stream demand, cancellation and control. |
| Replay | `internal/runtime/replay/` | [SR-ACK](reconnect.md) per-session sequence accounting, retransmission and capacity. |
| Spring | Adapter project | Translate container events to the public SPI. Install a single server for all declared endpoints. |
| Lab | Independent consumer trees | Drive real HTTP and official clients. Never import an implementation package or use a project classpath for artifact tests. |

### Internal integration boundary

The three `internal.wire` subpackages are `frame` (reader, encoder, results,
message model, length and handshake code), `json` and `pack` (one body codec
each). Test packages mirror these names. Under `internal.runtime` use
`session` for HubSession, dispatch, worker coordination and application-facing
server assembly, `routing` for HubDirectory, and `replay` for ReplayWindow
and ReplayPump. These directory assignments refine the package roots in
the individual contracts. The public and SPI declarations do not move.

Freeze these seams with the first executable tests. The API owner supplies
the immutable catalog reader under `internal.binding`. Given a path and
folded target it returns an optional descriptor with exactly the original
argument reader, method kind, callback and optional return codec. It performs
no host callbacks. The dispatch owner calls it only on the registered path.
Use one isolated compilation unit for all core packages to avoid a published
dependency cycle.

| Private seam | Inputs and output | Who supplies it |
| --- | --- | --- |
| `BodyCodec.read` | A bounded read-only ByteBuffer containing exactly one unframed body. Return a decoded WireMessage or Skipped, or a typed SR-WIRE failure. Reject trailing data. | Frame owner declares. JSON and pack each implement it. |
| `BodyCodec.write` | One immutable WireMessage, outbound body budget. Return owned bytes without framing. Enforce the final framed limit in WireEncoder. | Same codec pair |
| `SessionFactory.open` | Endpoint, immutable identity, logical ID, physical epoch, negotiated flags, writer and a terminal callback. Return one HubSession. No user callback until handshake. | HTTP declares the port. Session assembly implements it. |
| `TransportEngine.handle` | One SPI Exchange. Return the exchange completion stage as specified in SR-API. It may outlive the initiating servlet call. | HTTP implements. Server facade delegates. |
| `ServerAssembly` | Construct from the same four inputs as SignalRServer.create. Bind both BodyCodecs, SessionFactory, scheduler, per-path HubDirectory and TransportEngine. Expose handle, clients, groups and shutdown with the facade signatures. | Session owner implements. API owner constructs once after validation. |

The mailbox events and the outbound writer contract are in SR-RUN. Provide
recording doubles only under test roots. Do not publish an incomplete service,
install throwing fallback methods in production or admit a fake to a consumer run.

### Integration sequence

1. `SignalRServer.create` snapshots the catalog and options. Reject invalid
   descriptors before accepting requests. Allocate one dispatcher, one endpoint
   directory per path and a server-local connection registry. The caller owns
   both executors. Shutdown and registration are linearized against each other.
2. `handle(exchange)` enters TransportEngine. It resolves the path, validates
   the host identity, and reserves, finds or upgrades an attachment according to
   SR-HTTP. Each accepted logical connection has a stable object identity.
   Attachment epoch increases on replacement. Old callbacks release only their
   own resources. A stale close cannot delete a new writer.
3. On first attach initialize one HubSession with immutable path and endpoint,
   identity, negotiated flags, connection ID, options, monotonic clock and
   a transport output port. Feed bytes into its serialized mailbox in arrival
   order. A partial frame consumes bounded space. A complete handshake selects
   the wire codec once. Queue its response before publishing the connection
   and never lose a coalesced first invocation. No dispatcher sees raw HTTP.
4. The session validates direction, binding and authorization, runs callbacks
   off the I/O thread and posts completion, cancellation and timeouts back to
   the same mailbox. The directory snapshots eligible recipients. Each target
   owns its encoding, backpressure and cancellation. A callback cannot hold a
   registry lock or write directly to a socket.
5. For each outbound message create one immutable framed representation per
   destination. Charge limits before queue insertion. SR-ACK owns retention
   and the reconnect barrier. Transport owns write completion. Redelivery
   consumes the original frame without assigning a second sequence number.
   A sent message and a confirmed business result are separate facts.
6. On timeout or close, compare owner and epoch, stop new admissions, run the
   appropriate detach or terminal path exactly once and release all charged
   bytes, timers, pending results and group registrations. Shutdown completes
   after callbacks reach their specified terminal state. No method closes or
   shuts down an application-owned executor.

### Capacity and invariants

Enforce SR-API options, SR-RUN mailbox and stream limits, SR-ACK retention and
SR-HTTP transport budgets independently. A smaller applicable bound wins.
Count bytes after UTF-8 encoding, before dispatch. Sharing a byte array cannot
avoid logical queue accounting. Never reserve by an untrusted declared length.
Set a process ceiling of 4,096 combined reservations, attached, detached and draining
connections per server. Acquire one permit atomically before publishing a
reservation or direct upgrade. Reject overflow before allocating a token with
HTTP 503 and an empty body. Existing polls and replacements reuse their permit.
Every failed allocation, timeout, terminal shutdown or release returns it exactly
once. The host additionally limits ingress per principal and total memory.

Use a monotonic source for elapsed time and UTC wall time only for external
credential expiry. Inject these and ID entropy through internal constructors
for repeatable tests. Production IDs come from a cryptographically secure
source. Never use an attacker-selected identifier as allocation size, class
name, metric dimension or destination URI. Redact IDs, headers, claims,
payloads and query strings. Count active reservations, connections, retained
bytes, queued sends, group entries, callbacks and timer registrations in
test-observable internal snapshots. A terminal snapshot must return to baseline.

### Compatibility and change control

A new public member or altered default requires an API diff and both external
consumer runs. Changes to protocol, security decisions, ordering or bounds
require new positive, negative, cross-version and cleanup cases. A different
result from Microsoft must be mapped to an explicit documented restriction or
corrected before acceptance. Never update the expected result from Java output.
Maintain a new revision whenever a committed contract's meaning changes.
Only the [laboratory contract](lab.md) and Plan evidence establish what ran.
