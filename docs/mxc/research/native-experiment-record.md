# Native source and ABI experiments

## Conditions

The experiments used the unmodified `v1.1.0` source commit `c66201839d63cae2239db5e92f1f1d6076cf5181`, Rust 1.93.0, Linux 6.18.64 x86-64 and Debian glibc 2.41. Native builds used upstream default features and an external Cargo target directory. Upstream source, package downloads, probe source, binaries and raw logs stayed in local scratch space and are not deliverables.

## Results

| Experiment | Observed result | What it proves |
|---|---|---|
| `cargo +1.93.0 build --locked -p mxc_ffi --lib` | Passed without source changes | Default native library is buildable on this host |
| Linux dynamic export comparison | Exactly 48 `mxc_*` symbols, no missing/extra production symbols | Manifest matches this compiled Linux binary; no Windows probe/test seam exported |
| Rust `repr(C)` layout probe | Five struct sizes/alignments and all 20 field offsets passed | Manifest matches the real upstream Rust types on Linux x86-64 |
| `cargo +1.93.0 test --locked -p mxc_ffi --lib` | 73 passed, 0 failed, 1 ignored | Unit-level ABI/resource/validation assertions; ignored host test not counted as executed |
| `cargo +1.93.0 test --locked -p mxc_ffi --test ffi` | 12 passed, 0 failed | Native extern routing, input failures, output/error ownership and discovery checks |
| Accepted-contract test suites | 278 + 281 + 390 passed for 0.9.0-alpha / 1.0.0 / 1.1.0-alpha; 21 version-boundary tests passed; no ignored cases | 970 native parser/contract assertions across all accepted versions |
| Explicit ignored `real_echo_streaming_roundtrip` | Failed: expected exit 0, actual exit 1 | Actual MXC isolated execution is blocked on this host; positive acceptance remains open |
| Real C ABI strict Bubblewrap capture diagnostic | API status 0, exit 1, timeout false; backend reported forbidden `NETLINK_ROUTE` socket creation | Identifies network-namespace setup failure and distinguishes API success from launcher/workload outcome |
| Standalone layout probe without upstream lock | Dependency resolution failed on yanked `pin-project-lite 0.2.17` | Re-resolving transitive dependencies does not reproduce the pinned build |
| Same layout probe with upstream lock reused | Built and all layout assertions passed | Fixed dependency identity resolves the standalone probe's reproducibility issue |

The `extern_spawn_json_reaches_the_lxc_backend` test exercises dispatch/error behavior; its success is not evidence of a usable privileged LXC host or isolation. The failed real echo is not papered over by unit-test success, by a simplified `bwrap` command or by removing network isolation. JVM/Native Image results are recorded by the separate FFM/AOT research track.

## Reproduction

Use a clean local checkout at the complete commit. Install the exact upstream Rust toolchain without changing the repository. From `src/`, set `CARGO_TARGET_DIR` to a local directory outside Design and Plan and run:

```sh
cargo +1.93.0 build --locked -p mxc_ffi --lib
cargo +1.93.0 test --locked -p mxc_ffi --lib
cargo +1.93.0 test --locked -p mxc_ffi --test ffi
cargo +1.93.0 test --locked -p mxc-sdk --test mxc_contract_v0_9_0_alpha --test mxc_contract_v1_0_0 --test mxc_contract_v1_1_0_alpha --test mxc_contract_version_boundaries
cargo +1.93.0 test --locked -p mxc_ffi --lib real_echo_streaming_roundtrip -- --ignored
```

Compare `nm -D --defined-only <target>/debug/libmxc_ffi.so` to the manifest entries whose `required_in_linux_runtime` is true. Inspect `readelf -d` and `ldd` on the locally built trusted binary to identify direct and transitive dependencies. The observed OpenSSL and system-library versions describe this build, not the eventual supported distribution floor.

For Rust layout verification, create a separate local Cargo binary depending on `mxc_ffi` by path and seed its dependency lock from the upstream `src/Cargo.lock`. For each `repr_c_struct` entry in `native-abi.json`, assert `size_of`, `align_of` and every `offset_of` against the manifest. Do not create an edited copy of the ABI structs to prove themselves. Build and execute that probe locally and discard its source/output after formal results are integrated.

For the restricted-host diagnostic, call `mxc_run_json` with contract `1.0.0`, containment `bubblewrap`, process command `echo mxc_research` and timeout 5,000 ms. Read status, exit, timeout, both output strings and structured error before calling `mxc_run_result_free` exactly once. This text-only diagnostic is intentionally distinct from the Java byte-preserving capture design. Re-run the real echo and broader security/IO suites on a Linux host whose user/network namespaces and `NETLINK_ROUTE` setup are permitted; do not weaken the request to obtain a passing result.

## Open acceptance

The positive end-to-end Bubblewrap execution/security/IO/PTY suite is not complete on this restricted host. LXC positive integration, AArch64 execution, release-build distribution baselines and performance measurements are also not established by these native experiments. They remain explicit acceptance work rather than inferred pass results. Core source conclusions and exact manifests remain usable while those host-dependent checks are outstanding.

## Local VM feasibility follow-up

The final review considered a locally emulated Linux guest as a way to run the
strict backend under its own kernel without changing host security settings.
QEMU software emulation would not require KVM, TAP, host root privileges or a
weaker MXC request. Only project-owned guest files would be exposed; no external
machine or paid service was provisioned.

The inspected environment had adequate space and memory (approximately 12 GiB
free disk and 9 GiB available memory) but no QEMU executable, guest kernel,
installed kernel modules or `/dev/kvm`. KVM absence alone is not a software
emulation blocker. Ordinary HTTPS acquisition of the official Debian package
repository and the configured package cache timed out. There were no local apt
package indexes or archive cache, and a read-only package query also encountered
an existing host configuration permission restriction. No proxy, host policy or
permission configuration was changed to work around those observations.

Building the emulator and kernel from source would also require absent tools
and headers: ninja/meson, flex/bison, and GLib/pixman development metadata were
not present. GCC, make, pkg-config and Perl alone do not supply that missing
toolchain. With ordinary package acquisition unavailable, this route was stopped
before any VM boot. The result is **blocked environment setup**, not a failed
guest isolation test or proof that local software emulation is technically
unsuitable. It does not alter the separately observed native NETLINK_ROUTE denial.

To resume, supply an ordinarily obtainable local QEMU system emulator and a
verified Linux kernel/root filesystem, or use a provisioned Linux test host.
Run the original default isolation request unchanged, then the paired positive
and negative backend tests. Guest execution, if used, must be recorded with its
own kernel, distribution, CPU/emulation and runtime conditions; it cannot
automatically satisfy native AArch64 or the Ubuntu release-floor gates.
