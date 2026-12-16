# Independently consumable Java libraries

[Public Java signatures](../api/README.md) · 34 artifacts, 597 public top-level types and the checkable ABI inventory.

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

The [Plan handoff](https://github.com/IzuLoom/Korda-Plan/pull/36) tracks delivery. Its immutable Design input governs implementation after integration.

## Packet index

| Family | Read | Coverage |
| --- | --- | --- |
| Build and release | [engineering](engineering.md) · [release](release.md) · [qualification](qualification.md) | Independent coordinates, verification, Gradle marker, BOM, external consumers |
| Execution | [workspace](workspace.md) · [sandbox](sandbox.md) · [execution](execution.md) | Leases, MXC adapter, trusted and isolated launch, transfer and receipts |
| Connectivity | [device](device.md) · [execution-device](execution-device.md) · [mcp](mcp.md) · [mcp-bridges](mcp-bridges.md) | WSS gateway, remote jobs, MCP client, server and adapters |
| Agents | [harness](harness.md) · [usage](usage.md) · [adk](adk.md) · [harness-tools](harness-tools.md) | Skills, recovery, context and provider facts, model and tool adapters |
| CI jobs | [ci](ci.md) | Single job executor and replaceable GitLab Runner driver |
| Optional data | [documents](documents.md) · [search](search.md) | Versioned extraction, citations, indexes and retrieval |

## Contract closure

[Catalog](catalog.json) · 17 packets · 35 planned coordinates. The existing MXC artifact is an external input. Usage belongs to two artifacts and has one shared contract. The release plugin's marker accompanies its own implementation. The optional set contains the eight document/search artifacts and one BOM.

For review, `reviewAfter` names the contracts whose decisions have to be fixed before finalizing a dependent specification. Start source inspection, negative vectors and host preparation immediately. Within a family, use per-artifact dependencies. Closing one group never requires waiting for unrelated work in the same row.

| Review round | Contracts ready when their own inputs are fixed |
| --- | --- |
| 1 | [device](device.md) · [documents](documents.md) · [engineering](engineering.md) · [harness](harness.md) · [mcp](mcp.md) · [release](release.md) · [workspace](workspace.md) |
| 2 | [sandbox](sandbox.md) · [search](search.md) · [usage](usage.md) |
| 3 | [adk](adk.md) · [execution](execution.md) |
| 4 | [ci](ci.md) · [execution-device](execution-device.md) · [harness-tools](harness-tools.md) · [mcp-bridges](mcp-bridges.md) |
| 5 | [qualification](qualification.md) |

## Evidence boundary

The December 16 research scope maps chapters 1–2 and 11 to engineering, 3–4 to execution, 5–6 to connectivity, 7–8 to agents, 9–10 to CI and release, 12.2 to optional data, and 21–22 to qualification. Product screens, commercial domain logic, operations of the private deployment and mobile UI remain outside this set. Host-only transport and mobile compatibility checks appear in the device contract. Existing libraries are used directly for storage, observability and data operations where no new stable Korda contract is needed.

Source and binary inspection, arithmetic checks, narrowly scoped mechanism probes and earlier maintainer evidence have different meanings. No new library, JVM consumer, Native Image application, live model or release has been built or qualified by these documentation changes.

## Reproduce the decision checks

Run `python3 eng/ci/libraries.py` for the catalog, safety model and literal protocol checks. CI recalculates 34 byte-level assertions from the Device frames and dispatch keys, remote execution envelopes, MCP stdio lines (including LF), framed tool arguments, the standalone MXC mapper fixture and the release manifest with its one-byte mutation. Valid JSON can still fail byte length, framing, correlation or digest checks. Test each module's other vectors in its own work order. This checker neither runs an untrusted example nor executes a product.

Read the final **Rehearsal decisions** section in each reviewed packet alongside the corresponding **Rehearsal cases** in Plan. Treat contract figures as exact inputs for the specified fixture only. A stricter policy, unsupported host or conflicting version must take the documented failure path.
