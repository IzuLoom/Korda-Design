# Continuation review: contract consistency and recoverable evidence

> Historical review: this record predates the single-artifact amendment. Its
> split-module/classified-runtime/BOM conclusions are superseded by current
> C01/C02/C05/C06 and the [single-artifact review](single-artifact-review.md).
> Original observations remain evidence only for their stated conditions.

## Reviewed input and scope

This independent continuation review starts from the integrated Design commit
`596c6b714375291d5b00dc246b9ceea7882488b4` on `mxc`, with Microsoft MXC v1.1.0
fixed at `c66201839d63cae2239db5e92f1f1d6076cf5181`. It reads the formal C01–C07
contracts, public declaration catalog, consumer specification, research records
and prior independent reviews. It is a document/source consistency review, not
a new execution of the native, JVM, Native Image or consumer-compilation probes.
Previously valid experiment results are reused with their original conditions
and limitations.

The review concentrates on whether implementation must invent a missing core
decision, whether equivalent public operations have conflicting ownership or
cancellation semantics, and whether a future executor can reconstruct the
research from formal records after temporary material is removed. Plan retains
the sole progress/handoff ledger and must bind the actual merged Design commit.

**Verdict: approved for candidate Design integration after the resolved
clarifications below, subject to the actual local and remote documentation
checks.** This independent review found no remaining blocking issue in the
reviewed increment. It does not report a future PR check, merge or push event as
already completed; the integrator records those actual outcomes in Plan.

## Consistency findings

The reviewed candidate already determines the following implementation inputs.
These statements are findings about the design's completeness, not claims that
the future SDK implements them.

| Area | Reviewed conclusion |
| --- | --- |
| Public surface and module ownership | C01 and the declaration catalog identify the stable/Dev split, 86 public types and 763 declarations. The qualified internal bridge keeps Dev borrowing the same client and avoids a reverse dependency or second native owner. |
| Native handles and temporary memory | C02/C03 require one exclusive caller per sandbox, exactly-once native destruction, confined native storage and a separate IO owner for transferred descriptors. Cancellation does not authorize freeing an in-flight call's storage. |
| Asynchronous completion | Owned launch/capture cancellation, wait-observer cancellation and dispatched resize/lifecycle cancellation are distinct. Read-only completion views, removable waiter registrations and bounded admission/resize queues have explicit behavior. |
| Close and interruption | Client close signals all owners before waiting on one aggregate deadline. Overdue or interrupted close retains cleanup obligations and reports them through the documented exception/stage instead of reporting physical release. |
| Streams and PTY | Bounded queues, caller stream claims, unclaimed discard transitions, partial IO and SIGPIPE handling are specified. The PTY drain barrier precedes native wait/free; pipe EOF and hidden bridge failures retain their documented limits. |
| Scope and security | C04 rejects excluded containment, state-aware ID prefixes and backend blocks before native dispatch, including dry-run. Present UI policy is an explicit Java refusal because the fixed local backends ignore it. No failed capability probe authorizes fallback. |
| Native Image and distribution | C02/C05/C06 fix generated foreign metadata, runtime-only initialization, application native-access permission, exact runtime trust constants, private extraction, the defining-loader claim and classified Maven resources. Neither matching LP64 layouts nor cross-building proves a missing CPU execution lane. |
| Record and value semantics | The public catalog and member references explicitly require defensive copies, content equality and redacted summaries where needed. A record's compiler-provided member shape is not permission to retain its default implementation when those requirements need an override. |

No new blocking architectural choice was identified in those reviewed areas.
The prior PTY correction, handle-free Dev cleanup protocol and synchronous
native-query leases remain consistent across the owner contract and public
semantics. Their future product race, failure and genuine-backend tests remain
required; source reasoning and the earlier narrow probes cannot substitute for
them.

## Reproduction and specification clarifications

Two documentation issues were identified and resolved in this continuation:

1. The schema research record required a recreated corpus of exactly 191
   comparisons with a 59/59/73 version distribution, but its category-level
   instructions did not uniquely determine every input. The new maintained
   [corpus specification](../research/schema-corpus-recipe.md) fixes the input
   transformations, version/definition selection, JSON spellings, order and
   independent expected-result procedure. It preserves the distinction between
   replaying that finite experiment and the future complete schema acceptance
   matrix. The old corpus, generator, Java classes and raw output are not formal
   deliverables.
2. The JSON semantic policy already assigns generic `JsonValue.parse` and native
   envelopes a 4,194,304-byte total bound, while complete requests and
   `ExactRequest.of` have a 1,048,576-byte bound. C04's phrase applying the same
   limits to all parse/serialization routes was ambiguous. C04 revision 2 now
   states the four entry points separately, preserves the common
   depth/string/number limits, and reapplies the request bound when a generic
   value is embedded in a request. The public method's behavior/Javadoc and
   member reference agree. This clarifies the existing catalog policy rather
   than choosing a new parser architecture.

The reviewer independently inspected the corpus expansion procedure and reran
the new documentation-recovery check. Its inputs came from the formal tables;
the old corpus was read only for the final comparison. The three source-Schema
byte hashes matched the recorded pins. All 191 reconstructed records matched
the historical corpus byte for byte: 34,151 bytes, SHA-256
`67b93cff6587fa9017a00bbdadb103a403a28274672f247b63561f7033a60b41`, with the
recorded 59/59/73 distribution and 70 accepted/121 rejected outcomes from
`jsonschema` 4.26.0. This checks recoverability; it does not repeat or add JVM/AOT
execution evidence.

The reviewer also recomputed the public declaration identity using the original
catalog algorithm. It remains
`44c0bb8c9a326a08c914e69fa66c4609f90ec2c364d103554afc2e04d058cec7`; all 86 types
and 763 signatures are unchanged. C04's registry version and its dependent
contract references now identify revision 2. The budget clarification therefore
does not invalidate the earlier consumer-typing evidence. No complete native
probe or consumer-compilation suite was repeated for these wording changes.

## Environment-limited evidence and authority

The existing source/mechanism/consumer evidence is usable under its recorded
conditions. The strict Bubblewrap attempt actually failed during namespace
setup when the host refused `NETLINK_ROUTE`; that remains a failed attempt with
an environment cause. Positive Bubblewrap execution/security/PTY, appropriate
LXC hosts, matching AArch64 execution, the Ubuntu 24.04/glibc 2.39 floor and
genuine sandbox performance measurements are not established by this review.

The user's continuation instruction is to record unavailable sandbox or host
capabilities and continue independent authorized work. It does not authorize
changing host policy, replacing an isolated request with host execution or
converting unexecuted acceptance into a pass. Preserve the existing blocked or
not-run results and the exact resume prerequisites. Do not repeatedly retry a
known unchanged host denial, and do not make that denial a reason to withhold
otherwise coherent formal design/plan integration.

The reviewer checked the new [environment gate record](../research/environment-gates.md)
and its AGENTS/current-phase references against that instruction. E01 preserves
the actual failed launch and E02–E04 preserve missing environment execution;
E05 makes genuine workload measurements depend on usable backends. Future
unauthorized product acceptance is listed separately. The disposition applies
to this restricted continuation, permits distinct available research and
resumption when actual authorized prerequisites change, and does not invent
an additional product-approval requirement.

The candidate may therefore be integrated with explicit environment exceptions
and future execution gates. It must not be labeled fully accepted research,
implementation-complete or release-ready on that basis. All product tasks remain
`planned_candidate`; `implementation_authorized` remains `false`, and Maven
publication remains unauthorized. This review does not create or amend a Plan
task ledger and does not authorize any operation on `main`.
