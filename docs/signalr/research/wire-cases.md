# Reference codecs and frame vectors

**SR-WIRE · revision 2 · mechanism_verified** for the following in-memory .NET calls and Java token checks. This is the byte oracle for [wire format](../contracts/wire.md). The checks cover only reference protocol calls and token operations. See the [separate reference host run](baseline.md) for its scope. Product interoperability remains `not_run`.

## Inputs

macOS 27.2.1 arm64, .NET SDK 11.0.100, Microsoft.NETCore.App 11.0.0, fresh `net11.0` console app, no ASP.NET shared framework reference. Use the two protocol packages at 11.0.1 from NuGet with MessagePack 2.5.303. Both and their common assembly report [dotnet/dotnet d203efbcc95e6e682202de9bfe890a1bfd20a3f9](https://github.com/dotnet/dotnet/tree/d203efbcc95e6e682202de9bfe890a1bfd20a3f9). Their `OriginalRepoCommitHash` matches [aspnetcore v11.0.1](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/docs/specs/HubProtocol.md) at `eaa350d1b3433cb72cdc1c80529274914e73374e`. Observed package SHA-256 values identify these inputs.

| Microsoft.AspNetCore.SignalR package | NuGet archive SHA-256 |
| --- | --- |
| [Common](https://www.nuget.org/packages/Microsoft.AspNetCore.SignalR.Common/11.0.1) | `305ef52d01badda66d8a9e53ef86e55d4b78cb431b84e5a0f37f892fe7da1f6f` |
| [Protocols.Json](https://www.nuget.org/packages/Microsoft.AspNetCore.SignalR.Protocols.Json/11.0.1) | `63d2f72122d4c069367ca7031dc4de0b1bafdf5a9f8212e316e6628367c2c66b` |
| [Protocols.MessagePack](https://www.nuget.org/packages/Microsoft.AspNetCore.SignalR.Protocols.MessagePack/11.0.1) | `80d4e928ca080f4556496b3f72ef84e940829635c0aeae6ed2bf1d2e360cf7bd` |

## Complete reference frames

Append **one literal byte 1E** to each UTF-8 JSON cell. The hexadecimal MessagePack column already includes its length prefix. Strings have no implicit newline. These are isolated codec inputs. Repeated IDs do not describe a valid live session.

| Case | JSON before RS | Framed MessagePack |
| --- | --- | --- |
| F01 | `{"type":1,"invocationId":"i","target":"Echo","arguments":["a"]}` | `0E960180A169A44563686F91A16190` |
| F02 | `{"type":1,"target":"Echo","arguments":["a"]}` | `0D960180C0A44563686F91A16190` |
| F03 | `{"type":1,"headers":{"h":"v"},"invocationId":"i","target":"Echo","arguments":["a"],"streamIds":["u"]}` | `14960181A168A176A169A44563686F91A16191A175` |
| F04 | `{"type":2,"invocationId":"i","item":"a"}` | `07940280A169A161` |
| F05 | `{"type":2,"invocationId":"i","item":null}` | `06940280A169C0` |
| F06 | `{"type":3,"invocationId":"i","error":"E"}` | `08950380A16901A145` |
| F07 | `{"type":3,"invocationId":"i"}` | `06940380A16902` |
| F08 | `{"type":3,"invocationId":"i","result":"a"}` | `08950380A16903A161` |
| F09 | `{"type":3,"invocationId":"i","result":null}` | `07950380A16903C0` |
| F10 | `{"type":4,"invocationId":"i","target":"Echo","arguments":["a"]}` | `0E960480A169A44563686F91A16190` |
| F11 | `{"type":5,"invocationId":"i"}` | `05930580A169` |
| F12 | `{"type":6}` | `029106` |
| F13 | `{"type":7}` | `049307C0C2` |
| F14 | `{"type":7,"error":"E","allowReconnect":true}` | `059307A145C3` |
| F15 | `{"type":8,"sequenceId":1}` | `03920801` |
| F16 | `{"type":9,"sequenceId":1}` | `03920901` |

## Reproduction and observed scope

Use an empty scratch directory outside all three repositories. Keep the project and caches there. The table is a maintained fixture. Generate the probe locally from the procedure below.

```sh
export DOTNET_CLI_HOME="$PWD/.cli" NUGET_PACKAGES="$PWD/packages" TMPDIR="$PWD"
export DOTNET_GENERATE_ASPNET_CERTIFICATE=false DOTNET_CLI_TELEMETRY_OPTOUT=1
dotnet new console --framework net11.0 --no-restore
dotnet add package Microsoft.AspNetCore.SignalR.Protocols.Json --version 11.0.1 --no-restore
dotnet add package Microsoft.AspNetCore.SignalR.Protocols.MessagePack --version 11.0.1 --no-restore
dotnet restore -s https://api.nuget.org/v3/index.json
shasum -a 256 packages/microsoft.aspnetcore.signalr.*/11.0.1/*.nupkg
```

1. Supply `Program.cs` using `Microsoft.AspNetCore.SignalR` and `Microsoft.AspNetCore.SignalR.Protocol`. Implement `IInvocationBinder` returning `typeof(string)` for GetReturnType and GetStreamItemType and the one-element list `[typeof(string)]` for GetParameterTypes. Construct the corresponding messages explicitly from each row. Leave absent streamIds null. Set Headers on F03. Use `CompletionMessage.WithError`, `Empty` and `WithResult` for F06–F09, including a null payload for F09. Use `PingMessage.Instance` and `CloseMessage.Empty` for F12–F13.
2. Run `dotnet run --no-restore` after adding the following checks. For default `JsonHubProtocol` and `MessagePackHubProtocol` through `IHubProtocol`, call GetMessageBytes on each row. For every proper prefix including the empty prefix wrap it in `ReadOnlySequence<byte>`. TryParseMessage must return false with unchanged length. For the full frame concatenated with the protocol's Ping, parse once, compare message class and re-encoded bytes, then require the remaining input to parse as exactly one Ping. Observed 32 byte round trips and 666 JSON plus 141 binary prefix checks. An unknown type 99 (`{"type":99}` plus RS or `029163`) followed by Ping returned false with the unknown frame consumed, then Ping parsed normally.
3. For each protocol and versions 1 and 2 call `HandshakeProtocol.WriteRequestMessage` into `ArrayBufferWriter<byte>`, append F01, parse with TryParseRequestMessage, verify name/version, then parse F01 to exhaustion. All four pairs succeeded. GetSuccessfulHandshake returned `7B7D1E`. Both protocol objects returned true for IsVersionSupported with −1, 0, 1 and 2 and false for 3. This last observation explains the explicit positive-version guard in the Java contract.
4. Parse the differences below with the same binder. These are observations of individual protocol calls. A peer may impose additional restrictions before or after the codec.

| Input | Observed 11.0.1 result |
| --- | --- |
| Handshake `{"protocol":"bad","protocol":"json","version":1}` or `{"protocol":"json","version":1}{}` followed by RS | Selected json in both cases |
| Handshake version `"1"` as a string | InvalidDataException |
| F01 with JSON invocationId null, then with empty string | InvalidDataException for null, InvocationMessage for empty |
| F09 plus `"error":"E"`, F05 with item removed | InvalidDataException for each |
| F15 with 9223372036854775808 | FormatException |
| JSON `{"type":6}{}` plus RS, binary `82009106`, `03910600`, `049306C301` | Ping for each, including a redundant length group, an extra root byte and appended array fields respectively |
| `0C950180C0A44563686F91A161` and `039207C0` | Invocation and Close with legacy arities |
| `8080808008` and `06940380A16904` | FormatException for prefix overflow, InvalidDataException for result kind 4 |
| `07950380A16902C0` | Completion despite appended nil after void |

The Java profile rejects ambiguous roots, duplicate properties, redundant length groups and the extra void payload. Keep validation of the framing layer separate from the interpretation of a completed message. Even the reference codec can consume a frame and return false.

Repeat with the [reference runtime](baseline.md) using its `dotnet bin/Debug/net11.0/<project>.dll`. The 11.0.1 runtime produced identical frames, prefix counts and error classifications to 11.0.0 for the same probe binary.

## Independent Java token check

**mechanism_verified** on the same host with Homebrew OpenJDK 27.0.1.1 for both compilation and execution. Compile a fresh scratch probe with `javac --release 27 -Werror -Xlint:deprecation`. The rebuilt probe reported major version 71 under `javap -v`. These observed SHA-256 values identify the only two external JARs on both classpaths.

| Input | SHA-256 |
| --- | --- |
| [Jackson Core 3.1.8](https://repo.maven.apache.org/maven2/tools/jackson/core/jackson-core/3.1.8/jackson-core-3.1.8.jar) | `762caa009970e8c35527fcc2cfbde50afed0d6a195ee4a7fac22d80fea72c471` |
| [msgpack-core 0.9.12](https://repo.maven.apache.org/maven2/org/msgpack/msgpack-core/0.9.12/msgpack-core-0.9.12.jar) | `261e78e32227d298f25c328aecd532a789d487d8073f97ba9b6aa6dbe41a2be3` |

Read F01–F16 from this table, one pair at a time. Use a `JsonFactory` with `StreamReadFeature.STRICT_DUPLICATE_DETECTION` and explicit empty ObjectReadContext and ObjectWriteContext. Copy each token with `copyCurrentEventExact` into a UTF-8 generator and compare the original JSON bytes. For these small trusted binary fixtures verify the first byte equals the remaining length. Unpack the top-level array count, repack the count and each contained value, then require end-of-input and byte equality. Generic unpackValue is used solely on these fixed trusted fixtures. Production uses [bounded traversal](../contracts/wire.md#framing-and-bounded-parsing).

In `MessagePack.DEFAULT_UNPACKER_CONFIG` disable both str/bin conversions, set both malformed and unmappable actions to `CodingErrorAction.REPORT` and cap strings at 32,768 bytes. Observed all 16 JSON and 16 binary bodies identical after round trip. JSON keys `x` and `\u0078` in the same object failed with StreamReadException. Binary `A1FF` and `C40161` requested as strings failed with MessageStringCodingException and MessageTypeException respectively.

Run `jdeps --multi-release 27 --print-module-deps` on each JAR separately. Jackson Core reported `java.base`. msgpack-core reported `java.base,jdk.unsupported`. The probe used the full JDK with no module overrides. Launch a fresh JVM per row and retain standard error separately. Each JVM exited successfully with the same 32 byte comparisons and three expected rejections.

| JVM options | Observed standard error |
| --- | --- |
| Defaults | A terminal deprecation warning for `sun.misc.Unsafe.arrayBaseOffset` in msgpack-core's `MessageBuffer` initializer |
| `-Dmsgpack.universal-buffer=true` | Empty |
| `--sun-misc-unsafe-memory-access=deny` | The initializer printed an `UnsupportedOperationException` for `arrayBaseOffset` before falling back to the universal buffer |
| `--sun-misc-unsafe-memory-access=deny -Dmsgpack.universal-buffer=true` | Empty |

The fallback is visible in `javap -c -p org.msgpack.core.buffer.MessageBuffer` against the pinned JAR. The host can select the universal buffer before class initialization. These results cover token operations only. Java Hub codec execution, packaged consumers and Native Image remain outside this probe.
