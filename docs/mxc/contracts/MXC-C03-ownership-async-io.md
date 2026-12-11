# MXC-C03 — Ownership, asynchronous execution and IO

Revision: 2. Status: candidate.

## Authority and decision

This contract applies to Linux JVM and Native Image equally. It depends on
MXC-C01's public surface and MXC-C02's private ABI gateway. The fixed engine is
MXC v1.1.0, commit `c66201839d63cae2239db5e92f1f1d6076cf5181`.
The [native streaming contract](https://github.com/microsoft/mxc/blob/c66201839d63cae2239db5e92f1f1d6076cf5181/src/ffi/mxc_ffi/src/streaming.rs)
requires serialization of **every call on the same sandbox**, including getters,
poll, kill, resize and free. A blocking wait on one thread concurrent with kill
on another is invalid Rust aliasing. Each opaque stream has a similar exclusive
call/free rule; separate output closers can wake readers, but no corresponding
stdin closer exists. The implementation must obey these constraints rather than
treat a Java future or thread interrupt as cancellation of a native call.

C07 requires Windows JVM and Native Image to demonstrate the same observable
ownership and lifecycle guarantees for the Windows routes they implement. Native
stdio there transfers Windows handles. Test those handles with the Windows IO
adapter and release their ownership exactly once through MXC. The Linux-specific
fd, error and signal rules below govern the GNU/Linux profile.

The selected design has one dedicated platform control thread and one dedicated
platform IO thread per admitted process. The control owner is the only caller
of handle operations. The IO owner takes transferred native file descriptors,
makes them nonblocking and multiplexes them with POSIX `poll`. Java streams
communicate with bounded Java queues; public callers may use ordinary or virtual
threads. Native calls are not dispatched to the common ForkJoinPool and there is
no unbounded cached native-call executor. This avoids both the native aliasing
hazard and a permanently blocked opaque stdin write. Java 25 documents that
[native and foreign calls pin a virtual thread's carrier](https://docs.oracle.com/en/java/javase/25/core/virtual-threads.html).

The two-owner design is deliberate: `try_wait` can initiate timeout termination
and native teardown, and can therefore block. A single global control loop would
let one backend stall all processes. A single global poller is also unnecessary
complexity for the initial bounded concurrency contract. Replacing these owners
is a future performance change requiring the same race and lifetime acceptance.
In PTY mode the native engine also starts one input and one output bridge thread.
These two Rust threads are additional to the two Java owners; the transferred
descriptors are the bridge's ordinary pipes, not the terminal master.

## Ownership table

| Resource | Owner and release rule |
| --- | --- |
| Loaded matching native library | Process-wide loader cohort; retained in a global arena until process exit; never unloaded while calls or callbacks may exist |
| Native sandbox handle | Its control owner; one successful allocation, one final free after all handle calls and metadata copies finish |
| Borrowed JSON and out-parameter storage | Confined arena on the calling control thread, valid for the complete native call |
| Returned allocated string / error fields | Copy completely, then the exact native destructor in `finally`; static version text is never freed |
| Transferred stdin/stdout/stderr descriptors | IO owner after one successful transfer; close once with `mxc_native_pipe_close`; `-1` is absent, zero is valid |
| Java stream wrappers and byte queues | Process object; closing is idempotent and signals the owner, never closes a descriptor on the caller's thread |
| Callback stub | Its documented call/lifetime scope; no Throwable may cross the upcall boundary |
| Operation observer | Java state only; completion cancellation does not free a process handle |

No `MemorySegment`, arena, descriptor, pointer or generated binding is public.
Native handle address objects stay on their owner. Only copied Java values and
validated descriptor integers cross the owner handoff. Each native-calling owner
uses a confined arena, and closes it only after its final downcall returns.
No shared arena is closed concurrently with a call. Failure while constructing
the IO owner returns all transferred descriptors to an exactly-once cleanup path
before the sandbox is freed. Taking native stdio and taking opaque streams are
mutually exclusive for the handle; the product chooses native stdio on Linux.

The client strongly retains live child ownership records, including cancelled
starts and overdue cleanup, until physical cleanup completes. A Cleaner may
enqueue a best-effort close request; it cannot call native free, invoke consumer
callbacks or establish deterministic cleanup. Correct use remains `close` or
try-with-resources; terminal children also clean themselves automatically.

## Admission, commands and state

`ClientOptions.maxActiveProcesses` defaults to 64. Admission is fail-fast:
reserve one slot atomically before scheduling native spawn; otherwise fail with
the SDK resource-limit error. There is no hidden launch backlog. A slot includes
STARTING and cleanup-retained children and is released only after actual cleanup.
Closing a client rejects new admission before signalling existing children.

The owner state machine is:

```mermaid
stateDiagram-v2
    [*] --> Starting: reserve slot
    Starting --> Active: spawn and ownership transfer
    Starting --> Terminating: cancellation already requested
    Starting --> Finalizing: spawn failed
    Active --> Terminating: cancel, terminate or close
    Active --> Finalizing: terminal observation
    Terminating --> Finalizing: terminal observation
    Finalizing --> Closed: metadata, descriptors and handle released
    Finalizing --> CleanupPending: close observation deadline
    CleanupPending --> Closed: owner eventually returns
    Closed --> [*]
```

`CleanupPending` is an externally reportable observation of overdue physical
cleanup; it does not give a second thread permission to touch the native handle.
The control owner retains the preceding physical step until that step returns.
Spawn errors and exceptions at every transfer boundary enter the same cleanup
logic. Each native allocation has a separately tracked acquired/released bit;
the public state alone is insufficient for partial-construction cleanup.

Cancellation, timeout, close and termination are coalesced flags, not unlimited
queue entries. Waiters share the terminal outcome but use an explicitly removable
observer registry: registration, cancellation and terminal publication use the
same lock, and each registration has an O(1) removal token. Do not retain cancelled
observers as `CompletableFuture` dependent nodes on a long-lived process promise.
At most 1,024 live wait registrations per process are allowed; excess observers
fail RESOURCE_LIMIT. An observer never enqueues another native wait. Resize requests use a bounded queue of 64 entries;
when full they fail with a resource-limit error rather than dropping a requested
resize. Idempotent termination calls share one terminal operation. A synchronous
metadata getter reads the published cache and does not race a native getter.
No consumer code runs on either native owner: completion publication and dependent
callbacks are dispatched through per-completion virtual notification tasks.

## Spawn, cancellation and time

Native spawn is a synchronous call and may block before returning a handle.
`spawnAsync` means the caller can observe/cancel a scheduled start; it does not
mean the native engine exposes an asynchronous spawn primitive. If cancellation
wins before a handle exists, retain the call and its borrowed inputs. When it
returns, an acquired handle is terminated and cleaned without publishing it as
an active process. Never free its input arena early or claim the call was killed.

The operation completion/cancellation race has one synchronized decision point:
the first accepted terminal publication wins. `cancel()` reports whether this
request was newly accepted, was already requested, or arrived after completion.
For owned run/spawn/capture operations, an accepted request completes the observer
exceptionally with `CancellationException` and signals owned termination.
`cleanup()` remains the authoritative completion of physical release. Cancellation
is not a claim that the process has stopped at that instant. An already published
successful spawn transfers ownership to its process; cancelling the completed
spawn operation cannot retroactively terminate it.

For `waitForAsync`, cancellation cancels only that wait observation. It never
terminates the process, changes other waiters or consumes their result. Its own
observer cleanup is immediate. A process can have many wait observers; all
successful observers receive the same cached immutable `WaitResult`.

`MxcProcess.poll()` returns the currently published `Optional<WaitResult>` without
a native downcall, blocking, registering a waiter or claiming/discarding streams.
It is empty until the control owner publishes the authoritative finalized wait
outcome, even if an earlier native poll has noticed exit but finalization is still
running. It does not promise physical IO cleanup; use `closeAsync`/cleanup for
that. It is the safe nonblocking observation API, distinct from a zero-duration
wait which still performs the wait mode's unclaimed-stream transition.

`MxcOperation.await(Duration)` and `MxcProcess.waitFor(Duration)` use a monotonic
observation deadline. On expiry they throw `TimeoutException` without changing
execution. Interrupted observation throws `InterruptedException`; blocking
operations must not swallow interruption. The synchronous **owning** facade
methods `run`, `spawn` and `spawnPty` request cancellation of their unreturned
child when interrupted, then propagate `InterruptedException`; the client keeps
the outstanding cleanup obligation. Ordinary wait interruption leaves the child
running. These differences are part of the public Javadoc.
Synchronous `MxcProcess.waitFor` overloads remove their private registration in
`finally` on timeout or interruption; they cannot leave an unreachable observer
attached to a long-running child. They may instead wait directly on a condition
over the same cached terminal state without allocating an async observer.
An explicit caller-owned `MxcOperation.await` timeout keeps that operation alive
so the caller can await it again or cancel it. Repeated timed synchronous waits
must not grow the registry or retained completion-node count.

### Handle-free Dev invocations

Dev `lifecycleJsonAsync`, including dry-run dispatch, uses the same bounded
admission and client cleanup tracking as a pending process start. Reserve one
slot and one platform control owner before scheduling; an envelope-only call
needs no IO owner. Its confined input, result and error storage remains valid
until the native call returns. Cancellation accepted before dispatch skips the
call. Cancellation accepted during dispatch completes the observer with
`CancellationException`, but cannot interrupt native execution, kill a nonexistent
handle or promise rollback of a native side effect. On return, copy or discard
the result as appropriate and invoke its exact destructor before closing the
arena, completing `cleanup()` and releasing admission. Any returned process
handle instead follows the ordinary process-ownership transition and cancellation
rule; it cannot escape cleanup because the observer has already cancelled.

Client close includes these admitted invocations in the same aggregate deadline
and retains overdue cleanup. The synchronous `lifecycleJson` facade requests
this same cancellation on interruption before throwing `InterruptedException`.
Expected-phase, Linux scope and UI preflight still precede native dispatch.
The fixed Linux generic lifecycle routes are unsupported, but that limitation
does not authorize an unbounded executor, early result free or false rollback.

Fresh synchronous platform/backend discovery and Linux telemetry value calls
have no sandbox handle. Each client-owned native query acquires a counted open
lease atomically with the client's close/admission gate. New native queries after
close fail CLOSED. The caller uses a confined arena for the entire direct call
and matching result destruction, then releases the lease in `finally`. These
leases do not consume process admission or create an executor; caller concurrency
is not converted into an unbounded internal thread pool. `closeAsync()` waits
for all such leases as well as admitted invocations and child owners. An overdue
query therefore remains represented in the same cleanup stage; close cannot
free its storage or falsely report all native resources released.

Discovery is potentially blocking, including when the caller chooses a virtual
thread. Cached `runtimeInfo()` performs no native call or lease acquisition and
remains readable after close. These narrow synchronous queries cannot borrow a
live process's handle or weaken its exclusive-owner rule. Pure value helpers
without a client/native call do not acquire a client lease.

### Execution deadlines and termination

The request's timeout is the upstream execution timeout in unsigned 32-bit
integer milliseconds: absence and zero mean no limit; nonzero values are sent
unchanged. The native handle owns its actual launch-relative deadline. Start a
20 ms control polling cadence immediately after spawn, even if nobody waits.
Use `try_wait` serially; this native path already applies the request deadline.
Do not start a second Java execution deadline with a different origin or add
queue/spawn latency to the native budget. Java observation deadlines remain
independent. If an internal future route explicitly needs `kill_for_timeout`,
invoke it only after its own documented execution deadline and only after a
final poll has not already observed an exit; never use it for cancellation.

`terminate()` means the native forced tree/container termination operation.
There is no promised graceful SIGTERM period. A termination request, a native
request timeout, client close and caller cancellation have distinct SDK reasons;
the upstream `timed_out` field is preserved independently. A nonzero workload
exit is a normal `WaitResult`. A failure to request or observe termination is an
SDK error and cannot be reported as confirmed process death. LXC termination
stops its container, as specified by the pinned backend.

Freeze the cached terminal `WaitResult` exactly once after native finalization.
If native `timed_out` is true, its reason is EXECUTION_TIMEOUT. Otherwise use the
first termination cause for which the control owner actually issued a successful
native termination request: CANCELLED, TERMINATED, CLIENT_CLOSED or CAPTURE_LIMIT.
A final poll that observes exit before such a native request selects EXITED,
even if an observer cancellation flag raced with that observation. A failed kill
does not establish a terminal cause or a confirmed exit. The public value retains
the original timeout bit independently and does not rewrite backend exit values.
Later output-drain failure is ErrorCode.DRAIN_TIMEOUT with a partial result;
it cannot change a `WaitResult` already delivered to other waiters.

## Control finalization

All control downcalls, including `pid`, warnings, output metadata and PTY size,
run serially. Cache stable values before publishing a process. `try_wait` has
three outcomes: no exit, terminal exit, or native error. Do not treat an error as
the child's exit code. Once terminal exit is observed, publish an internal
terminal timestamp to the IO owner immediately; this starts the configured drain
deadline without waiting for a public waiter. For ordinary pipe processes, call
native `wait` on the same owner for finalization. For PTY processes, first satisfy
the drain barrier below. Only then retrieve authoritative timeout/exit data,
warnings and metadata before freeing the handle. A successful `try_wait` alone
does not prove teardown completed. A setup/launcher exit may be a normal nonzero
exit with useful stderr even when spawn itself succeeded.

Native cleanup and IO draining are separate obligations because transferred
endpoints have their own ownership. Ordinary pipe finalization may finish before
drains, or vice versa. The complete process cleanup record is published only after both
owners have released their resources. Preserve the original failure as primary;
attach later teardown failures as structured/suppressed diagnostics without
discarding the partial byte capture. Warnings are the upstream string sequence,
not a fabricated structured warning API.

### PTY drain barrier

The pinned engine's `LivePty.take_native_stdio()` starts two bridge threads and
returns pipe endpoints. Both Bubblewrap/LXC native `wait` call
`finish_native_bridge()`: it waits only one second for output and then silently
cancels the bridge. Handle destruction also shuts the bridge down. Therefore
neither `wait` nor `free` may run immediately after a normal PTY terminal poll.
The control owner waits for the IO owner's explicit barrier result:

1. Natural stdout-pipe EOF has been observed, with all delivered bytes accounted
   for in capture, the direct-reader queue, or an explicitly selected discard;
   then native finalization cannot truncate bytes still in that bridge.
2. The drain deadline expired or an endpoint IO error occurred; preserve the
   incomplete-output failure and partial data, close the endpoint on its IO
   owner, and then finalize. Later native EOF must not convert that failure into
   a successful full capture.
3. The caller explicitly closed/discarded output or cancelled/closed its owning
   operation; record that selected semantics, have the IO owner acknowledge
   endpoint release, and then finalize. This is not an implicit successful capture.

The barrier is owner-to-owner state, not an extra native thread or public wait
registration. It never calls a native handle from the IO owner. A full claimed
queue keeps backpressure until its reader makes progress or the drain deadline
records failure; it cannot trigger the one-second native shortcut. `poll()` and
waiters still publish only the final authoritative result after native `wait`;
PTY output draining can therefore delay that publication. Native `try_wait` and
`kill` do not finish this bridge at the pinned source; their ordinary blocking
and aliasing rules remain unchanged. Error/partial-construction cleanup may
explicitly abandon output, but must retain the causal failure before teardown.

This removes SDK-induced truncation caused by premature finalization. The native
bridge itself converts reader errors into pipe EOF and does not expose a bridge
error/truncation status through C ABI. Natural pipe EOF proves closure of that
observable transport, not end-to-end delivery of every byte emitted by a terminal
under an unreported native bridge failure. Do not invent a native diagnostic or
claim that Java can detect that upstream limitation. The source evidence and
actual mechanism experiment are recorded in
[PTY bridge draining](../research/pty-bridge-drain.md).

## POSIX endpoint engine

After `take_native_stdio`, get existing flags with `fcntl(F_GETFL)` and set
`O_NONBLOCK` while preserving other flags. Verify/set `FD_CLOEXEC` similarly.
Bind libc privately through FFM with target-correct `ssize_t`, `size_t`, `pollfd`,
`sigset_t` and `timespec` layouts. `fcntl`'s variadic boundary is at argument 2;
errno is captured immediately through `Linker.Option.captureCallState("errno")`.
Never inspect JDK-private `FileDescriptor` fields or introduce JNI for this path.

Each present endpoint has a bounded 256 KiB Java queue by default. The IO owner
uses a maximum 64 KiB read/write quantum per ready endpoint before advancing to
the next. `poll` waits at most 20 ms, including when only a cancellation/close
flag may arrive; a wakeup eventfd is not required for revision 1. Poll output
only when queue space exists and input only when queued bytes exist. This
prevents busy looping on writable stdin and bounds memory under backpressure.
Do not allocate a new native buffer per poll; reuse confined scratch storage.

| POSIX outcome | Required handling |
| --- | --- |
| Partial read/write | Advance only the returned byte count; retain the remainder |
| `EAGAIN` / `EWOULDBLOCK` | Recompute interest and poll; not an error or EOF |
| `EINTR` during read/write/poll | Check close/cancel and retry the still-valid operation |
| Read zero | EOF; close endpoint once after queued bytes are accounted for |
| `POLLHUP` with readable data | Drain available data before declaring EOF |
| Read `EIO` | IO failure for every transferred endpoint, including PTY bridge pipes; the Rust reader handles terminal-master EIO internally |
| `POLLNVAL` or unexpected descriptor error | Fail the endpoint, record diagnostics, enter owned cleanup |
| Write `EPIPE` | Fail/close stdin, retain original output and process observation |
| Close interrupted/reported failed | Do not retry the same numeric descriptor; it may already have been released and reused |

A close request is handled by the IO owner after the current poll/read/write
returns. Other threads cannot close a descriptor to wake poll. This avoids
closing a reused descriptor during a concurrent operation. Native pipe close
uses the MXC destructor rather than a second competing libc close path.

### SIGPIPE

Rust may already choose a signal disposition, but Java embedding cannot depend
on a process-wide ignored SIGPIPE. The dedicated IO thread saves its original
signal mask and blocks SIGPIPE first. Immediately before each write it uses
`sigpending`/`sigismember` to snapshot preexisting pending SIGPIPE. After an EPIPE
it consumes a newly generated thread-directed SIGPIPE with nonblocking
`sigtimedwait` only if that signal was not already pending in that write's
snapshot. It must not consume an application signal that predates the write.
Standard-signal coalescing remains operating-system behavior; the SDK does not
claim to distinguish simultaneously generated identical signals.
Restore the previous mask after the final write and pending
signal handling. Never install/replace the process signal handler, change the
control/spawn thread's mask, or mask signals in a public caller. The target's
libc signal layouts and constants require a native ABI probe on GNU/Linux x86_64.

## Public stream claims and capture

Calling a stream getter claims that endpoint for direct consumption. Repeated
getters return the same wrapper; they do not create another reader or ownership
lease. Each wrapper serializes its own reads or writes. Distinct stdout/stderr
and stdin can be used concurrently. `flush()` waits until bytes accepted by that
wrapper have reached the OS pipe; for PTY this is the bridge input pipe, not the
terminal. It does not promise application-level receipt or bridge consumption.
Read, write and flush queue waits are interruptible; interruption throws
`InterruptedIOException`, records bytes transferred where applicable and restores
the interrupt status. They have no implicit execution timeout and wake on
termination, endpoint failure or close. An observation deadline may use an
interruptible Java task; this does not interrupt a native call.
Closing stdin first rejects new writes and tries to flush previously accepted
bytes before closing the input pipe, unless termination/forced close selected discard.
For ordinary pipes that closure supplies EOF once the accepted bytes are read.
For PTY it asks the native bridge to send the terminal's canonical VEOF sequence;
raw-mode workloads need their own application protocol and are not promised a
terminal half-close or read EOF. Terminal line discipline may transform bytes;
capture preserves the bytes actually delivered by the bridge, not a raw binary
channel independent of terminal settings.
Stream close waits at most the client's close timeout. If stdin cannot flush
within that budget, discard unsent queued input, request owner-side endpoint
close and throw `IOException` describing incomplete delivery. Do not silently
report successful delivery, block forever, or kill the whole process merely
because the caller closed one stream. If the owner itself has not returned,
physical release remains tracked in process cleanup. Closing an output stream
discards its buffered remainder and closes that endpoint; the workload can then
observe a broken pipe. This is explicit caller action, not silent data loss.
Output close also waits at most the close budget for owner-side release and
reports an overdue close as `IOException`. Repeated closes do not repeat native
destruction; they observe the same close outcome. Close interruption requests
forced endpoint closure and throws `InterruptedIOException` while preserving
the cleanup obligation.

`capture` atomically claims all available endpoints. It fails before consuming
data if any endpoint was already directly claimed or another capture exists.
Run/capture default stdin is EOF. `CaptureOptions.input` is a defensively copied
byte array, at most 16 MiB; its bytes are queued with the same backpressure and
EOF follows the last accepted byte. Larger/interactive input uses `spawn`.
`CaptureOptions` defaults to 16 MiB stdout, 16 MiB stderr, overflow `FAIL`, and a
two-second post-terminal drain timeout. Zero capture limits are valid; retained
limits are per stream. Explicit `TRUNCATE` retains each configured prefix and
continues draining, marking each truncated result. `FAIL` requests termination
and returns a typed capture-limit error with available partial output.

On the first public `waitFor`, `waitForAsync` or `terminate` terminal observation,
unclaimed outputs switch atomically to discard drains and unclaimed stdin closes.
Public `terminate()` both requests termination and observes its result, so it
uses this same transition. Internal cancellation/termination flags do not invoke
that public observation path and never steal capture-owned endpoints.
This prevents deadlock from pipes nobody
chose to read. A later capture or getter of an endpoint already assigned to
discard/EOF fails with the stream-state error. Already claimed streams remain
the caller's responsibility: waiting while refusing to consume a full claimed
output intentionally applies backpressure. Document and demonstrate concurrent
draining; never silently steal those bytes to make a wait complete.

The drain deadline starts when the control owner first observes terminal exit,
not when spawn begins. Descendants holding inherited pipe ends cannot keep
cleanup alive indefinitely. On expiry, close remaining endpoints through their
owner and report incomplete output. Capture fails with a drain-timeout error
and partial output; direct readers can consume already buffered bytes and then
receive `IOException` rather than a successful EOF. A successful result requires
actual observable-transport EOF (or explicit truncation with complete draining),
not mere process exit. PTY bridge EOF has the upstream error-reporting limit
specified above. PTY stdout is merged terminal output and stderr is absent; never invent
a second PTY stream. Initial and resized dimensions are 1..32767, default 24x80.

`resizeAsync(PtySize)` enqueues one bounded control operation and returns
`MxcOperation<PtySize>`. Successful completion publishes the accepted size only
after native success, and `size()` reads that cached value. Cancellation before
dispatch removes the resize entry in O(1) and it never runs. After dispatch,
cancellation stops observation but cannot undo the native call; cleanup waits
for that call, and the cache still follows its actual success/failure. Neither
case terminates the process. `resize(PtySize)` waits for the same operation and
declares `InterruptedException`; interruption uses this resize-cancellation rule.
Client/process close rejects queued undispatched resize operations with CLOSED
and retains any in-flight call until it returns. There is no fake hard native
resize deadline; an async operation's timed await limits only observation.

## Close and callback behavior

`closeAsync()` is idempotent and initiates termination if needed, then observes
complete physical cleanup. `close()` waits up to `ClientOptions.closeTimeout`
(five seconds by default). The close deadline limits the caller's wait; it does
not make a blocked native call preemptible. If it expires, throw the cleanup
timeout exception carrying access to eventual cleanup; keep every native
resource and owner that is still required. Do not return a successful close,
free active memory, or start another handle caller to meet the deadline.

Client close establishes one total monotonic deadline, signals every child
first, and waits for their aggregate cleanup within that one budget. It never
waits a fresh five seconds for each of up to 64 children. Its
`MxcCleanupException.cleanup()` observes the aggregate eventual report and retains
each unreleased owner. A process close uses the same rule for its control and IO
owners. Repeated close cannot extend an already waiting caller's deadline.

Because public `close()` does not declare a checked interruption, an interrupted
close restores the interrupt flag and throws `MxcCleanupException` with CANCELLED,
the InterruptedException cause and the same live aggregate cleanup stage. It
does not abandon the initiated close. Deadline expiry uses CLEANUP_TIMEOUT.
When physical cleanup has completed with recorded failures, synchronous close
throws the same exception family carrying the first failure's code and an
already completed report. `CleanupReport.nativeResourcesReleased` means no
sandbox/stream handle, transferred descriptor, active query lease or borrowed
native storage owned by the report's process/client operations remains. The
verified process-lifetime library lookup and cohort caches are deliberately
excluded; closing a client does not unload them. This is not a
promise that native backend teardown left no host-side remnants. It can be true
while the report retains backend cleanup failures or diagnostics.

Close is safe concurrently with cancellation, polling, metadata reads, resize
and Java stream operations. Exactly one transition requests termination and
exactly one owner releases each resource. New operations fail after admission
closes. Completion callbacks may call close or wait without running inside a
native-owner lock. Consumer exceptions remain on their dependent completion
stage and cannot escape through a C callback or stop cleanup. The unmodifiable
completion view must not expose a writable `CompletableFuture` that could forge
success or independently cancel native ownership.
Use a private `CompletableFuture` and its `minimalCompletionStage()` view;
`toCompletableFuture()` yields a separate observer copy. Do not build another
general-purpose future framework. Wait registration removal and the explicit
owner cancellation protocol remain separate from the future implementation.

## Evidence and required acceptance

Source evidence establishes the serialization, native transfer and blocking
requirements. A local Linux x86-64 FFM probe passed JVM and default-optimization
Native Image execution for a 262,144-byte binary pipe roundtrip, nonblocking
backpressure, poll cancellation, EPIPE with SIGPIPE handling, and real MXC native
stdio transfer/finalization on the host's failing strict Bubblewrap launch.
The observed termination of that launcher is not positive sandbox acceptance.
This research probe used the simple no-preexisting-pending-signal case; preserving
an existing pending signal is a specifically required product test, not claimed
as already executed. See [FFM/AOT evidence](../research/ffm-aot.md).

Implementation tests must force all state races, every partial allocation
failure, native blocking beyond the close deadline, inherited descendant pipe
holds, cancellation before handle publication, simultaneous output pressure and
stdin, and independent progress of two processes when one control call stalls.
Run the same real-engine Linux families on JVM and Native Image on GNU/Linux x86_64.
Allocation/destruction counters in a labeled mechanism fixture prove the owner
algorithm; real sandbox security and workload tests remain separate gates.
