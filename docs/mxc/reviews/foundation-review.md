# Foundation independent review

## Scope

The Plan/CI work line independently reviewed the Design foundation's contributor
rules, repository boundary, path registrations, Python runner/checkers, and Git
self-tests. This review does not accept the SDK design or native runtime behavior.

## Findings and disposition

The review confirmed `mxc` event guards, PR and multi-commit push selection,
rename handling, current-reference dependency routing, deduplicated checks,
ordinary-prose zero checks, and the absence of artifact upload or product probes.

It reproduced a deletion gap: the initial foundation's deliberately optional
catalogs allowed an entire API catalog or all four manifests to be deleted later
without a failure. The fix adds an explicit `REQUIRED_DOCUMENTS` registry, which
the task first introducing a catalog must extend, and two real Git negative
tests. The foundation permits no catalogs yet; integrated catalog tasks cannot
silently return to that state. No source, executable, log, or experimental output
is part of this review record.

## Verification

Run `python3 eng/ci/run.py --all` and inspect the two whole-catalog deletion tests.
The initial 28 tests passed before the review; the revised suite includes the two
regressions. PR and merged-branch remote CI are recorded in Plan's handoff.
