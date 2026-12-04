# MXC-C04 — Exact Schema mapping and Linux security

Revision: 3. Status: candidate. Product implementation is not authorized.

Revision 3 places stable and Dev generated code in the same `modules/mxc`
product. One generator emits nonconflicting private packages under
`target/generated-sources/mxc-schema/` and `target/generated-sources/mxc-schema-dev/`
relative to that module, compiled into its single JAR. No Schema/codec module is
published. The accepted schemas, validation budgets and security rules are unchanged.

Revision 2 clarifies the distinct complete-document budgets already recorded in
the public API catalog. Public signatures and the accepted source schemas are
unchanged; request construction does not acquire the larger generic-JSON budget.

## Source authority and version registry

This contract fixes MXC v1.1.0 at
`c66201839d63cae2239db5e92f1f1d6076cf5181` and the exact accepted versions below.
The complete [Schema catalog](../manifests/schema-coverage.json) records each
definition, property occurrence and enum literal with its original JSON Pointer.
The [coverage links](../api/coverage-links.json) give each row an exact public
symbol or explicit internal/excluded disposition and its implementation/test
owner. A Schema-admitted field is not proof of Linux backend enforcement.

| Exact version | Definitions / properties / enum literals | Public authoring |
| --- | --- | --- |
| `0.9.0-alpha` | 54 / 137 / 35 | Advanced exact JSON compatibility only |
| `1.0.0` | 54 / 135 / 33 | Stable `ContainerRequest` and common policy values |
| `1.1.0-alpha` | 80 / 202 / 55 | `DevContainerRequest` common fields and `TestFeature`, plus exact JSON |

Older schema files in the repository are historical source inventory, not extra
accepted versions. Do not accept a version by prefix, assume a semver range or
rewrite an unsupported version to the stable one. `experimental` is an explicit
invocation option and never a permission derived from a JSON property.

Primary sources are the pinned [version registry](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/schemas/schema-version.json),
[stable Schema](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/schemas/stable/mxc-config.schema.1.0.0.json),
[Dev Schema](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/schemas/dev/mxc-config.schema.1.1.0-alpha.json)
and [exact Rust adapters](https://github.com/microsoft/mxc/tree/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/policy/exact).

## Deterministic generation and validation

Use Python 3 and the pinned schemas to generate package-private exact validators,
wire DTOs and static Jackson Core token readers/writers under
`target/generated-sources/mxc-schema`. Public value names and signatures come
from C01's catalog, not a generic schema generator's naming guesses. The generator
consumes a reviewed explicit public-to-wire mapping; changes to that mapping,
the schema hashes or public API must be checked together. It emits a manifest
of every source pointer and generated/public target and fails on an unmapped
row. No runtime schema download, Java reflection, Databind or handwritten JSON
tokenizer is used. Jackson Core owns JSON tokenization and encoding.

The fixed input is JSON Schema draft-07. Compile precisely the present assertion
subset: boolean schemas; local `$ref` into `definitions`; `type`; `properties`;
`additionalProperties`; `required`; `items`; `minItems`; `minLength`/`maxLength`;
`minimum`/`maximum`; `pattern`; `enum`/`const`; `allOf`; `oneOf`; `not`; and
`if`/`then`/`else`. Ignore only the explicit annotation set `$schema`, `$id`,
`title`, `description`, `$comment` and `definitions` as a declaration container.
Reject any future unknown validation keyword during generation rather than
silently weakening validation. Follow draft-07 `$ref` sibling semantics and
type-specific applicability: a `required` assertion alone does not assert that
an instance is an object. `oneOf` requires exactly one successful alternative;
`if` failure chooses `else` without itself becoming a validation error.

The three fixed regex patterns are compiled to Java `Pattern` with reviewed
equivalence tests against the source expressions, not automatically translated
to a different regex dialect. String lengths count Unicode code points. Compare
numeric limits using exact integer/decimal arithmetic, including unsigned 64-bit
values in excluded-platform exact schemas. JSON Schema may structurally accept
an integral JSON decimal whose native deserializer rejects its lexical numeric
form; structural validation never replaces native parsing/semantic validation.

Jackson streaming builds the SDK's small closed `JsonValue` algebra only for
arbitrary annotations, advanced exact validation and unknown native output
extensions. Normal typed request serialization writes known fields directly.
Object/array/string/number/boolean/null are distinct values. Numbers preserve an
exact decimal or integer representation; they never pass through `double` and
lose unsigned-width precision. Object key order is deterministic for generated
typed documents, while supplied exact JSON retains its original valid text.

### Parser and allocation limits

The complete-document budget depends on the entry point. MiB means 1,048,576
bytes; all totals count the complete encoded UTF-8 document, including syntax,
escaping and supplied whitespace.

| Entry point | Maximum complete document | Required application |
| --- | ---: | --- |
| Typed native request serialization | 1,048,576 bytes | Count the final request, including embedded annotation/extension values. |
| `ExactRequest.of` | 1,048,576 bytes | Check the original supplied text before parsing; retain that exact text only after successful validation. |
| Generic `JsonValue.parse` | 4,194,304 bytes | Parse one generic value; this does not authorize a request of the same size. |
| Native JSON result/diagnostic envelope | 4,194,304 bytes | Enforce the total bound before parsing the native envelope. |

All four paths share a nesting limit of 64 containers, a maximum of 1,048,576
UTF-8 bytes per decoded string and a maximum of 1,024 characters per numeric
lexeme. If a previously parsed or constructed `JsonValue` is embedded in a
request, typed request serialization MUST apply the 1 MiB aggregate request
budget again. Successful standalone parsing never waives that smaller limit.
These are explicit SDK resource limits and construction failures, not
undocumented truncation. Check a length before allocating a proportional buffer
and check cumulative size during writing.
The total bound limits aggregate array/object entries as well. Configure the
Jackson token-length bound as an initial allocation guard and separately count
the exact UTF-8 bytes without silently treating UTF-16 code units as bytes.

Reject duplicate keys, malformed UTF-16, malformed JSON, trailing non-whitespace,
unregistered versions, wrong closed fields and structural mismatches. Do not
enable permissive comments, single quotes, NaN/Infinity or multiple root values.
Reject a leading BOM in a supplied Java string. `_comment` can contain arbitrary
JSON, including explicit null and an escaped U+0000; command/environment/path
strings reject NUL because their downstream execution representation cannot
support it. JSON serialization escapes an allowed NUL and never places a literal
NUL inside a native C string. Decoding binary process output is a separate,
explicit charset operation; the JSON rules do not make process capture text-only.

## Stable field mapping

The full mapping is machine-readable in the API/coverage catalogs. This table
fixes the important presence and behavior rules implementers must not infer.

| Java surface | Exact wire field and behavior |
| --- | --- |
| `ContainerRequest.commandLine` | Required `process.commandLine`; nonempty; no Java shell wrapping or requoting |
| `containment` | `process`, `bubblewrap` or `lxc`; LXC value also supplies required `lxc.distribution` and `lxc.release` |
| `containerId` | Optional exact `containerId`; not renamed to a synthetic SDK identity |
| `workingDirectory` | Optional `process.cwd`; preserve lexical spelling; native target validation remains authoritative |
| `Environment.backendDefault()` | Omit `process.env` and `inheritDefaultEnv` |
| Replacement environment | Emit the ordered `KEY=VALUE` array, including an empty array, and false inheritance |
| Overlay environment | Emit the ordered entries and true inheritance; merge with native backend defaults, not Java's full host environment |
| `timeoutMillis` / `timeout(Duration)` | Optional unsigned 32-bit integer milliseconds; exact conversion only, zero means no native deadline |
| `FilesystemPolicy` | Independent optional `readonlyPaths`, `readwritePaths`, `deniedPaths`; retain omission versus empty |
| `NetworkPolicy` | Optional egress/ingress objects; every optional allow/deny/default/hostLoopback field preserves its presence |
| `NetworkPeer` | Exact CIDR and optional exclusions; no DNS resolution or family widening in Java |
| `NetworkPort` | Optional protocol/port/endPort; 1..65535, end requires start and cannot precede it; omission means all matching ports |
| `NetworkRuntimeConfig` | Exact optional `runtimeConfig.networkProxy`; proxy address is not itself an enforced destination policy |
| `LifecyclePolicy` | One-shot `destroyOnExit` and `preservePolicy`; does not create generic lifecycle support |
| `UiPolicy` | All three common UI fields are retained structurally; any present UI block is rejected by Java Linux execution preflight because native Bwrap/LXC ignore it |
| `TelemetryOptions` | Optional `telemetry.enabled`; not an override of Linux not-applicable behavior |
| `LegacyFallback` | Compatibility-only `fallback.allowDaclMutation`; no isolation fallback is permitted |
| `schema`, `comment` | Optional editor `$schema` URI and arbitrary `_comment`; neither changes version or security authority |

Only a positive exact integral millisecond `Duration` or zero can be represented.
Reject negative, fractional-millisecond or out-of-range durations without
rounding/saturation. The maximum is 4,294,967,295 ms, not `Integer.MAX_VALUE`.
Builder omission methods restore absence rather than writing null.

Environment entries preserve order and duplicate names until native processing.
The helper overloads accepting an environment list use that list only; they do
not fill missing variables from ambient process state. The no-argument helper
overloads intentionally snapshot ambient state, and this difference is explicit
in their Javadoc. Helpers never automatically add their proposed paths to a
request or grant the complete home/root directory.

## Linux execution and fail-closed routing

The complete backend evidence is in
[Linux backend capabilities](../research/linux-backend-capabilities.md).

| Requested route | Product disposition |
| --- | --- |
| Default `process` | Bubblewrap on Linux; no unsandboxed host-process interpretation |
| Explicit Bubblewrap | Supported pipes, capture, inherited stdio and PTY when actual host prerequisites are met |
| Explicit LXC | Supported create-and-run pipes/capture/PTY; inherited stdio rejected; host/privilege requirements remain explicit |
| Generic lifecycle for local Bwrap/LXC | Unsupported; preserve phase/containment errors rather than simulate state |
| Hyperlight | Source/CLI capability recorded, but no matching SDK streaming dispatch; no CLI fallback |
| W365 Agents | Remote Windows service, excluded from Linux-local execution even though client code compiles on Linux |
| Windows-specific containment and Seatbelt | Explicit platform exclusion; retain exact schema/source coverage and refusal tests |

The SDK must not retry a failed launch with policy removed, a different backend,
host networking, inherited privileges, disabled isolation, or a hidden remote
service. Neither a native warning nor an exception message authorizes fallback.
The legacy DACL-consent schema field is ignored by the pinned normalized runtime
policy; it does not authorize Java to relax anything. Native backend restrictions
and warnings are preserved, with documented actual limits rather than broader
marketing guarantees.

The execution preflight has a concrete out-of-scope dispatch guard, including
the advanced exact-JSON route and lifecycle dry runs. Permit only absent/default
one-shot containment, `process`, `bubblewrap` and `lxc` as local selections.
Reject any explicitly excluded containment with SDK UNSUPPORTED_CONTAINMENT and
absent native detail before a native operation. For lifecycle phases addressed
by `sandboxId`, take the exact substring before its first `:` and reject the
registered excluded prefixes `iso`, `microvm`, `wsb`, `wslc` and `w365`. Do not
trim, case-fold, decode or reinterpret the opaque suffix. Missing/unknown prefixes
may reach native validation to preserve the real malformed-ID/unsupported result:
the fixed dispatch table cannot route them to another backend. Validate the exact
version/schema and expected phase before applying this gate.

Also reject present backend-specific request blocks `appContainer`,
`macos_sandbox`, `processContainer`, `seatbelt`, `wslc`, `hyperlight`, `microvm`,
`windowsSandbox`, `isolationSession` and `w365Agents` wherever the exact version's
top-level request admits them. Pairing an excluded block with `containment:
"bubblewrap"` does not make its settings applicable or permit silently ignoring
it. Presence, including an empty block, is sufficient for this scope refusal.
Apply structural/phase checks first, then this scope gate, then the UI-policy
refusal. Unknown future fields already fail exact-schema validation/generation.

This is a narrow scope check, not a replacement sandbox-ID parser. The pinned
[`state_aware_dispatch` table](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/core/mxc_common/state_aware_dispatch.rs)
routes the five prefixes, and the
[`mxc_engine` dispatcher](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/core/mxc_engine/state_aware.rs)
includes W365 on Linux. An operating-system check alone would not prevent remote
Windows service calls. A future upstream prefix change fails the mapping/drift
gate and requires a reviewed scope decision before updating the engine pin.

There is one explicit stricter Java policy decision. The pinned
[`UiPolicy` model documentation](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/core/mxc_common/models.rs)
states that LXC and Bubblewrap accept and ignore `policy.ui`. Therefore a
Linux-local request containing a `ui` block, including an empty/default block,
fails Java execution preflight with POLICY_VALIDATION and absent native detail.
Typed values and exact-JSON structural validation may represent the block, but
execution cannot falsely imply its controls are enforced. The error explains
the upstream accept-and-ignore behavior; it must not claim native rejected it.
This documented additional refusal preserves isolation intent. It is distinct
from the explicitly compatibility-only legacy fallback field and is tested as
an intentional Java/upstream behavioral difference.

Discovery is a fresh native report combined with known SDK-route limitations.
It is advisory and cannot replace launch-time validation. Unknown native backend
names/capability names/isolation tiers are retained by typed wire-value records;
an unknown discovered backend does not become a selectable supported containment.
Failure diagnostics distinguish missing runtime, missing tool, unsupported route,
host denial and native backend failure, while keeping the native message/code.
Do not run sudo, install packages, modify sysctls, disable AppArmor or rewrite
firewall policy as an automatic discovery/remediation action.

## Host prerequisites and policy boundaries

The planned release floor is Ubuntu 24.04 LTS, glibc 2.39 and OpenSSL 3. That
choice is a distribution target awaiting actual release-baseline acceptance,
not a claim this research host exercised it. Ubuntu 24.04's AppArmor restrictions
on unprivileged user namespaces require an appropriate host/backend profile;
the SDK must report denial and must not disable that host protection. Source:
[Ubuntu 24.04 release notes](https://documentation.ubuntu.com/release-notes/24.04/).

Bubblewrap requires usable user/network namespaces and the backend's seccomp
support. The basic bwrap floor is 0.5.0; masking missing denied paths under a
read-only source requires 0.11.0 or later and compatible unprivileged OverlayFS,
and refuses setuid bwrap for that mode. Source:
[pinned Bubblewrap guide](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/backends/bwrap/bubblewrap-backend.md).
Default deny networking uses a private network namespace. Network-enabled policy
also requires the actual slirp, namespace, iproute, firewall and conntrack
prerequisites. A permitted rule is not a promise the host provides connectivity.

LXC requires a configured runtime and explicit distribution/release. A properly
configured unprivileged host can execute without a network section; network
policy configuration requires root. The SDK never acquires that privilege.
Killing a live LXC handle stops the container. One embedding process may have
only one live claim to the same LXC name, and freeing the handle owes claim and
network teardown. Source:
[pinned LXC guide](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/backends/lxc/lxc-backend.md).

Filesystem rules are native-enforced policy; Java does not remount or reimplement
them. The backend exposes a read-only system baseline rather than an empty root.
Do not canonicalize away a deny, follow a symlink and widen a grant, add ambient
HOME, or silently drop a missing path rule. Host directories containing Unix
sockets may expose host services outside IP network restrictions; retain this
documented boundary in guides and threat-model tests.

Network deny takes precedence over allow. There is no implicit general DNS
allowance. Native proxy enforcement and explicit direct rules must obey the
selected backend's supported combinations; invalid combinations fail instead of
losing rules. An external proxy's destination policy is caller-owned. Bubblewrap
slirp currently does not provide useful IPv6 connectivity merely because an
IPv6 allow rule parses. LXC IPv6 is similarly not guaranteed, and stock bridge
DHCP renewal may be blocked on long runs. The LXC root workload can ask container
init to launch work outside the restricted descendant subtree; do not claim
this is the same security boundary as Bubblewrap. A native network provider
exit is detected; an alive but wedged provider is not necessarily detected.

## Output, logging and telemetry

Capture bytes are opaque and may contain secrets or malformed text. Default
`toString`, exception summary and diagnostics redact command arguments,
environment values, policy document contents, proxy credentials and process
output. Native details are available through explicit accessors, not logged
automatically. Do not emit a request/response body to a logger for routine
debugging. A `System.Logger` category may report operation ID, stage, duration,
SDK/native code, backend ID and cleanup state without payloads.

Warnings remain the exact copied native string list; applications can inspect
them deliberately. Revision 1 has no hidden warn-as-error transformation and
no warning-based policy relaxation. Output metadata is an immutable JSON object
with unknown extension fields preserved under the bounded parser; it is not
arbitrary executable code or a reflected Java object graph.

All six telemetry controls are bound and exposed with the native typed result
distinctions. On Linux the operation is not applicable and a user consent
presenter is not invoked. The native request-consent function nevertheless
requires a valid non-null internal callback before it reaches that platform
decision. Consent-state and telemetry-policy wire spellings are `not-applicable`,
while action-result spelling is `notApplicable`; do not normalize these distinct
wire enums by guessing. Policy `allowsCollection` for NOT_APPLICABLE is true as
an upstream policy predicate, whereas consent-state `allowsCollection` is false;
neither means Linux collection occurs. Preserve the policy included in the same
consent-status response. No Java implementation invents a Linux consent store,
prompt, data collection or background network service.

## Acceptance and honest limits

The native source/contract suites have run against the real fixed engine; counts
and commands are in the [native experiment record](../research/native-experiment-record.md).
The current host cannot create the NETLINK_ROUTE socket needed by the default
strict Bubblewrap setup. A returned process handle followed by exit 1 therefore
does not establish successful isolation. Positive file/network/PTY/LXC tests,
both CPU lanes and the minimum distribution baseline remain mandatory real
acceptance gates. No mocked backend or passing JSON validation substitutes for
them. This contract fixes what must be implemented and tested without claiming
those unexecuted host results.
