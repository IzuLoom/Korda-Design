# Java server for ASP.NET Core SignalR

Use **JDK 27 only** for the server, adapters, tests and package consumers.
Target the official .NET 11.0.1 client. A Java application registers typed hub
methods once. Spring MVC supplies HTTP, WebSocket and the authenticated user.
The same core can run behind another HTTP adapter. Only the application owns
device identity, durable commands, tenancy policy and business state.

## Reading order

| Question | Authority for this batch |
| --- | --- |
| Which version and execution evidence? | [Source and reference runs](research/baseline.md) and [wire probes](research/wire-cases.md) |
| What belongs in each module? | [SR-ARCH](contracts/architecture.md) |
| What should compile? | [SR-API](api/java.md) |
| What bytes cross the connection? | [SR-WIRE](contracts/wire.md) |
| Which request creates or attaches a transport? | [SR-HTTP](contracts/transports.md) |
| Who dispatches and cancels work? | [SR-RUN](contracts/runtime.md) |
| Which messages survive a transport loss? | [SR-ACK](contracts/reconnect.md) |
| How do Spring and Boot host this? | [SR-SPRING](contracts/spring.md) |
| How is compatibility measured? | [SR-LAB](contracts/lab.md) |
| What did the execution review change? | [Review](reviews/executor.md) |

The [index](contracts/index.json) binds all normative inputs. Each behavior
belongs to the indicated contract. A change to a boundary updates both sides,
the revision and the Plan binding in one review cycle. Protocol details use
upstream source and differential observations at the pinned version. Explicit
host policy and safety limits are listed separately from upstream behavior.

See the [Plan](https://github.com/IzuLoom/Korda-Plan/blob/SignalR/docs/signalr/README.md)
for scheduling and acceptance, and its
[handoff](https://github.com/IzuLoom/Korda-Plan/blob/SignalR/ledger/evidence/batches/SignalR-Java-01/handoff.md)
for current progress. The candidate does not claim product qualification.
