# release-verification-junit · public Java declarations

**REL-1 · Java 21 · revision 2.** The four public types below expose the integration surface. Compile with the public release-verification artifact and Jupiter API and Platform Launcher 6.1.3. Keep the test engine in the worker runtime. Declaration bodies carry no behavior. Each note is the required Javadoc contract and test mapping. All inputs are non-null, nulls fail with NullPointerException, malformed caller-supplied values with IllegalArgumentException.

**ReleaseScenario · R13–R15.** id is the stable key within a launch target. level supplies the cumulative operation budget. mode selects completion requirements. iterations overrides level. durationSeconds is the active interval in whole seconds. parallelism bounds all workers together. ratePerSecond is the global start target. Only the three defaults with value -1 indicate absence. Convert explicit duration seconds to an ISO duration before passing annotation fields to ReleasePlan.resolve. Reject zero, invalid mode combinations, duplicate IDs and unsupported method shapes at discovery. The annotation creates exactly one release-tagged test. No parameterized, templated, inherited-ambiguous or dynamic scenarios.

```java
package io.github.izuloom.korda.release.junit;

import io.github.izuloom.korda.release.Level;
import io.github.izuloom.korda.release.Mode;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@Test
@Tag("release")
@ExtendWith(ReleaseExtension.class)
public @interface ReleaseScenario {
    String id();
    Level level() default Level.NORMAL;
    Mode mode() default Mode.COUNT;
    long iterations() default -1;
    long durationSeconds() default -1;
    int parallelism() default 1;
    int ratePerSecond() default -1;
}
```

**ScenarioManifest · R13–R15.** Its canonical constructor and component accessors bind each selected ID to exactly one JVM method descriptor of the form pkg.BinaryClass#method(Lio/github/izuloom/korda/release/ReleaseContext;)V. Use binary nested-class names. Match methodsById.keySet() exactly to the nonempty protected requiredIds of this launch. Reject aliases, duplicates or missing IDs before materializing the map. Snapshot map and set recursively without nulls, expose immutable views. Component equality, hashCode and toString follow record semantics, never persist toString. Serialize IDs by unsigned UTF-8 order.

```java
package io.github.izuloom.korda.release.junit;

import java.util.Map;
import java.util.Set;

public record ScenarioManifest(
        Map<String, String> methodsById, Set<String> requiredIds) {}
```

**ScenarioDiscovery.inspect and discover · R13–R15, R37.** inspect validates a borrowed TestPlan without execution, rediscovery or closing the launcher. discover delegates to inspect(launcher.discover(request),requiredIds) and returns only the manifest. For a one-pass JVM run the host discovers once, calls inspect, then executes that original plan once. Perform synchronous read-only discovery through the borrowed launcher and request, no invocation or mutation. Traverse release-tagged Jupiter leaves with a concrete MethodSource. Require a nonstatic, nonprivate, void method taking exactly one ReleaseContext. Reject resolution failures, extra, duplicate, missing, dynamic or ambiguous selected IDs with IllegalStateException. Return an immutable manifest. The host checks actual starts, final listener outcomes and sealed evidence separately. Do not infer execution from discovery. A native test image consumes the build JVM manifest. No runtime classpath scan.

```java
package io.github.izuloom.korda.release.junit;

import java.util.Set;
import org.junit.platform.launcher.Launcher;
import org.junit.platform.launcher.LauncherDiscoveryRequest;
import org.junit.platform.launcher.TestPlan;

public final class ScenarioDiscovery {
    private ScenarioDiscovery() { throw new UnsupportedOperationException(); }
    public static ScenarioManifest inspect(
            TestPlan plan, Set<String> requiredIds) { throw new UnsupportedOperationException(); }
    public static ScenarioManifest discover(
            Launcher launcher, LauncherDiscoveryRequest request,
            Set<String> requiredIds) { throw new UnsupportedOperationException(); }
}
```

**ReleaseExtension · R13–R15.** Public empty constructor performs no work. beforeEach validates the current descriptor and trusted launch files, obtains the launch-scoped runner and opens a method context once. supportsParameter returns true only for index zero of the current annotated method with the exact ReleaseContext type. Decline unrelated constructors, lifecycle parameters and other tests. resolveParameter returns the same open context, throwing ParameterResolutionException on mismatch, missing or closed state. afterEach records any test error, always closes the context, retains the first failure and suppresses teardown errors without discarding either outcome. Missing launch configuration raises ExtensionConfigurationException, file failures propagate IOException. No mutable instance fields or ThreadLocal storage. Always close the owned runner through the root store at launch end. Never close the host launcher.

```java
package io.github.izuloom.korda.release.junit;

import org.junit.jupiter.api.extension.AfterEachCallback;
import org.junit.jupiter.api.extension.BeforeEachCallback;
import org.junit.jupiter.api.extension.ExtensionContext;
import org.junit.jupiter.api.extension.ParameterContext;
import org.junit.jupiter.api.extension.ParameterResolutionException;
import org.junit.jupiter.api.extension.ParameterResolver;

public final class ReleaseExtension
        implements BeforeEachCallback, ParameterResolver, AfterEachCallback {
    public ReleaseExtension() { throw new UnsupportedOperationException(); }

    @Override
    public void beforeEach(ExtensionContext context) throws Exception { throw new UnsupportedOperationException(); }

    @Override
    public boolean supportsParameter(
            ParameterContext parameterContext, ExtensionContext extensionContext)
            throws ParameterResolutionException { throw new UnsupportedOperationException(); }

    @Override
    public Object resolveParameter(
            ParameterContext parameterContext, ExtensionContext extensionContext)
            throws ParameterResolutionException { throw new UnsupportedOperationException(); }

    @Override
    public void afterEach(ExtensionContext context) throws Exception { throw new UnsupportedOperationException(); }
}
```

**Worker binding · R13–R15.** Use root store namespace (ReleaseExtension.class, planDigest, pipeline, job, attempt, target) with key runner. The test store uses the same namespace with key equal to ExtensionContext.getUniqueId(). Configure one launch per target. Host-provided absolute files korda.release.plan and korda.release.identity carry, respectively, a JSON object with schemaVersion=1, policy, plan, target, manifest, environmentDigest and toolVersion, and the v1 Identity object. Match identity, policy, plan, target and manifest exactly before executing. The isolated directory korda.release.output receives one new file named SHA-256(UTF-8 unique ID) followed by .json containing the corresponding Evidence object, written atomically. The host's independent listener joins results by the same unique ID and compares the required set. Missing evidence, late registrations, disabled tests and failures elsewhere in the test container can only weaken the decision. Use release-verification v1 serialization, digest and time rules. Never rely on the worker file alone as authorization.


**R37.** The isolated output directory is the parent of `runner/`, the empty WorkerInput output root. Its immutable fixture sibling is `fixtures/`, under the same protected parent as the output directory. The host provisions both before launch, including for a run with no replay. Never accept path values from an annotation. The root store owns the runner through launch closure. Correlate descriptor IDs by string value. Do not compare TestPlan object references for listener equivalence.
