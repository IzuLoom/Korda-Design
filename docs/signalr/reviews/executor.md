# Executor review protocol

Read the [registry](../contracts/index.json) from a clean checkout. Pick one
official client scenario for each transport pair, an illegal request and a
replay fault. Trace each through registration, HTTP admission, decoding,
dispatch, delivery and disposal. For each decision find a single contract
owner, observable output, bound and test. Match every signature to the
consumer examples and every pinned link to an actual source path.

The post-PR review must record the sampled revision, concrete disagreements,
resolutions and unverified claims. A review of source and probes cannot grant
Java compatibility or publication approval.

## Findings after opening PR 17

Reviewed the [initial PR head](https://github.com/IzuLoom/Korda-Design/commit/1760fe51483289b165feb8e24a874015128a2664)
against SignalR-Java-01 with separate reviews of the HTTP, host, protocol
and laboratory boundaries. Walked an unauthenticated upgrade, an incomplete
POST, a poll between terminal replies, a resumed stream and an external
consumer. These findings were resolved within the first candidate revision.

| Execution ambiguity | Resolution and regression |
| --- | --- |
| A rejected WS upgrade had no safe Servlet write path. | [SR-SPRING](../contracts/spring.md) selects upgrade or HTTP rejection on the original thread. SPR-05 covers rejection before listener registration. |
| A read timeout could abort the socket before 408 was observable. | [SR-API](../api/java.md) gives the exchange independent read cancellation. API-04 and HTTP-06 suppress late bytes and assert the response. |
| Invalid handshake or Close could disappear between LP polls. | [SR-HTTP](../contracts/transports.md) reserves one bounded final read with fresh access checks, 409 before claim and 404 afterward. HTTP-11 includes capacity and expiry. |
| Recovery could replay onto a replacement while an old callback still owned the result. | [SR-RUN](../contracts/runtime.md) and [SR-ACK](../contracts/reconnect.md) align epoch, invocation direction, slot release and one replay barrier. |
| The lab could accidentally test group state on one hub and reconnect another. | [SR-LAB](../contracts/lab.md) keeps the operations on one session, enables the same replay flags and fixes DTO casing for both hosts. |
| Resolving core directly would hide a broken adapter publication. | The adapter consumer declares only the adapter, verifies the exact transitive core and checks both descriptor formats. |
| Parallel implementers could choose different seams or overwrite build outputs. | [SR-ARCH](../contracts/architecture.md) assigns internal types and handoffs. SR-LAB isolates per-selector caches and outputs. |

The Spring record distinguishes actual Servlet rejection and read-timeout tests
from product tests. The protocol record distinguishes Microsoft frames and Java
token probes from a complete codec. No packaged Java SignalR server has been
qualified. The independent Plan review must check the same routes and deadlines.

## Revision 2 · Single Java release

The previous [candidate](https://github.com/IzuLoom/Korda-Design/commit/79422d6408f6243f452c543d0160d9062a5ade42)
could compile declarations against an older API while running the tests on
a newer JVM. Rechecked the wrapper, emitted bytecode, package metadata,
Java and external Kotlin callers, wire tokens and both Servlet host modes on
JDK 27. The [build record](../research/baseline.md#jdk-27-build-probe)
links each observation. Keep every transport, encoding and rejection case
on this release. An unavailable Native Image toolchain cannot change the
Java target or remove any required test.
