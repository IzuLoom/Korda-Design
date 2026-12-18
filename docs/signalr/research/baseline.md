# SignalR-Java-01 source and execution record

## Immutable scope

Inspected on 2026-12-18. The target is ASP.NET Core SignalR, independent of
classic ASP.NET SignalR, Azure service redirects and the hosting language.
Use the [v11.0.1 tree](https://github.com/dotnet/aspnetcore/tree/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR).
A version bump requires rerunning the reference, comparing specifications, code
and cases, classifying each change, advancing affected contracts and rebinding
the task graph. Do not infer client support from a server NuGet version.

| Source audited | What the implementer must derive |
| --- | --- |
| [Hub protocol](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/docs/specs/HubProtocol.md) and [transport specification](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/docs/specs/TransportProtocols.md) | Direction, handshake, framing, transfer format and negotiation. Use the pinned HTTP implementation to resolve obsolete examples. |
| [Connection dispatcher](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/Internal/HttpConnectionDispatcher.cs) and [C# connection](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/clients/csharp/Http.Connections.Client/src/HttpConnection.cs) | Version zero versus one, token secrecy, direct WebSocket versus stateful negotiation, endpoint handling. |
| [Hub settings](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/server/Core/src/HubOptionsSetup.cs) and [context](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/server/Core/src/HubConnectionContext.cs) | Handshake and ping 15 s, client timeout 30 s, inbound limit 32 KiB, upload buffer 10, reconnect conditions. |
| [Dispatcher](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/server/Core/src/Internal/DefaultHubDispatcher.cs) and [typed proxy](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/server/Core/src/Internal/TypedClientBuilder.cs) | Observable call semantics. CLR discovery, dynamic proxy generation, DI scopes and exception types stay private to ASP.NET. |
| [C# functional cases](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/clients/csharp/Client/test/FunctionalTests/HubConnectionTests.cs) and [hubs](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/clients/csharp/Client/test/FunctionalTests/Hubs.cs) | Official suite boots its own server. Port externally visible assertions into a driver with a replaceable base URI. |
| [TS setup](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/clients/ts/FunctionalTests/ts/Common.ts) and [runner](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/clients/ts/FunctionalTests/scripts/run-tests.ts) | Jest receives HTTPS then HTTP base URI separated by a semicolon. The outer runner starts its own host. Preserve certificate validation in the new driver. |
| [JDK downloads](https://www.oracle.com/java/technologies/downloads/) and [Gradle 9.8.1](https://docs.gradle.org/9.8.1/release-notes.html) | JDK 27 is the current GA release. The wrapper supports it as both daemon and toolchain. |
| [Spring Boot 4.2 baseline](https://docs.spring.io/spring-boot/4.2/system-requirements.html) and [4.2.0 BOM](https://repo.maven.apache.org/maven2/org/springframework/boot/spring-boot-dependencies/4.2.0/spring-boot-dependencies-4.2.0.pom) | Boot 4.2.0 supports JDK 27. Framework 7.1.0, Tomcat 11.0.27, Servlet 6.1, Jackson BOM 3.1.8, JUnit 6.1.3. |

## Reference-only smoke run

`mechanism_verified` on macOS arm64. The [Microsoft release manifest](https://builds.dotnet.microsoft.com/dotnet/release-metadata/11.0/releases.json)
identified the ASP.NET Core 11.0.1 osx-arm64 runtime archive. Verified SHA-512
`d634f6bfd21cf29d682d94b31f461fc685697c83940be764d5d37dd67b48cba118bc3dc0d09345c308ff72a6a78c0cd1eabb3264c7e98f5990e14ae23a071ad6`
before extraction. SDK 11.0.100 compiled the temporary application. Both
`Microsoft.AspNetCore.App` and `Microsoft.NETCore.App` actually ran at 11.0.1.
The qualification environment uses SDK 11.0.101 to match that patch throughout.

To reproduce in an empty temporary directory, create a `net11.0` Web SDK
application and add `Microsoft.AspNetCore.SignalR.Client` and
`Microsoft.AspNetCore.SignalR.Protocols.MessagePack` at 11.0.1. Use
`dotnet build`, then the extracted runtime's `dotnet bin/Debug/net11.0/<project>.dll`.
Register SignalR with MessagePack, bind Kestrel to `http://127.0.0.1:0` and
map `/default` with stateful reconnect allowed. Implement Echo(string) as
identity and Stream(int n) as the asynchronous sequence from 0 through n−1.
Use the assigned URI after StartAsync. In each row build a new official
HubConnection with exactly one transport, add MessagePack only on binary rows
and request stateful reconnect on WebSocket rows. Start and invoke `eCHO`
with the scalar sequence U+624B U+673A U+0020 U+1F315 U+001E, then consume
Stream(3) to completion and dispose the connection.

| Actual pair | Echo, including final U+001E | Stream |
| --- | --- | --- |
| WebSockets / JSON | exact | 0, 1, 2 then end |
| WebSockets / MessagePack | exact | 0, 1, 2 then end |
| ServerSentEvents / JSON | exact | 0, 1, 2 then end |
| LongPolling / JSON | exact | 0, 1, 2 then end |
| LongPolling / MessagePack | exact | 0, 1, 2 then end |

POST to `/default/negotiate` returned 200 with version, connection ID and
transports. Adding `?negotiateVersion=1&useStatefulReconnect=true` also
returned a separate connection token and the stateful flag. Three fresh direct
ClientWebSockets sent a JSON handshake plus RS for versions 1, 2, 3 respectively.
The first two received an empty object plus RS. Version 3 received a handshake
error naming the version and protocol plus RS. This exercise never interrupted
a live connection. It provides no evidence of replay, fault recovery, Java
acceptance, Native Image or production capacity. See the separate
[wire probe](wire-cases.md) for framing evidence.

## Host and product baseline

The [Korda build](https://github.com/IzuLoom/Korda/tree/4f124b9ea4c0015abdfe4a4ec412b696699fccd1)
uses Gradle 9.8.1 and a dedicated MXC toolchain. Its [title selector](https://github.com/IzuLoom/Korda/blob/4f124b9ea4c0015abdfe4a4ec412b696699fccd1/.github/ci/title.mjs)
builds MXC tasks from host arrays. A future SignalR scope needs its own selection
flag and job. Routing SignalR through those arrays would invoke MXC. Preserve
the existing [Gradle launcher](https://github.com/IzuLoom/Korda/blob/4f124b9ea4c0015abdfe4a4ec412b696699fccd1/.github/ci/gradle.mjs)
and rate-limit handling. Documentation CI does not build these modules.

### JDK 27 build probe

`mechanism_verified` on macOS arm64 with Homebrew OpenJDK 27.0.1.1. Export
the pinned Korda tree to a disposable directory, point `JAVA_HOME` and
`PATH` at that JDK and disable Gradle toolchain auto-detection and download.
With cached build dependencies, run the wrapper offline. Confirm the launcher
and daemon with `./gradlew --version`. List `projects :mxc:tasks --all` before
and after adding three test projects with the paths, catalog alias and
compiler settings in [SR-ARCH](../contracts/architecture.md). Add a trivial
Java entry point checking `Runtime.version().feature() == 27` in each project.
Use the Java library and Maven Publish plugins with Javadoc and source JARs.

The root `assemble checkAll --dry-run` completed. The lab class compiled.
Both temporary library builds generated Javadoc with warnings fatal and
published test coordinates to a scratch file repository. Both JAR entry
points ran on 27.0.1.1. Each `javap -verbose` reported 71.0 and both API
and runtime variants in each Gradle module file declared JVM 27. These were
synthetic inputs. No product was built or qualified. See the independent
[declaration](../api/java.md), [token](wire-cases.md) and
[Servlet](../contracts/spring.md) probes for the other JDK 27 observations.
