# harness-spring-boot-starter · public declarations

HBT-01 and ADK-01 revision 4. Declaration revision 2. The Boot 4.2.0 application selects this artifact. Only the auto-configuration entry point and immutable configuration properties are public. The declaration probe checks Java linkage. Verify the mandatory metadata separately with the real Boot condition and lifecycle suites.

This catalog fixes the Java surface. Every fenced declaration is a separate compilation unit. Placeholder method bodies are solely for signature compilation. No SDK, consumer or runtime behavior is delivered here. All public record constructors, accessors, enum constants and interface operations are included in the section’s acceptance mapping. Each handwritten declaration must document its purpose, validation, concurrency, failure and ownership at the declaration site.

## Managed assembly

The entry constructor is inert. Manual construction, missing dependencies and a missing enable flag perform no provider I/O. The configuration property record uses constructor binding. When active, require nonblank project, location, apiVersion and credentialRef. All references and durations must be non-null after binding. Nulls fail with NullPointerException. Invalid ranges or unsupported settings fail with IllegalArgumentException. Failure messages never echo configuration values. No secret, identity token, raw endpoint, worker command or tool declaration is accepted as a property.

**Consumer checks** HB-T01, HB-T02, HB-T03, HB-T04, HB-T05, HB-R01.

```java
package io.github.izuloom.korda.harness.spring;

public final class HarnessAutoConfiguration {
    public HarnessAutoConfiguration() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.harness.spring;

import io.github.izuloom.korda.harness.Durability;
import java.time.Duration;

public record HarnessProperties(boolean enabled, String project, String location, String apiVersion, String credentialRef, Durability durability, int maxModelCalls, int maxToolCalls, int maxParallelTools, Duration runTimeout, Duration drainTimeout, long outputBytes) {}
```

## Mandatory Boot metadata

Install one LF-terminated entry `io.github.izuloom.korda.harness.spring.HarnessAutoConfiguration` in `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`. No package scanning. Apply the following metadata to the actual production declarations. Preserve method parameter names and record components.

| Target | Required annotation and attributes |
| --- | --- |
| HarnessAutoConfiguration | `org.springframework.boot.autoconfigure.AutoConfiguration` with defaults. |
| HarnessAutoConfiguration | `org.springframework.boot.autoconfigure.condition.ConditionalOnClass` with `name={"io.github.izuloom.korda.harness.Harness","io.github.izuloom.korda.harness.adk.HarnessBuilder"}`. |
| HarnessAutoConfiguration | `org.springframework.boot.autoconfigure.condition.ConditionalOnProperty` with `prefix="korda.harness",name="enabled",havingValue="true",matchIfMissing=false`. |
| HarnessAutoConfiguration | `org.springframework.boot.autoconfigure.condition.ConditionalOnMissingBean` with `type="io.github.izuloom.korda.harness.Harness"`. A host-provided instance suppresses the entire managed lifecycle. |
| HarnessAutoConfiguration | `org.springframework.boot.context.properties.EnableConfigurationProperties` with `value=HarnessProperties.class`. |
| HarnessProperties | `org.springframework.boot.context.properties.ConfigurationProperties` with `prefix="korda.harness",ignoreUnknownFields=false`. Apply `org.springframework.boot.context.properties.bind.DefaultValue` to each component that has a default below. |

| Property suffix | Default and validation |
| --- | --- |
| enabled | false. Explicit true is required for activation. |
| project, location, api-version, credential-ref | No default. Nonblank and bound to an approved project, region, API and secret lookup key. Reject inline secret values. |
| durability | DURABLE. EPHEMERAL is explicit and does not claim recovery after restart. |
| max-model-calls, max-tool-calls, max-parallel-tools | 16, 32, 4 respectively. Require positive integers and parallelism ≤ tool limit. The host policy may impose stricter ceilings. |
| run-timeout, drain-timeout | 300s, 30s respectively. Positive whole milliseconds. |
| output-bytes | 1048576. Positive. Apply to visible UTF-8 output across all child agents. |

## Bean ownership and checks

Use package-private `org.springframework.context.annotation.Bean` methods on HarnessAutoConfiguration. Resolve by type, reject unresolved ambiguity and back off before any managed construction if the host supplies a Harness. No public factory methods. Separate class loading of optional integrations from base registration.

1. `kordaHarnessBindings` returns an internal immutable Bindings. Require one HarnessProperties, IdentitySource, InstructionSource, PolicyService, AgentDefinition and EgressPolicy. DURABLE additionally requires one RunStore, SessionJournal and UsageStore and verified durable schema 1. Accept zero or one host ToolRegistry and HostServices. Absence means no tools or optional services. A missing or ambiguous required dependency fails before any Cloud invocation. Match property values to policy at startup.
2. `kordaHarnessFactory` accepts Bindings and returns an internal ManagedFactory. Use HarnessBuilder.create, bind instructions with the borrowed InstructionSource, pass one explicit CloudProfile with connect timeout min(5 seconds, run-timeout) and request timeout bounded by the effective run deadline, and snapshot the chosen storage and services. Pass runtime ceilings to a managed Harness wrapper that intersects every submitted request with property and policy limits before admission. Use ADK-01 owned Cloud client and per-run Runner factories inside the assembly. Never publish Google types as beans.
3. `kordaHarness` accepts ManagedFactory and returns exactly one Harness. Declare `destroyMethod=""` to suppress inferred AutoCloseable destruction. The owned lifecycle is the sole shutdown actor. The factory constructs a NEW instance with no model probe.
4. `kordaHarnessLifecycle` accepts Harness and HarnessProperties and returns `org.springframework.context.SmartLifecycle`. Phase 0, automatic startup. Wait for ready on a management worker before reporting running. On partial startup failure close only acquired owned resources. On stop seal admission and await drain once through drain-timeout. Emit sanitized pending IDs before invoking the lifecycle completion callback exactly once. Repeated stop is idempotent. Do not create web listeners, controllers, public health routes or automatic application scans.

HB-T01 and HB-T02 exercise condition metadata and every malformed setting with a real context. HB-T03 validates defaults, overrides, both durability modes and exact bean cardinality. HB-T04 verifies startup failure and double shutdown. HB-T05 verifies the absence of unintended listeners and secret-bearing events. Require ai-jvm verification of the actual Boot application with a separately qualified Google runtime.
