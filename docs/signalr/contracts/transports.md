# HTTP connections and transport lifetime

| Field | Value |
| --- | --- |
| Contract | `SR-HTTP` |
| Revision | 2 |
| Status | `candidate` |
| Baseline | [dotnet/aspnetcore v11.0.1](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/docs/specs/TransportProtocols.md) at `eaa350d1b3433cb72cdc1c80529274914e73374e` |
| Evidence | `source_audited` for the pinned behavior. Java execution and interoperability are `not_run`. |
| Implementation | `implementation_authorized: false` |

## Boundary and precedence

This contract defines a single server process serving one or more registered hub
paths. Each connection needs affinity to that process for its entire lifetime.
A restart invalidates every reservation and detached connection. Clients on a
different node MUST negotiate again after lookup failure. A public connection
ID is never an authentication credential.

The Java 27 build targets `--release 27`. The core implementation package is
`io.github.izuloom.korda.signalr.internal.transport`. Its `TransportEngine`
MUST own routing, reservation, lookup, attachment, request serialization,
transport deadlines and disposal. The [host bridge](../api/java.md#host-bridge)
and [Servlet adapter](spring.md) own HTTP parsing, credentials, actual sockets,
asynchronous writes and container cancellation. The engine receives a sanitized
`Exchange` and completes its stage once the exchange ends. It MUST release all
request references then, including the original long poll request. A logical
connection retains only immutable identity and endpoint data, bounded byte
queues, state and the [hub session](runtime.md).

The [dispatcher](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/Internal/HttpConnectionDispatcher.cs),
[negotiation codec](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections.Common/src/NegotiateProtocol.cs)
and [dispatcher tests](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/test/HttpConnectionDispatcherTests.cs)
resolve ambiguities in the baseline prose. In particular the field is
`useStatefulReconnect`, the prose's `useAck` has no effect, and concurrent
HTTP sends serialize. Java-specific restrictions below are intentional
compatibility boundaries. Changes to route selection, wire fields, deadlines,
admission or loss behavior require a revision and another interoperability review.

## Request admission

Let `P` be the exact, case-sensitive path of one registered endpoint, for
example `/chat`. It has one leading slash, one or more slash-separated
`[A-Za-z0-9_-]+` segments and no trailing slash.
[Route mapping](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/ConnectionEndpointRouteBuilderExtensions.cs)
gives the following operations. Query keys used by SignalR match without ASCII
case sensitivity. Values of `id` are opaque and case-sensitive. Parse them once.
Ignore unrelated fields such as a poll cache buster. The Java host MUST reject
malformed encoding, duplicate reserved keys, ambiguous credentials and paths
that become a different route after decoding or normalization before dispatch.

| Method and path | Operation | Identifier |
| --- | --- | --- |
| `POST P/negotiate` | Reserve one connection | Server-generated |
| `GET P` with an explicit `text/event-stream` entry in the parsed `Accept` list | Server-Sent Events (SSE) | Required |
| `GET P` with a validated HTTP/1.1 WebSocket upgrade | Full duplex WebSocket (WS) | Optional on first open only |
| Other ordinary `GET P` | Long Polling (LP) | Required |
| `POST P` | Send raw bytes to an SSE or LP connection | Required |
| `DELETE P` | End LP | Required |
| `POST P/refresh` | Replace credentials when enabled | Private v1 token required |

Upstream selects SSE before WS and LP. The Java profile rejects simultaneous
SSE and WS requests with 400 to avoid an ambiguous upgrade. Wildcards alone
select no SSE stream. The adapter MUST reject malformed WebSocket upgrade
markers or conflicting
`Sec-WebSocket-*` headers before they can become an ordinary poll. A separate
`Upgrade: h2c` offer on a GET carries no WebSocket intent and still permits
ordinary routing.
ASP.NET also dispatches extended `CONNECT`. This contract makes no HTTP/2 WebSocket
upgrade claim. An unsupported method reaching a mapped route yields 405.
An unmapped path, including disabled `P/refresh`, yields 404. Preflight is a
host operation with no connection lookup, allocation or mutation.

The following checks MUST precede allocation, lookup side effects, upgrading
or cancelling any current reader.

1. Use HTTPS or WSS in production. Trust scheme and host forwarding only from
   configured proxies. The host MUST compare browser origins against explicit
   permitted origins including scheme and effective port, also on upgrades.
   An empty allowlist denies every request carrying an Origin header.
   CORS alone cannot enforce WebSocket origin policy. For a permitted
   cross-origin credentialed request echo exactly its origin, vary on `Origin`
   and allow credentials only by policy. Never combine a wildcard with
   credentials. Limit preflight to the route's methods and permitted headers
   including required authorization and SignalR client headers. Apply CSRF
   protection for ambient credentials. Missing origin grants no authentication.
2. Authenticate each request using the host. A query `access_token` is a
   browser exception only when explicitly enabled for WS or SSE GET on a hub
   route over TLS. Require one nonempty value with no competing credential.
   Never accept it for negotiation, LP, refresh, sends or deletion. Strip it
   and authorization
   and cookie headers before handing the exchange to the core. Enforce
   `HubAccess.allowConnection` on each request. A required credential missing,
   invalid or expired yields 401. An unauthorized principal or disallowed
   origin yields 403. Do not redirect to login or echo credentials.
3. Bind the reservation to the endpoint instance and stable identity on
   negotiation. Validate the same tuple on first attach and every later use.
   Direct WS uses its own authenticated request. Java requires an unchanged
   authentication bit, issuer, tenant, subject and routed `userId`. Anonymous
   access requires explicit host policy. A token alone MUST NOT cross an
   identity or endpoint boundary.

Access logs, metrics, traces, exception messages and proxy logs MUST exclude
raw URLs with queries, connection tokens, credential material, bodies and
claims. This also covers v0 IDs. Use an independent correlation value. All
secret-bearing JSON responses MUST carry `Cache-Control: no-store`.

## Negotiation and lookup

`POST /chat/negotiate?negotiateVersion=1` with no body produces HTTP 200,
`Content-Type: application/json` and a byte-accurate `Content-Length`. Encode
one compact UTF-8 object with no record separator. The following example has
all transports available and two illustrative independent values.

```json
{"negotiateVersion":1,"connectionId":"AAAAAAAAAAAAAAAAAAAAAA","connectionToken":"BBBBBBBBBBBBBBBBBBBBBA","availableTransports":[{"transport":"WebSockets","transferFormats":["Text","Binary"]},{"transport":"ServerSentEvents","transferFormats":["Text"]},{"transport":"LongPolling","transferFormats":["Text","Binary"]}]}
```

* Missing `negotiateVersion` selects 0. Parse a supplied value as a signed
  decimal 32-bit integer with surrounding whitespace allowed. Above 1 selects
  1. This contract accepts 0 and 1. This is independent of the hub handshake
  version. A v0 object includes `"negotiateVersion":0` and omits
  `connectionToken`. The client supplies `id=connectionId` for v0 and
  `id=connectionToken` for v1 on every subsequent request.
* Invalid, empty or overflowing input yields HTTP 200 with only
  `{"error":"The client requested a non-integer protocol version."}`.
  Below the minimum yields only
  `{"error":"The client requested version '-1', but the server does not support this version."}`
  with the actual parsed integer substituted. Neither case allocates a slot.
  The upstream minimum can additionally disallow version zero.
* Preserve the example's order. This contract enables all three transports,
  subject to host capability. Omit WS when
  `TransportRequest.webSocketAvailable()` is false. A normal negotiate
  request itself has no upgrade flag. Emit neither `url` nor `accessToken`.
  Redirecting to an external service is outside this server profile.
* Emit `"useStatefulReconnect":true` only for a true request value (trimmed,
  case-insensitive), server opt-in, version 1 and available WS. Omit the field
  otherwise, including invalid booleans. The pinned dispatcher checks only
  the option and request flag. Java requires a distinct private token and
  a viable transport. The [TypeScript client](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/clients/ts/signalr/src/HttpConnection.ts)
  enables this feature only when selecting WS. A fallback to SSE or LP
  permanently disables it for the new connection.
* Include `tokenLifetimeSeconds` only under the refresh rules below. Extra
  fields MUST NOT change either identifier or imply a completed handshake.

Follow the [connection manager](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/Internal/HttpConnectionManager.cs)
and [manager tests](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/test/HttpConnectionManagerTests.cs).
Generate 16 cryptographically random bytes per identifier and encode as 22
unpadded base64url characters. Generate the v1 secret independently. Reject
equality or collisions and retry before publication. Publish atomically under
the endpoint and lookup token. Never fall back to a v1 public ID or silently
create a connection for an unknown supplied token. A syntactically valid token
from a different endpoint gets the same 404 as a nonexistent one. On failed
response delivery remove any unclaimed reservation. If delivery is uncertain
the inactive deadline bounds retention.

## State, concurrency and bounds

The [server capacity rule](architecture.md#capacity-and-invariants) admits
4,096 combined reservations, live, detached and draining connections. Acquire
one permit
before allocating a token for a negotiation or direct WS upgrade. On saturation
return 503. Reuse that permit for all polls and eligible replacements. Return
it once on failed setup or final removal.

A reservation is transport state only. The first successful activation binds
the transport permanently and starts exactly one hub session. Core state
follows the [connection context](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/Internal/HttpConnectionContext.cs)
and [dispatcher options](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/HttpConnectionDispatcherOptions.cs)
with these explicit Java ownership rules.

| State | Admitted transitions and result |
| --- | --- |
| Reserved | First authorized GET selects WS, SSE or LP and enters attached. Expiry removes an unused reservation without a hub callback. |
| Attached | One active output reader. LP response completion moves to between polls. Unexpected eligible WS loss moves to detached. SSE loss, terminal close or fatal error enters closing. |
| Between polls | The same LP connection accepts POST, DELETE and another poll. An admitted poll enters attached. Inactivity enters closing. |
| Detached | Only an eligible WS replacement can restore attached state. Timeout, explicit terminal failure or expiry enters closing. |
| Closing | Revoke all session access, cancel input and ordinary timers, finish any claimed output under its deadline and release the session once. Only LP can retain a final unread response. |
| Draining LP | Allow one authorized GET for terminal output only. Claim, expiry or shutdown removes that capability. A draining entry has no route to a live session. |
| Removed | No lookup or revival. A later reconnect requires a new negotiation or direct open. |

The engine MUST serialize state changes per logical connection. Separate the
logical lifetime, physical WS epoch and LP poll generation. A poll change
does not change the hub epoch. Reserve one attachment or replacement at a
time under a short critical section. Revalidate the state, identity revision
and generation before publishing. Retired callbacks MUST NOT deliver bytes,
advance another reader, end a replacement, change deadlines or release a
new owner's buffer. No network operation, host policy, user callback or
asynchronous wait may run under the registry lock or a state lock.

**Deadlines.** Use monotonic elapsed time for transport timers and UTC for
ticket expiry. The [inactive timeout](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/ConnectionOptionsSetup.cs)
is 15 seconds from reservation, last LP response completion or WS detachment.
An attached poll instead has a [90 second wait](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/LongPollingOptions.cs).
POST, refresh, rejected attempts and failed replacements MUST NOT reset the
inactive timer. Check deadlines during admission as well as on scheduled
expiry so a late timer cannot revive a slot. The earliest applicable terminal
deadline wins. Only initial activation starts the 15 second hub handshake
deadline once. The [hub defaults](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/server/Core/src/HubOptionsSetup.cs)
apply unless overridden in `ServerOptions`. After success the hub owns its
15 second keep-alive and 30 second client timeout, including the first inbound Ping rule. LP advertises
inherent keep-alive and suppresses periodic server Ping. A poll or HTTP body
alone never counts as a hub Ping. See the
[hub context](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/server/Core/src/HubConnectionContext.cs).

**Flow control.** In each direction use a 65,536 byte pause threshold and
32,768 byte resume threshold. Charge retained slices by byte ownership and
bound both waiting work and the in-flight write. The hub's default 32,768 byte
inbound message limit, HTTP body limit and default
[100,000 byte replay threshold](reconnect.md)
are separate checks. One HTTP payload can hold several hub messages. A single
hub message split across requests is still subject to its own limit. Feed
complete outgoing frames up to SR-RUN's 65,536 byte limit in order. Pause
when a complete frame would exceed the available credit. Resume when at or
below the low threshold with room for the next frame. Never drop a prefix
to make a write fit. Reserve space for one in-flight SSE event separately.
An input of N bytes expands to at most `8 × N + 10` bytes with line framing.
Enforce that bound on the formatter and release its scratch space after flush.

Each connection MUST have one ordered outbound writer. Retain immutable data
until the matching asynchronous completion, then release exactly once on
success, failure or cancellation. Borrowed input expires at callback return.
Consume immediately or copy before queuing. Suspend intake where possible.
An unsuspendable WS fragment that cannot be admitted MUST fail the connection
rather than silently truncate it. A physical write with no completion within
10 seconds is a terminal send failure. Cancel pending writes and abort any
committed response. Time spent waiting for an LP client is governed by the
inactive timer. Distinguish normal shutdown, timeout, overload and peer loss
in diagnostics without secret values.

## WebSocket open, loss and replacement

The [WebSocket transport](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/Internal/Transports/WebSocketsServerTransport.cs)
accepts either a negotiated id or a direct upgrade. An absent `id` permits
skipping negotiation only for WS. Java rejects an explicitly empty `id` as
missing on a token-bearing request, avoiding unintended direct creation.
A direct connection receives a fresh internal v0-style identifier, no
negotiation response, no private token, no explicit refresh and no resume.
Both paths MUST perform the [wire handshake](wire.md) on first activation.

1. Validate and claim the slot synchronously before the host's upgrade
   deadline. Invoke `Exchange.upgrade` on the request thread once. On a
   successful HTTP/1.1 upgrade the container emits 101 with the standard
   upgrade headers and no HTTP entity. Start the physical writer on
   `onOpen`. A failed first upgrade retires the claim and releases its
   resources. Use a fresh negotiation for another transport after binding.
2. Deliver text and binary fragments in order as bytes. Neither the WS
   message boundary nor `last` terminates a hub record. The handshake
   itself is UTF-8 JSON followed by `0x1e`, including when carried as binary.
   The session publishes the selected protocol, version, active transfer format
   and stateful flag before enqueueing success. Register the logical session
   only after successful handoff. For MessagePack
   the successful handshake may therefore be a binary WS message containing
   `7b 7d 1e`. Subsequent sends use text for JSON and binary for MessagePack.
   WS protocol Ping and Pong are independent of hub Ping.
3. Resume requires all of endpoint opt-in, positive negotiation, v1 private
   token, WS, a successful version 2 hub handshake and a still-live runtime
   reconnect feature. A version 1 hub handshake disables resume. Loss before
   a complete handshake, a peer Close frame, server shutdown, protocol
   failure, send timeout, revocation or terminal hub Close MUST invalidate
   the connection. A normal WS close uses 1000, internal failure uses 1011.
   Send no exception detail. Bound the closing handshake to
   [5 seconds](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/WebSocketOptions.cs), then abort.
   A local abnormal-loss indication such as 1006 is never sent on the wire.
4. On eligible abrupt physical loss, fence the old epoch before calling
   `detach`. Preserve the logical connection, identity, invocations, groups
   and replay state. A replacement uses another WS upgrade at the same `P`
   with the same private `id` during the 15 second window. Repeat authorization
   and applicable refresh policy. A competing eligible upgrade can supersede
   an apparently live socket after these checks. Invalidate the old writer,
   stop its intake and detach it before releasing replacement traffic.
   If a replacement claim is already in progress return 409. Java uses
   generation fencing so the Servlet request thread need not block waiting
   for a stale socket callback.
5. On a successful replacement install one fresh writer and increment the
   epoch. Run `resume` with that writer before ordinary sends. Feed inbound bytes to
   `receive` concurrently once the epoch is installed. Waiting for replay
   completion before accepting peer Sequence or Ack can deadlock. No second
   handshake, connection callback or public ID is issued. [SR-ACK](reconnect.md) owns Sequence,
   acknowledgements, duplicate suppression, replay and failure handling.
   Discard any incomplete transport fragment from the retired socket.
   An upgrade failure before installation leaves the original detached
   deadline unchanged. A distinct eligible loss of an installed replacement,
   even during replay, starts a new 15 second window. An explicit replay
   failure is terminal. SR-ACK's shorter five-second progress deadlines
   take priority. A terminal runtime resume failure retires the slot.
   A fresh negotiation after removal starts a new logical connection with no
   replay guarantee.

On terminal WS close retire the token before attempting any final hub frame.
Call `HubSession.end(cause)` once. Let the writer flush the final frame or
reach its deadline before requesting socket shutdown. Never wait for input
or enqueue another frame on a retired epoch.

## Half-duplex transports

### Server-Sent Events

The [SSE transport](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/Internal/Transports/ServerSentEventsServerTransport.cs)
responds 200 with `Content-Type: text/event-stream`,
`Cache-Control: no-cache,no-store`, `Pragma: no-cache` and
`Content-Encoding: identity`. Disable response buffering and compression.
Immediately write and flush the three bytes `3a 0d 0a` so EventSource opens
before the client POSTs its handshake. Keep the response open without a
content length. Every send MUST flush a complete unnamed event.

Follow the [formatter](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/ServerSentEventsMessageFormatter.cs).
Preserve the UTF-8 payload and its hub record separators. Split on LF, strip
a preceding CR from a pre-LF segment when its byte length exceeds one, retain
empty segments including a trailing one, prefix each segment with `data: `,
terminate with CRLF and add one final CRLF. The length condition reproduces
the pinned formatter for a segment consisting solely of CR. An empty formatter
input produces CRLF alone. The transport does not emit empty buffer reads.
For example `{}\x1e` becomes `data: {}\x1e\r\n\r\n`. Two records may share
an event. An SSE event MUST NOT introduce a hub record separator or split a
UTF-8 code point. Never add EventSource IDs, retry metadata or base64 framing.

Only text is available. A MessagePack handshake gets the text handshake error
specified by [SR-WIRE](wire.md) and a final flush, then EOF. After headers are
committed the HTTP status remains 200. End on disconnect, close or deadline.
There is no `Last-Event-ID` recovery or reattachment.

### Long Polling

All LP GET responses, including failed lookups, MUST carry
`Cache-Control: no-cache, no-store`, `Pragma: no-cache` and
`Expires: Thu, 01 Jan 1970 00:00:00 GMT`. Follow the
[poll reader](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/Internal/Transports/LongPollingServerTransport.cs).
A pending poll is the only reader of the outbound byte queue.

| Poll outcome | Response and ownership |
| --- | --- |
| First activation | Immediately flush 200, `application/octet-stream`, `Content-Length: 0`. Never wait for hub bytes. |
| Data claimed | Return 200, `application/octet-stream`, exact byte length and available raw bytes in order. No JSON wrapper or base64. |
| Empty wait reaches 90 seconds | Return 200, `text/plain`, `Content-Length: 0`. Leave the logical connection alive. |
| Replaced empty poll or final empty read | Return 204 with no entity. A 204 MUST NOT include `Content-Length`. |
| Peer abort | Release that reader and complete its stage. There is no HTTP response to the departed peer. |
| Internal failure before commit | Return 500 with an empty body and terminate. After commit abort the exchange. |

After the first empty response the client POSTs the handshake and polls
again. Handshake success for LP means enqueueing the response in the bounded
transport queue. Logical registration MUST NOT wait for consumption by the
next poll. A poll may carry the handshake response and subsequent messages.

Allow one queued successor per active poll. Reject a further concurrent
successor with 409 while the first replacement is still pending.
An authorized overlapping poll cancels the previous wait, waits asynchronously
for that reader to retire, then installs its own generation. If the retiring
reader already owns a batch, let that one write finish under the send
deadline. Never send 204 after committing data. If cancellation wins before
claim, the bytes stay queued for the next poll. After an ambiguous delivery
or aborted committed write do not replay the batch. Ordinary LP and SSE have
no acknowledgement or loss recovery. Only a completed poll with no successor
starts the inactive timer. Terminal output follows the rules below.

#### One final LP response

The [upstream completion path](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/src/Internal/HttpConnectionDispatcher.cs#L423-L452)
can leave LP inactive after writing data, so a client can poll after the
application ends. Java bounds this behavior to one final batch. In particular
a handshake POST can fail while the client has no pending GET. Removing every
lookup immediately would lose the handshake error.

1. On a terminal handshake error or server-initiated Hub Close with viable
   output, atomically retire the session and reserve the final LP response
   under the same endpoint and token. Keep at most one drain entry and one
   waiting reader per connection. Stop input, credential updates,
   reconnect, routing and application dispatch immediately. Later POST,
   DELETE, refresh and non-LP attachment attempts see a removed connection.
   Complete pending input cancellation and
   lifecycle cleanup independently of the final GET. Keep the capacity permit
   until the last response releases its bytes or the drain expires.
2. Seal the unclaimed, already accepted transport bytes in order, including
   any successful handshake still queued, followed by the one terminal frame.
   A failed handshake emits its error alone. Never append Hub Close to it.
   The existing 65,536 byte LP queue and one reserved terminal frame of at
   most 65,536 bytes bound the batch. Transfer ownership of the immutable
   slices. No application, invocation, subscription or runtime writer remains
   reachable through this entry. A poll arriving during sealing may wait for
   the seal under the same deadline. Do not expose a transient 404 between
   retirement and publication.
3. Give any current empty poll priority, then its already authorized successor
   if the current poll owns a different batch. Otherwise allow one later LP GET
   on the identical path and lookup key. Revalidate host admission, the
   authenticated owner, claims and expiry before releasing bytes. For an
   explicitly anonymous endpoint, a new reader must still pass the original
   anonymous policy and present the private v1 token. Anonymous v0 may finish
   an already admitted poll only. Without one, discard the anonymous v0
   batch immediately. A changed owner or unauthorized request cannot consume
   the batch or extend the deadline. Never run credential renewal during drain.
4. After any earlier claimed write finishes, atomically remove the drain
   lookup and assign the sealed batch to exactly one eligible reader. Return
   200 with `application/octet-stream` and the exact byte length. A second
   GET while a reader is reserved gets 409. After claim it gets 404.
   A previously admitted empty losing poll ends with 204.
   Neither an aborted winner nor an ambiguous write creates a second chance.
   If there is no terminal output to deliver, finish an empty pending poll
   with 204 and remove the entry immediately.
5. Expire unread output 15 seconds from terminal retirement. Recheck that
   deadline at claim. Keep the 10 second send deadline for a claimed batch.
   A DELETE admitted while live, credential revocation or expiry, shutdown,
   physical write failure and transport abort discard unread output
   immediately. Never arm a drain after one of those termination causes.
   Finish any remaining uncommitted empty poll with 204, cancel timers,
   clear the saved identity and batch, and release each lease and permit once.

### Upload and termination

`POST P?id=…` accepts application bytes, including a handshake and several
records in one body or a partial record continued in a later POST. Java
admits only an activated SSE or LP connection. The upstream dispatcher can
write to a reserved pipe before attachment. This contract rejects this ordering
with 409 to avoid unowned queued data.

* Take one FIFO write permit per connection before calling
  `Exchange.readBody(65536)`. Allow 16 waiting requests with unread bodies
  per connection and fail excess work with 503. Start a 10 second absolute
  read deadline on permit acquisition. On timeout, call `Exchange.cancelRead()`, return
  408 if writable and admit zero bytes. A late callback cannot affect the
  next owner. These are Java limits. Check the declared and actual length,
  including chunked input.
  Reject more than 65,536 bytes with 413 and admit zero bytes. Java adds
  this per-request cap and whole-body check to the upstream streaming copy.
  The hub message limit still applies independently.
* Validate state and owner again when the complete body arrives. Feed the
  exact bytes in order to `HubSession.receive` under the current epoch.
  Empty sends succeed without fabricating an input frame. Never interpret
  form data or transcode text. A successful 200 has an empty `text/plain`
  response. It confirms input admission only. No hub result is implied.
  Concurrent requests MUST NOT interleave their bytes. If the client retries
  after losing the 200, duplicate effects are possible.
* Release the permit on every exit, including peer abort, disposal and
  decoder failure. A failed body read before admission contributes no bytes.
  Never requeue an already admitted prefix. Observe disconnects even when
  waiting for another writer or flow control.
* `DELETE P?id=…` is LP only. After checking ownership, atomically enter
  closing, revoke new admission, complete an empty outstanding poll with
  204, initiate asynchronous cleanup and return 202 with empty `text/plain`.
  A repeated DELETE after removal returns 404. A completed claim follows
  the one-writer rule above. DELETE never refreshes identity.

## Authentication renewal

`HubEndpoint.Builder.authenticationRefresh`,
`closeOnAuthenticationExpiration` and `statefulReconnect` default to false
independently. The [refresh cases](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/test/HttpConnectionDispatcherTests.AuthenticationRefresh.cs)
cover explicit renewal, implicit replacement and races. Enabling refresh
registers `POST P/refresh?id=…`. Use the host-authenticated replacement
identity. Do not read a principal or token from a JSON body, issue a new
credential or rotate the connection token. Explicit refresh requires v1.
An LP poll or stateful replacement may also refresh implicitly when enabled.
Initial attachment establishes the initial identity after owner checks.
Ordinary sends, DELETE and other GETs cannot update authorization.

1. Check expiry and the stable owner tuple first. The host supplies an
   immutable `HubIdentity` with an optional expiration. The Java profile
   keeps routing fixed even if an upstream custom policy could permit
   migration. A mismatch cannot evict the current owner. With refresh
   disabled, retain the connection identity and authorize each HTTP request
   separately.
2. Snapshot the identity revision, active epoch and expiration. An older
   finite expiration than the current finite expiration is stale. Ignore
   stale updates. An identical implicit refresh bypasses the extra callback.
   Changed claims at the same expiration require a decision. Invoke
   `HubAccess.allowRefresh(path, previous, proposed)` outside locks. By
   default both claims and user ID must match. A thrown callback fails closed.
3. Revalidate the snapshot, epoch, expiry and connection state before acting
   on either acceptance or denial. A superseded decision has no effect,
   including a stale denial. A removed slot yields 404. Serialize successful
   `HubSession.refresh(epoch, identity)` with invocation admission and publish
   the new immutable identity and deadline atomically. Already admitted calls
   keep their snapshot. Subsequent authorizations see the new one.
4. Explicit policy denial leaves the existing connection alive. An implicit
   additional-policy denial returns 403 JSON `permission_change_rejected`
   and ends the connection only if the rejected revision is still current.
   A stable owner mismatch instead returns the plain 403 below. Enabling
   close on authentication expiration makes the current finite expiration
   terminal even while detached. Cancel superseded timers by revision.
   With that flag off an established socket can outlive the ticket. Each
   later HTTP exchange still requires currently valid credentials.

Explicit success, including a skipped stale update, returns 200 JSON `{}`
or `{"tokenLifetimeSeconds":120}`. Match the dispatcher by computing the
hint from the authenticated request's expiry, even on skipped refresh.
Negotiation includes the same optional property when refresh is enabled.
For a positive finite remaining lifetime truncate to whole seconds and cap
at 2,147,483,647. Less than one second can yield zero. Otherwise omit the
field. The hint grants no extension. Upstream optionally caps ticket lifetime
relative to now and rejects native Windows identities with 400
`windows_identity_not_supported`. The Java host supplies effective expiry
and portable identities only. The SPI exposes neither a Windows handle nor
a separate maximum-lifetime option.

## HTTP failure contract

Apply admission first. Then resolve the requested operation, required id,
endpoint lookup, owner, transport and active state before mutating the slot.
After response commitment a failure can only finish or abort that exchange.
Never append a second HTTP error to a stream. The following table defines
UTF-8 `text/plain` bodies, with no newline. Empty means zero bytes. Java
normalizes the unknown WS token response to the same media type as other
lookups, for which the upstream WS branch leaves the type unspecified.

| Before commitment | Status | Exact body |
| --- | --- | --- |
| Malformed or ambiguous request, body read failure | 400 | Empty |
| Missing required id | 400 | `Connection ID required` |
| Unknown, removed, expired, cross-path token or v1 public ID | 404 | `No Connection with that ID` |
| Lost activation or send race with disposal after lookup | 404 | Empty |
| Owner changed on ordinary exchange | 403 | `The user associated with this connection changed.` |
| Requested transport unavailable | 404 | `WebSockets transport not supported by this end point type` with the actual transport name substituted |
| Changing bound transport | 400 | `Cannot change transports mid-connection` |
| Duplicate SSE or ordinary WS, pending replacement conflict, send before attach | 409 | Empty |
| POST to WS | 405 | `POST requests are not allowed for WebSocket connections.` |
| DELETE on a non-LP connection | 400 | `Cannot terminate this connection using the DELETE endpoint.` |
| Other method on a mapped route | 405 | Empty |
| Active body read timed out | 408 | Empty |
| Upload above the Java cap | 413 | Empty |
| No capacity for new work | 503 | Empty |
| Unexpected internal failure | 500 | Empty |

Refresh uses `application/json` with `{"error":"CODE"}` and the code below
instead of plain transport errors after host admission. These codes are
literal strings. An unsupported method still returns the plain 405.

| Condition | Status | Code |
| --- | --- | --- |
| Disabled handler reached directly | 404 | `refresh_disabled` |
| Missing or empty id | 400 | `missing_connection_token` |
| Unknown private token, wrong path or removed connection | 404 | `connection_not_found` |
| v0 or direct WS lookup using its public id | 400 | `unsupported_negotiate_version` |
| Stable owner changed | 403 | `user_changed` |
| Additional permission policy denied | 403 | `permission_change_rejected` |

## Evidence and acceptance

Source review on Darwin arm64 used Git 2.56.1. In a local checkout of
`dotnet/aspnetcore`, verify the tag and inspect the exact baseline with
the following commands. Re-run against the same commit before comparing
a changed behavior.

```sh
revision=eaa350d1b3433cb72cdc1c80529274914e73374e
test "$(git rev-parse 'v11.0.1^{commit}')" = "$revision"
git show "${revision}:src/SignalR/common/Http.Connections/src/Internal/HttpConnectionDispatcher.cs"
git grep -n -E 'PostSendsToConnectionInParallel|StalePoll|CloseTimeout|UseStatefulReconnect' "$revision" -- src/SignalR/common/Http.Connections/test
```

Use the linked dispatcher and manager cases plus the pinned
[negotiation](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/test/NegotiateProtocolTests.cs),
[WS](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/test/WebSocketsTests.cs),
[SSE](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/test/ServerSentEventsTests.cs),
[formatter](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/test/ServerSentEventsMessageFormatterTests.cs)
and [LP](https://github.com/dotnet/aspnetcore/blob/eaa350d1b3433cb72cdc1c80529274914e73374e/src/SignalR/common/Http.Connections/test/LongPollingTests.cs)
tests as behavioral references. The following are required Java gates,
currently `not_run` because this candidate has no implemented server.
Exercise the engine with scripted exchanges, controlled clocks and forced
callback ordering. Repeat wire cases against a real host and pinned clients
under [SR-LAB](lab.md). Compare the full response, byte stream, residual
state and observed callbacks. Record intentional differences separately.

| Case | Stimulus and required observation |
| --- | --- |
| HTTP-01 | Negotiate absent, 0, 1, 2, -1, blank, non-integer and overflow. Check exact fields, lengths and errors. Turn WS capability off. Inject a random collision. Confirm independent v1 secrets and zero allocations on errors. |
| HTTP-02 | Exercise every error row, duplicate parameters with mixed casing, expired credentials, path alias, second endpoint, v1 public ID and empty id. Failed claims never replace an authorized reader. |
| HTTP-03 | Open direct and negotiated WS. Split the handshake and coalesce the next message. Verify JSON and MessagePack reply formats, v1 disablement, one callback, normal Close, premature EOF, send timeout and close timeout. |
| HTTP-04 | Verify immediate SSE comment and headers before the first POST. Test empty, LF, CRLF, trailing LF, multi-byte UTF-8 segmented per byte and multiple records. Assert MessagePack refusal, second reader conflict and release on disconnect. |
| HTTP-05 | Assert initial empty LP, POST handshake, binary batch, empty timeout, overlap before and after data claim, peer abort, concurrent DELETE and repeated DELETE. Check 200 versus 204, zero duplicate drains and no timer reset by stale completion. |
| HTTP-06 | Post parallel identifiable payloads. Force timed out, aborted, truncated, empty, 65,536 and 65,537 byte uploads with and without lengths, plus a split oversized hub message. Assert FIFO order, no partial body admission, bounded memory and recovery of every permit. |
| HTTP-07 | Test preflight, credentialed CORS, untrusted WS origin, absent origin, cookie CSRF, header/query conflict, query token per transport and secret redaction including reverse proxy logs. Verify rejection precedes allocation. |
| HTTP-08 | Exercise every refresh code, explicit denial versus implicit termination, same expiry changed claims, stale poll, newer replacement winning while an older callback denies, finite/subsecond/unbounded TTL and expiry at detach. Verify stable routing and subsequent invocation identity. |
| HTTP-09 | Disconnect an eligible v2 session and resume on the same token. Race two upgrades, late old data, old error, lost replay, timeout and final Close. Assert one active epoch, concurrent inbound Sequence handling, ordered replay and no second handshake. Check inactive time just before, at and after 15 seconds. |
| HTTP-10 | Exercise the 4,096-slot ceiling and both watermarks, slow clients, rejected executor work, timer expiry, cancellation during upgrade and shutdown with active, detached and unused slots. Assert no leaked tokens, claimed buffers, requests, timers, sessions or pending stages. |
| HTTP-11 | With no pending LP GET, POST a bad handshake and fetch its error once. Repeat with queued success and a terminal Hub Close. Race a GET during sealing, two authorized readers, a foreign owner, refresh, DELETE, abort after claim and the 15 second deadline. Try anonymous v0 and v1 separately. Check byte order, one winner, immediate retirement of user routes and zero retained state. |
