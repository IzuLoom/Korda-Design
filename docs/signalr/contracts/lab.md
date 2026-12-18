# Reproducible compatibility laboratory

**SR-LAB · revision 2 · candidate** · SignalR-Java-01 · `implementation_authorized: false`

[SR-ARCH](architecture.md) defines the two libraries. The [reference record](../research/baseline.md)
fixes the provenance of the Microsoft server, clients and tests. This contract
defines a non-shipping test boundary. Qualification is `not_run` for Java.
The purpose is to detect a defect even if the Java reader and writer make
the same mistake.

## Independent paths

| Peer | Source directory under `tests/signalr/` | Observable interface |
| --- | --- | --- |
| Reference | `dotnet/ReferenceHost/` | Microsoft.NET.Sdk.Web, Kestrel with official hubs and authentication. Accept only loopback, OS-assigned ports. |
| .NET driver | `dotnet/Driver/` | Console application using public HubConnection APIs. An independent codec command reads and writes protocol vectors through Microsoft implementations. |
| Second consumer | `ts/` | Node client with an explicit JSON or MessagePack protocol. Run the same supported behavioral scenarios, ensure transport choice is visible. |
| Binary fixtures | `vectors/` | Reviewed input catalog and a deterministic, source-keyed fixture generator. No copies of upstream classes. |
| Fault harness | `raw/` | Standalone Java 27 test client and loopback relay using JDK HTTP/WebSocket and a controlled stream endpoint. Inject logical frames and faults outside the official client. |
| Java peers | `spring-host/` | Separate Gradle consumer builds for Boot and plain MVC. Host code depends only on published APIs. |
| Coordinator | `build.gradle.kts` and `src/` | Run discovery, fixture checks, fork management, comparison, reports. JUnit tests open real sockets. |

Compile the two .NET processes with SDK 11.0.101, target `net11.0`, disable
roll-forward and require framework version 11.0.1. Use exact 11.0.1 NuGet pins
for the client and MessagePack. Check in global.json, NuGet lock files and
a package-lock with Node 24.23.0 and `@microsoft/signalr` plus
`@microsoft/signalr-protocol-msgpack` at 11.0.0. Restore in locked mode.
Compare actual loaded versions, package integrity and source IDs to expected
inputs. Dependency omission, incompatible package or substitution is an error.
Use the official [functional hubs](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/clients/csharp/Client/test/FunctionalTests/Hubs.cs)
as the reference for `/default`, and the [TS hub](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/clients/ts/FunctionalTests/TestHub.cs)
for `/testhub`. Separate endpoints avoid overloading Stream. Both Java
hosts must register the same application operations. Never expose fault
controls, test authorization keys or observation APIs in either product JAR.

Enable stateful recovery explicitly on both hosts for `/default`, `/lab`,
`/authRefreshHub` and `/testhub`. The latter deliberately extends the
Microsoft TS fixture. Keep it off on `/lab2` and `/default-nowebsockets`.
Enable refresh on `/authRefreshHub` only. Keep Echo, Counted, Gate, AskClient
and all group operations on the same `/lab` connection. Ensure TS CustomObject
preserves the exact member names `Name` and `Value` through explicit DTO
metadata for both encodings, matching the upstream
[TS host settings](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/clients/ts/FunctionalTests/Startup.cs).
No change to general-purpose JSON policy is implied.

The other lab consumers are isolated projects in `consumers/` that resolve
Maven POMs independently of Gradle module metadata. Run Java 27 consumers, an
external Kotlin 2.5.0 caller targeting JVM 27 and an adapter-only transitive lookup. Kotlin is
a consumer compatibility probe, outside both product JARs. Put the optional
AOT host in `native/`. Each selector gets its own Gradle project cache,
build directory or disposable source checkout, plus private child build roots.
Never run parallel Gradle invocations writing to the same project outputs.

## Inputs and run isolation

Call `:signalr-lab:prepareRun -PsrRun=<absolute-file>` once per clean checkout.
The task owns staging and the manifest. Stage both publications into a new
local Maven repository outside the checkout using one Gradle invocation.
Require a clean tracked revision, an empty run directory below a caller-owned
temporary root, no symbolic path components inside that root, and no remote
publication destination. A second producer for the same directory fails.
Write a temporary manifest and atomically rename after hashing all files.
Consumers load it read-only. A new run gets a new directory, even at the
same revision. Verification tasks take `-PsrRun` as their only run selector.

The UTF-8 JSON object below specifies the field set. Bracketed values stand
for actual data. Reject duplicate keys, unknown fields, missing files and
out-of-root paths. Hashes use lowercase hex. All paths except `upstreamRoot`
are relative to the manifest directory. One publication row per regular
artifact or descriptor, including both source and Javadoc JARs. Checksums
and repository metadata are inventoried as auxiliary files.

```json
{
  "schema": 1,
  "runId": "<uuid>",
  "korda": "<40-hex>",
  "upstream": "eaa350d1b3433cb72cdc1c80529274914e73374e",
  "upstreamRoot": "<absolute-verified-checkout>",
  "version": "0.1.0-sr.<40-hex>",
  "repository": "repo",
  "files": [{"path":"repo/<relative-file>","bytes":1,"sha256":"<64-hex>"}],
  "tools": {"gradle":"9.8.1","java":"<vendor+build>","dotnetSdk":"11.0.101","framework":"11.0.1","node":"24.23.0"},
  "producer": {"os":"<os>","arch":"<arch>"},
  "seed": 114514,
  "fixtures": "<64-hex>",
  "locks": "<64-hex>"
}
```

Populate `tools.java` with the JDK 27 vendor and full runtime version from
the actual producer. Check every mandatory Java process against this value
and [SR-ARCH](architecture.md) before accepting its results. Reject a mismatch
even if all application assertions pass.

Use `UPSTREAM` to locate the verified reference tree. Compute each set digest
by sorting repository-relative POSIX paths by UTF-8 bytes. Hash the concatenation
of each file's lower-case SHA-256, one ASCII space, path and LF. `fixtures`
covers all tracked files in `tests/signalr/vectors/`. `locks` covers each tracked
Gradle dependency lock, verification metadata, `packages.lock.json`, `global.json`
and `package-lock.json` for the new modules and lab. Reject symlinks, duplicate
paths and control characters. Read the Git object and compare the working bytes.
Rehash the manifest and every file before and after every independent consumer.
Resolving the Korda group from a sibling project, included build, local cache,
alternate repository or path outside the verified set fails. Check class
protection-domain code source and hash the loaded JAR. Maven and Gradle may
cache a byte-identical verified copy inside their isolated run directories.

Consumers write only `results/<selector>/<attempt-uuid>/`. Use isolated HOME,
Gradle user home, Maven local repository, NUGET_PACKAGES, npm cache, test
certificates, ports, work directories and temporary files. Allocate one
process tree per peer and profile. Pass credentials via private ephemeral
files. Bind TLS to localhost and loopback SANs with a private test CA installed
only for these processes. Redact query strings and never disable trust checks.

## Observation and comparison

1. Freeze the case inventory before starting Java. A row identifies a stable
   case and variant, source SHA, relative path, blob ID, method and data row
   or contract gate, applicability, exact inputs, direction, expected events,
   postcondition and applicable intentional deviation. A change in source ID,
   row count or coverage requires review. Dispositions are `execute`,
   `negative`, `local-policy` and `upstream-internal`. Only the last may
   omit an execution and requires the equivalent externally observable test
   or an explanation of why there is none.
2. A process writes a single readiness JSON line with its run nonce, PID,
   profile, actual loopback URI, runtime versions and loaded library hashes.
   Match the spawned PID and a per-process 128-bit challenge through an
   authenticated lab-only endpoint before sending test traffic. Distinguish
   host role, boot mode and client identity. Fail a substituted server even
   when its behavior is identical. Separate diagnostic output from control.
3. For each scenario run the identical driver first against the reference,
   then against each candidate with the same script and input. Use fresh
   sessions. Force one transport and protocol per cell, except for explicit
   fallback tests. Observe the actual HTTP negotiation, transfer type, hub
   version, request sequence and replies. Verify client-to-server bytes with
   an independent reader. Verify Java-produced output with the Microsoft
   reader. Do not use a decoder from the candidate to decide both directions.
4. A lab relay terminates only private test TLS. Reassemble hub records
   before dropping, duplicating or delaying a selected frame. Forward the
   original bytes in unaffected directions. Record a barrier event before
   injecting a fault and acknowledge the resulting cut. Inject TCP loss
   without a graceful close for resume tests. No reachability outside the
   allowed loopback peer pair. A missed trigger fails the test.
5. Emit UTF-8 JSON Lines. Each observation carries `runId, attempt, case,
   variant, source, step, processRole, profile, transport, encoding, hubVersion,
   direction, connectionAlias, invocationAlias, event, ordinal, payloadDigest,
   frameLength, splitOffset, faultPhase, outcome, errorClass, dispatchCount,
   cancelled, resourceDelta, elapsedNanos`. Use JSON null only for inapplicable
   observations. Record SHA-256 of each sanitized input and result stream and
   bind the summary to the exact manifest, driver and peer hashes. Record the
   first divergent event, expected and actual values, reproduction seed and
   all previous attempts. Never export raw traces or credentials.
6. Compare exact frame bytes for normative fixtures including terminators,
   prefixes and selected encoding. For independent serializer output compare
   parse results when different field order, legal escaping or equivalent
   integer widths are permitted. Preserve null versus absent, headers,
   scalar types, numeric range, arrays, stream order, terminal count and
   dispatch effects. Compare canonicalized objects recursively after sorting
   keys by scalar value. Never coerce strings, numbers or booleans.
7. Assign generated connection IDs and invocation IDs aliases bijectively in
   order of observation within direction. Require freshness or identity
   according to the case. Preserve all equality relationships. Remove only
   physical port, nonce, cryptographic randomness and absolute timestamps.
   Verify expiry and deadline windows before replacing times. Compare allowed
   unordered recipients as multisets, ordered writes per connection and causal
   edges across peers. No blanket sorting of traces. Require public error
   class, HTTP status, closure and delivery semantics. Exact error text is
   required where fixed by contract. Never accept secret or stack leakage.
8. Every peer exit, cancellation and timeout has a cleanup assertion. Use
   monotonic deadlines of 60 s for process readiness, 15 s for ordinary
   effects, the specified protocol deadline plus 5 s for deliberate timeout
   cases and 10 s to stop each peer. Kill any remaining owned process tree
   and fail the case. Deterministic timer tests also exercise one tick before,
   exactly at and one tick after expiry without sleeps. Terminate timers,
   subscribers and sockets before the next case.

## Required coverage

For each of the five pairs in the [reference run](../research/baseline.md)
exercise both Spring profiles on Java 27 with both official consumers.
Include Echo, streaming, shutdown and an authentication denial on both
WebSocket encodings for each host. Exercise indirect transport
restrictions with raw requests. SSE with binary must fail selection. Test
both stateful modes on WebSocket. On ordinary reconnect require fresh state.
On resume require the same logical connection and contiguous replay.
Run HTTP-only failures without a WebSocket dependency and handshake failures
without entering user code. Independently exercise revocation, cross-tenant
denial and malformed traffic. A profile may be marked unsupported only for
a documented inapplicable combination, never for a missing tool.

A required verdict needs a nonempty exact inventory match, no skips, no
unexpected differences, successful negative controls and cleanup, and the
same artifact digest throughout. An infrastructure failure is `blocked`,
a behavior mismatch is `failed`. Both prevent qualification. Report optional
AOT capability separately. Passing reference tests establishes the expected
behavior of the reference only.
