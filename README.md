# Korda library design

Start with the [headless library design](docs/libraries/README.md) and [current phase](CURRENT-PHASE.md).
Use one working PR per documentation repository targeting **`next`** only.
English documentation and documentation CI are in scope. The earlier
MXC records below remain available as a reference.

## Historical Korda.Mxc design

Korda.Mxc is a planned Java 25 SDK over Microsoft's MXC Rust engine and C ABI.
It uses FFM, supports the ordinary JVM and GraalVM Native Image, and is intended
for Maven distribution through the sole product coordinate
`io.github.izuloom.korda:mxc`, with native resources selected inside one JAR.
The acceptance profiles cover GNU/Linux x86_64, macOS arm64 and Windows x64.

This branch contains research, specifications, and documentation infrastructure.
It does not contain the production SDK, generated bindings, native binaries, or
experimental source. Product implementation and publication are not authorized.

## Start here

- [Current phase and evidence boundaries](CURRENT-PHASE.md)
- [Contributor and branch rules](AGENTS.md)
- [Documentation standard](docs/documentation-standard.md)
- [MXC research and design index](docs/mxc/README.md)
- [Pinned upstream and reference baselines](docs/mxc/research/baseline.md)
- [Plan and canonical handoff](https://github.com/IzuLoom/Korda-Plan/blob/next/ledger/evidence/batches/Korda-Mxc-01/handoff.md)

Historical scope. Active contributor instructions are above.
