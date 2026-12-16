# Korda.Mxc research and design map

## Fixed baseline

Read [the baseline](research/baseline.md) before using upstream documentation.
The JVM and Native Image share one Java API and one native engine; Linux backend
limitations remain explicit. The Rust SDK, C ABI, .NET SDK, Node SDK, and JSON
Schemas are separate evidence surfaces and must be reconciled.

## Versioned candidate contracts

| ID | Specification | Owner line |
| --- | --- | --- |
| MXC-C01 | [Architecture and public Java API](contracts/MXC-C01-architecture-api.md) | Architecture/API |
| MXC-C02 | [ABI generation, layouts and native loading](contracts/MXC-C02-abi-binding-loader.md) | FFM/AOT |
| MXC-C03 | [Ownership, async, cancellation and IO](contracts/MXC-C03-ownership-async-io.md) | Architecture/API |
| MXC-C04 | [Schema mapping and Linux security](contracts/MXC-C04-schema-security-linux.md) | Architecture/API + upstream audit |
| MXC-C05 | [GraalVM Native Image and automatic configuration](contracts/MXC-C05-native-image.md) | FFM/AOT |
| MXC-C06 | [Single Maven artifact, native distribution and licensing](contracts/MXC-C06-maven-distribution.md) | FFM/AOT |
| MXC-C07 | [Testing, performance and product CI](contracts/MXC-C07-testing-product-ci.md) | Architecture/API |

Source inventories and coverage manifests are owned by the upstream audit line.
Documentation CI and the implementation graph are developed with Plan in
parallel. Shared files and cross-contract changes require integration review.
The [registry](contracts/index.json) records exact revision dependencies and
evidence classes. Candidate designs do not become accepted merely because their
document checks pass; [current phase](../../CURRENT-PHASE.md) preserves open gates.

## Exact coverage and research

- [Source baseline and map](research/baseline-and-source-map.md),
  [tracked inventory](manifests/source-inventory.json) and
  [SDK helper/conformance obligations](research/sdk-helpers-and-conformance.md).
- [Native ABI review](research/native-abi-review.md) and
  [complete ABI manifest](manifests/native-abi.json).
- [Exact Schema/language correspondence](research/schema-and-language-coverage.md),
  [Schema rows](manifests/schema-coverage.json) and
  [Rust/.NET/Node declarations](manifests/api-coverage.json).
- [Linux backend/security boundaries](research/linux-backend-capabilities.md)
  and [native experiments](research/native-experiment-record.md).
- [FFM and Native Image research](research/ffm-aot.md) and
  [Maven/JPMS/packaged consumer evidence](research/maven-ecosystem.md).
- [Single-artifact distribution and actual publication audit](research/single-artifact-distribution.md).
- [Java 25 cold-cache retry and real-native single-JAR JVM/AOT](research/single-artifact-jvm-aot.md).
- [Exact static Schema validation mechanism](research/schema-validation.md) and
  [deterministic historical corpus recipe](research/schema-corpus-recipe.md).
- [PTY bridge draining and finalization](research/pty-bridge-drain.md).
- [Recorded environment gates and resumption conditions](research/environment-gates.md).

## Public API, decisions and independent review

- [Exact public catalog](api/public-api.json) and
  [modular type/member reference](api/types-and-members.md).
- [Every source row's Java disposition](api/coverage-links.json) and
  [coverage guide](api/coverage-guide.md).
- [Independent Java/Kotlin compilation](api/consumer-compilation.md).
- [Prospective consumer guide](guides/consumer-guide.md).
- [Technical decision record](decisions/core-decisions.md).
- [Foundation review](reviews/foundation-review.md),
  [source review](reviews/upstream-review.md),
  [FFM/distribution review](reviews/ffm-distribution-review.md) and
  [architecture/API/security review](reviews/architecture-review.md), and
  [continuation consistency/recovery review](reviews/continuation-review.md), and
  [single-artifact integration review](reviews/single-artifact-review.md).

## Delivery rule

Every integrated design increment must have a matching Plan commit that pins the
actual full Design integration SHA. A passing document check establishes only
document validity. Required consumer compilation, real MXC execution, Native
Image behavior, security tests and remote CI retain their own acceptance gates.
