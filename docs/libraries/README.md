# Independently consumable Java libraries

Revision 1 · Candidate contracts · Headless batch H1 · 2026-12-16

A command-line program must be able to acquire a scoped workspace, run a bounded job, verify its receipt and export one digest-checked object. A second consumer can invoke that path over a device connection. Neither consumer requires a model. The smallest MCP server has no execution provider. The agent assembly is an additional client of published APIs. CI jobs must not depend on Docker. No UI, product service, tenant database, billing, account system or product implementation belongs in this batch.

## Ownership and composition

| Contract family | Owns | Does not own |
| --- | --- | --- |
| Workspace, Sandbox, Execution | Relative paths and leases, capability admission, jobs and receipts | Machine selection or business authority |
| Device and remote execution | Delivery, identity binding, connection epochs, stable destination and reconciliation | Execution policy or rebinding a user to another device |
| MCP and adapters | Protocol negotiation, scoped catalogs and tool mediation | Ambient filesystem access, AI orchestration |
| Skills, Harness, Usage | Google ADK integration, context, checkpoints and provider facts | Pricing, payment, implicit approval |
| CI and release | Job life cycle, immutable verification evidence, publication decision inputs | Release credentials or general test framework |
| Documents and Search | Optional parsers, versioned positions, permission-filtered retrieval | Editors, viewers, application storage or a new ORM |

The December 16 Java scope is specialized here. Products may combine public artifacts. Every dependency between distinct libraries MUST resolve an exact already public Maven Central coordinate. Reject Gradle project edges, shared internal sources, sibling outputs, substitution, composite product builds, private mirrors with unverified bytes, local repositories and unpublished sibling candidates, including in tests. A disposable repository may contain the single artifact under test and its own plugin marker only. A public dependency is selected even when its source project happens to be checked out. Shared build conventions must never leak into a published classpath.

The existing input is [MXC 0.2.0](https://repo.maven.apache.org/maven2/io/github/izuloom/korda/mxc/0.2.0/) at [Korda 4f124b9](https://github.com/IzuLoom/Korda/tree/4f124b9ea4c0015abdfe4a4ec412b696699fccd1). The maintainer confirms the three tested profiles, Linux x64, macOS arm64 and Windows x64. Preserve the single public JAR. No binding changes, repackaging or repeat qualification. Each new adapter checks the actual host capabilities required by the requested operation. A missing backend on one runner does not erase the baseline or count as an integration pass.

## Execution targets

Use the repository wrapper and a Java 27 development toolchain. Preserve Java 25 consumer compatibility unless a contract specifies a lower floor. Make GraalVM Native Image a release gate for each eligible API and implementation through a separately compiled external consumer. JVM startup caches do not satisfy that gate. Host plugins are exercised by the real host and their output by a native consumer. Only an assembly requiring an AI runtime without official end-to-end native support can stay JVM-only. Keep the independent APIs and adapters native-testable.

The [Plan handoff](https://github.com/IzuLoom/Korda-Plan/blob/docs/headless-libraries/ledger/libraries/handoff.md) tracks delivery. Its immutable Design input governs implementation after integration.

## Packets

- [Workspace leases and content references](workspace.md)
- [Skills and agent runtime contracts](harness.md)
- [Release verification and promotion](release.md)
- [DOC-01 · Bounded extraction and durable source positions](documents.md)
- [Enforce policy before admitting a process](sandbox.md)
- [Device transport, registration and routing](device.md)
- [Publication boundaries, build contracts and native consumers](engineering.md)
- [Context capacity and model usage](usage.md)
- [MCP protocol, directory and gateway](mcp.md)
- [ADK orchestration and Google Cloud adapter](adk.md)
- [SEARCH-01 · Versioned search over authorized chunks](search.md)
- [Execution from approval to durable receipt](execution.md)
- [Single-job execution on a host without Docker](ci.md)
- [Connect explicit MCP tools to devices and controlled execution](mcp-bridges.md)
- [Remote execution over an authenticated device](execution-device.md)
- [Agent tool bridges and Spring assembly](harness-tools.md)
- [Integration profiles and failure containment](qualification.md)
