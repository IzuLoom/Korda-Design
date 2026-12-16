# Exact contracts and cross-language SDK coverage

## Exact contract counts

| Contract | Definitions | Property occurrences | Enum-literal occurrences | Java handling |
|---|---:|---:|---:|---|
| `0.9.0-alpha` | 54 | 137 | 35 | Explicit Dev compatibility; not the stable authoring default |
| `1.0.0` | 54 | 135 | 33 | Stable Java request mapping |
| `1.1.0-alpha` | 80 | 202 | 55 | Explicit Dev data and experimental authorization |
| Total | 188 | 474 | 123 | 785 individually sourced coverage rows |

Every field occurrence and enum literal has its exact JSON Pointer and Linux disposition in [schema coverage](../manifests/schema-coverage.json). Counts include shared definitions repeated between versions and therefore do not represent distinct Java business concepts. The exact immutable schema files and [version registry](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/schemas/schema-version.json) are authoritative.

## Mapping decisions

Stable Java authoring stamps the fixed stable contract. It does not let normal consumers assemble a version string or depend on a moving development schema. Dev authoring provides typed Linux-applicable models for the fixed development contract and an advanced complete exact-JSON route for registered versions. The latter preserves document meaning; experimental permission is a separate invocation control and cannot be granted by the JSON document itself. Stable and Dev operations may share engine/FFM internals, but their public type/version contracts remain explicit.

Generate exact internal data models and serializers from the pinned schema, with handwritten, idiomatic public policy facades where the stable authoring model intentionally differs. Do not expose reflection-based arbitrary-object serialization as a route around the closed contract. Native validation remains authoritative for backend semantic constraints even after Java structural validation. Unknown fields, unknown versions and phase mismatches fail. Do not silently erase fields to make a request execute.

Presence must survive mapping. `process.env` omitted, an empty array, a nonempty array, and `inheritDefaultEnv` explicitly false represent different authoring choices. In particular, Java must not transform an empty environment into omission. Timeout is an unsigned 32-bit millisecond field from 0 through 4,294,967,295; narrowing it to signed `int` without range validation loses valid input. Network port ranges use their own exact bounds. Omitted network rules do not authorize unrestricted access. Source: [stable schema](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/schemas/stable/mxc-config.schema.1.0.0.json), [Rust stable adapter](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/policy/exact/v1_0.rs).

Annotations without a constrained scalar type, including `_comment`, require an explicit JSON value representation rather than forced stringification. Some values are accepted structurally but meaningful only for excluded backends; keep their exact Dev schema inventory and their native refusal semantics. A Schema declaration is not a Linux execution-support claim. `fallback.allowDaclMutation` is a legacy DACL-consent declaration retained by the exact schemas; the pinned native parser test `legacy_fallback_settings_do_not_change_runtime_policy` establishes that it does not alter normalized runtime policy. It never authorizes Java to execute without isolation. This is an explicit compatibility-only field rather than an implemented Linux security feature.

## Native and language surface correspondence

| Capability | Rust | .NET | Node | Java design obligation |
|---|---|---|---|---|
| Captured run | Byte-preserving result | Text result | Text result | Byte-preserving capture plus explicit decoding convenience |
| Live pipes | Owned Rust IO traits | Owned Stream objects | Node streams | Safe Java input/output streams with serialized native calls and clear EOF behavior |
| PTY | Explicit process type | Explicit process type | Explicit process type | Explicit separate terminal API; merged output; no implicit PTY allocation |
| Inherited stdio | Extensible spawn options | Extensible spawn options | Extensible spawn options | Bubblewrap allowed; LXC rejected according to native route |
| Async wait/capture | Rust API largely blocking | Tasks and cancellation semantics | Promises and workers | Deliberately designed cancellation/control state machine; do not infer cancellation parity from async spelling |
| Discovery | Native current-host data | Native JSON projection | Some module-lifetime caching | Advisory native discovery and fresh launch validation |
| Phase lifecycle | Typed stable and exact Dev | Typed stable and exact Dev | Typed stable and exact Dev | Source coverage and explicit Linux-local unsupported behavior |
| Policy helpers | Pure environment/path helpers | Equivalent helper family | Equivalent helper family | Java Linux helper implementation; no C ABI exists for these helpers |
| Errors | Code/message/context plus optional details | FFI status and structured fields | Language error projection | Preserve C ABI fields and acknowledge missing arbitrary Rust `details` |
| Consent | Synchronous/async presenter types | Presenter Tasks | Presenter Promise | Linux notApplicable behavior; no invented collection/prompt |

Authorities: [Rust operations/types](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/api-reference/rust/v1/api.md), [.NET operations/types](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/api-reference/dotnet/v1/api.md), [Node operations/types](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/api-reference/node/v1/api.md), and the corresponding source declarations linked row by row in the API manifest.

## Source extraction and completeness checks

[API coverage](../manifests/api-coverage.json) records **1,339 source declarations**: 464 Rust, 459 .NET and 416 Node. The extraction used Tree-sitter 0.25.2 with Rust 0.24.0, C# 0.23.1 and TypeScript 0.23.2 grammars. All selected source files parsed without syntax errors. TypeScript names are resolved through the public package entrypoint export graph rather than treating every exported implementation helper as a supported root API. There were no unresolved named exports in that closure.

The source inventory includes 262 type declarations across languages, 89 free operation declarations, 156 methods, 27 explicit Rust trait methods, 179 Rust fields, 396 properties, 161 enum variants, 60 TypeScript literal values, eight constants/constant-or-field declarations and one namespace. Language aliases, nested containment variants and repeated V1/Dev names are intentional occurrences, not accidental double counting. Host-language inherited methods and derive-generated library behavior are represented by their owning type, not expanded into an artificial SDK workload.

Upstream reference headings were cross-checked against the source inventory. Rust adds `ToolsPolicyContainerType`, which is re-exported in source but omitted from reference type headings, and the three Dev option types. The .NET/Node Dev option types are likewise extracted from source even though their Dev references describe them mainly in prose. Namespace aliases such as `policy.filesystem.FilesystemPolicyResult` identify the same declaration as their source owner. `SDK_CONTRACT_VERSION` is a constant, not a class.

The mapping/disposition column is a researched obligation and intentional Linux limitation. It is not a claim that the 1,339 cross-language source declarations have been implemented in Java or that runtime parity has been tested. Exact Java signatures belong to the public API contract; implementation remains unauthorized in this phase.

## Upstream differences to preserve explicitly

The .NET Dev reference states that cancellation of `RunJsonAsync` can stop awaiting without stopping native execution, while other operations own and dispose live handles. Node's platform-support cache can preserve an earlier failure until restart. These are observable language-runtime choices, not requirements to reproduce flawed Java cancellation or stale cache behavior. The Java contract must make its own stronger resource/cancellation guarantees using the actual C ABI constraints and document intentional differences. Sources: [.NET Dev reference](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/api-reference/dotnet/v1/dev.md), [Node platform implementation](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/sdk/node/src/v1/platform.ts).
