# Java types and complete public members

This is the exact prospective public API for the Linux-only Korda.Mxc SDK. It is
a design contract, not production source. The machine-readable authority is
[public-api.json](public-api.json); each symbol includes its signature, Javadoc,
defaults, nullability, errors, ownership, thread-safety, compatibility and task/test
ownership. Implementers must not add implicit constructors or expose FFM types.

## Packages and common rules

- `io.github.izuloom.korda.mxc`: client, process, operation, result, runtime,
  diagnostics and telemetry API; the single `io.github.izuloom.korda:mxc` artifact.
- `io.github.izuloom.korda.mxc.config`: immutable stable authoring, policy helpers
  and the closed JSON value algebra; the same product artifact.
- `io.github.izuloom.korda.mxc.dev`: explicit versioned Dev view and exact JSON
  compatibility access; the same product artifact, with explicit Dev permission unchanged.

One JPMS module `io.github.izuloom.korda.mxc` exports these three packages.
The bootstrap `HelloWorld` API in release `0.1.0` is excluded from the planned
`0.2.0` SDK; C01 documents this explicit pre-1.0 breaking migration.

All public packages use JSpecify 1.0.0 `@NullMarked`. Java null is rejected except
the `@Nullable Object` argument of `equals`. Optional.empty means omitted; JSON
null is an explicit JsonValue. Collections are immutable snapshots and byte
arrays are defensively copied. Builders are mutable and not thread-safe;
detached values are immutable and thread-safe. Native resources occur only in
the client/operation/process ownership tree and never in configuration values.

Record canonical constructors, component accessors, equals/hashCode/toString,
and enum constants/values/valueOf are listed explicitly. Inherited JDK behavior
is governed by the catalog's inherited-member rule. SDK interface inheritance is
declared once: MxcPtyProcess inherits the entire MxcProcess surface. Record/value
toString output must redact payloads; it is not permission to print environments,
JSON, process bytes or raw native diagnostics. Structural equality uses byte
content where a value contains an array.

The catalog's `compiler_generated` marker identifies a language-supplied public
signature shape. It does not permit the default body when the specified behavior
requires an override. Implement explicit equality/hash, redacted `toString` and
defensive accessors where required; in particular, `NumberValue` overrides
equality/hash to follow its scale-independent numeric contract. Declaration-only
fixtures may inherit these shapes because their runtime behavior is not tested.

## Fixed behavior decisions

`MxcOperation.await(Duration)` and `MxcProcess.waitFor(Duration)` apply an
observation timeout and never set a native execution timeout or implicitly kill
the child. `cancel()` is the explicit operation request. Owned run/capture
cancellation terminates; cancelling an independent wait only detaches that
observer. CompletionStage views cannot mutate engine completion. Synchronous
run/spawn conveniences request cancellation if interrupted before transferring
ownership, while the client retains cleanup tracking.

The first direct stream accessor claims its endpoint, and repeats return the
same wrapper. Capture must atomically claim every endpoint before any direct
claim or wait/discard transition. The first wait or public `terminate()` closes
unclaimed stdin and discards unclaimed output; directly claimed and capture-owned
endpoints keep their existing owners. Internal cancellation flags do not take
over capture streams. Claimed output remains the caller's concurrent drain
responsibility. Capture feeds its finite copied input, closes its input pipe,
concurrently drains outputs, enforces explicit FAIL/TRUNCATE behavior and never
treats drain expiry as silent success. PTY stdout is merged and stderr is absent.
PTY pipe closure requests native canonical-mode VEOF; raw-mode applications need
their own completion protocol. Flush acknowledges the owned pipe, not terminal
processing or workload receipt.

PTY native stdio uses ordinary pipes and two upstream bridge threads. On terminal
native polling, start the output drain deadline and wait for natural pipe EOF or
an explicitly recorded drain/forced-close outcome before native wait/free can
stop the bridge. Authoritative `poll`/wait publication follows that finalization,
so native exit can precede the public terminal result. Errors on a transferred
pipe remain IO failures; the Rust reader alone translates terminal-master EIO.
The pinned bridge can turn an internal reader/sink failure into EOF without an
ABI diagnostic. Capture preserves the bytes it receives, and truncation flags
describe known SDK omissions, not a guarantee of complete terminal transport.

Stable typed authoring stamps 1.0.0; Dev common typed authoring stamps
1.1.0-alpha. Complete closed-contract JSON is an explicit Dev compatibility
surface, including 0.9.0-alpha. Non-Linux fields remain visible through source
coverage and exact JSON validation but do not become fabricated Linux features.
Generic phase lifecycle is unsupported by the pinned Bubblewrap/LXC routes;
one-shot destroyOnExit/preservePolicy do not change that fact. Hyperlight CLI
availability does not create an SDK dispatch path; remote Windows W365 is outside
this local Linux product scope. No unsupported route invokes an alternate CLI,
remote provisioner or unsandboxed process.

Exact invocation validates structure and expected phase, then Linux scope, then
UI policy. Explicit non-Linux containment, registered external-platform ID
prefixes and present non-Linux backend policy blocks are rejected before any
native call, including dryRun. This matters because the native Linux dispatcher
can route a W365 prefix remotely. Any present common ui object is likewise
rejected by Java preflight; upstream Bubblewrap/LXC accept and ignore that object.

Every default resource budget is a design bound, not a benchmark result. The
native engine remains authoritative for isolation and semantic policy validation.
The companion consumer experiment document reports compilation separately from
FFM, native engine or isolation execution.

## Modular declaration catalog

| Member reference | Types | Symbols |
| --- | ---: | ---: |
| [Configuration and common immutable values](common-values.md) | 36 | 277 |
| [Client, process, capture and asynchronous operations](process-async.md) | 15 | 146 |
| [Runtime, diagnostics, cleanup and telemetry](runtime-diagnostics-telemetry.md) | 28 | 272 |
| [Explicit Dev and exact JSON access](dev.md) | 7 | 68 |

The complete catalog contains 86 public types and 763 explicit symbols. Each machine-readable symbol points to its owning member reference. Exact Javadoc is retained in `public-api.json`; member tables render the signature and required behavior without duplicating every shared policy.

[Consumer compilation evidence](consumer-compilation.md) records declaration-only Java and Kotlin validation. [Coverage dispositions](coverage-guide.md) explains the separate source-to-API mapping.
