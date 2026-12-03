# Source-to-Java dispositions and ownership

## Authority and completeness

[coverage-links.json](coverage-links.json) assigns one explicit design disposition
to every row in the three fixed upstream capability manifests. It does not count
repository file inventory rows as public APIs, and it does not claim that a
mapped Java declaration has been implemented.

| Manifest | Fixed source rows | Coverage key |
| --- | ---: | --- |
| [Cross-language SDK API](../manifests/api-coverage.json) | 1,339 | Manifest path plus source entry `id` |
| [JSON Schema](../manifests/schema-coverage.json) | 785 | Manifest path plus source entry `id` |
| [Native ABI](../manifests/native-abi.json) | 88 | Manifest path plus source entry `id` |
| Total | **2,212** | Every composite key occurs exactly once |

All three inputs fix Microsoft MXC v1.1.0 commit
`c66201839d63cae2239db5e92f1f1d6076cf5181`. Their source locations, declarations,
versions and Linux applicability remain authoritative evidence. A Java mapping
does not change an upstream source fact or upgrade an experiment's evidence
level. Formal source inventory coverage is described separately in
[the source baseline](../research/baseline-and-source-map.md).

## Meaning of each disposition

| Disposition | Rows | Meaning |
| --- | ---: | --- |
| `public_api` | 960 | The row has one or more exact catalog symbol targets and a specific Java adaptation. It is designed, not implemented. |
| `binding_only` | 47 | Keep a private ABI/transport or compatibility declaration; raw handles, destructors and unavailable native detail do not become public Java API. |
| `unsupported_linux` | 377 | The fixed Linux-local SDK cannot execute this capability, notably generic persistent lifecycle phases. Retain exact Dev validation and explicit unsupported behavior where applicable. |
| `excluded_platform` | 686 | The capability or option is Windows/macOS/remote-platform specific and has no executable Linux public counterpart. Structural exact-JSON coverage may still recognize its wire form. |
| `compatibility_only` | 88 | Preserve an exact legacy version/field or replace a language-version constant with immutable typed-version access. This does not authorize a less isolated fallback. |
| `language_specific` | 54 | A source-language namespace, constructor, trait, closer, synthetic field or convenience is intentionally adapted to a named Java facility or omitted with a reason. |

Every row has nonempty `implementation_tasks`, `test_families` and a rationale.
Where `java_symbols` is present, every identifier resolves exactly in
[public-api.json](public-api.json). `public_api` rows always have a nonempty Java
target list. Other dispositions may name a public type or rejection operation
that preserves information without claiming execution support.

All 763 Java symbols also have their own task and test ownership, including the
450 `sdk_owned` declarations that have no direct upstream row. Builders,
defensive-copy constructors, cancellation observers, resource budgets and other
Java conveniences are designed SDK responsibilities. They need not be forced
into an artificial one-to-one source mapping. The remaining 313 symbols have at
least one exact `source_ids` correspondence; one source row can map to several
Java symbols and several source declarations can map to one Java symbol.

Implementation task names use the fixed `MXC-*` identifiers in Korda-Plan.
Test-family names are those same task identifiers lowercased, plus the relevant
consumer gate. These links assign behavioral and acceptance responsibility.
They do not grant multiple tasks concurrent ownership of a public source file:
MXC-API owns root public declarations, MXC-SCHEMA owns public `.config`
declarations, and MXC-DEV owns public `.dev` declarations. Other tasks implement
private engines or coordinate a reviewed interface change through that owner.

## Intentional adaptations that require review

**Byte capture:** native `mxc_run_json` and its result are retained privately for
ABI compatibility, but native text capture is lossy for arbitrary bytes/NUL.
Java capture uses spawn plus native descriptor transfer and concurrent bounded
draining. Source `run` capabilities therefore map to the typed Java run/capture
operations, while the lossy ABI capture helper is not falsely described as the
binary implementation. See [the ABI review](../research/native-abi-review.md).

**Cached observation:** upstream `try_wait`/`TryGetExitCode` maps to Java
`MxcProcess.poll()`, with the explicit difference that Java returns only the
authoritative cached result after serialized native wait finalization. It makes
no native call and does not claim/discard streams. `waitFor(Duration.ZERO)` is a
different operation because wait mode still applies its unclaimed-stdio rules.

**Linux UI policy:** the pinned common model explicitly says Bubblewrap and LXC
accept and ignore the common UI object. Java intentionally applies stricter
preflight: any present `ui`, including `{}` or explicit default values, fails
`POLICY_VALIDATION` with no native detail before native entry. This is a deliberate
Java fail-closed decision, not a claim that upstream rejects it. The fields remain
structurally typed and exact-JSON representable. See the pinned
[common model documentation](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/core/mxc_common/models.rs#L733-L747)
and MXC-C04.

**Lifecycle and other platforms:** generic provision/start/stop/session types do
not create a stable Linux container object when the selected Linux backends have
no phase implementation. Dev exact JSON retains complete registered contracts
and explicit errors. Native state-aware dispatch routes by containment or the
substring before the first `:` in `sandboxId`; its remote Windows 365 route is
compiled on Linux. Therefore every invocation, including dryRun, performs Java
scope preflight after structural/expected-phase validation and before UI checks.
It rejects explicit non-Linux containment and the exact prefixes `iso`,
`microvm`, `wsb`, `wslc` and `w365` with `UNSUPPORTED_CONTAINMENT`, empty native
detail and zero native calls. Unknown prefixes or identifiers without a colon
remain subject to the fixed native malformed/unsupported validation; Java does
not attempt a second complete opaque-ID parser.

The same preflight rejects any present backend-specific top-level block named
`appContainer`, `macos_sandbox`, `processContainer`, `seatbelt`, `wslc`,
`hyperlight`, `microvm`, `windowsSandbox`, `isolationSession` or `w365Agents`, even
when an otherwise valid Linux containment was selected. It cannot silently
ignore an external-platform security block. Hyperlight CLI availability does
not create an SDK route; Windows 365 remote execution is outside this
Linux-local scope. Exact readable output metadata such as denial-capture results
is retained without a Linux execution promise. The dispatch basis is the pinned
[state-aware dispatcher](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/core/mxc_common/state_aware_dispatch.rs#L235-L272);
MXC-C04 fixes the complete preflight algorithm.

**Source-language wrappers:** .NET stream closer objects and Node-specific helper
fields are not replicated mechanically. Java stream wrappers own bounded close
signalling, unknown backend/capability/tier identifiers retain their exact string
in strong value types, and absent C ABI fields are never invented. PTY pixel
dimensions remain unavailable because this C ABI carries only rows/columns.

**Telemetry:** all six native operation families and complete output types have
explicit mappings. Linux results remain not applicable and user presenters are
invoked zero times. The native request still requires a valid internal non-null
callback because its null check precedes the Linux not-applicable branch.

## Validation and maintenance

The Design public API check validates exact symbol uniqueness, policy names,
Javadoc and local specification targets. Korda-Plan's fixed-Design input check
must additionally compare the composite source key set, validate every Java
target, require nonempty known task/gate ownership for every source and Java
symbol, and reject an implementation claim or an unresolved placeholder target.
Its full Design commit pin is authoritative; a working-tree catalog is not a
substitute for a merged Design revision.

When a public signature changes, update its members file and exact source links,
rerun the [consumer compilation](consumer-compilation.md), and synchronize Plan
only after the Design increment is merged into `mxc`. A semantic change without
a signature change still requires affected contracts, task behavior and runtime
acceptance to be reviewed. Passing documentation CI does not satisfy those
product tests.
