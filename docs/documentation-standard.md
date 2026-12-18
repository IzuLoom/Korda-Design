# Documentation standard

## Structure and responsibilities

| Path | Responsibility |
| --- | --- |
| `docs/mxc/research/` | Source-backed research, comparison, experimental conclusions and reproduction |
| `docs/mxc/manifests/` | Maintained source inventory, native ABI, SDK and Schema coverage specifications |
| `docs/mxc/contracts/` | Versioned normative design contracts and their registry |
| `docs/mxc/api/` | Exact public Java API, behavior, defaults, Javadoc and consumer examples |
| `docs/mxc/decisions/` | Technical decisions, rejected alternatives, consequences and evidence |
| `docs/mxc/reviews/` | Independent findings, resolutions and residual limitations |
| `docs/mxc/guides/` | Consumer, packaging, diagnostics and compatibility guidance |
| `schemas/` | Schemas for maintained structured documents |
| `templates/` | Reusable formal document templates |
| `eng/ci/` | Documentation classification, validation and self-tests |

Do not store a duplicate task ledger in Design. Plan owns task files, dependency
edges, progress, and the sole formal handoff. A link to Plan is sufficient.

## Normative contracts

A contract has an immutable ID, an incremented document version, scope, status,
source baseline, inputs/outputs, invariants, error semantics, resource and thread
ownership, compatibility rules, evidence, and acceptance obligations. Use `MUST`
for required behavior, `SHOULD` for a recommendation with a justified exception,
and `MAY` for an explicitly optional behavior. Do not use an unqualified
"supported" when only the source or a synthetic mechanism has been inspected.

Status and evidence are independent. A design may be a documented candidate
while a source claim is already verified. Only an independent review and all
applicable research gates may promote the design to accepted. Product tasks stay
`planned_candidate` and `implementation_authorized: false` in this research phase.

## Evidence labels

| Label | Meaning |
| --- | --- |
| `source_audited` | A claim was traced to pinned source or primary documentation |
| `mechanism_verified` | A real local probe demonstrated a narrow mechanism, not product behavior |
| `consumer_compiled` | An independent consumer compiled against specified API declarations |
| `integration_verified` | A real pinned MXC engine executed the stated workload on the recorded host |
| `not_run` | Required execution has not happened; state the reason and exact gate |
| `failed` | A real execution failed; retain the concise cause and next action |

A document records exact tools, relevant host conditions, input class, observed
result, limitation, and reproducible commands. Do not paste raw terminal output,
full source files, or large generated data dumps. A maintained per-symbol ABI
specification or per-field coverage mapping is a formal deliverable; unreviewed
extractor output is temporary material.

## API specifications

For every exported Java type/member, define its complete signature, accessibility,
generic/nullable/optional semantics, defaults, validation, exceptions, native
ownership, concurrency, cancellation, compatibility, and Javadoc intent. Specify
immutable collections and byte array ownership. Public APIs must not expose FFM,
Rust pointers, generated bindings, native arena lifetimes, or implementation-only
handles. Kotlin consumer compilation is an explicit gate.

## Source citations and revision policy

Use canonical links pinned to full Git commit SHA for upstream source. Cite
official JDK/GraalVM/Maven documentation with the applicable version. A newer
upstream release triggers impact analysis; it does not silently replace the
baseline. Changes in policy semantics, ABI, defaults or errors require a coverage
and compatibility review. User-facing examples are instructions to be compiled
and run, never substitutes for such verification.

## Validation and temporary material

Classify changed paths in `eng/ci/registry.py`. Structured references, graph
edges, schema dependencies and deletion effects require executable validation.
Ordinary prose may select zero checks. Follow the repository's strict
[Temporary material rule](../AGENTS.md#temporary-material) for all experiments.

## SignalR-Java-01

Use `docs/signalr/README.md` for the reading order, `research/` for pinned
observations, `contracts/` for the index and behavior, `api/` for declarations
and `reviews/` for the executor audit. These are distinct registry classes.
SignalR supports only the latest generally available Java feature release,
currently JDK 27. Apply [SR-ARCH](signalr/contracts/architecture.md) to
compilation, tests, packaging and consumers. Product sources and tests use
Java. The Kotlin example is an external consumer check. JVM AOT and Native
Image are separate, optional trials. MXC keeps its own toolchain and matrix.
