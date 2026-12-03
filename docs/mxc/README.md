# Korda.Mxc research and design map

## Fixed baseline

Read [the baseline](research/baseline.md) before using upstream documentation.
The JVM and Native Image share one Java API and one native engine; Linux backend
limitations remain explicit. The Rust SDK, C ABI, .NET SDK, Node SDK, and JSON
Schemas are separate evidence surfaces and must be reconciled.

## Contract ownership

| ID | Planned specification | Owner line |
| --- | --- | --- |
| MXC-C01 | Architecture and public Java API | Architecture/API |
| MXC-C02 | ABI generation, layouts, compatibility and native loading | FFM/AOT |
| MXC-C03 | Ownership, asynchronous execution, cancellation and I/O | Architecture/API |
| MXC-C04 | Schema mapping, Linux capabilities and security | Architecture/API + upstream audit |
| MXC-C05 | GraalVM Native Image and automatic FFM configuration | FFM/AOT |
| MXC-C06 | Maven modules, native distribution, dependencies and licensing | FFM/AOT |
| MXC-C07 | Product testing, performance gates and modular product CI | Architecture/API |

Source inventories and coverage manifests are owned by the upstream audit line.
Documentation CI and the implementation graph are developed with Plan in
parallel. Shared files and cross-contract changes require integration review.
These rows reserve document identities; they do not claim that any contract is
already complete or accepted.

## Delivery rule

Every integrated design increment must have a matching Plan commit that pins the
actual full Design integration SHA. A passing document check establishes only
document validity. Required consumer compilation, real MXC execution, Native
Image behavior, security tests and remote CI retain their own acceptance gates.
