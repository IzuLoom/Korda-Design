# Documentation CI

This is documentation infrastructure. It never builds the SDK, downloads upstream
source, runs sandbox probes, publishes packages, or uploads Actions artifacts.

## One local and remote entry point

```bash
python3 eng/ci/run.py --all --install-dependencies
python3 eng/ci/run.py --event pull_request --base origin/mxc --head HEAD --list --json
python3 eng/ci/run.py --event pull_request --base origin/mxc --head HEAD
python3 eng/ci/run.py --event push --base BEFORE_SHA --head AFTER_SHA
```

The selected `--head` must be checked out when executing checks. Actions passes
its event implicitly: Python reads `GITHUB_EVENT_NAME` and `GITHUB_EVENT_PATH`.
The workflow checks out the actual PR head or push after SHA, fetches two commits,
then invokes the same runner. PR events must target `mxc`; push events must target
`refs/heads/mxc`. Branch deletion is rejected. YAML has no path/type/check logic.

PR selection compares the PR head with its merge-base against the actual base
SHA. Push selection uses the event's before/after range, including every pushed
commit. First pushes compare the empty tree. Missing shallow history is fetched
in bounded increments. No historical acceptance commit is replayed. Remote PR
mergeability and the merged `mxc` push are checked separately.

## Registration and dependency impact

`registry.py` defines `Registration(paths, types)`, `DocumentType(checks, affects)`
and `Check(command, requirements)`. Matching types are additive. A `*` uses Python
`fnmatch`, so it may span directories. Ordinary Markdown under the registered
prose directories selects zero checks. Unregistered surviving paths fail; register
new structured types deliberately. Do not add a universal JSON fallback.

Renames participate as both removed and added paths. Deleted dependencies still
select surviving consumers. Current contract indexes, manifests, and public API
catalogs contribute their actual referenced document paths. Schema changes select
their consumers; CI changes select the self-tests and all structured checks.
Each check runs once, even when several paths/types/dependency edges select it.
New document types require registry/checker/Schema/tests, not dispatcher or YAML
changes. Only dependencies needed by selected checks are installed in a temporary
directory. A zero-check prose change installs nothing.

## Check boundaries

- Contract Schema and links: exact IDs, versions, local specification paths and
  acyclic contract dependencies.
- Manifest Schema and links: required fields, unique entry IDs, one fixed source
  revision, safe source paths and current specification references. Source
  existence and semantic truth are checked against the pinned local checkout
  during research; document CI does not pretend to repeat that audit.
- Public API catalog: complete signature/Javadoc/policy references and unique
  declaration identities. Actual Java/Kotlin compilation is a separate gate.
- Runtime format Schemas: standalone draft-2020-12 metaschema validation of the
  runtime manifest and main-SDK trust audit catalog grammars. No generated runtime instance or native
  archive belongs in this repository; this check does not inspect a product JAR.
- Source-to-Java coverage: the public API and coverage-link Schemas, exact source
  ID sets, matching upstream pin, declaring types, counts, dispositions and both
  directions of source/symbol references. Actual referenced source catalogs
  select this check when changed or removed. Plan separately verifies task/gate
  existence against the complete merged Design commit; document CI never
  downloads another repository to approximate that pin.
- CI self-tests: real temporary Git repositories exercise PR divergence, merges,
  multi-commit pushes, shallow clones, deletes, renames, dependency changes,
  additive types, deduplication, invalid data, and event target guards.

Initial foundation increments may precede their maintained contract/API catalogs.
The check prints that absence explicitly; it does not claim technical completion.
Once a catalog exists, its schema and all surviving references must validate.
The task that first introduces it MUST add the path to `REQUIRED_DOCUMENTS` in
the registry. Deleting a whole required catalog, including all four manifests at
once, cannot silently restore bootstrap behavior. This transition has explicit
real-Git negative tests.

`coverage.py` is a narrow formal-record checker, not a product generator or API
compiler. Its tests use small documents in real temporary Git repositories;
missing rows, stale reverse links, wrong revisions, invalid Schemas, deletion,
renames and multi-input check deduplication must fail/select exactly as specified.
