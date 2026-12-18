# Documentation CI

This is documentation infrastructure. It never builds the SDK, downloads upstream
source, runs sandbox probes, publishes packages, or uploads Actions artifacts.

## One local and remote entry point

```bash
python3 eng/ci/run.py --all --install-dependencies
python3 eng/ci/run.py --event pull_request --base origin/SignalR --head HEAD --list --json
python3 eng/ci/run.py --event pull_request --base origin/SignalR --head HEAD
python3 eng/ci/run.py --event push --base BEFORE_SHA --head AFTER_SHA
NEEDS='{"documents":{"result":"success"}}' python3 eng/ci/verification.py
```

The selected `--head` must be checked out when executing checks. Actions passes
its event implicitly: Python reads `GITHUB_EVENT_NAME` and `GITHUB_EVENT_PATH`.
The workflow checks out the actual PR head or push after SHA, fetches two commits,
then invokes the same runner. PRs can target any branch. Push events must name a branch.
Tag pushes and branch deletions are excluded from validation. YAML has no path/type/check logic.

PR selection compares the PR head with its merge-base against the actual base
SHA. Push selection uses the event's before/after range, including every pushed
commit. First pushes compare the empty tree. Missing shallow history is fetched
in bounded increments. No historical acceptance commit is replayed. Remote PR
mergeability and the post-merge branch push are checked separately.

## Required verification and merge enforcement

The unconditional `documents` job uses the local `run.py` entry point. After
installing the shared Python dependencies, it runs the selected read-only
validators concurrently and fails the job if any validator fails. A valid prose-only change still runs
the selector successfully, with zero selected content checks. It does not skip
the job.

The dependent final job has `if: always()` and passes GitHub's `needs` result to
`verification.py`. The verifier accepts only `documents.result == "success"`;
missing, malformed, failed, cancelled, skipped or neutral results fail. Pull
requests publish the exact check name `CI / Verification`; branch pushes
publish `Branch verification`, so a push result cannot satisfy the PR gate.
The workflow also handles PR base edits and has no path filter. A cancelled
document job cannot produce a successful final check; the latest PR commit must
have a passing gate before merge.

This adapts [Korda's final verification job](https://github.com/IzuLoom/Korda/blob/e2887051fd9aa4bf1f2c2ae31f67d41ce84a9150/.github/workflows/ci.yml)
and [verifier](https://github.com/IzuLoom/Korda/blob/e2887051fd9aa4bf1f2c2ae31f67d41ce84a9150/scripts/ci/verification.py)
at that fixed source commit to one unconditional document runner. Its matrix
inventory and separate security verdict logic are not needed here. Python still
owns classification, dependencies, diff interpretation, execution and final-result
validation. GitHub documents the dependency-failure behavior and use of `always()`
in [`jobs.<job_id>.needs`](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idneeds).
The [`needs` context](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#needs-context)
provides each direct dependency's result.
The settings below follow [Korda's all-branches rule](https://github.com/IzuLoom/Korda/rules/28680676).

The workflow produces a check; GitHub repository rules make it mandatory.
Configure an active branch ruleset with these settings before treating the gate
as merge enforcement:

| Setting | Required value |
| --- | --- |
| Target | All branches (`~ALL`), no exclusions |
| Enforcement | Active |
| Bypass list | Empty |
| Pull request | Required; no additional review-count requirement |
| Required status context | `CI / Verification` |
| Expected source | GitHub Actions, integration ID `15368` |
| Require up-to-date branch | Disabled, matching the reference rule |
| Exempt branch creation | Disabled |

Read back the effective rule,
confirm the exact check name and provider on the PR's latest head, and wait for
success before merging. A pending, missing or failing required check must block
the merge. Record actual rule, PR and run results in the canonical handoff;
this setup specification alone is not proof that remote settings are active.
See GitHub's [required-status-check behavior](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)
and [repository rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets).

Merge queues are not enabled by this change. Supporting them later requires a
tested `merge_group` event parser and workflow trigger together.

### Apply and read back the rule

`merge-ruleset.json` is the reviewable GitHub REST request for this rule. Its
critical scope, provider, PR requirement and lack of bypasses are checked by the
CI self-tests. Changing it selects all documentation checks. Committing the file
does not configure GitHub; an administrator must apply it and read back the
effective rules before merging under this mechanism.

From this repository, first inspect existing rulesets:

```bash
CI_REPOSITORY=IzuLoom/Korda-Design
gh api --paginate "repos/$CI_REPOSITORY/rulesets" --jq '.[] | {id, name, target, enforcement}'
```

Only if `Document CI merge gate` is absent, create it once:

```bash
gh api --method POST "repos/$CI_REPOSITORY/rulesets" --input eng/ci/merge-ruleset.json
```

Save the returned ID in the formal handoff. If the rule already exists, inspect
that ID and its exact branch scope before changing it; do not create duplicates
or overwrite a different rule. An intended update to this same rule uses `PUT`
at `repos/$CI_REPOSITORY/rulesets/RULESET_ID` with the same input file.

Read back the ruleset and its effective rules on individual branches:

```bash
gh api "repos/$CI_REPOSITORY/rulesets/RULESET_ID"
gh api "repos/$CI_REPOSITORY/rules/branches/SignalR"
gh api "repos/$CI_REPOSITORY/rules/branches/mxc"
gh api "repos/$CI_REPOSITORY/rules/branches/main"
```

Replace `RULESET_ID` with the actual returned ID. Confirm the active rule matches
the table above, then verify the latest PR head is blocked until its required
check succeeds. If administration access is unavailable, record the blocker;
passing workflow checks alone do not establish merge enforcement.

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

## SignalR design references

The registry classifies the [overview](../../docs/signalr/README.md), research,
contracts, Java API and reviews separately. Edits, deletions and renames in
those document groups select `signalr-contracts` once. Changes to the
[index](../../docs/signalr/contracts/index.json) or its
[schema](../../schemas/signalr-contract-index-v1.schema.json) select the same
check. Unrelated MXC prose retains its own routing.

Run `python3 eng/ci/signalr.py` from the repository root with the dependencies
in `eng/ci/requirements.txt`. The validator checks the ASP.NET Core tag and
full commit, the eight required ID and path pairs, and each document's
revision and candidate status. Include the ID, revision and status in the
opening lines. Link each specification from the overview. The check resolves
relative Markdown file links in the SignalR tree and checks ASP.NET Core
source links against the pin. It runs offline. Proving the source behavior
and executing the interoperability tests remain separate research steps.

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
  Final-gate subprocess tests reject unsuccessful, missing or malformed dependency
  results, and route actual zero-check and failed-runner outcomes through the gate.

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
