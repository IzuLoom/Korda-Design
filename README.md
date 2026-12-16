# Korda library design

[Public Java signatures](docs/api/README.md) · 34 artifacts, 597 public top-level types and the checkable ABI inventory.

Start with the [headless library design](docs/libraries/README.md) and [current phase](CURRENT-PHASE.md).
Use one working PR per documentation repository targeting **`next`** only.
English documentation and documentation CI are in scope. The earlier
MXC records remain available as a reference.

## Library work

| Start | Use |
| --- | --- |
| [Library index](docs/libraries/README.md) | Select a family or review the dependency order. |
| [Machine-readable catalog](docs/libraries/catalog.json) | Check ownership, public Maven edges and verification profiles. |
| [Engineering](docs/libraries/engineering.md) | Build independent candidates and native consumers. |
| [Cross-module qualification](docs/libraries/qualification.md) | Reproduce the host and failure cases. |
| [Contributor rules](AGENTS.md) · [Policy](docs/documentation-standard.md) · [Checks](eng/ci/README.md) | Review changes and run documentation CI. |

Run `python3 eng/ci/run.py --all --install-dependencies` from this repository.
Product test commands in the packets are future acceptance instructions.

## MXC reference

[MXC contracts](docs/mxc/README.md) · [Historical overview](https://github.com/IzuLoom/Korda-Design/blob/c6a797f9c6f91b7e78790d856831b00fc8565667/README.md) · [Historical phase](https://github.com/IzuLoom/Korda-Design/blob/c6a797f9c6f91b7e78790d856831b00fc8565667/CURRENT-PHASE.md)

The active baseline is the [published single JAR](https://repo.maven.apache.org/maven2/io/github/izuloom/korda/mxc/0.2.0/)
with the maintainer-confirmed Linux x64, macOS arm64 and Windows x64 test history.
Earlier branch names, open actions and authorization records belong to the original batch.
