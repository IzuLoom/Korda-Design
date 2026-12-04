# FFM, AOT and distribution increment review

> Historical review: this record predates the single-artifact amendment. Its
> split-module/classified-runtime/BOM conclusions are superseded by current
> C01/C02/C05/C06 and the [single-artifact review](single-artifact-review.md).
> Original observations remain evidence only for their stated conditions.

## Scope and method

The integration owner independently reviewed C02, C05 and C06 against the source
audit, owner contract draft, actual experiment summaries, API/module decisions
and formal distribution Schemas. The FFM researcher performed the experiments;
this review does not relabel those experiments as a complete product test.
The upstream remains `c66201839d63cae2239db5e92f1f1d6076cf5181`.

## Findings resolved before integration

| Finding | Resolution |
| --- | --- |
| ABI u16 carrier could be mistaken for accepted PTY dimensions | Public/native semantic limit is 1..32767; carrier retains unsigned bits |
| Same-handle blocking wait and concurrent kill would violate Rust aliasing | C03 serialized control owner and transferred-descriptor IO are the selected path |
| A combined named/unnamed native-access permission fails classpath Native Image | Application chooses one explicit permission; dependency metadata remains automatic |
| A packaged manifest's self-reported SO hash is not a trust anchor | Compiled main-SDK manifest digests precede parsing and file verification; shadowable resource is audit-only |
| Multiple defining SDK classloaders can load the same FFM library | Verified single-defining-loader String claim; duplicate definitions fail before native loading |
| Extraction root and external runtime override were insufficiently distinguished | Exact private-cache path, UID/mode rules and direct verified external-bundle loading are specified |
| ABI fingerprint serialization was ambiguous | Complete canonical JSON algorithm and array ordering are fixed |
| Graal's default CPU target exceeds a portable baseline | Compatibility-target consumer actually built/ran; older CPUs and AArch64 execution remain unclaimed |
| Jackson's top-level license omits bundled notices | Actual JAR notices and future standalone-AOT aggregation are recorded |
| Schema prototype could be mistaken for complete field/runtime conformance | Generated 1,108 nodes and 191 selected oracle cases are explicitly distinct from full product acceptance |
| Integration could lose previously required source catalogs | Registry merges retain all four catalogs, the contract index and both runtime Schemas |

The target-UID downcall uses the canonical Native Image `int()` descriptor,
although GNU C names the unsigned result `uid_t`. POSIX linker options and the
Java capture-buffer parameter are separated from actual C argument metadata.

## Decision and limits

Approved as a candidate contract/mechanism increment. Local integration ran all
seven documentation checks with 36 real-Git self-tests successfully. Remote PR
and `mxc` push checks are recorded separately in Plan after actual execution.
No native probes, generated bindings, raw logs or artifacts are in this tree.

Positive default sandbox execution is still blocked by NETLINK_ROUTE permission
on this host. LXC, matching AArch64 execution, release-floor execution and full
future product semantics retain their own gates. Source, mechanism, packaging,
consumer compilation and document validity are not interchangeable evidence.
