# Korda.Mxc Linux consumer guide

## Status and supported direction

This guide specifies the **future complete SDK**. The coordinate
`io.github.izuloom.korda:mxc` already has an immutable Hello-only `0.1.0` release;
that artifact does not provide the native SDK below. The first complete SDK is
planned as `0.2.0`, pending implementation, acceptance and separate publication
authorization. Keep the version placeholder below until such a release exists.

Earlier Java 25/Kotlin consumers compiled the unreleased API draft with two
modules. The current single-module distribution and `RuntimeInfo.runtimeId()`
change supersede that layout; the [compilation record](../api/consumer-compilation.md)
separates historical evidence from current acceptance. These are usage
specifications, not a claim that complete SDK isolation has already passed.

Korda.Mxc embeds Microsoft's Rust MXC engine through the Java FFM API. Ordinary
JVM execution and GraalVM Native Image use the same public Java API. Application
code works with immutable requests, Java streams, byte arrays and completion
stages; it does not allocate native memory or use raw handles. The reviewed
engine is MXC v1.1.0, commit
`c66201839d63cae2239db5e92f1f1d6076cf5181`. That engine version is distinct from
the future Maven SDK version and the request's JSON contract version.

The initial distribution targets GNU/Linux x86_64 and AArch64. Ubuntu 24.04 is
an example host; Linux acceptance is not tied to a distribution name. Each native
manifest records its measured ELF/libc requirements, and the runtime checks the
actual host. Matching AArch64 and successful sandbox execution remain mandatory
and are not established by x86_64 research mechanisms. Other operating systems, musl and remote
Windows execution are outside this release design. See
[the distribution contract](../contracts/MXC-C06-maven-distribution.md) and
[the Linux security contract](../contracts/MXC-C04-schema-security-linux.md).

## One Maven dependency and automatic runtime selection

Declare one product dependency. There is no platform classifier, product BOM,
separate Dev package or native runtime artifact to choose. The build baseline is
Maven 3.10.2 with Java release 25; a single artifact does not require Maven 4 or
a custom resolver plugin.

```xml
<properties>
  <maven.compiler.release>25</maven.compiler.release>
  <korda.mxc.version>REPLACE_WITH_ACCEPTED_VERSION</korda.mxc.version>
</properties>

<dependencies>
  <dependency>
    <groupId>io.github.izuloom.korda</groupId>
    <artifactId>mxc</artifactId>
    <version>${korda.mxc.version}</version>
  </dependency>
</dependencies>

<build>
  <plugins>
    <plugin>
      <groupId>org.apache.maven.plugins</groupId>
      <artifactId>maven-compiler-plugin</artifactId>
      <version>3.16.0</version>
    </plugin>
  </plugins>
</build>
```

The same JAR contains Stable and Dev API packages, private implementations and
both Linux native resource bundles. The loader normalizes the host OS/CPU,
selects the internal `linux-x86_64` or `linux-aarch64` runtime identity, verifies
the compiled manifest hash and native file identities, and extracts/loads only
that bundle. Unsupported systems and invalid bundles fail before workload
execution. `RuntimeInfo.runtimeId()` reports the selected internal identity;
it is not a Maven classifier. Dev examples need no second dependency, and their
experimental permission remains explicitly false by default.

The initial release design covers Linux only. When Windows is separately
implemented and accepted, its native resources and internal selection rules
join this same `io.github.izuloom.korda:mxc` coordinate. Applications will still
use the single dependency. The larger main JAR is the cost of shipping every
accepted platform together. Native Image automatically includes all resources
currently bundled by the SDK; this first design favors the same automatic
configuration over target-specific resource pruning. Only the matching native
library is loaded in the resulting executable.

Jackson Core and JSpecify are ordinary transitive Java dependencies. The
one-product rule does not mean zero third-party dependencies or a shaded fat JAR.
A Kotlin application keeps its normal Kotlin/JVM build dependencies; the SDK
requires no Kotlin runtime or coroutine library. The published product POM is
parent-free; the build reactor is not an extra downloaded product. Sources and
Javadoc JARs are optional IDE/documentation attachments of this same release.

Applications do not install Rust or jextract, and the SDK does not download
native code on first use. Host sandbox tools and system libraries remain separate
requirements. A single dependency does not grant native access, install Linux
host packages or weaken security when host prerequisites are unavailable.

### Migrating the published bootstrap example

The `HelloWorld.greeting()` and `HelloWorld.main(String[])` type in the published
`0.1.0` bootstrap artifact is deliberately removed in the planned next pre-1.0
SDK release. This is a documented breaking change, not an in-place update of
`0.1.0`. Existing greeting consumers may stay pinned to that immutable version;
new SDK applications define their own entry point and use the `Mxc` examples
below after an accepted SDK release. No complete native SDK is available merely
because the same coordinate already resolves.

## Launching on the JVM or as a Native Image

The application explicitly grants native access to the module that makes the
FFM calls. Use one permission matching the application's packaging mode.

| Packaging | Native-access argument |
| --- | --- |
| Classpath | `--enable-native-access=ALL-UNNAMED` |
| Named SDK module | `--enable-native-access=io.github.izuloom.korda.mxc` |

Do not combine the two into a dependency default: the tested Native Image
classpath build rejects a named module that is not present. A Dev consumer still
grants native access to this same module because all API packages share its engine.
Missing permission produces `NATIVE_ACCESS_DENIED` before native loading.

For classpath deployment, `MXC_APP_CP` contains the application, the one `mxc`
JAR and its normal third-party Java dependencies:

```bash
java --enable-native-access=ALL-UNNAMED \
  -cp "$MXC_APP_CP" example.BinaryCapture
```

A modular application declares one SDK module dependency, including when it
uses the Dev package:

```java
module example.korda {
    requires io.github.izuloom.korda.mxc;
}
```

Set `MXC_APP_MP` to the application, the one `mxc` JAR and its Java dependencies.
The runtime resources are already inside the SDK module; no additional runtime
JAR or classpath resource entry is needed. The current bounded module/resource
probe and historical Java 25 native tests are distinguished in
[the distribution audit](../research/single-artifact-distribution.md).

```bash
java --enable-native-access=io.github.izuloom.korda.mxc \
  --module-path "$MXC_APP_MP" \
  --module example.korda/example.BinaryCapture
```

The same mode-specific argument is needed at Native Image build time. The
research toolchain is GraalVM CE 25.6.5.1+2.1 on Java 25.0.5.1. The single SDK
JAR supplies foreign descriptors, resources and runtime-initialization metadata;
consumers do not enumerate C functions, write reflection configuration or run a
tracing agent for Korda.Mxc. Native Image's own Linux compiler/linker build
prerequisites still apply. A JVM-only consumer does not need that build toolchain.

```bash
native-image -O2 -march=compatibility \
  --enable-native-access=ALL-UNNAMED -cp "$MXC_APP_CP" \
  example.BinaryCapture korda-example-classpath

native-image -O2 -march=compatibility \
  --enable-native-access=io.github.izuloom.korda.mxc \
  --module-path "$MXC_APP_MP" \
  --module example.korda/example.BinaryCapture korda-example-module
```

The resulting executable does not need a Java launcher permission argument when
run. It contains the runtime resources but still loads the verified shared
native engine at runtime and requires the declared Linux libraries and backend
capabilities. It is not a fully static/musl executable. Maven applications may
use the selected `org.graalvm.buildtools:native-maven-plugin:1.1.20` with the same
application build arguments. Full permission, CPU-target and compiler-limitation
details are in [MXC-C05](../contracts/MXC-C05-native-image.md).

## Binary execution and typed request construction

This example sends four bytes, including NUL and a non-UTF-8 byte, through trusted
command text. It never decodes output to make capture work:

```java
package example;

import java.time.Duration;
import io.github.izuloom.korda.mxc.*;
import io.github.izuloom.korda.mxc.config.*;

public final class BinaryCapture {
    public static void main(String[] args) throws Exception {
        var request = ContainerRequest.builder("/usr/bin/cat")
                .containment(Containment.bubblewrap())
                .environment(Environment.backendDefault())
                .timeout(Duration.ofSeconds(10))
                .build();
        var capture = CaptureOptions.defaults()
                .withInput(new byte[] {0, 1, (byte) 0xff, 10});

        try (var client = Mxc.create()) {
            ExecutionResult result = client.run(request, capture);
            byte[] output = result.stdout();
            System.out.println("exit=" + result.outcome().exitCode()
                    + ", timeout=" + result.outcome().timedOut()
                    + ", stdoutBytes=" + output.length);
        }
    }
}
```

`ExecutionResult` owns immutable snapshots; constructor inputs and returned byte
arrays are copied. `stdoutUtf8()` and `stderrUtf8()` are explicit strict decoders
and can throw `CharacterCodingException`. A nonzero workload exit is ordinary
result data, including a launcher that starts and then reports a host denial.
Successful SDK invocation is not evidence that the requested workload or
isolation setup succeeded.

Command text follows MXC's actual parser. Java neither adds a shell nor provides
an argument-escaping DSL. Use trusted command text and do not concatenate
untrusted fragments into a command. `Path` values retain lexical meaning rather
than silently expanding `~` or canonicalizing a security rule.

`Environment.backendDefault()` preserves backend defaults. `replace(entries)`
uses precisely that ordered list; an empty list is different from omission.
`overlay(entries)` requests an overlay on backend defaults. Neither explicit
form silently merges `System.getenv()`. All typed inputs reject null; absent
optional fields remain distinct from empty, false, zero and JSON null.

`timeout(Duration)` accepts only exact nonnegative whole milliseconds up to
4,294,967,295. It rejects fractional milliseconds instead of rounding them to
zero. Zero and omitted execution timeout are unlimited under the native contract.
The convenience duration does not include a new Java-side launch deadline.

Default capture retains at most 16 MiB for each output, takes at most 16 MiB of
copied input, and sends stdin EOF after that input. The default overflow mode
`FAIL` requests termination and yields a typed error with partial output.
Explicit `TRUNCATE` retains prefixes, keeps draining and marks truncation on the
result. The default post-terminal drain limit is two seconds; incomplete draining
fails with `DRAIN_TIMEOUT` and partial output instead of silently reporting EOF.
Use live streams for larger or interactive input.

## Full-duplex streams without a wait/read deadlock

Claim all three endpoints before starting a wait. Drain stdout and stderr
concurrently while writing input. The following application utility copies regular
host files through a child using bounded stream buffers; it does not call
`readAllBytes()` or retain the complete outputs in heap memory.

```java
package example;

import java.io.*;
import java.nio.file.*;
import java.util.List;
import java.util.concurrent.*;
import io.github.izuloom.korda.mxc.*;
import io.github.izuloom.korda.mxc.config.ContainerRequest;

public final class DuplexFiles {
    public static WaitResult copy(Mxc client, ContainerRequest request,
                                  Path inputFile, Path outputFile, Path errorFile)
            throws Exception {
        try (var workers = Executors.newVirtualThreadPerTaskExecutor();
             var process = client.spawn(request)) {
            OutputStream stdin = process.stdin().orElseThrow();
            InputStream stdout = process.stdout().orElseThrow();
            InputStream stderr = process.stderr().orElseThrow();

            var completed = new ExecutorCompletionService<Long>(workers);
            Future<Long> input = completed.submit(() -> {
                try (stdin; var source = Files.newInputStream(inputFile)) {
                    return source.transferTo(stdin);
                }
            });
            Future<Long> output = completed.submit(() -> drain(stdout, outputFile));
            Future<Long> error = completed.submit(() -> drain(stderr, errorFile));
            var pumps = List.of(input, output, error);
            boolean complete = false;
            try {
                for (int i = 0; i < pumps.size(); i++) {
                    completed.take().get();
                }
                WaitResult outcome = process.waitFor();
                complete = true;
                return outcome;
            } finally {
                if (!complete) {
                    for (Future<Long> pump : pumps) {
                        pump.cancel(true);
                    }
                }
            }
        }
    }

    private static long drain(InputStream source, Path destination) throws IOException {
        try (source; var target = Files.newOutputStream(destination)) {
            return source.transferTo(target);
        }
    }
}
```

The resource declaration order closes the process before closing the worker
executor. Completion-order collection observes a failing pump without first
waiting for the child or another blocked pump. An interrupted/failing caller
cancels the remaining pumps and enters process close, which requests termination
and uses the bounded cleanup-observation rule. The SDK polls native termination
even before a public wait, so post-terminal drain limits already apply while
the utility collects pumps. Host files are the application's own IO, separate
from filesystem paths exposed inside the sandbox. For sockets or custom streams,
supply their own timeout and cancellation rules: the SDK cannot make an arbitrary
application-provided blocking stream interruptible.

The first `stdin()`, `stdout()` or `stderr()` call exclusively claims that endpoint
for direct access; repeated calls return the same wrapper. The wrapper serializes
calls in its direction, while different directions can progress concurrently.
The first wait closes **unclaimed** stdin and switches **unclaimed** outputs to
discard. Already claimed output remains the caller's responsibility. Calling a
wait while refusing to consume claimed output can therefore apply backpressure
indefinitely. A later getter cannot reclaim an endpoint already assigned to
discard/EOF.

`process.capture(options)` instead atomically claims all untouched endpoints.
Do not call a stream getter, even just to inspect its presence, before choosing
capture. Capture rejects earlier direct claims, wait/discard transitions and
inherited stdio. Ordinary `spawn` uses pipes; `SpawnOptions.inherited()` explicitly
chooses inherited stdio, which the pinned LXC route does not support.

Stream queue waits are interruptible and use `InterruptedIOException`, preserving
interrupt status and transferred-byte information. Closing stdin attempts to
flush accepted bytes before closing its input pipe within the close budget;
incomplete delivery is reported. PTY input has the canonical/raw-mode distinction
described below. Closing an output discards that endpoint's buffered remainder and may
give the child a broken pipe. Closing one stream is not a request to terminate
the whole process. See [MXC-C03](../contracts/MXC-C03-ownership-async-io.md).

## Observation, cancellation, termination and cleanup

| Operation | Meaning |
| --- | --- |
| Request `timeoutMillis` / `timeout(Duration)` | Native execution deadline; zero or absence is unlimited |
| `process.poll()` | Pure cached terminal observation; no native call, IO claim/discard or waiter registration |
| `process.waitFor(...)` | Observe termination, with wait mode's unclaimed-IO transition |
| `operation.await(Duration)` | Limit only this observation; expiry leaves the operation available to await again or cancel |
| `operation.cancel()` | Explicit operation-specific request; accepted cancellation is not proof of native quiescence |
| `process.terminate()` | Request native forced process-tree/container termination and observe the eventual result |
| `closeAsync()` / `operation.cleanup()` | Observe actual resource cleanup, separately from result publication |
| `close()` | Initiate cleanup and observe it within the client's close budget |

Cancellation of an owned run/capture or an unpublished spawn requests termination
or cleanup when the native call returns. Cancellation of `waitForAsync()` only
detaches that waiter. A successfully published spawn has transferred ownership;
cancelling its completed spawn operation cannot retroactively kill the process.
The public `terminate()` is also a terminal observation: like a first wait it
discards unclaimed outputs and closes unclaimed stdin. It leaves directly claimed
or capture-owned streams with their existing owners. Internal operation
cancellation signals do not steal capture streams or apply that public transition.
Cancelling a `CompletableFuture` obtained from `completion().toCompletableFuture()`
only cancels that detached observation; use `MxcOperation.cancel()` for the SDK
protocol.

This example explicitly chooses to cancel an owned run after an observer timeout:

```java
package example;

import java.time.Duration;
import java.util.concurrent.TimeoutException;
import io.github.izuloom.korda.mxc.*;
import io.github.izuloom.korda.mxc.config.ContainerRequest;

public final class AsyncControl {
    public static ExecutionResult awaitOrCancel(Mxc client, ContainerRequest request)
            throws InterruptedException, TimeoutException {
        MxcOperation<ExecutionResult> operation = client.runAsync(request);
        try {
            return operation.await(Duration.ofSeconds(1));
        } catch (TimeoutException observerExpired) {
            CancellationDisposition disposition = operation.cancel();
            operation.cleanup().thenAccept(report -> System.out.println(
                    "cancel=" + disposition
                    + ", resourcesReleased=" + report.nativeResourcesReleased()));
            throw observerExpired;
        }
    }
}
```

The timed await alone did not cancel the operation. This utility's explicit
timeout branch does. If the caller interrupts `operation.await`, the operation
continues unless that caller separately cancels it or closes the owning client.
In contrast, interruption of synchronous owning `client.run`, `spawn` or
`spawnPty` requests cancellation before it returns an unowned child to nobody.

`poll()` remains empty until serialized native wait finalization publishes an
authoritative result, even if an earlier native poll noticed exit. A published
`WaitResult` is not proof that all output descriptors have finished cleanup.
For PTY, normal finalization first lets merged output reach natural EOF, or
records the drain timeout or an explicit forced closure. The public result can
therefore remain pending during that output-drain interval after native exit.
Native timeout has reason `EXECUTION_TIMEOUT`; other termination reasons record
the first owner-issued successful kill cause. A later output drain failure does
not rewrite an already published outcome.

The default client admits 64 shared process/lifecycle slots, including active,
pending and cleanup-retained children and envelope-only lifecycle calls, with
256 KiB per-endpoint Java queues. Admission is fail-fast rather than an unlimited
backlog. There are at most 1,024 live wait registrations per process and 64 queued
resize commands. These are design resource budgets, not measured throughput
claims. `ClientOptions` configures admission, endpoint buffer size, drain timeout
and close timeout. The waiter and resize caps are fixed SDK bounds in this
revision, not additional builder options.

## PTY size and merged output

PTY uses one merged output stream; `stderr()` is absent. Sizes are specified as
columns then rows and must each be 1..32767. `PtySize.defaults()` is 80 by 24.
The following intentionally demonstrates control only; terminal output is not
claimed for manual reading. Leaving the resource scope requests termination,
discards unused output and observes the bounded close result:

```java
package example;

import java.time.Duration;
import io.github.izuloom.korda.mxc.*;
import io.github.izuloom.korda.mxc.config.ContainerRequest;

public final class PtyControl {
    public static void resizeThenStop(Mxc client, ContainerRequest request)
            throws Exception {
        try (MxcPtyProcess terminal = client.spawnPty(request, PtySize.defaults())) {
            MxcOperation<PtySize> resize = terminal.resizeAsync(new PtySize(120, 40));
            PtySize applied = resize.await(Duration.ofSeconds(1));
            System.out.println("terminal=" + applied.columns() + "x" + applied.rows());
        }
    }
}
```

Interactive applications must drain their claimed merged stdout concurrently
and supply input using the same stream ownership rules. Terminal mode may alter
how input/output behaves; PTY is not a replacement for byte-transparent pipes.
Closing its input requests the native bridge's canonical-mode VEOF behavior.
Raw-mode applications need their own completion protocol; input closure does not
promise to end them. Flush acknowledges delivery to the bridge pipe, not terminal
processing or receipt by the application running inside the sandbox.

The native bridge's output must normally reach EOF before final native wait
stops it. The SDK applies the configured post-terminal drain deadline first;
expiry fails capture with `DRAIN_TIMEOUT` and partial output. Direct readers
consume already buffered bytes and then receive `IOException`. Explicit close
can discard unread output as part of cleanup. A pipe IO failure is never relabeled
as normal terminal EOF by Java.

There is a limit in the pinned upstream bridge: internal reader/sink errors can
end output without a diagnostic in the C ABI. The SDK cannot recover those bytes
or identify every such loss. Retained capture bytes are exact bytes received by
the SDK; `stdoutTruncated()` describes known SDK omissions and is not a transport
integrity guarantee. Native exit success and observed EOF do not remove this
upstream limitation. See the [bridge research](../research/pty-bridge-drain.md)
and [ownership contract](../contracts/MXC-C03-ownership-async-io.md).

`resize(PtySize)` waits and declares `InterruptedException`. `resizeAsync`
cancellation removes an undispatched command; after dispatch it cancels only
observation, never kills the process and cannot undo an applied size. `size()`
reports the last successful actual result. The timed await above is not a hard
native resize deadline.

## Explicit Dev and exact JSON authorization

Stable typed requests always serialize contract `1.0.0`. `DevContainerRequest`
uses `1.1.0-alpha`; `ExactRequest` also structurally accepts registered
`0.9.0-alpha` documents for compatibility. Choosing a Dev version does not grant
experimental permission. `JsonOptions(true)` is an independent explicit choice.

```java
package example;

import io.github.izuloom.korda.mxc.*;
import io.github.izuloom.korda.mxc.dev.*;

public final class DevUsage {
    public static ExecutionResult run(Mxc client) throws InterruptedException {
        ExactRequest request = ExactRequest.of("""
                {
                  "version": "1.1.0-alpha",
                  "containment": "bubblewrap",
                  "process": {"commandLine": "/usr/bin/printf hello"},
                  "test": {"message": "explicit development example"}
                }
                """);
        MxcDev dev = MxcDev.attach(client);
        return dev.run(request, new JsonOptions(true), CaptureOptions.defaults());
    }
}
```

The Dev view borrows the existing client and cannot close it or load a second
engine. For typed authoring, use `ExactRequest.from(DevContainerRequest.of(common))`
and pass the same explicit options. Exact JSON preserves original document text,
known version and omission/null distinctions; it is not an unchecked escape hatch.
Duplicate keys, unknown closed-contract fields, invalid shapes and exceeded
budgets are rejected. Requests are limited to 1 MiB UTF-8, nesting depth 64,
1 MiB per string and 1,024 characters per number token.

Every invocation, including `lifecycleJson(..., dryRun=true, ...)`, validates
structure/expected phase, then Linux scope, then UI intent. It rejects explicit
non-Linux containment, excluded ID prefixes and non-Linux backend policy blocks
before native calls. In particular, a `w365:` ID cannot cause a remote Windows
service call merely because the native Linux library contains that route. A
present common UI object, even `{}`, fails `POLICY_VALIDATION`: the pinned Linux
backends accept and ignore UI policy, so Java deliberately refuses to pretend
those controls are enforced.

The pinned Bubblewrap and LXC SDK routes do not provide generic persistent
provision/start/exec/stop/session lifecycle. Dev's exact request/result types and
dry-run entrypoints preserve explicit unsupported outcomes, not successful
container state transitions. One-shot lifecycle flags do not change that limit.
An envelope-only operation uses one platform owner and no stream IO owner.
Cancellation before dispatch skips it; cancellation during the native call stops
observation without preempting or rolling back that call. The owner frees the
eventual response before releasing its admission slot, and client close includes
that pending cleanup.
No SDK call substitutes the Hyperlight CLI, provisions a remote Windows machine
or executes an unisolated host process. The exact exclusions are normative in
[MXC-C04](../contracts/MXC-C04-schema-security-linux.md).

## Errors and continuing cleanup

Pure Java input mistakes use `NullPointerException` or `IllegalArgumentException`;
conflicting stream ownership is a state error. Actual SDK failures use
`MxcException.code()`. `nativeDetail()` contains only copied fields available
from the C ABI and may be empty for a Java preflight refusal. Partial capture is
available through `partialResult()` when an operation retained output before
failing. Nonzero process exit alone does not throw `MxcException`.

`close()` has a five-second observation budget by default. Timeout throws
`MxcCleanupException` with `CLEANUP_TIMEOUT`; the cleanup stage remains live.
Interrupted close restores the thread's interrupt flag and uses `CANCELLED`
with an `InterruptedException` cause. Completed cleanup with failures throws
using the first failure's code. `nativeResourcesReleased=true` means SDK-owned
native resources owned by the report are released, not that every backend host
artifact disappeared; the report can still contain cleanup failures. The verified
process-wide library and loader-cohort caches are deliberately retained and are
excluded from that release flag.

Applications should retain access to eventual cleanup, including suppressed
exceptions added by try-with-resources:

```java
package example;

import io.github.izuloom.korda.mxc.*;

public final class FailureHandling {
    public static void inspect(MxcException failure) {
        System.err.println("SDK error=" + failure.code());
        failure.partialResult().ifPresent(partial -> System.err.println(
                "retained stdout bytes=" + partial.stdout().length));
        observeCleanup(failure);
        for (Throwable suppressed : failure.getSuppressed()) {
            observeCleanup(suppressed);
        }
    }

    private static void observeCleanup(Throwable failure) {
        if (failure instanceof MxcCleanupException cleanupFailure) {
            cleanupFailure.cleanup().thenAccept(report -> System.err.println(
                    "resourcesReleased=" + report.nativeResourcesReleased()
                    + ", cleanupFailures=" + report.failures().size()));
        }
    }
}
```

Native messages, request JSON, environment values, proxy credentials, warning
strings and process output may be sensitive. Default diagnostic rendering is
redacted; inspect raw fields deliberately rather than logging them routinely.
An overdue cleanup never authorizes a caller to free native state or start a
second native-handle caller. Closing the client tracks every accepted start and
child through actual cleanup.

## Kotlin/JVM use

The API is ordinary Java consumed by Kotlin/JVM; no Kotlin DSL or coroutine layer
is required. Records use their Java accessor methods. JSpecify nullness rejects
null options and null collection elements in the independently checked Kotlin
consumer.

```kotlin
package example

import java.time.Duration
import io.github.izuloom.korda.mxc.*
import io.github.izuloom.korda.mxc.config.*

object KotlinCapture {
    fun copy(): ByteArray = Mxc.create().use { client ->
        val request = ContainerRequest.builder("/usr/bin/cat")
            .containment(Containment.bubblewrap())
            .environment(Environment.replace(listOf(EnvironmentEntry("LANG", "C.UTF-8"))))
            .timeout(Duration.ofSeconds(10))
            .build()
        val result = client.run(
            request,
            CaptureOptions.defaults().withInput(byteArrayOf(0, 1, -1, 10))
        )
        result.stdout()
    }
}
```

Kotlin `use` has the same resource and suppressed-close-exception semantics as
Java's owned client. Suspending or cancelling an application coroutine does not
automatically define an MXC cancellation request; an application adapter must
explicitly connect its cancellation policy to `MxcOperation.cancel()` and retain
cleanup observation.

## Host capability and security boundaries

`platformSupport()` and `availableBackends()` perform fresh native discovery.
They are advisory: finding a binary is not proof that kernel namespaces, host
security profiles, network helpers or privileges allow a workload. The SDK
reports the actual failure and does not install packages, run sudo, change
sysctls, disable AppArmor or switch to weaker isolation.

Fresh discovery and native telemetry queries are synchronous caller-thread calls.
Each takes a counted open-client query lease, separate from process/lifecycle
admission slots; close waits until its temporary native storage is released.
New native queries after close fail `CLOSED`. Cached `runtimeInfo()` remains
readable after close and makes no native call. Retrieving the borrowed telemetry
view itself requires an open client; a retained view still checks that gate for
each native query.

Bubblewrap needs usable namespace/seccomp support and the dependencies for the
requested network mode. Default-deny networking uses a private network namespace.
The source's base Bubblewrap floor is 0.5.0; masking missing denied paths under a
read-only source needs 0.11.0 or later and compatible unprivileged OverlayFS,
with the source's setuid restrictions. LXC needs a configured runtime plus
explicit distribution/release; its network policy path requires root, which the
SDK does not acquire. LXC root workloads also have the documented ability to
ask container init to start work outside a restricted descendant subtree. The
two backends must not be represented as identical security boundaries.

Filesystem policy adds to a read-only native system baseline; the sandbox is
not an empty filesystem. Host Unix sockets can expose services outside IP network
rules. Native network deny precedes allow, there is no implicit general DNS
allowance, and successfully parsed IPv6 rules do not promise IPv6 connectivity.
Use the backend-specific limits in [MXC-C04](../contracts/MXC-C04-schema-security-linux.md)
when choosing a policy. Policy helpers only propose path fragments; they do not
grant paths until the application explicitly adds them to a request.

The native library normally loads from a verified private cache. An explicit
`ClientOptions.runtimeDirectory` must name an already expanded, exact accepted
runtime bundle; it is not an arbitrary `.so` path or a new extraction root.
Multiple clients share one process-wide cohort. Plugin applications must share
one defining SDK class loader; a separately loaded SDK copy is rejected with
`RUNTIME_MISMATCH`. See [MXC-C02](../contracts/MXC-C02-abi-binding-loader.md).

Linux telemetry APIs return their exact not-applicable outcomes and do not
invoke the application's consent presenter. No Linux consent store, background
collection or telemetry network service is synthesized.

## Evidence boundary and further reference

The complete [API catalog](../api/public-api.json),
[member index](../api/types-and-members.md) and
[consumer compilation record](../api/consumer-compilation.md) are the signature
authority. This guide's Java and Kotlin examples were separately compiled
against those declaration JARs; the Dev JSON example was checked against the
fixed upstream Dev Schema. They were not executed against a fake SDK and are
not product runtime evidence. The POM is a future dependency specification, not
a claim that these unpublished coordinates resolved.

To reproduce the guide's declaration checks, first follow the linked consumer
compilation record to create the two declaration JARs and set `MXC_API_CP`,
`MXC_JDK` and `MXC_KOTLINC`. Choose `MXC_GUIDE_PROBE` outside both formal
repositories. Copy the six complete Java class blocks into matching `.java`
files under its `src` directory and the Kotlin block into `src/KotlinCapture.kt`.
The standalone `module-info` fragment belongs to the separately documented JPMS
consumer, not to this classpath source directory. Compile without executing the
declaration fixtures:

```bash
"$MXC_JDK/bin/javac" --release 25 -classpath "$MXC_API_CP" \
  -d "$MXC_GUIDE_PROBE/classes/java" "$MXC_GUIDE_PROBE/src/"*.java
JAVA_HOME="$MXC_JDK" "$MXC_KOTLINC" -jdk-home "$MXC_JDK" -jvm-target 25 \
  -classpath "$MXC_API_CP" -d "$MXC_GUIDE_PROBE/classes/kotlin" \
  "$MXC_GUIDE_PROBE/src/KotlinCapture.kt"
```

Validate the `DevUsage` JSON document against the pinned `1.1.0-alpha` Schema
with the same draft-07 oracle used in the Schema research. A Schema match is
structural evidence and does not establish a successful Dev execution.

Separate real native, FFM, POSIX, packaging and Native Image mechanism results
are recorded in the research documents. The current host's strict Bubblewrap
attempt fails while creating a `NETLINK_ROUTE` socket. A returned child handle
followed by exit code 1 is preserved as that failure; it does not establish a
successful isolated workload. Full successful Linux security/IO/PTY/LXC cases,
both CPU architectures and actual binary compatibility remain explicit
product acceptance gates. No example or document check replaces them.
