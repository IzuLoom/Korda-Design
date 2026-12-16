# Public Java contract directory

The 34 executable library, starter and build-tool surfaces below contain **588 public top-level types**. Nested declarations and the Java members generated for records and enums are included in the binary check. The optional [BOM](../libraries/engineering.md#bom) is a POM with no Java types. The existing MXC artifact is consumed without redefining its API. These are candidate signatures. No product module is implemented here.

Use one Markdown declaration per Java compilation unit. Method bodies that only throw are structural syntax for the documentation checker. Never copy a stub into a product, run it as an example, publish it or use it to resolve a product dependency. The exact declarations in this directory settle names, generic bounds, parameter order, returns, public visibility, exceptions and overloads. The linked contract governs behavior, failure transitions, resource ownership, defaults and test obligations. Earlier shorthand such as `S<T>`, abbreviated record examples and partial interface diagrams always expand to these declarations. Required annotations and framework metadata documented next to a declaration are also normative. Do not add public members to solve an implementation problem.

| Artifact and declarations | Behavior | Floor | Top-level types | Class files | Field and method descriptors |
| --- | --- | --- | ---: | ---: | ---: |
| [workspace](workspace.md) | [workspace](../libraries/workspace.md#workspace) | 25 | 21 | 21 | 118 |
| [sandbox](sandbox.md) | [sandbox](../libraries/sandbox.md#sandbox) | 25 | 24 | 24 | 187 |
| [sandbox-mxc](sandbox-mxc.md) | [sandbox](../libraries/sandbox.md#sandbox-mxc) | 25 | 3 | 3 | 13 |
| [execution-api](execution-api.md) | [execution](../libraries/execution.md#execution-api) | 25 | 72 | 72 | 506 |
| [execution-local](execution-local.md) | [execution](../libraries/execution.md#execution-local) | 25 | 3 | 3 | 12 |
| [execution-sandbox](execution-sandbox.md) | [execution](../libraries/execution.md#execution-sandbox) | 25 | 3 | 3 | 10 |
| [device-contracts](device-contracts.md) | [device](../libraries/device.md#device-contracts) | 17 | 39 | 42 | 234 |
| [device-client-jdk](device-client-jdk.md) | [device](../libraries/device.md#device-client-jdk) | 25 | 5 | 6 | 35 |
| [device-spring-boot-starter](device-spring-boot-starter.md) | [device](../libraries/device.md#device-spring-boot-starter) | 25 | 2 | 2 | 6 |
| [execution-device](execution-device.md) | [execution-device](../libraries/execution-device.md#execution-device) | 25 | 11 | 11 | 74 |
| [mcp-core](mcp-core.md) | [mcp](../libraries/mcp.md#mcp-core) | 25 | 19 | 19 | 106 |
| [mcp-client](mcp-client.md) | [mcp](../libraries/mcp.md#mcp-client) | 25 | 10 | 10 | 46 |
| [mcp-server](mcp-server.md) | [mcp](../libraries/mcp.md#mcp-server) | 25 | 10 | 10 | 35 |
| [mcp-device](mcp-device.md) | [mcp-bridges](../libraries/mcp-bridges.md#mcp-device) | 25 | 7 | 7 | 38 |
| [mcp-execution](mcp-execution.md) | [mcp-bridges](../libraries/mcp-bridges.md#mcp-execution) | 25 | 8 | 8 | 52 |
| [skills](skills.md) | [harness](../libraries/harness.md#skills) | 25 | 15 | 15 | 102 |
| [harness-api](harness-api.md) | [harness](../libraries/harness.md#harness-api) · [usage](../libraries/usage.md#harness-api) | 25 | 185 | 218 | 1736 |
| [harness-adk](harness-adk.md) | [adk](../libraries/adk.md#harness-adk) · [usage](../libraries/usage.md#harness-adk) | 25 | 25 | 25 | 214 |
| [harness-mcp](harness-mcp.md) | [harness-tools](../libraries/harness-tools.md#harness-mcp) | 25 | 4 | 4 | 22 |
| [harness-execution](harness-execution.md) | [harness-tools](../libraries/harness-tools.md#harness-execution) | 25 | 8 | 8 | 41 |
| [harness-spring-boot-starter](harness-spring-boot-starter.md) | [harness-tools](../libraries/harness-tools.md#harness-spring-boot-starter) | 25 | 2 | 2 | 17 |
| [ci-executor](ci-executor.md) | [ci](../libraries/ci.md#ci-executor) | 25 | 26 | 26 | 202 |
| [ci-gitlab](ci-gitlab.md) | [ci](../libraries/ci.md#ci-gitlab) | 25 | 4 | 4 | 19 |
| [release-verification](release-verification.md) | [release](../libraries/release.md#release-verification) | 21 | 26 | 26 | 185 |
| [release-verification-junit](release-verification-junit.md) | [release](../libraries/release.md#release-verification-junit) | 21 | 4 | 4 | 19 |
| [release-gradle-plugin](release-gradle-plugin.md) | [release](../libraries/release.md#release-gradle-plugin) | 21 | 2 | 2 | 14 |
| [documents-api](documents-api.md) | [documents](../libraries/documents.md#documents-api) | 25 | 19 | 19 | 107 |
| [documents-html](documents-html.md) | [documents](../libraries/documents.md#documents-html) | 25 | 1 | 1 | 3 |
| [documents-pdf](documents-pdf.md) | [documents](../libraries/documents.md#documents-pdf) | 25 | 1 | 1 | 3 |
| [documents-tika](documents-tika.md) | [documents](../libraries/documents.md#documents-tika) | 25 | 1 | 1 | 2 |
| [search-api](search-api.md) | [search](../libraries/search.md#search-api) | 25 | 25 | 25 | 150 |
| [search-sqlite](search-sqlite.md) | [search](../libraries/search.md#search-sqlite) | 25 | 1 | 1 | 1 |
| [search-lucene](search-lucene.md) | [search](../libraries/search.md#search-lucene) | 25 | 1 | 1 | 1 |
| [search-pgvector](search-pgvector.md) | [search](../libraries/search.md#search-pgvector) | 25 | 1 | 1 | 1 |

## Contract verification

[index.json](index.json) is the maintained type ownership and fingerprint manifest. Each `sha256` hashes the exact UTF-8 Markdown blob. The `topLevel` list is sorted by fully qualified name. The `abiSha256` input consists of the public declaration listing from JDK 27.0.1.1 `javap -public -constants -s` for all probe class files ordered by relative path. Drop blank and Compiled-from lines, trim line ends and beginnings, join by LF including the final LF, then hash UTF-8. Count `descriptor:` lines. This includes compiler-supplied members and synthesized bridges. Total 625 class files and 4,311 descriptors. These counts are declaration checks only. No runtime coverage is inferred.

**Probe environment** · Linux x64, OpenJDK 27.0.1.1 archive SHA-256 `82172b79a4e4a8546e2538c525b63e020f419922a5d30f9873bbb832ce95637b` checked against the publisher. Use real public JUnit Jupiter API and Platform (6.1.3), OpenTest4J 1.3.0, API Guardian 1.1.2, Gradle 9.8.1 distribution and Servlet API 6.1.0 for host-only signatures. No application classpath, annotation processor, test runtime or network lookup in the checker. Its temp tree is never an artifact repository. Compiling type references in this documentation model does not relax the actual Central-only rule.

```bash
export JUNIT_API_PATH="$JUNIT_DIRECTORY/*"
export GRADLE_API_PATH="$GRADLE_HOME/lib/*:$GRADLE_HOME/lib/plugins/*"
export SERVLET_API_PATH="$SERVLET_DIRECTORY/jakarta.servlet-api-6.1.0.jar"
python3 eng/ci/declarations.py --javac "$JAVA_HOME/bin/javac" --jobs 3
```

Use a fresh private temporary area, the pinned distribution and exact Java 17, 21 or 25 release flag from the catalog. Run in topological order with independent work in parallel. The checker compares all measured declarations with the manifest. Normal offline Document CI verifies the source hashes, type ownership, relationships and manifest structure. Run the compiler check separately when changing an API or its upstream inputs. An ABI difference requires a reviewed revision, corresponding plan update and downstream verification. Do not regenerate a baseline just to clear a failed test.

The host signatures above were compiled with these SHA-256 inputs.

| Public input | SHA-256 |
| --- | --- |
| apiguardian-api-1.1.2.jar | `b509448ac506d607319f182537f0b35d71007582ec741832a1f111e5b5b70b38` |
| junit-jupiter-api-6.1.3.jar | `555d6cf20fa1710884dd01b86cc5785397ba73e21ada2d4b784f5f1a14dcafc4` |
| junit-platform-commons-6.1.3.jar | `a4774ae923c109544034aeae7c762cf017fbcdd1342403ba90e0921984b608c3` |
| junit-platform-engine-6.1.3.jar | `21ad7ad3a35beda16387979317be1833a72a71d812f9a66ee4b9a7bafb56334c` |
| junit-platform-launcher-6.1.3.jar | `1dec64b1fc0b7c47a11302aa5b4d37d8160c041b396e27067709ce775601a7b6` |
| opentest4j-1.3.0.jar | `48e2df636cab6563ced64dcdff8abb2355627cb236ef0bf37598682ddf742f1b` |
| jakarta.servlet-api-6.1.0.jar | `8a31f465f3593bf2351531a5c952014eb839da96a605b5825b93dd54714c48c4` |

## Reproduce individual work items

Use the compiler invocation above with `--listings ../fresh-abi`. Choose a new directory outside both repositories. Use the files only after **all** declaration checks succeeded. One .abi file per Java artifact contains exactly the normalized bytes whose digest is recorded in the index. They are local scratch inputs for Plan's `--members` check. Do not commit, publish or execute the probe classes. Missing files, modified text, another javap format or a changed member require a new successful check. No runtime test result is inferred.

The API entry's own revision and blob hash in the index identify the declaration. An older behavior revision mentioned in a signature preamble records its original input. Always apply the behavior revisions bound by the current catalog for the complete set of rules, including later implementation decisions. A change to the Java surface requires a new declaration revision and consumer review.
