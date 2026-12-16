# Upstream research increment review

## Scope and independence

The integration owner independently reviewed the source-audit owner's four
catalogs, six research conclusions and native experiment record before publishing
this increment. The fixed upstream is MXC v1.1.0 at
`c66201839d63cae2239db5e92f1f1d6076cf5181`. The review concerns source coverage and
evidence classification, not completion of the Java product.

## Findings and dispositions

| Finding | Disposition |
| --- | --- |
| A residual sentence confused a preliminary declaration count with Java implementation | Corrected to 1,339 cross-language source declarations; no implementation claim |
| Dev authoring prose mentioned only the exact JSON route | Clarified typed Linux Dev authoring plus advanced registered exact JSON |
| Linux compilation, native unit tests and dispatch tests could be mistaken for real isolation | Experiment record explicitly preserves failed default Bubblewrap setup and open positive host gates |
| Source inventory can be mistaken for line-by-line review of every tracked path | Inventory is a reproducible complete path/blob index; declaration and schema catalogs carry focused source evidence |
| Source ABI contains more functions than the Linux binary | Fifty production source declarations, two Windows-only exclusions and exactly 48 verified Linux exports are distinguished; five test-only exports are excluded |
| Cross-language convenience helpers lack native exports | Pure Java helper parity is planned explicitly; no additional native engine or JNI layer is inferred |

## Integration decision

Approved as a source-audited research increment. Exact public Java declarations,
FFM/AOT packaging contracts, full end-to-end Linux security/IO/PTY execution,
AArch64 execution and distribution-floor validation are separate acceptance
surfaces. The current host's NETLINK_ROUTE refusal remains a real blocker to
positive sandbox acceptance; no isolation weakening is authorized.

Document schema/reference checks and the real-Git CI self-tests must pass for
this tree before merge. Their success verifies the formal records, not product
behavior.
