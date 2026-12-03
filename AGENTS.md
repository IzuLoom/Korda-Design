# Korda-Design contributor guidance

## Purpose and authority

This repository owns formal research conclusions, architecture, public API and
native ABI specifications, versioned contracts, decisions and their reasons,
consumer documentation, independent reviews, and reusable document templates.
[Korda-Plan](https://github.com/IzuLoom/Korda-Plan/tree/mxc) owns research progress,
implementation tasks, dependencies, acceptance gates, and the canonical handoff.
Read [CURRENT-PHASE.md](CURRENT-PHASE.md) before interpreting any recorded state.

The active product is **Korda.Mxc**: Java 25, the upstream Rust engine and C ABI,
FFM, GraalVM Native Image, and Maven distribution. JVM and Native Image are both
required. Research, experiments, design, plans, and acceptance are Linux only.
Do not introduce QML, ORM, another product, production implementation, or a Maven
release. Kotlin interoperability is a consumer requirement, not a Kotlin DSL task.
All maintained repository documents are English; user communication is Chinese.

## Branch and integration rules

`mxc` is the long-lived integration branch. Work in a task branch and isolated
worktree created from the current remote `mxc`. The only permitted PR flow is:

```text
task branch -> reviewed PR -> mxc
```

Before creating a PR and again before merging, inspect its **actual** base ref
and verify `mxc`. Run the relevant local checks, independent review, and remote
checks. The user has authorized self-merging passing task PRs into `mxc`; no
additional permission is required. Integrate useful, coherent batches promptly.
Never create a PR to `main`, commit or push to `main`, merge into `main`, or
rewrite published history. Completion of research does not change these rules.

## Document placement and CI registration

Follow [the document standard](docs/documentation-standard.md). Every new or moved
document must be considered for its CI type and correctly covered by the path
rules in `eng/ci/registry.py`. Reuse directory rules; ordinary prose may have zero
checks. Types are additive and selected checks are deduplicated. Add a structured
type only when there is a real programmable correctness rule, with its Schema,
checker, dependency rules, and tests. Python owns classification, Git diff
analysis, dependency impact, and scheduling. Workflow YAML only checks out and
starts Python. Both PRs to `mxc` and pushes to `mxc` must be covered.

CI changes require the full local entry point and its real temporary Git tests:

```bash
python3 eng/ci/run.py --all --install-dependencies
python3 eng/ci/run.py --event pull_request --base origin/mxc --head HEAD --list
```

The runner documents event semantics, multi-commit pushes, additions, deletion,
both sides of renames, dependency changes, and the exact commands used by Actions.
Document CI is not a native build, Java compilation, sandbox test, or AOT test.

## Evidence and consistency

Pin upstream source by full commit SHA and exact contract versions. Cite source
paths and primary documentation. Distinguish `source_audited`,
`mechanism_verified`, `consumer_compiled`, `integration_verified`, and `not_run`.
Never promote a mock, generated stub, compilation, or passing documentation check
to proof of real MXC behavior. Record unavailable tools and missing host
capabilities honestly. Changes to API, ownership, concurrency, security, or ABI
require affected contracts and coverage entries to be reviewed together.
Do not silently weaken isolation or fall back to unsandboxed execution.

Under the current continuation instruction, record local sandbox permission and
missing-host prerequisites once, retain the affected result as blocked or not
run, and continue independent work. Do not repeatedly retry an unchanged denial,
request broader privileges or provision another host just to close that gate.
Resume only when an authorized environment with the required capabilities is
actually available. The [environment gate record](docs/mxc/research/environment-gates.md)
identifies the evidence, resumption conditions and unchanged acceptance duties.

After a Design batch is merged, synchronize Plan's full Design commit pin,
affected tasks and the unique handoff at
`ledger/evidence/batches/Korda-Mxc-01/handoff.md`. Formal deliverables must be
recoverable from the remote `mxc` branches, PRs, handoff, and fixed upstream source.

## Temporary material

Keep **all** experiment code, probes, generated bindings, upstream source copies,
raw logs, command output, benchmark samples, screenshots, binaries, JARs, shared
libraries, caches, archives, and temporary interruption/recovery files on the
execution machine **outside this repository**. Do not commit them, upload Actions
artifacts, move them to another repository, or copy them to another remote storage
service. Tests of the documentation CI are permitted infrastructure; product and
research probes are not. Formal documents retain only concise conclusions,
source versions, experiment conditions, necessary explanatory snippets, and
commands sufficient to regenerate evidence locally.

Review `git diff --check`, the entire staged diff, paths, links, and each file's
repository responsibility before committing. Never delete another project,
another active executor's directory, or unsaved formal work. On continuation,
first establish that formal results are safely pushed; then remove only obsolete
Korda.Mxc worktrees, research/build directories, and caches and rebuild a clean
working environment from the remote records. Do not repeat still-valid evidence.
