# device-client-jdk public Java declarations

DEV-C01 revision 4 · declaration revision 2 · `io.github.izuloom.korda:device-client-jdk:0.1.0` · Java 25 baseline. Public dependency `io.github.izuloom.korda:device-contracts:0.1.0`. Jackson Core 3.3.0 remains internal.

These are signature specimens only. Throwing bodies carry no implementation meaning. Use each description as the Javadoc contract for all listed members and inherited value accessors. Record components are final by value. Local nulls fail synchronously with NullPointerException, invalid shapes with IllegalArgumentException and invalid lifecycle with IllegalStateException. Transport operations fail through DeviceException as specified in DEV-C01. No public peer-selection, deserializer, worker-thread or credential defaults.

## Profile

Choose a configured absolute WSS authority and authenticated endpoint. Require an explicit hostname, no fragment, user information or query, no credential-bearing path and no redirects. maxBytes is the maximum assembled UTF-8 message size 8192…65536. maxCalls is active logical work, 1…64. A host wanting all permitted capacity supplies 65536 and 64. Expose only the type name in diagnostics.

```java
package io.github.izuloom.korda.device.jdk;

import io.github.izuloom.korda.device.Endpoint;
import java.net.URI;

public record Profile(URI uri, Endpoint instance, int maxBytes, int maxCalls) {}
```

Verification · DEV-T01, DEV-P02, DEV-P05.

## CredentialProvider

Provide a fresh, short-lived audience-bound handshake proof for the exact configured instance on initial connection and controlled refresh. The connector closes each returned Evidence and erases any copies when the handshake settles. No caching beyond the handshake. A rejected refresh is terminal until explicit restart.

```java
package io.github.izuloom.korda.device.jdk;

import io.github.izuloom.korda.device.Endpoint;
import io.github.izuloom.korda.device.Evidence;
import java.util.concurrent.CompletionStage;

public interface CredentialProvider {
    CompletionStage<Evidence> renew(Endpoint instance);
}
```

Verification · DEV-T01, DEV-T02.

## Connection

A logical session survives authenticated reconnect. leaseEpoch returns the last installed positive fence, not a grant. status is an instantaneous observation governed by the DEV-C01 state machine. Only ONLINE admits inherited DeviceClient.call with the exact fixed endpoint and unique attempt ID. OFFLINE and SUSPECT return failed handles without dispatch. DRAINING and CLOSED reject new work. sendReceipt uses an existing immutable outbox entry under current delivery authorization. Accept only a verified same-stream contiguous Ack. A lower position leaves the row pending. offer sends exactly one connector-initiated metadata request, compares every returned field and returns the approved part size on success. It never starts the HTTPS transfer. The same ONLINE, deadline and admission rules apply. See DEV-R04 through DEV-R06. Reject an impossible high Ack and keep the outbox on any lost response.

```java
package io.github.izuloom.korda.device.jdk;

import io.github.izuloom.korda.device.Ack;
import io.github.izuloom.korda.device.DeviceClient;
import io.github.izuloom.korda.device.Receipt;
import io.github.izuloom.korda.device.TransferOffer;
import java.util.concurrent.CompletionStage;

public interface Connection extends DeviceClient {
    public enum Status {
        OFFLINE, CONNECTING, AUTHENTICATING, REGISTERING, ONLINE, SUSPECT, DRAINING, CLOSED
    }
    long leaseEpoch();
    Status status();
    CompletionStage<Ack> sendReceipt(Receipt receipt);
    CompletionStage<Long> offer(TransferOffer offer);
}
```

Verification · DEV-P03, DEV-P04, DEV-W04, DEV-T02, DEV-T04.

## ConnectionEvent

Report transitions in emission order per connector. Zero epoch is reserved for events before first registration. Thereafter report the last installed positive epoch, even on disconnect. Use code OK for normal transitions, an approved DEV-C01 safe problem code on failure. Never expose proofs or peer text.

```java
package io.github.izuloom.korda.device.jdk;

public record ConnectionEvent(Connection.Status status, long epoch, String code) {}
```

Verification · DEV-T01, DEV-T02, DEV-T03.

## DeviceConnector

Create an OFFLINE thread-safe connector without starting I/O. Require HttpClient.Redirect.NEVER and host trust checks. CredentialProvider authenticates outbound connections. The verifier and local authorizer check reverse calls before authoritative consume. Journal and ReceiptReplay provide durable authority and sender state. Borrow the scheduler, worker pool, HTTP client, authorities and clock. register must run exactly once before connect and before service-table publication. connect claims one active profile, freezes its services and completes only after Registered and successful recovery of any advertised stream positions. An overlapping connect fails fast. Permanent failure ends that attempt. Restart by explicitly constructing a fresh connector. After an established connection, temporary failures use the same logical Connection and new waiter maps.

```java
package io.github.izuloom.korda.device.jdk;

import io.github.izuloom.korda.device.DeviceAuthenticator;
import io.github.izuloom.korda.device.DeviceAuthorizer;
import io.github.izuloom.korda.device.DispatchJournal;
import io.github.izuloom.korda.device.ReceiptReplay;
import io.github.izuloom.korda.device.Services;
import java.net.http.HttpClient;
import java.time.Clock;
import java.time.Duration;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Executor;
import java.util.concurrent.Flow;
import java.util.concurrent.ScheduledExecutorService;

public final class DeviceConnector implements AutoCloseable {
    public DeviceConnector(HttpClient http, CredentialProvider credentials,
                           DeviceAuthenticator verifier, DeviceAuthorizer local,
                           DispatchJournal journal, ReceiptReplay replay,
                           ScheduledExecutorService timers, Executor workers, Clock clock) { throw new UnsupportedOperationException(); }
    public void register(Services services) { throw new UnsupportedOperationException(); }
    public CompletionStage<Connection> connect(Profile profile) { throw new UnsupportedOperationException(); }
    public Flow.Publisher<ConnectionEvent> events() { throw new UnsupportedOperationException(); }
    public CompletionStage<Void> drain(Duration grace) { throw new UnsupportedOperationException(); }
    @Override public void close() { throw new UnsupportedOperationException(); }
}
```

Verification · DEV-W01, DEV-T01 through DEV-T04, DEV-P01 through DEV-P05, DEV-NATIVE.

## Lifecycle, demand and diagnostics

`events()` admits one subscriber per publisher. Supply the current status first, then ordered transitions. Retain at most 64 pending status events per subscriber. Overflow terminates that subscription with RESYNC_REQUIRED and leaves the connection intact. A second subscription or nonpositive demand signals onSubscribe followed by the applicable IllegalStateException or IllegalArgumentException. Stop delivery on subscription cancellation. Do not change active requests. DEV-T02 and DEV-T03 must include these cases.

`drain` accepts 0…60000 whole milliseconds. It seals admission before pending completion, stops reconnects, preserves unacknowledged receipts, closes owned transport and subscriptions and completes successfully with Void after cleanup. Zero skips waiting. A deadline cannot imply a business cancellation. Close and repeated drain calls share the first started drain. `close()` starts the same operation with a 10-second grace and returns without blocking a callback. Preserve failed disposal as an exceptional drain result and final sanitized event. Keep external pools and HTTP client alive.

Apply DEV-C01 heartbeat 10 s, suspicion 20 s and lease 30 s, slot and byte limits, 5 s writer timeout, capped full jitter and the exact reverse-call grant checks. Replay both JVM and Native Image consumers with a separate Boot gateway. No adapter dependency on Spring or MXC.
