# ci-gitlab · public Java declarations

**CI-1.3–1.5 · revision 2 · Java 25.** The only public types are the assignment record, authority SPI, supervised service and short-lived Custom executor driver. These stubs carry no behavior. Each declaration's notes and mapping are normative Javadoc content. No public daemon protocol class, Runner registry or direct publication service. Nulls fail synchronously with NullPointerException, invalid caller-supplied value shapes with IllegalArgumentException. Malformed external driver input follows the exit protocol.

**Assignment · G01, G02, G04, G06.** The public canonical constructor binds nonblank trusted instance and runner IDs, positive manager-issued project, pipeline and job numbers, a full lowercase 40- or 64-hex repository revision and the raw response SHA-256 in 64 lowercase hex. The seven component accessors are immutable, equality and hashCode compare component values. Redact IDs and responseDigest from toString. Never retain the response or job token on this type. Check constructor bounds, every accessor and equality under G02. Repeated invocations cannot derive a new authority from matching environment values.

```java
package io.github.izuloom.korda.ci.gitlab;

public record Assignment(
        String instance, long project, long pipeline, long job,
        String revision, String runner, String responseDigest) {}
```

**DriverHost · G01–G14.** A trusted host implements synchronous callbacks on the supervisor’s bounded administrative worker pool. The SPI must handle distinct jobs concurrently, serializing changes per assignment. The supervisor never calls it while holding session or journal locks. Throw SecurityException for policy denial, IllegalStateException for a stale or mismatched assignment and UncheckedIOException for an unavailable trusted store. A callback failure cannot yield an OK frame.

```java
package io.github.izuloom.korda.ci.gitlab;

import io.github.izuloom.korda.ci.JobLease;
import io.github.izuloom.korda.ci.JobReceipt;
import io.github.izuloom.korda.ci.JobSpec;
import io.github.izuloom.korda.ci.StageSpec;
import io.github.izuloom.korda.workspace.BlobRef;
import java.io.InputStream;

public interface DriverHost {
    JobSpec resolve(Assignment assignment);
    BlobRef stage(JobLease lease, InputStream script, long length);
    StageSpec command(
            JobLease lease, String phase, int sequence, int attempt, BlobRef script);
    String publish(JobReceipt receipt);
}
```

**GitLabSupervisor · G01, G04–G06, G10–G14.** open is a synchronous administrative operation. Verify the protected file and actual manager fingerprint, require a matching authority and host composition, reconcile pending invocations, then bind the numeric loopback TLS listener. Do not begin serving until recovery has fenced every unresolved resource. Unsafe configuration raises SecurityException, unavailable storage or sockets raise UncheckedIOException and unreconciled installation state raises IllegalStateException. Release partially created sockets and schedulers on failure. close is idempotent and blocks only on an administrative thread. Stop admission, cancel active jobs through CiExecutor, retain pending facts before closing owned connections, shut down owned workers and flush the outbox within 60 seconds. Throw IllegalStateException if mandatory persistence was not confirmed. The caller owns and closes jobs and all other injected dependencies after supervisor shutdown.

```java
package io.github.izuloom.korda.ci.gitlab;

import io.github.izuloom.korda.ci.CiExecutor;
import io.github.izuloom.korda.workspace.CallContext;
import io.github.izuloom.korda.workspace.LocalWorkspaceResolver;
import java.nio.file.Path;
import java.util.concurrent.Executor;

public final class GitLabSupervisor implements AutoCloseable {
    private GitLabSupervisor() { throw new UnsupportedOperationException(); }
    public static GitLabSupervisor open(
            Path config, CiExecutor jobs, LocalWorkspaceResolver resolver,
            CallContext authority, DriverHost host, Executor io) { throw new UnsupportedOperationException(); }
    @Override public void close() { throw new UnsupportedOperationException(); }
}
```

**GitLabDriver · G01–G05, G07–G14.** main forwards exactly the argument vector, process environment and standard streams to run, then exits with the returned status. run blocks for one invocation only and never terminates the VM. Snapshot arguments and environment, never mutate inputs, own the client connection, flush but never close supplied output streams. Calls share no process-local job state. Use separate streams for simultaneous calls. On malformed input, output failure, lost communication or uncertain authority use the system-failure path. Normal script failure preserves the actual code separately. No shell string expansion, fallback binary or application-controlled class loading.

```java
package io.github.izuloom.korda.ci.gitlab;

import java.io.OutputStream;
import java.util.Map;

public final class GitLabDriver {
    private GitLabDriver() { throw new UnsupportedOperationException(); }
    public static void main(String[] args) { throw new UnsupportedOperationException(); }
    public static int run(
            String[] args, Map<String, String> env,
            OutputStream out, OutputStream err) { throw new UnsupportedOperationException(); }
}
```

| Member or invocation | Inputs, result and failure contract | Cases |
| --- | --- | --- |
| DriverHost.resolve | Cross-check the manager-issued identity, deployment, project, revision, trust, policy and approved assignment against independent host state. Return exactly one fenced JobSpec. Repeat calls for the same live assignment return the same job specification. A new attempt needs explicit authenticated authorization. | G01, G02, G05 |
| DriverHost.stage | Borrow the caller's stream until return. Read exactly length raw bytes, 1 through 8 MiB, into a fresh protected, immutable script object. Compare the sealed size and digest to the form subsequently checked by the supervisor. Reject truncation or extra bytes. Never close the input or return a host path. | G02, G04, G07 |
| DriverHost.command | Accept only approved phase names for that assignment in the permitted order. sequence is one-based and contiguous. attempt is the stage tryNumber, independent of JobKey.attempt. Bind the verified BlobRef, locked interpreter, cwd, environment references, deadline and reduced controls. Return a StageSpec only. No launch from this method. | G07–G09, G12 |
| DriverHost.publish | Deliver the durable signed receipt with assignment, target, fence, actual manifest hash and policy. Return the lowercase ci/ack/1 hash only after validating the authenticated acknowledgement of the identical sealed envelope. Reject an invalid proof with SecurityException. An unobserved acknowledgement raises UncheckedIOException. A duplicate with identical key, fence, revision and bytes is idempotent. Reject conflicting bytes. Keep undelivered records in the outbox across restart. | G05, G06, G10, G13 |
| GitLabDriver.run config | Require exactly --config, absolute protected file and config. Validate manager input and reserve the exact lease first. Only one Runner configuration JSON object may reach stdout. Include job-private builds_dir, cache_dir, builds_dir_is_shared=false, selected shell, driver and opaque job_env session. | G01, G02 |
| GitLabDriver.run prepare | Same two leading tokens and prepare. Recover the specific reservation, verify matching session and response identity, revalidate controls, prepare private tools and directories. No script execution or new assignment on replay. | G01, G05 |
| GitLabDriver.run run | Same two leading tokens, run, absolute manager script path, exact phase name. Hash and seal an approved regular file, send the framed request, relay bounded redacted progress, classify the terminal reply. The invocation ID includes manager directory identity, script file identity and phase. Distinct tries create distinct IDs. A lost reply never licenses a second launch. | G02–G05, G07–G09 |
| GitLabDriver.run cleanup | Same two leading tokens and cleanup. Trigger independent finish and signed publication. Missing state requires reconciliation. The external verifier still needs a matching positive receipt when Runner reports success. | G06, G10, G13 |
| GitLabDriver.main | Use the configured runtime identity and TLS material at process launch. Exercise all four exact argument vectors inside both JVM and Native Image processes. No static startup capture of environment, streams or secrets. | G11–G14 |

**Exit and diagnostics.** All four verbs accept only their listed argument counts. Return zero only for a confirmed successful operation. On a known normal script failure write exactly its signed decimal code to the approved BUILD_EXIT_CODE_FILE, and return the positive byte value from BUILD_FAILURE_EXIT_CODE. All other external invocation faults use SYSTEM_FAILURE_EXIT_CODE. Missing, invalid or colliding mappings for this pinned Runner produce exit 2 and require a suspended profile. No other hard-coded success or failure mapping. Only the conflict-free control file may be replaced. Use stderr for bounded reason codes and trace IDs. Neither stream may contain manager environment, authorized script source or unredacted secrets.

**Version and lifecycle.** The mutually authenticated protocol and pinned Runner 19.7.0 allowlist are fixed by CI-1.3–1.5. Session, invocation and transport request IDs identify distinct lifetimes. Preserve their relation in the trusted outbox before transmitting. Cleanup convergence is independent of the driver process. A JVM exit or interrupted driver never constitutes a verified job termination. The deployed service must use public workspace, sandbox, sandbox-mxc, execution-api, execution-sandbox and ci-executor artifacts under a verified host composition. The two entry classes expose no unsigned alternate launcher.
