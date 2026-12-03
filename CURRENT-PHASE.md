# Current phase

**Batch:** Korda-Mxc-01

**State:** research and detailed design in progress

**Product implementation authorized:** false

**Maven publication authorized:** false

**Integration branch:** `mxc`

**Acceptance platform:** Linux

The selected source baseline is Microsoft MXC `v1.1.0`, commit
`c66201839d63cae2239db5e92f1f1d6076cf5181`. Stable JSON contract `1.0.0` and
development contract `1.1.0-alpha` are distinct surfaces. Source revision, SDK
release version, and JSON contract version are not interchangeable.

## Current work

1. Establish English modular documentation, contributor rules, Schemas, templates,
   dependency-aware Python documentation CI, and a recoverable Design/Plan handoff.
2. Audit every public ABI, SDK, and Schema capability against the pinned source.
3. Specify Java public API, resources, concurrency, cancellation, timeout, I/O,
   Linux security, and precise unsupported-capability behavior.
4. Validate FFM and Native Image locally, then bind the resulting design to
   executable implementation tasks without authorizing production code.

## Evidence boundary

The previous local work contained uncommitted CI drafts and FFM probe sources,
not integrated deliverables or successful experiments. The remote `mxc` branches
initially pointed at each repository's initial commit. No prior MXC task PR was
found during this continuation check.

This environment initially exposes OpenJDK 21, without an available Java 25
compiler, GraalVM Native Image, Maven, or Rust compiler on PATH. The official GraalVM Community release and Maven downloads subsequently
provided a working Java 25 compiler, Native Image and Maven. The pinned Rust
1.93.0 toolchain also built the unmodified MXC C ABI locally. Java FFM mechanism
experiments are progressing; the latest GraalVM distribution exposed a native
compiler issue that is being investigated. Complete API consumer compilation
and end-to-end JVM/AOT MXC behavior remain separate, unfinished gates.
Research completion must not be declared while those required gates remain open.

The canonical, continuously maintained progress and next-action record belongs in
[Plan's handoff](https://github.com/IzuLoom/Korda-Plan/blob/mxc/ledger/evidence/batches/Korda-Mxc-01/handoff.md).
