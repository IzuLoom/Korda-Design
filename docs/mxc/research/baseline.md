# Source and engineering baseline

**Evidence:** source_audited. **Product execution:** not_run.

| Source | Fixed revision | Purpose |
| --- | --- | --- |
| [microsoft/mxc](https://github.com/microsoft/mxc/tree/c66201839d63cae2239db5e92f1f1d6076cf5181) | `v1.1.0`, `c66201839d63cae2239db5e92f1f1d6076cf5181` | Product source baseline |
| [IzuSharp/Korda-Design](https://github.com/IzuSharp/Korda-Design/tree/ca66e1150122377a893d44b0c6456cabaa2e4233) | `ca66e1150122377a893d44b0c6456cabaa2e4233` | Read-only design and documentation CI reference |
| [IzuSharp/Plan](https://github.com/IzuSharp/Plan/tree/ab712769a54d1870a73c07f2b8f356aa4821d545) | `ab712769a54d1870a73c07f2b8f356aa4821d545` | Read-only task packages, dependency graph and CI reference |

The MXC release is pinned rather than following the moving upstream default
branch. The [release notes](https://github.com/microsoft/mxc/releases/tag/v1.1.0)
describe stable typed V1 and separate development JSON APIs. The stable Schema is
`schemas/stable/mxc-config.schema.1.0.0.json`; the development Schema is
`schemas/dev/mxc-config.schema.1.1.0-alpha.json`. Historical schemas remain part
of the inventory, with an explicit compatibility disposition rather than an
implicit promise to expose all historical typed APIs.

The C ABI source is `src/ffi/mxc_ffi/src/{lib,error_detail,streaming,pty,state_aware}.rs`.
Its own [stability statement](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/lib.rs)
does not promise a stable external ABI. Korda bindings and runtime packages must
be a matched, verified pair; a version string alone cannot certify arbitrary
binary compatibility.

## Reference-method reuse

The two old AGENTS files require separate repository responsibilities, modular
document classification, additive types, Python-owned Git diff and dependency
analysis, deduplicated checks, real temporary Git self-tests, and strict exclusion
of temporary material. These methods are retained. C# technology content,
historical task ledgers, old product specifications and old `main` integration
rules are not imported. The current user's `task -> PR -> mxc` rule governs this
project.

## Local reproduction

Use fresh directories outside the formal repositories:

```bash
git clone --branch v1.1.0 --depth 1 https://github.com/microsoft/mxc.git upstream-mxc
git -C upstream-mxc rev-parse HEAD
git ls-remote https://github.com/IzuSharp/Korda-Design.git refs/heads/main
git ls-remote https://github.com/IzuSharp/Plan.git refs/heads/main
```

Require the MXC SHA above before reproducing an experiment. Record source and
tool versions in the formal conclusion; keep generated sources, logs, binaries
and dependency caches only on the execution machine.
