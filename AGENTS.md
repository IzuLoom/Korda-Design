# Repository mechanisms

## Responsibility

This repository owns research conclusions, architecture, interfaces, contracts and
reviews. Planning is maintained separately. Read the overview, document policy,
phase record and canonical handoff for current scope and authority.

## Integration

Start from the current remote integration tip in an isolated task branch/worktree.
Submit coherent changes through pull requests; verify the designated target
before creation and merge. Integrate after review and applicable local/remote
checks under existing authorization. Preserve published history and inspect the
staged diff for repository responsibility.

## Documentation CI

A registry maps paths to document types, checks and consumer dependencies.
Types combine and dependency impact propagates. Run each selected check once.
Run independent builds and tests in parallel, including within a package and
across operating systems. Consumers wait for successful producers of their inputs.
Parallel checks own their writable outputs.
Unreferenced prose may need no checks. Structured documents validate schemas,
references and revisions; changed or deleted inputs recheck surviving consumers.

Pull requests compare merge-base to head; pushes compare before to after across
all commits. Deletions and both rename paths participate. The workflow handles
checkout and event entry, then invokes the same runner used locally.
New types extend the registry, validators and tests instead of the dispatcher or
workflow. CI infrastructure changes run all registered checks and real temporary-Git
self-tests; ordinary changes run only their applicable checks.

A final verification job always checks the document job's result, including when
no content checks apply. Only success passes. Repository rules must require that
PR-specific check before merge; push verification uses a separate name. Keep the
rule active without bypasses and verify its actual remote configuration.

## Contract synchronization

Pin source inputs by full commit and contract revision. Changes update affected
contracts, coverage and consumers together. Shared files have one owner.
Downstream plans bind an actually integrated design commit and synchronize task
inputs and handoff when that binding advances.

## Evidence and recovery

Keep source review, compilation, mechanism probes and real execution distinct.
Record missing prerequisites and continue independent work; retry blocked work
when its prerequisites change. A single canonical handoff records actual versions,
checks, blockers, reproduction and next work so continuation uses remote records.

Commit only formal deliverables and documentation CI. Experiments, generated
output, upstream copies, raw logs, binaries and caches stay local outside formal
repositories; no workflow artifact uploads or remote transfer. Retain concise
conclusions and reproduction steps. Clean stale project work only after formal
results are committed and pushed; protect active work and unsaved changes.
