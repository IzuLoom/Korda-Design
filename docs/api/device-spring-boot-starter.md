# device-spring-boot-starter public Java declarations

DEV-C01 revision 4 · declaration revision 3 · `io.github.izuloom.korda:device-spring-boot-starter:0.1.0` · Java 25 baseline. Public transport API `io.github.izuloom.korda:device-contracts:0.1.0`. Host graph uses Spring Boot 4.2.0, Framework 7.1.0 and Jackson Core 3.1.8. No JDK connector or execution implementation on this classpath.

These declaration specimens describe Java linkage only. Required Spring metadata and package-private bean wiring are specified below the linkage declarations. The annotations are validated in the real Boot consumer. Signature-only compilation cannot establish registration or lifecycle behavior. Local nulls throw NullPointerException, malformed inputs IllegalArgumentException and invalid lifecycle IllegalStateException. Asynchronous failures use the DeviceException problem contract. Carry all member-specific constraints below into Javadoc.

## DeviceGateway

A thread-safe host-managed gateway. accept authenticates a pending upgrade, associates the exact transportId and Principal, and takes responsibility for closing Evidence after authentication. Never create a dispatchable lease during this step. register requires the original connection ID, principal, matching endpoint and a fully authorized manifest within 5 s. Claim once and complete only after publication. If publication fails, conditionally release only that lease and disconnect. Inherited DeviceClient.call resolves a current grant, rechecks policy and current owner, and applies the DEV-C01 dispatch, waiter and replay contract. disconnect is idempotent for an absent connection. It seals admission, releases pending waiters, withdraws only the matching publication and conditionally releases the lease. drain accepts 0…60000 whole ms, closes admission before waiting, preserves outbox entries and returns one stable stage across calls. Successful Void stages resolve normally. The host retains all injected resources.

receiveRelay is a trusted host adapter entry point only. Disable it when multi-node mode is off. The authenticated cluster receiver passes the original Dispatch with hops=1. Require current local ownership and recompute grant, authorized principal and digest from trusted state. Never accept a relay via the device WebSocket route or a generated HTTP controller. Return GatewayRelay.Forward immediately, with the exact acceptance, progress, cancellation and completion behavior of DEV-C01. A wrong owner returns STALE_ROUTE before reservation. No further hop is allowed.

```java
package io.github.izuloom.korda.device.spring;

import io.github.izuloom.korda.device.DeviceClient;
import io.github.izuloom.korda.device.Dispatch;
import io.github.izuloom.korda.device.Evidence;
import io.github.izuloom.korda.device.GatewayRelay;
import io.github.izuloom.korda.device.Lease;
import io.github.izuloom.korda.device.Manifest;
import io.github.izuloom.korda.device.Principal;
import java.time.Duration;
import java.util.concurrent.CompletionStage;

public interface DeviceGateway extends DeviceClient {
    CompletionStage<Principal> accept(Evidence proof);
    CompletionStage<Lease> register(Principal owner, Manifest manifest, String connectionId);
    GatewayRelay.Forward receiveRelay(Lease owner, Dispatch request);
    CompletionStage<Void> disconnect(String connectionId);
    CompletionStage<Void> drain(Duration grace);
}
```

Verification · DEV-G01 through DEV-G04, DEV-P01 through DEV-P05, DEV-D18, DEV-INTEROP.

## DeviceGatewayAutoConfiguration

Public Boot entry point with an inert zero-argument constructor. Constructing it manually never starts a listener. All runtime beans are package-private factory methods, keeping Spring handler and property types outside the advertised Java surface. No public factories, nested API classes or static state.

```java
package io.github.izuloom.korda.device.spring;

public final class DeviceGatewayAutoConfiguration {
    public DeviceGatewayAutoConfiguration() { throw new UnsupportedOperationException(); }
}
```

Verification · DEV-G01, DEV-G02, DEV-NATIVE.

## Mandatory annotation contract

The imports file at `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` contains one line, `io.github.izuloom.korda.device.spring.DeviceGatewayAutoConfiguration`, terminated by LF. No component scanning. Apply these annotations to that class in the production artifact.

| Annotation type | Attribute values |
| --- | --- |
| `org.springframework.boot.autoconfigure.AutoConfiguration` | Defaults. No proxy bean methods. |
| `org.springframework.boot.autoconfigure.condition.ConditionalOnClass` | `name={"org.springframework.web.socket.WebSocketHandler","jakarta.servlet.Servlet","jakarta.websocket.Session"}` |
| `org.springframework.boot.autoconfigure.condition.ConditionalOnWebApplication` | `type=org.springframework.boot.autoconfigure.condition.ConditionalOnWebApplication.Type.SERVLET` |
| `org.springframework.boot.autoconfigure.condition.ConditionalOnProperty` | `prefix="korda.device.gateway", name="enabled", havingValue="true", matchIfMissing=false` |
| `org.springframework.boot.context.properties.EnableConfigurationProperties` | `value=io.github.izuloom.korda.device.spring.GatewayProperties.class` |
| `org.springframework.web.socket.config.annotation.EnableWebSocket` | Defaults. Use raw WebSocket handlers. |

The package-private record `GatewayProperties(boolean enabled, String path, List<String> allowedOrigins, boolean allowNative, boolean multiNode, Duration drainTimeout, String nodeId)` carries `org.springframework.boot.context.properties.ConfigurationProperties(prefix="korda.device.gateway", ignoreUnknownFields=false)`. Use constructor binding, compiler parameter names, immutable collections and explicit host validation. No public property type. Accept these exact external keys under that prefix.

| Key | Default | Validation |
| --- | --- | --- |
| `enabled` | false | Enabled servlet configuration only. Disabled or missing removes every Korda mapping. |
| `path` | `/korda/device/v1` | One absolute literal path. No query, fragment, empty segment, dot segment, percent escapes or wildcard. |
| `allowed-origins` | Empty list | Exact HTTPS origins only. Reject wildcard, user info, query, fragment and non-origin paths. A browser must match one entry and pass the host's authentication chain. |
| `allow-native` | false | Absent Origin accepted only after explicit native authentication and a true flag. Reject enabled configuration if both this flag is false and the origin list is empty. |
| `multi-node` | false | True requires a unique GatewayRelay plus an authoritative shared registry and journal. A node may never forward twice. |
| `drain-timeout` | 10 s | Zero to 60 s inclusive, whole milliseconds only. |
| `node-id` | No default | Mandatory unique DEV-C01 identifier. |

## Wiring and verification

Use `org.springframework.context.annotation.Bean` with the exact names below. All methods have package visibility in the auto-configuration and resolve dependencies by type, except for the qualified executor names. Do not use inter-bean method calls.

- `kordaDeviceBindings` returns internal immutable GatewayBindings. Require one each of GatewayProperties, Services, DeviceAuthenticator, DeviceAuthorizer, ConnectionRegistry, ServiceCatalog, RouteResolver, DispatchJournal, ReceiptInbox and java.time.Clock. Resolve zero or one TransferBroker by type. An absent broker disables transfer negotiation only. A duplicate fails configuration. Inject the admitted sender and verified current lease into ReceiptInbox and any TransferBroker. Exercise DEV-R04 through DEV-R06. Use a unique GatewayRelay when multi-node is true. Borrow `java.util.concurrent.Executor` qualified `kordaDeviceWorkers` and `java.util.concurrent.ScheduledExecutorService` qualified `kordaDeviceTimers`. Restrict scheduling to one heartbeat and one renewal timer per live connection plus one deadline per accepted call. Guard worker submissions by the fixed DEV-C01 capacity before scheduling. Ambiguous or missing binding fails before route publication.
- `kordaDeviceGateway` takes GatewayBindings and returns DeviceGateway. Apply `org.springframework.boot.autoconfigure.condition.ConditionalOnMissingBean(value=io.github.izuloom.korda.device.spring.DeviceGateway.class)` only here. A replacement gateway still passes through the mandatory binding validation, origin checks, explicit service table and lifecycle.
- `kordaDeviceRoutes` takes GatewayBindings and DeviceGateway and returns `org.springframework.web.socket.config.annotation.WebSocketConfigurer`. Register exactly one TextWebSocketHandler behind a HandshakeInterceptor at the configured path. Explicitly reject unmatched Origin in the interceptor, including default same-origin access when the list is empty. Authentication and any cookie anti-CSRF check must complete before upgrade. Reject slow authentication by the 5 s limit. No optional HTTP controllers or reflection-driven services.
- `kordaDeviceLifecycle` takes GatewayBindings and DeviceGateway and returns `org.springframework.context.SmartLifecycle`. Auto-start after validation, phase 0. Shutdown seals admission, invokes drain once with the configured timeout and releases the lifecycle callback exactly once after disposal. Report failures through a bounded operational event and never swallow an incomplete result.

DEV-G01 must check disabled, absent-class, non-servlet, replacement, bad-origin, missing-bean and valid startup contexts. DEV-G02 must probe upgrade authentication over real WSS. DEV-NATIVE builds separate enabled and disabled images, tests runtime property binding, then repeats WSS and shutdown before acceptance. Reference the [Boot 4.2 auto-configuration API](https://docs.spring.io/spring-boot/4.2/api/java/org/springframework/boot/autoconfigure/AutoConfiguration.html) and [conditional property API](https://docs.spring.io/spring-boot/4.2/api/java/org/springframework/boot/autoconfigure/condition/ConditionalOnProperty.html) for annotation behavior.
