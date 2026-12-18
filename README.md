# Korda Design

The active work on this branch is the [Java SignalR server design](docs/signalr/README.md).
Read the [current phase](CURRENT-PHASE.md), [repository instructions](AGENTS.md)
and [document policy](docs/documentation-standard.md).
Open English pull requests against **`SignalR`**. The MXC material below belongs
to its original batch only.

[Contract index](docs/signalr/contracts/index.json) · [Java API](docs/signalr/api/java.md) · [Source and probes](docs/signalr/research/baseline.md)

## Historical Korda.Mxc design

Korda.Mxc is a planned Java 25 SDK over Microsoft's MXC Rust engine and C ABI.
It uses FFM, supports the ordinary JVM and GraalVM Native Image, and is intended
for Maven distribution through the sole product coordinate
`io.github.izuloom.korda:mxc`, with native resources selected inside one JAR.
The acceptance profiles cover GNU/Linux x86_64, macOS arm64 and Windows x64.

This branch contains research, specifications, and documentation infrastructure.
It does not contain the production SDK, generated bindings, native binaries, or
experimental source. Product implementation and publication are not authorized.

### Start here

- [Current phase and evidence boundaries](CURRENT-PHASE.md)
- [Contributor and branch rules](AGENTS.md)
- [Documentation standard](docs/documentation-standard.md)
- [MXC research and design index](docs/mxc/README.md)
- [Pinned upstream and reference baselines](docs/mxc/research/baseline.md)
- [Plan and canonical handoff](https://github.com/IzuLoom/Korda-Plan/blob/SignalR/ledger/evidence/batches/Korda-Mxc-01/handoff.md)
