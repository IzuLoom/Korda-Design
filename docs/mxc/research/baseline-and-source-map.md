# MXC baseline and source review map

Status: source audit completed for the surfaces described below; host-dependent execution acceptance remains separate.

## Pinned source

| Item | Fixed value |
|---|---|
| Repository | `https://github.com/microsoft/mxc` |
| Release tag | `v1.1.0` |
| Complete source commit | `c66201839d63cae2239db5e92f1f1d6076cf5181` |
| Native package version | `1.1.0` |
| Rust toolchain | `1.93.0` (upstream channel `1.93`) |
| Stable Java contract target | `1.0.0` |
| Registered exact JSON contracts | `0.9.0-alpha`, `1.0.0`, `1.1.0-alpha` |
| Research execution host | Linux x86-64 |

The source commit is the peeled release `v1.1.0` object returned by the actual remote. Remote `HEAD` was `ca5c0f408b6186efdcf4238facd19394dd6bac9a` when inspected. This newer development head is not the adopted baseline. Updating it requires a source, ABI, contract and regression impact review; a moving branch cannot identify a reproducible SDK. Native package and configuration-contract versions are distinct. Their authorities are [workspace package metadata](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/Cargo.toml), [the Rust toolchain file](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/rust-toolchain.toml), and [the contract-version registry](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/schemas/schema-version.json).

## Complete path index and focused review

[Source inventory](../manifests/source-inventory.json) records all **2,496 tracked paths**, their Git blob identities and role categories. A path marked `indexed` has been enumerated, not certified by a manual review of every line. The following paths were traced for the specific conclusions in this research:

| Surface | Source owner | Reviewed responsibility |
|---|---|---|
| Rust public SDK | `src/mxc-sdk/src/lib.rs`, `policy.rs`, `policy/network.rs`, `options.rs`, `configs/`, `sandbox.rs`, `state_aware_sdk.rs`, `dev/`, `telemetry.rs` | Versioned exports, types, defaults, helpers and operations |
| Native C ABI | `src/ffi/mxc_ffi/src/{lib,error_detail,streaming,pty,state_aware}.rs` | All production externs, layouts, strings, ownership, callbacks and concurrency |
| Native dispatch | `src/mxc-sdk/src/core/mxc_engine/` | Platform routing, experimental permission, launch, discovery and lifecycle capabilities |
| Exact JSON contracts | `src/mxc-sdk/src/core/mxc_contract/`, `schemas/` | Published/development version boundaries and exact structural data |
| Linux process isolation | `src/mxc-sdk/src/backends/bubblewrap/common/` | Tool lookup, namespace setup, filesystem, network, process lifetime, cancellation and PTY |
| Linux container isolation | `src/mxc-sdk/src/backends/lxc/common/` | Explicit LXC selection, command/PTY execution, container-name claims, network and cleanup limits |
| Remote backend distinction | `src/mxc-sdk/src/backends/w365agents/` | Cross-platform host client to a remote Windows service; outside Linux-local acceptance |
| Official .NET binding | `sdk/dotnet/Microsoft.Mxc.Sdk/` | Generated P/Invoke, safe handles, stream/control locks, cancellation and AOT serialization |
| Official Node binding | `sdk/node/src/v1/`, `sdk/node/src/bindings/` | Versioned export closure, workers, subprocess differences, pipes, PTY and captured text |
| Published references | `docs/api-reference/{rust,dotnet,node}/v1/` | Operation/type correspondence and documentation-versus-source drift |
| Upstream tests | `src/ffi/mxc_ffi/tests/`, `src/mxc-sdk/tests/`, SDK test trees, `tests/scripts/` | Contract, memory, process, security and host-specific acceptance obligations |
| Build/distribution | `src/Cargo.toml`, `src/Cargo.lock`, `build.sh`, SDK package projects, pipeline definitions | Native features, dynamic dependencies, code generation, licensing and reproducibility |

## Inventory boundaries

[Native ABI manifest](../manifests/native-abi.json) has all 50 production source function declarations, including the two Windows-only symbols, plus five explicit test-only functions. Exactly 48 production symbols are required in the default Linux library. It also enumerates 23 constants, five `repr(C)` structs, four opaque handle types and one callback type.

[API coverage](../manifests/api-coverage.json) inventories public source declarations using pinned Tree-sitter grammars, with source path, line, language, signature and Linux disposition. It covers Rust's curated V1 modules and re-exported types, .NET's public V1/Dev types, and the TypeScript export closure from the package V1/Dev entrypoints. Fields, properties, explicit trait methods, enum variants and union literals are counted separately. These rows are declaration occurrences across languages, not independent product features. Derived language/library methods are supplied by the host language rather than expanded as new SDK operations.

[Schema coverage](../manifests/schema-coverage.json) inventories all 188 definitions, 474 property occurrences and 123 enum-literal occurrences across the three accepted contracts. Older archived schema files remain in the path index but are rejected by the adopted parser and are not new Java compatibility targets.

## Source precedence and identified reference drift

Implementation and exact configuration contracts decide supported behavior. Upstream prose helps explain it but cannot override guarded dispatch. Examples discovered in this baseline include a broad Rustdoc statement that LXC needs root despite the backend guide's restricted unprivileged case, a discovery list containing Hyperlight despite the SDK streaming dispatcher lacking its execution route, and `ToolsPolicyContainerType` being publicly re-exported while omitted from the Rust type-reference headings. The manifest includes the actual source declaration. See [Linux capability decisions](linux-backend-capabilities.md) and [schema/SDK mapping](schema-and-language-coverage.md).

## Reproduce the fixed-source review

Clone the upstream repository into a local research directory, check out the complete commit in detached mode, and verify `git rev-parse HEAD`. Enumerate `git ls-tree -r HEAD` and compare every path/blob against the source manifest. Read the five ABI source files and compare exported declarations against `native-abi.json`; on Linux compare `nm -D --defined-only` with its `required_in_linux_runtime` set. Reparse the three exact schema files and compare definition names, JSON property pointers and enum values with `schema-coverage.json`. Source-generation scripts, checked-out upstream content and raw outputs stay outside Design and Plan.
