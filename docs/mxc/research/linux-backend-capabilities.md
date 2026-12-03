# Linux backend capabilities and security boundaries

The adopted SDK reuses the Rust engine and C ABI. A capability is supported only when the actual SDK route, selected backend, native build and host prerequisites all support it. Host discovery alone is advisory. No Java retry may remove policy, change the requested backend or execute without isolation.

## Backend and operation matrix

| Backend/selection | Linux SDK route | Capture / pipes | Explicit PTY | Inherited stdio | Phase lifecycle | Decision |
|---|---|---|---|---|---|---|
| `process` | Resolves to Bubblewrap | Yes, subject to host | Yes | Yes | No | Default stable Linux choice |
| `bubblewrap` | Direct in-process backend | Yes, subject to host | Yes | Yes | No | Supported stable Linux backend |
| `lxc` | Direct in-process backend | Yes, subject to host | Yes | No | No | Explicit stable backend with stronger host requirements and distinct security limitations |
| `hyperlight` | Linux CLI runner exists; SDK streaming route is absent | SDK rejects | SDK rejects | SDK rejects | No | Record an upstream SDK gap; do not invoke a CLI fallback behind the Java facade |
| `w365_agents` | Dev cross-platform client to a remote Windows service | Existing-container remote execution | Not Linux-local PTY | No local guarantee | Remote service lifecycle | Preserve source/Schema inventory; outside Linux-local execution acceptance and no remote provisioning in this research |
| ProcessContainer, WSLC, IsolationSession, Windows Sandbox, NVX MicroVM | Windows backends/features | Unavailable | Unavailable | Unavailable | Unavailable | Explicitly excluded platform capability; preserve exact error/Schema behavior |
| Seatbelt | macOS backend | Unavailable | Unavailable | Unavailable | Unavailable | Explicitly excluded platform capability |

Sources: [public Rust facade](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/lib.rs), [streaming/PTY/inherited dispatch](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/core/mxc_engine/dispatch.rs), [lifecycle dispatch](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/core/mxc_engine/state_aware.rs), [Hyperlight CLI guide](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/backends/hyperlight/hyperlight-backend.md), [remote W365 runner](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/backends/w365agents/mod.rs).

The Linux-local lifecycle exclusion is not an omission from the research. Neither Bubblewrap nor LXC implements MXC's generic provision/start/exec/stop/deprovision backend trait in this release. A persisted LXC container selected through create-and-run settings is not interchangeable with that phase API. The eight lifecycle-related ABI declarations remain inventoried and tested for refusal; Java must not fabricate a success-shaped lifecycle. W365's host-client code must not be mislabeled as a Linux local sandbox simply because it compiles on Linux.

## Linux native deployment prerequisites

The Java SDK does **not** need `lxc-exec` as a sidecar for Bubblewrap or LXC: `spawn_runner` calls both backend implementations in process. External host tools remain required. The default native build also links the OpenSSL stack through upstream dependencies; the research ELF needed `libssl.so.3`, `libcrypto.so.3`, `libgcc_s.so.1` and glibc, with this host's OpenSSL transitively requiring zlib and zstd. Production artifacts need an audited build image and explicit dependency manifest; this debug build does not establish a minimum glibc version.

Bubblewrap requires a supported Linux user-namespace host and x86-64 or AArch64 seccomp generation. The base tool floor is `bwrap 0.5.0`; policies requiring masking a missing denied target below a read-only bind need `bwrap 0.11.0` plus suitable unprivileged OverlayFS. A setuid Bubblewrap executable is refused for that overlay mode. Tool lookup ignores relative/empty PATH entries and then uses fixed system directories; execution uses the checked executable rather than silently trying a different copy. Source: [Bubblewrap backend prerequisites/tool lookup](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/backends/bwrap/bubblewrap-backend.md).

An omitted or ruleless deny network request uses a private network namespace. Network-enabled private-namespace modes add slirp4netns, iproute2 `ip`, util-linux namespace tools, IPv4/IPv6 iptables tools, shell/sleep and suitable conntrack support. Missing tools or unusable namespace/firewall support fail; the SDK does not switch to the host network namespace.

LXC requires the LXC runtime and a valid image/distribution configuration. A properly configured unprivileged LXC host can run a request without a network section; network-policy setup requires root. This narrower rule comes from the backend guide rather than the abbreviated root-only Rustdoc. No Java code should automatically obtain privilege, mutate host configuration or invoke sudo. Source: [LXC prerequisites and streaming](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/backends/lxc/lxc-backend.md).

## Filesystem, process and terminal semantics

Bubblewrap exposes a limited read-only system baseline rather than an empty root filesystem. User home directories and arbitrary project paths are not visible unless policy permits them. Writable/read-only/denied path policies are enforced by native validation and mounts; Java must preserve exact values and must not canonicalize a requested deny into a broader allow. Unsupported overlay/mount cases fail before execution. Passing a host directory containing Unix sockets can expose host services outside IP firewall policy; the Java documentation must retain this limitation.

Bubblewrap uses a dedicated spawning thread to keep its `--die-with-parent` relationship valid when an embedding caller's thread is short-lived. The Java SDK must not add an alternate spawning path that bypasses this upstream lifetime owner. Ordinary pipes/inherited stdio separate the workload from the host's controlling terminal. Interactive terminal use is explicit PTY allocation, with merged terminal output and resize support. Source: [Bubblewrap process and terminal design](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/backends/bwrap/bubblewrap-backend.md).

LXC kill stops the **container**, not only the workload. One live sandbox may claim a particular container name per embedding process. The claim lasts until the handle is dropped. Cleanup, stale proxy mapping checks and network teardown are owed on all terminal paths. Teardown warnings should be collected before final handle destruction whenever the ABI still exposes them. Source: [LXC streaming contract](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/backends/lxc/lxc-backend.md).

## Common UI policy limitation

The pinned [common model](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/core/mxc_common/models.rs)
explicitly states that LXC and Bubblewrap accept and ignore the common UI policy.
Its presence/defaults survive normalization but these Linux runners do not
enforce clipboard, injection or UI-disable controls from that block. Schema
acceptance must not be described as enforcement or native rejection. MXC-C04
selects an explicitly stricter Java preflight refusal of any present UI block
on Linux-local execution, preserving source behavior as evidence while refusing
to offer an unenforced security requirement as a successful SDK operation.

## Network guarantees and limitations

| Policy issue | Required Java description |
|---|---|
| Direction defaults | Preserve native deny defaults when sections/fields are omitted. Absence is not an instruction to allow the host network. |
| DNS | IP egress rules govern port 53; there is no hidden general DNS allowance. |
| Proxy enforcement | Native private-namespace rules restrict direct egress; proxy environment variables alone do not constitute enforcement. External proxy destination policy remains caller-owned. |
| Proxy plus direct rules | Preserve native rejection of combinations the selected backend cannot enforce; never discard the direct rules. |
| Bubblewrap IPv6 | An allowed IPv6 destination remains unreachable with the current slirp path; accepting an allow rule does not create IPv6 connectivity. |
| Bubblewrap host loopback | Sandbox loopback differs from host loopback; proxy forwarding exposes the admitted endpoint, not all host-local services. An IPv6-only loopback proxy is refused on the current IPv4 gateway route. |
| Provider failure | A slirp provider that exits is detected and fails the run; a provider that remains alive but is wedged is not detected by this mechanism. |
| LXC privilege boundary | Network restrictions cover the MXC workload and its descendants. Container init retains capabilities; a root workload can ask init to launch another process outside that subtree. Do not claim a stronger network boundary than upstream supplies. |
| LXC long runs | The stock bridge's roughly one-hour DHCP renewal can be blocked by the rules, eventually removing network connectivity. |
| LXC IPv6 | Native rule acceptance does not imply working IPv6 egress. |

Authorities: [Bubblewrap directional network/proxy caveats](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/backends/bwrap/bubblewrap-backend.md) and [LXC documented limitations](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/docs/backends/lxc/lxc-backend.md).

## Observed host restriction

The research host can launch a simplified Bubblewrap command, but actual MXC setup requires more. A real strict Bubblewrap request through the unmodified C ABI returned API status 0 and process exit 1; its stderr identified failure to create a `NETLINK_ROUTE` socket with `Operation not permitted`. The explicitly invoked upstream real echo test failed for the same path. This is a blocked positive integration experiment, not successful isolation proof. Removing network isolation would change the tested contract and is not an acceptable workaround.

A successful `spawn` can therefore mean that the backend launcher process exists, while later setup failure appears as its nonzero exit and stderr. Java must distinguish native API failure, process outcome and advisory availability. It must not classify every nonzero exit as an SDK exception, and it must not describe a returned process handle as proof that isolation initialization completed.
