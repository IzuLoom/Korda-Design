# PTY bridge finalization and bounded draining

## Source finding and design consequence

The source remains Microsoft MXC v1.1.0, full commit
`c66201839d63cae2239db5e92f1f1d6076cf5181`. The independent final architecture
review found that transferred PTY stdio is **ordinary pipe transport bridged to
the terminal**, not the terminal master descriptor. This distinction affects
finalization order, input EOF, error interpretation and resource accounting.

The relevant unmodified source is:

- [`LivePty::take_native_stdio` and `NativeBridge`](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/core/mxc_pty/mod.rs):
  two native threads connect an input pipe and an output pipe to the terminal.
  `NativeBridge::finish` gives the output thread one second to finish, then
  cancels it. `LivePty::drop` shuts the bridge down immediately.
- [`BubblewrapSandboxProcess::wait`](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/backends/bubblewrap/common/bwrap_runner.rs)
  and [`LxcSandboxProcess::wait`](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/backends/lxc/common/lxc_runner.rs):
  call `finish_native_bridge` before returning. Their `try_wait` and termination
  paths do not themselves invoke that bridge finalizer.
- [`MxcPtyProcess::wait`](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/mxc-sdk/src/sandbox.rs):
  documents canonical-mode terminal EOF and the need for an application protocol
  in raw mode. The FFI adapts this process through the same sandbox interface in
  [`streaming.rs`](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/streaming.rs).

Calling native `wait` immediately after terminal `try_wait` can start that
one-second bridge cancellation while a bounded Java output queue is full. The
bridge can then discard pending terminal output and close its pipe. A subsequent
pipe EOF does not tell Java that this earlier finalizer discarded a tail. A Java
two-second drain timeout applied only after `wait` cannot repair this ordering.

C03 therefore requires a PTY drain barrier: after terminal observation, signal
the IO owner and its configured post-terminal deadline; defer both native `wait`
and handle free until the transferred output reaches natural EOF, or Java has
explicitly recorded drain failure/abandonment and closed its endpoint. A native
finalizer cannot race that barrier on a path advertised as successful capture.
The two native handle calls remain serialized on the control owner. No extra
unbounded buffer, engine modification or concurrent handle caller is introduced.

## Actual local mechanism evidence

The experiment ran on the existing Debian 13/glibc 2.41 x86_64 research host,
using the unmodified locked Rust 1.93.0 build. A local-only fixture used the real
exported Rust `mxc_sdk::mxc_pty::LivePty`, attached it to a small host child, and
took its native stdio. This is an explicit PTY transport fixture; its child is
**not an isolated MXC workload** and supplies no Bubblewrap/LXC security evidence.

The child slept for 200 ms, wrote 16,384 zero bytes and the line
`complete-output\n`, then exited successfully. The terminal transformed the
line ending to CRLF, so the expected output was 16,401 bytes. The transferred
output pipe was reduced to 4,096 bytes with Linux `F_SETPIPE_SZ` before writing,
and consumption was held until the child had exited. This creates controlled
backpressure without relying on the host's larger incidental pipe capacity.

| Executed mechanism | Observation |
| --- | --- |
| Rust: finalize bridge before consuming output | Finalization took about one second; only 4,095 bytes were read and the final marker was absent |
| Rust: consume through natural pipe EOF, then finalize | All 16,401 bytes and the final marker were retained; finalization did not incur the cancellation grace |
| Java 25 FFM: finalize before releasing the IO owner | The same 4,095-byte incomplete result was observed after about one second |
| Java 25 FFM: release the IO owner, await its natural EOF, then finalize | All 16,401 bytes and the marker were retained |
| Portable default-O2 Native Image: finalize first | The executable reproduced the 4,095-byte incomplete result after about one second |
| Same Native Image executable: drain before finalization | All 16,401 bytes and the marker were retained |

The Java fixture used a tiny local C ABI wrapper around the unmodified Rust PTY
implementation. A control thread exclusively owned fixture create/poll/finalize/
free; a separate platform IO thread used its own confined arena, nonblocking
`read`, `poll` with at most 20 ms wait, captured errno and owner-only fd close.
Capture was explicitly bounded at 32 KiB. This wrapper is research-only and is
not a proposed additional product ABI, JNI layer or production implementation.

The same fixture was compiled and executed with GraalVM Community
`25.6.5.1+2.1`, Java `25.0.5.1+2`, `-O2 -march=compatibility`, runtime FFM
initialization and seven local foreign descriptor entries. No shared-arena
optimization workaround or JVM fallback was used. Both Java modes observed
the expected incomplete early-finalization control and complete deferred case.
These are six actual comparison cases across Rust, JVM and Native Image, not
six successful isolated workload scenarios. Absolute timings are illustrative
mechanism observations, not a performance baseline.

## Exact behavior and remaining native limits

All transferred PTY endpoints are pipes. A libc `read` returning EIO on one is
an IO failure; Java must not apply a terminal-master EIO-as-EOF rule. The Rust
terminal reader handles actual master EOF/EIO behind the bridge.

Closing Java stdin flushes accepted bytes only as far as the bridge input pipe
and closes that pipe. Upstream then requests canonical terminal EOF where its
terminal mode permits it. Raw-mode programs need their own application-level
completion protocol; neither Java close nor flush guarantees terminal receipt
or a raw-mode half-close. A public `flush` acknowledgment is not a workload
acknowledgment.

The source bridge turns some terminal-reader failures into output pipe closure
and can discard terminal data after an output-sink failure. The selected C ABI
has no independent bridge error or dropped-byte report. The new ordering
prevents **SDK-induced early finalization loss**; it does not claim to detect
every upstream terminal transport failure. Natural pipe EOF establishes that
the bridge closed its output, not an externally verified byte count from the
workload. Retained bytes and Java capture-limit flags describe bytes delivered
by the bridge. Do not manufacture an upstream truncation flag or conceal this
boundary in PTY consumer documentation.

Two Rust bridge threads are additional to C03's two Java owner threads. Resource
budgets must include them and other backend-native threads. The fixture does not
establish a production thread/RSS benchmark or any older CPU/AArch64 result.

## Reproduction protocol

Keep all recreated source, outputs and binaries outside Design and Plan. Use the
fixed source and the native-build/toolchain instructions in
[native experiment evidence](native-experiment-record.md) and
[FFM/AOT evidence](ffm-aot.md). Build the locked `mxc-sdk` library and locate its
matching `libmxc_sdk-*.rlib` under the chosen Cargo target's `debug/deps` directory.
Do not substitute another source checkout or an unlocked dependency resolution.

The minimal Rust sequence to recreate is:

```text
LivePty::attach(Command("/bin/sh", "-c",
  "sleep 0.2; head -c 16384 /dev/zero; printf 'complete-output\\n'"), 24x80)
spawn child; drop the Command's retained terminal descriptors
take_native_stdio; close transferred stdin
fcntl(transferred stdout, F_SETPIPE_SZ, 4096)
poll child.try_wait until successful exit, with a three-second test deadline
A: finish_native_bridge; read transferred stdout through EOF
B: read transferred stdout through EOF; finish_native_bridge
assert A lacks the marker; assert B has exactly 16401 bytes and the marker
```

For the Java mechanism comparison, wrap only create, `try_wait`,
`finish_native_bridge` and destructor in a temporary `cdylib`. Return the owned
stdout fd to Java and keep all handle operations on the control thread. The
fixture signatures are `void*(int*)`, `int(void*)` for poll/finalize and
`void(void*)` for destruction. Java's other signatures are the already verified
POSIX read/poll/fcntl descriptors in C02/C05, including errno capture and
`fcntl`'s variadic index 2. This local wrapper's fd uses a fixture-only libc
`close` descriptor `int(int)`; the product's transferred MXC descriptors retain
their required `mxc_native_pipe_close` destructor. Generate the corresponding
local foreign metadata.
The IO owner waits on a gate before consuming: case A releases it after native
finalization, case B releases it first and requires EOF within two seconds.

With locally recreated fixture sources named for this experiment, commands are:

```bash
rustc --edition 2021 pty_finish_probe.rs \
  --extern mxc_sdk="$MXC_SDK_RLIB" -L "dependency=$MXC_TARGET/debug/deps" \
  -o "$MXC_PROBE_ROOT/pty-finish-probe"
rustc --edition 2021 --crate-type cdylib pty_bridge_fixture.rs \
  --extern mxc_sdk="$MXC_SDK_RLIB" -L "dependency=$MXC_TARGET/debug/deps" \
  -o "$MXC_PROBE_ROOT/libpty_bridge_fixture.so"
"$MXC_JAVA_HOME/bin/javac" -d "$MXC_PROBE_ROOT/classes" PtyBridgeProbe.java
"$MXC_JAVA_HOME/bin/java" --enable-native-access=ALL-UNNAMED \
  -cp "$MXC_PROBE_ROOT/classes" PtyBridgeProbe \
  "$MXC_PROBE_ROOT/libpty_bridge_fixture.so"
"$MXC_JAVA_HOME/bin/native-image" -O2 -march=compatibility \
  --enable-native-access=ALL-UNNAMED --initialize-at-run-time=PtyBridgeProbe \
  -cp "$MXC_PROBE_ROOT/classes" PtyBridgeProbe "$MXC_PROBE_ROOT/pty-bridge-probe"
"$MXC_PROBE_ROOT/pty-bridge-probe" "$MXC_PROBE_ROOT/libpty_bridge_fixture.so"
```

Future product acceptance additionally covers slow claimed readers, a completely
full Java queue, descendants retaining a terminal, Java drain-deadline expiry,
explicit close/cancellation, canonical versus raw input, finalizer exceptions
and exactly-once release. Execute real Bubblewrap/LXC cases on provisioned hosts
on JVM and Native Image. The current NETLINK_ROUTE host blocker is unchanged.
