# MXC-C01 — Architecture and public API

Revision: 1. Status: candidate. Product implementation is not authorized.

## Product boundary

Korda.Mxc is a Java 25 Linux SDK over Microsoft's existing Rust engine and C ABI.
Ordinary JVM execution and GraalVM Native Image are equal product targets.
Kotlin is an independently compiled consumer of the Java API; no Kotlin runtime,
DSL, QML or ORM implementation belongs to this product. There is no JNI/C++ bridge,
custom sandbox engine, subprocess CLI adapter, runtime dependency downloader or
remote Windows execution feature hidden behind the Java facade.

The engine is fixed at MXC v1.1.0,
`c66201839d63cae2239db5e92f1f1d6076cf5181`. Stable authoring uses exact schema
`1.0.0`; explicit Dev authoring uses `1.1.0-alpha`; the advanced exact-JSON route
also covers registered `0.9.0-alpha`. The native ABI is an upstream internal ABI,
so Java bindings and native resources are released as one exact cohort. C02 and
C06 define the loader and artifact identity; SDK version numbers are not native
ABI compatibility assertions.

## Modules and ownership

Group ID: `io.github.izuloom`.

| Product path / artifact | JPMS module | Responsibility |
| --- | --- | --- |
| `modules/korda-mxc` / `korda-mxc` | `io.github.izuloom.korda.mxc` | Stable public API; ownership/control/IO; private FFM, loading, codecs, errors and platform diagnostics |
| `modules/korda-mxc-dev` / `korda-mxc-dev` | `io.github.izuloom.korda.mxc.dev` | Explicit experimental typed authoring and exact-JSON compatibility view over a borrowed stable client |
| `modules/korda-mxc-runtime` / `korda-mxc-runtime` | Resource JAR, no API module | Matched native binaries and runtime manifest; classifiers `linux-x86_64` and `linux-aarch64` |
| `modules/korda-mxc-bom` / `korda-mxc-bom` | POM | Align the complete exact release cohort and both classified runtime dependencies |

Tests, `eng/generate`, `eng/native`, `eng/ci` and consumer projects are repository
infrastructure, not additional published products. Generated bindings and codecs
are build outputs, not handwritten public contracts. Main exports only
`io.github.izuloom.korda.mxc` and `.config`. Dev exports only `.dev`. The main
module additionally exports `internal.spi` **qualified to the Dev module**;
all FFM, loader, execution and codec implementation packages remain unexported.
Classpath consumers receive the same supported API boundary even though JPMS
encapsulation is not active there.

Use Jackson Core 3.3.0 streaming internally; do not expose Jackson types or use
Databind/reflection to serialize arbitrary consumer objects. Public packages use
JSpecify 1.0.0 `@NullMarked`, with `@Nullable` only where the declaration catalog
explicitly permits it. No framework, dependency injection container, reactive
streams framework or coroutine library is required. The actual Maven/JPMS/AOT
experiments and exact build plugins are specified in C05/C06.

## Public declaration authority

[public-api.json](../api/public-api.json) is the exhaustive signature and semantic
catalog. [types-and-members.md](../api/types-and-members.md) renders its types,
constructors, record components, enum constants and callable members. Do not
invent overloads, implicit public constructors, bean setters or generated methods
that escape this catalog. Each declaration carries its Javadoc, ownership,
defaults, exceptions, thread-safety and compatibility policy. C03 specifies
shared state-machine behavior; C04 specifies exact wire semantics.

| API family | Intended use and ownership |
| --- | --- |
| `Mxc`, `ClientOptions` | Create a thread-safe client; own all admitted starts, child processes and overdue cleanup |
| `ContainerRequest` and `.config` values | Immutable strongly typed stable request; builders are local mutable construction tools |
| `MxcOperation<T>` | Observe completion, request explicitly defined cancellation, await with observation deadlines and inspect cleanup |
| `MxcProcess`, `MxcPtyProcess` | Explicit live-process ownership; ordinary streams or merged PTY output; concurrent close and waits governed by C03 |
| `WaitResult`, `ExecutionResult` | Detached immutable outcome; binary capture; nonzero exit is data, not an SDK error |
| `RuntimeInfo`, platform/backend records | Fresh advisory discovery and exact cohort diagnostics; never proof of successful isolation |
| `MxcException`, `MxcCleanupException` | Typed SDK failures with retained native detail/partial result; eventual cleanup on overdue close |
| Filesystem policy helpers | Propose typed Linux policy from explicit/ambient environment; do not perform privileged operations or auto-apply grants |
| `Telemetry` and consent values | Preserve six native telemetry controls; Linux returns not-applicable and does not invoke the user's presenter |
| `MxcDev`, exact requests and Dev values | Borrow the same client/owners; never create an invisible second engine or own/close the parent |

Normal consumers use command-line text, policy values, Java streams, durations,
immutable records and completion stages. They never handle native memory or FFM.
The command-line string follows upstream parsing exactly: Java does not construct
an additional shell command, quote a hidden argv list or interpolate environment
values. Arguments are not an implicit shell-injection-safe DSL; C04 documents
the native command semantics and guides show explicit trusted command text.

## Value and behavioral standards

All configuration/result collection inputs are copied, and accessors return
immutable snapshots. Byte arrays are defensively copied on construction and
exposure and compare by content in value equality. `Path` values preserve their
lexical meaning; no automatic realpath resolution, case folding, home expansion
or allow-list broadening occurs. Optional absence is different from a present
empty array, false, zero, empty string or JSON null when the upstream schema
makes that distinction. Builders validate Java invariants at build time; native
semantic validation is still required before actual execution.

Null rejection is `NullPointerException` for non-null parameters. Pure Java
construction/range failures use `IllegalArgumentException`; closed/claimed
resource misuse uses the catalog's state failure. Actual SDK/native failures use
`MxcException`. Synchronous owning operations declare `InterruptedException`.
Observation waits also declare `TimeoutException` for their duration overloads.
Stream queue interruption uses `InterruptedIOException`, as C03 requires. Do not
wrap every exception into an uninformative generic runtime failure.

The public completion stage is a read-only/minimal view: a caller cannot forge
completion by completing a returned future. Explicit `cancel()` is the sole
operation cancellation contract. Ordinary `CompletionStage` dependent actions
have JDK semantics; the SDK dispatches completion away from native owners and
does not swallow exceptions thrown by consumer callbacks. A failed user callback
cannot corrupt handle ownership or block another process's native control lane.

Defaults are specified once and tested at both public and wire levels:

| Setting | Default |
| --- | --- |
| Containment | `process`, resolving to Bubblewrap on Linux |
| Environment and optional policy fields | Upstream backend default/absence; no Java ambient environment merge |
| Request execution timeout | Absent, meaning upstream no limit; explicit zero is also upstream no limit |
| Spawn stdio | Pipes; inherited stdio requires explicit `SpawnOptions` and is unsupported by LXC |
| PTY size | 24 rows by 80 columns; allowed range 1..32767 |
| Maximum admitted children | 64, including starts and cleanup-retained children |
| Queue size per present endpoint | 256 KiB |
| Captured stdout / stderr | 16 MiB each, overflow FAIL, empty input |
| Post-terminal drain timeout | Two seconds |
| Process/client/stream close observation budget | Five seconds |
| Runtime override | Absent; verified bundled runtime discovery is used |
| Dev experimental permission | False; never inferred from a JSON field |

Budgets are engineering bounds, not measured low-memory or latency claims.
Configuring multiple large captures can require substantial heap; C07 includes
the complete resource-cost accounting and pressure tests.

## Native error mapping

Preserve the numeric native status even when its message is absent. The optional
`NativeErrorDetail` copies message, operation, native code text and remediation;
null native strings remain absent. Rust's arbitrary `Error.details` is not
available through this ABI and must not be fabricated. Allocate/zero a fresh
error out-struct per call and free populated fields on every path.

| Native status | Public `ErrorCode` |
| --- | --- |
| 0 | Success; not an exception code |
| 1 | MALFORMED_REQUEST |
| 2 | UNSUPPORTED_CONTAINMENT |
| 3 | UNSUPPORTED_PHASE |
| 4 | BACKEND_UNAVAILABLE |
| 5 | MALFORMED_ID |
| 6 | STALE_ID |
| 7 | NOT_PROVISIONED |
| 8 | NOT_STARTED |
| 9 | ALREADY_STARTED |
| 10 | ALREADY_STOPPED |
| 11 | POLICY_VALIDATION |
| 12 | BACKEND_ERROR |
| 100 | NATIVE_NULL_ARGUMENT |
| 101 | NATIVE_INVALID_UTF8 |
| 102 | NATIVE_PANIC |
| 103 | CONSENT_PERSISTENCE |
| Unknown nonzero status | INTERNAL_ERROR with original numeric status and ABI mismatch diagnostics; never reinterpret as success |

Additional SDK codes distinguish UNSUPPORTED_PLATFORM, NATIVE_ACCESS_DENIED,
RUNTIME_NOT_FOUND, RUNTIME_MISMATCH, RESOURCE_LIMIT, CLOSED, CANCELLED,
CAPTURE_LIMIT, DRAIN_TIMEOUT, CLEANUP_TIMEOUT and IO_ERROR. Cancellation of an
operation observer uses `CancellationException` as specified by C03; CANCELLED
remains available for a structured failure/cleanup record. `MxcCleanupException`
retains the eventual `CompletionStage<CleanupReport>`. Preserve the earliest
causal failure, and attach later cleanup errors without hiding either.

Native panic containment is not protection against Java passing an invalid
pointer or freeing a live handle. Conversely a launcher may fail with exit 1 and
stderr after native spawn returned status 0. These are distinct outcomes; no
heuristic rewrites every nonzero workload exit into a backend exception.

## Dev bridge and unsupported phase API

`MxcDev.attach(Mxc)` creates a borrowed immutable view; closing the parent makes
future Dev operations fail CLOSED. It shares the same admission, deadlines,
loader cohort and cleanup records. There is no stable-to-Dev dependency cycle.
Handle-free lifecycle/dry-run calls reserve the same bounded admission slot and
use one platform control owner; C03 fixes their cancellation, result destruction
and retained-cleanup rules without inventing an uninterruptible-call rollback.
Before borrowing, compare the Dev artifact's compile-time cohort identity with
the main module's identity: SDK release, upstream commit, binding/ABI fingerprint
and exact Schema fingerprints must match. A mismatch is RUNTIME_MISMATCH before
the Dev view schedules work or initiates native activity. Creating the parent
may already have loaded the main module's valid runtime; attaching a mismatched
Dev artifact must not load another cohort or make an additional native call.
BOM alignment alone is insufficient because an
application can override dependency versions; JPMS versions do not cover the
classpath case either.
Public exact-JSON requests are parsed and checked in the Dev artifact; private
stable engine operations receive an immutable invocation with JSON text and
an explicit experimental boolean, never a consumer-supplied FFM callback.

The qualified SPI has a single `DevGateway` interface, a `DevAccess.borrow(Mxc)`
factory and internal immutable invocation records. Its operations return the
existing `MxcOperation<ExecutionResult>`, `MxcOperation<MxcProcess>`,
`MxcOperation<MxcPtyProcess>` and `MxcOperation<JsonValue.ObjectValue>` forms.
Separate entrypoints distinguish run, spawn, PTY, lifecycle dry-run/dispatch and
existing-container run/spawn/PTY; these map directly to the eight inventoried
lifecycle ABI functions. Parameters are JSON text, experimental permission,
the existing capture/spawn/PTY options and an exact phase wire string plus
dry-run flag for lifecycle; no Dev public type is referenced from the main module.

The precise internal method set is:

```java
record ExactInvocation(String json, boolean experimental) {}
record CohortIdentity(String sdkVersion, String upstreamCommit,
                      String abiSha256, String schemaSha256) {}
interface DevGateway {
    MxcOperation<ExecutionResult> run(ExactInvocation request, CaptureOptions options);
    MxcOperation<MxcProcess> spawn(ExactInvocation request, SpawnOptions options);
    MxcOperation<MxcPtyProcess> spawnPty(ExactInvocation request, PtySize size);
    MxcOperation<JsonValue.ObjectValue> lifecycle(ExactInvocation request,
                                                String expectedPhase, boolean dryRun);
    MxcOperation<ExecutionResult> runInContainer(ExactInvocation request, CaptureOptions options);
    MxcOperation<MxcProcess> spawnInContainer(ExactInvocation request);
    MxcOperation<MxcPtyProcess> spawnPtyInContainer(ExactInvocation request, PtySize size);
}
```

These types are public only inside the qualified internal SPI package.
`DevAccess.cohort()` returns `CohortIdentity`; `DevAccess.borrow(Mxc)` returns
`DevGateway`; `DevAccess.installAccessor(Function<Mxc, DevGateway>)` is the
once-only initialization hook. A second installation fails rather than replacing
the accessor. Compute `schemaSha256` from all three registered source schemas,
using their original file bytes at the pinned upstream commit. Form a JSON array
of objects with exactly `version` and `sha256` (lowercase hexadecimal SHA-256 of
those bytes), sorted by ascending Unicode code-point order of `version`. Serialize
that array with sorted object keys, no insignificant whitespace, ASCII escaping,
and UTF-8 without BOM or trailing newline; equivalently, Python
`json.dumps(rows, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('utf-8')`.
The SHA-256 of that serialized byte sequence is the cohort schema fingerprint.
Do not select schemas by a classpath resource's discovery order or hash parsed,
reserialized schema documents instead of their original bytes.

| Exact version | Original source file SHA-256 |
| --- | --- |
| `0.9.0-alpha` | `b5839fea7c6fa50aa829c2ebcfb4d8097f4da3693652129a218ccd41d582a7ea` |
| `1.0.0` | `207254fa94966a800fa70f01a2da73ae813d27fe8847200c92f4dd0e219649c2` |
| `1.1.0-alpha` | `f897524e847d9798d5d95e1005f8871d3c8460872232da5ee916cfba2a49cffd` |

For this source baseline, `schemaSha256` is
`34ec6be35a4ceec032e8ed28f214cc415e760488b3af01e122a938152fd02809`.
The two stable files are under upstream `schemas/stable/`; the development file
is under `schemas/dev/`, each named `mxc-config.schema.<version>.json`.

Implement the access seam with a once-installed main-module accessor: `Mxc`'s
static initialization supplies a stateless method reference to `DevAccess` which
can read its private engine. `DevAccess.borrow` invokes that accessor and checks
the parent's open state. It does not keep a registry of client instances, create
a second owner, use reflection/private lookup or introduce native-image dynamic
reachability. The internal SPI is versioned with the exact release cohort and
is not a supported third-party extension mechanism. Package/module encapsulation
is an API boundary, not a security boundary against hostile code in the same JVM.

Linux Bubblewrap/LXC do not implement generic provision/start/exec/stop/
deprovision phases at this source pin. The Dev methods retain explicit typed
operation/error behavior and exact JSON/dry-run validation; they must return the
native unsupported-phase/containment result for applicable unsupported requests.
Before any such native dispatch, C04's Linux scope gate rejects excluded
containment names and registered nonlocal sandbox-ID prefixes, including W365.
This gate also applies to dry runs and cannot assume that a Linux binary lacks
remote-client code. Locally generated scope refusals have no invented native
detail. Remaining malformed/unknown prefixes can preserve actual native errors.
One-shot LXC persistence does not create a general lifecycle API. Windows and
remote W365 lifecycle are cataloged and excluded from Linux-local execution.
Do not create synthetic IDs, successful state transitions or CLI workarounds.

## Compatibility and documentation acceptance

Stable public source/binary compatibility follows semantic SDK versioning after
the first stable SDK release. A new record component, removed overload, changed
default, error contract, ownership rule or sealed subtype set is a reviewed API
change, not an incidental generator update. Dev has an explicitly experimental
contract and moves only with the exact cohort; its instability never leaks a
moving schema into stable authoring. Runtime replacement requires the exact
manifest/hash/binding identity, even when upstream claims the same release name.

Every public declaration must have meaningful Javadoc covering parameters,
return value, exception conditions, default behavior, ownership, concurrency,
blocking/cancellation and compatibility as applicable. A generic "gets value"
sentence alone does not satisfy behavioral documentation. Examples must compile
in independent Java 25 and Kotlin projects against declarations, and later run
against real packaged artifacts on both JVM and Native Image. Declaration-only
stubs used in this research prove consumer typing, not production behavior.

The [API coverage links](../api/coverage-links.json) connect every audited native,
cross-language and Schema source row to exact Java symbols or an explicit
internal/excluded/unsupported disposition, implementation tasks and test families.
Every uncovered row blocks delivery. The source inventory's 2,496 tracked paths
remain a reproducible index; they are not counted as 2,496 reviewed API features.
