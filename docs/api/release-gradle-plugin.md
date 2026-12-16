# release-gradle-plugin · public Java declarations

**REL-1 · revision 2 · Java 21.** The two types below form the complete plugin API. Gradle supplies the org.gradle.api types. The implementation resolves only public release-verification plus Gradle's API. Jupiter and its published adapter belong to the forked test worker. Avoid Gradle internal API and cross-project classpath access. These bodies serve compilation only. Method notes specify required Javadoc and acceptance.

**ReleaseVerificationPlugin · R16–R18.** Public constructor is stateless with no side effects. apply accepts one non-null target, registers the project-local releaseVerification extension under the public interface type, declares tasks lazily, binds Java and publishing integration through plugin callbacks and isolates Test workers. Use PluginManager for application and idempotence. No per-daemon mutable state. Fail conflicting extension or task registration with GradleException. Do no file, credentials or network access in apply. Gradle owns the project and task lifetimes. Public ID io.github.izuloom.korda.release-verification resolves its matching marker with the same version as release-gradle-plugin.

```java
package io.github.izuloom.korda.release.gradle;

import org.gradle.api.Plugin;
import org.gradle.api.Project;

public final class ReleaseVerificationPlugin implements Plugin<Project> {
    public ReleaseVerificationPlugin() { throw new UnsupportedOperationException(); }
    @Override public void apply(Project project) { throw new UnsupportedOperationException(); }
}
```

**ReleaseVerificationExtension · R16–R18.** All getters return stable, non-null per-project Gradle property handles. No getter performs I/O or forces realization. The implementation supplies evidenceFrom explicitly and obtains property handles from ObjectFactory. Do not request Gradle-generated implementations of non-property methods. Reject null configuration inputs with NullPointerException, invalid registrations with IllegalArgumentException and missing or invalid effective configuration with GradleException. Make all configuration mutations on the project configuration thread, finalize on first execution-time read, and use isolated task inputs afterwards.

```java
package io.github.izuloom.korda.release.gradle;

import org.gradle.api.Task;
import org.gradle.api.file.DirectoryProperty;
import org.gradle.api.file.RegularFile;
import org.gradle.api.file.RegularFileProperty;
import org.gradle.api.provider.MapProperty;
import org.gradle.api.provider.Property;
import org.gradle.api.provider.Provider;
import org.gradle.api.provider.SetProperty;
import org.gradle.api.tasks.TaskProvider;

public interface ReleaseVerificationExtension {
    SetProperty<String> getCandidates();
    SetProperty<String> getRequiredScenarios();
    DirectoryProperty getStagingRepository();
    DirectoryProperty getReportsDirectory();
    MapProperty<String, String> getProfiles();
    MapProperty<String, String> getArtifactsToVerify();
    SetProperty<String> getProtectedPublications();
    SetProperty<String> getReleaseTasks();
    Property<String> getRetentionPolicy();
    RegularFileProperty getPolicyFile();
    void evidenceFrom(
            String producer, TaskProvider<? extends Task> task, Provider<RegularFile> report);
}
```

| Getter or method | Convention, ownership and validation | Test |
| --- | --- | --- |
| getCandidates | Empty set. Require one or more exact publication names on the target project. The plugin candidate includes implementation and marker. Unknown or extra coordinates fail before sealing. | R16 |
| getRequiredScenarios | Empty set. Require exact protected IDs for this worker. Empty allowed only for an explicitly approved artifact-only policy with nonempty verifier coverage. | R16, R17 |
| getStagingRepository | Project build directory under release/<runId>/stage. Only local candidate producers may write. Require a fresh private root, disjoint from reports and inputs. | R16, R17 |
| getReportsDirectory | Same run's sibling reports directory. Use separate task and fork subdirectories. No reuse across official runs. | R17 |
| getProfiles | Empty map. Keys are required scenario IDs and values are protected profile names. An absent mapping uses the scenario's protected defaults. Reject unknown profile names or weakening overrides. | R16, R17 |
| getArtifactsToVerify | Empty map. Each candidate must have an approved verifier ID. The exact verifier key is artifact.<publicationName> with the verifier ID as producer. Require the resulting full key to fit 128 characters. Two names may select the same producer. Resolve independently of the task classloader. | R16, R18 |
| getProtectedPublications | Empty set. Entries are exact formal Maven repository names. Treat unclassified remote repositories as blocked. Local releaseStaging is excluded. | R17 |
| getReleaseTasks | Empty set. Entries are absolute task paths, resolved only for this project. Reject wildcard, missing or cross-project tasks. Each formal writer depends on the gate and performs independent signed-input verification. | R17, R19 |
| getRetentionPolicy | Profile standard with 7-day restricted diagnostics and 365-day signed evidence. A stricter protected policy may require longer retention. Unknown or weaker profiles fail. | R17 |
| getPolicyFile | No default. Require a protected regular file with verified SHA-256 under the host's trusted policy root. Disallow a mutable job-provided replacement. | R17, R19 |
| evidenceFrom | Register once per producer ID. Declare the supplied task as a dependency and report provider as an input of collectEvidence, without calling get() during configuration. Reject duplicates, multiple writers, missing or stale files, paths outside the assigned run and dependency cycles. | R16–R19 |

**Named task contract · R16–R20.** These names expose lifecycle entry points only. No additional public task classes or remote publication API. stageCandidates depends on the selected publication-to-file tasks. verifyCandidateResolution and releaseScenarios each depend on stageCandidates. collectEvidence depends on stageCandidates and registered producer tasks. releaseGate depends on resolution, included scenarios and collection. The artifact-only case omits releaseScenarios from the graph. The run ID comes from the Gradle project property korda.release.runId and must match the REL-1.1 identifier syntax. Missing run ID fails before tasks write. Formal gate failures produce a nonzero task result. Even a successful result cannot substitute for the independent signed approval and immutable promotion protocol. R18 runs a native consumer using those inputs in a separate process. R19–R20 verify the external authority's control flow at a private recording endpoint.
