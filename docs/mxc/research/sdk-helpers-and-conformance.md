# SDK helpers and conformance obligations

## Filesystem-policy helper parity

The helper family exists in the Rust, .NET and Node public APIs but has no C ABI entrypoint. It is a suitable small Java implementation because it proposes typed filesystem policy; it does not execute commands, mount directories or reimplement a native isolation engine. Returned policy fragments take effect only if the caller includes them in an execution request. Authority: [Rust helper implementation](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/policy.rs).

| Helper | Linux behavior to preserve | Required tests |
|---|---|---|
| Available tools | Read supplied environment or process environment; collect PATH entries and the upstream known tool/SDK variables; distinguish path-list from single-path variables; remove duplicate paths, nonexistent directories and system-critical grants | Supplied environment remains isolated from ambient values; empty/relative/duplicate/critical/nonexistent entries; symlinks and exact case behavior; no automatic broad root grant |
| User profile | From `HOME`, include existing `.local/bin` and `.local/lib` as read-only paths | Missing HOME, missing paths, existing one/both; no whole-home grant |
| Temporary files | Use `TMPDIR`, otherwise `/tmp`, and propose the existing directory as read-write | Explicit empty/missing/nonexistent TMPDIR semantics; existence and no unrelated grants |

The known environment variable set in the pinned source includes Python, Visual Studio, PowerShell, vcpkg, Go, Rust, Java, Node, .NET, Conda, linker-path and virtual-environment locations. Preserve the specific list and path-list flags rather than broadening it based on name patterns. `ToolsPolicyContainerType.ProcessContainer` relates to Windows ACL filtering and has no additional Linux ACL behavior. These helpers are convenience policy proposals, not evidence that the proposed paths are safe for an arbitrary untrusted workload.

## Native behavior acceptance groups

The final implementation task graph must distinguish document checks, isolated mechanism probes, native ABI validation and real sandbox behavior. An ignored host test or a mocked callback does not satisfy a real backend acceptance gate.

| Group | Minimum meaningful acceptance |
|---|---|
| Source/binding drift | Exact upstream commit and contract registry; 48 Linux exports; 23 constants; five struct layouts; four opaque types; absent Windows/test exports |
| Boundary input/errors | Null/invalid UTF-8 at native boundary; Java malformed UTF-16; unknown field/version; wrong lifecycle phase; structured-detail cleanup on all failures |
| Native resources | One destruction per handle; no free during read/write; borrowed input lifetime; static version not freed; output strings freed on failure/success |
| Binary/text capture | Every byte value including NUL and invalid UTF-8; simultaneous large stdout/stderr; explicit text decoder; bounded retention and backpressure |
| Process control | Quick exit, nonzero exit, launch/setup failure, polling, kill, timeout classification, close races, wait cancellation and descendants retaining pipe endpoints |
| IO and terminal | stdin EOF, blocked write, stream closer, duplicate take rejection, PTY initial/default size, resize and merged output, unsupported inherited LXC |
| Filesystem | Allowed read/write and denied read/write; missing deny target under read-only source; symlink/mount target validation; no auto-expanded grants |
| Network | Default deny, permitted endpoint, denied endpoint, proxy bypass refusal, raw socket address-family filter, provider exit, unsupported mixed policy rejection |
| LXC-specific | Host prerequisites, named-container claim, kill stopping container, teardown warnings and documented privilege/DHCP/IPv6 limitations |
| JVM/AOT | Same public consumer and result contract on Java 25 and GraalVM Native Image; actual MXC library loaded in both; mechanism tests distinguished from backend tests |
| Packaging | No Rust/compiler requirement for consumer; exact runtime checksum/dependencies/license notices; missing/corrupt runtime fails; no runtime download fallback |

Upstream sources include [FFI tests](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/tests/ffi.rs), [Bubblewrap streaming tests](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/tests/streaming_bubblewrap.rs), [LXC streaming tests](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/tests/streaming_lxc.rs), [Unix PTY contracts](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/tests/unix_pty_contract/mod.rs), and [Linux backend test guidance](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/backends/bwrap/bubblewrap-backend.md).

## No silent behavioral substitutions

A failing launch may be an exit outcome with stderr rather than a structured native call failure. Discovery may list a backend the SDK cannot execute. A schema may admit a field the selected backend cannot enforce. A native timeout result does not prove that Java has drained or released every IO resource. Each layer must preserve these distinctions and every task's acceptance must exercise the actual contract it claims to satisfy.
