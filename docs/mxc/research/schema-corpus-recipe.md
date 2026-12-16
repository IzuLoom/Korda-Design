# Historical static-Schema comparison corpus

## Purpose and fixed inputs

This is the deterministic input specification for the 191 selected comparisons
reported in [the static-Schema experiment](schema-validation.md). It is a maintained
reproduction specification, not the raw case file or an exhaustive product test
suite. Recreate all generated material outside Design and Plan.

Use MXC commit `c66201839d63cae2239db5e92f1f1d6076cf5181`, the three original-byte
Schema hashes and Python `jsonschema` 4.26.0 recorded in that experiment. Process
versions in this order: `0.9.0-alpha`, `1.0.0`, `1.1.0-alpha`. For each version,
emit the common groups below in table order, then its version-specific tail.
Within a group, emit the listed values in order. Do not sort or deduplicate cases.

## Construction and oracle rules

For each version `V`, the base request `B` is the JSON object
`{"version":V,"containment":"bubblewrap","process":{"commandLine":"echo probe"}}`.
Here `V` denotes substitution of the exact version string; it is not a literal JSON
token. Every root mutation starts from a new deep copy of `B`. A `set` preserves
other members; a `replace` substitutes the entire named value. A root-value case
and a fragment-value case do not inherit any members from `B`.

All value cells below are JSON spellings unless explicitly marked as an operation.
Decode JSON escapes once. Thus `"\\"` is one backslash character, `"s\n"` ends
with one U+000A, and `"\ud83d\ude42"` is one U+1F642 code point. Preserve the
numeric spelling `1.0` as a decimal-number test distinct from the integer spelling
`1`; do not coerce Boolean `true` to a number. Object member order and whitespace
do not affect Schema validation, but the historical serialization convention is
defined below for exact local corpus reconciliation.

The root entry is `#`. A fragment entry beginning `#/definitions/` is resolved
against that version's complete source Schema using JSON Pointer unescaping
(`~1` to `/`, then `~0` to `~`). Run `Draft7Validator.check_schema` on each full
document. For each case, construct the full-document `Draft7Validator`, evolve
its active schema to the resolved fragment while retaining the document's
reference-resolution context, and obtain `expected` from `is_valid(value)`.
For `#`, the fragment is the complete document. Never infer expected success from
the case name, Java result, Linux backend support or the counts below.

Each scratch case has `id`, `version`, `entry`, `value`, and `expected`. Its ID
starts with `V + ":"`. A fixed label in the tables is the rest of the ID. For a
prefix ending in `-`, append the JSON spelling of that group's supplied value,
not the complete mutated request. The historical ID spelling uses Python
`json.dumps(value, ensure_ascii=True)` with its default comma/colon separators and
without sorting keys; the `missing-` group is the stated exception. The root
mutation tables specify member insertion order through `B` and the operation;
the literal objects use the displayed member order. Write the case object in the
five-field order above, using the same JSON encoding, followed by one LF per case.
These serialization details only recover the historical scratch bytes; they are
not SDK wire-format requirements.

## Common groups: 58 cases for each version

| Order | Label or prefix | Entry and construction | Ordered values or exact operation | Count |
| --- | --- | --- | --- | ---: |
| 1 | `minimal` | Root | Use `B` unchanged. | 1 |
| 2 | `default-containment` | Root | Remove `/containment` from `B`. | 1 |
| 3 | `wrong-root-` | Root; replace the entire request | `{}`, `null`, `true`, `1`, `[]`, `"request"` | 6 |
| 4 | `missing-` | Root | Remove `/version`, then remove `/process`, as separate cases. Append the unquoted key name to the prefix. | 2 |
| 5 | Fixed labels in the next table | Root | Emit the nine individual mutations in their listed order. | 9 |
| 6 | `timeout-` | Root; set `/process/timeout` | `-1`, `0`, `1`, `1.0`, `1.5`, `4294967295`, `4294967296`, `true`, `null`, `"1"` | 10 |
| 7 | `env-` | Root; set `/process/env` | `[]`, `["A=B"]`, `[1]`, `null`, `{"A":"B"}` | 5 |
| 8 | `port-` | `#/definitions/NetworkPort`; use `{"port":p}` for each supplied `p` | `0`, `1`, `65535`, `65536`, `1.5`, `true`, `"443"` | 7 |
| 9 | `network-rule-` | `#/definitions/NetworkRule`; use supplied value directly | `{"ports":[]}`, `{"ports":[{}]}`, `{"to":[]}`, `{}`, `{"unknown":1}` | 5 |
| 10 | `capability-literal-` | `#/definitions/ProcessContainerCapability`; use supplied value directly | `""`, `"s"`, `"S"`, `"\\"`, `"internetClient"`, `"learningModeLogging"`, `"s,s"`, `"\ud83d\ude42"`, `"s\n"` | 9 |
| 11 | `isolation-session-missing-network` | Root | Set `/containment` to `"isolation_session"`. | 1 |
| 12 | `phase-stop-valid-syntax` | Root; replace the entire request | `{"version":V,"phase":"stop","sandboxId":"probe"}` | 1 |
| 13 | `phase-stop-extra-process` | Root | Set `/phase` to `"stop"`, then `/sandboxId` to `"probe"`, preserving `B`'s containment and process. | 1 |

The nine root mutations in common group 5 are:

| Order | Fixed label | Exact operation on a fresh `B` |
| --- | --- | --- |
| 1 | `wrong-version` | Set `/version` to `"other"`. |
| 2 | `unknown-root` | Set `/unknown` to `1`. |
| 3 | `unknown-containment` | Set `/containment` to `"unknown"`. |
| 4 | `null-process` | Replace `/process` with `null`. |
| 5 | `empty-process` | Replace `/process` with `{}`. |
| 6 | `empty-command` | Replace `/process` with `{"commandLine":""}`. |
| 7 | `nonempty-unicode` | Replace `/process` with `{"commandLine":"\ud83d\ude42"}`. |
| 8 | `lxc` | Set `/containment` to `"lxc"`. |
| 9 | `lifecycle-unknown` | Set `/phase` to `"unknown"`. |

## Version-specific tails

For each of `0.9.0-alpha` and `1.0.0`, append exactly one root case:
`dev-field-in-stable`, which sets `/microvm` in a fresh `B` to
`{"image":"localhost/image"}`. This produces 59 cases per stable version.

For `1.1.0-alpha`, append the following groups instead, producing 73 cases:

| Order | Label or prefix | Entry and construction | Ordered values or exact operation | Count |
| --- | --- | --- | --- | ---: |
| 1 | `guid-` | `#/definitions/W365AgentsGuid`; use supplied value directly | `"01234567-89ab-cdef-0123-456789abcdef"`, `"x1234567-89ab-cdef-0123-456789abcdef"`, `"01234567-89ab-cdef-0123-456789abcdef\n"`, a string of exactly 36 repeated U+1F642 code points, `""`, `1` | 6 |
| 2 | `image-` | `#/definitions/ImageReference`; use supplied value directly | `"localhost/image"`, `"example.com/image:tag"`, `"localhost:5000/image"`, `"image"`, `""`, `"a/b"`, `"localhost/image\n"` | 7 |
| 3 | `microvm-field-on-bwrap` | Root | Set `/microvm` in a fresh `B` to `{"image":"localhost/image"}`. | 1 |
| 4 | `microvm-without-field` | Root | Set `/containment` in a fresh `B` to `"microvm"`; do not add a `/microvm` member. | 1 |

## Reconciliation and acceptance boundary

The independent oracle must yield 22 accepted/37 rejected cases for each stable
version and 26 accepted/47 rejected cases for Dev: 191 total, 70 accepted and
121 rejected. Each common 58-case segment has 22 accepted and 36 rejected cases.
The extra stable case is rejected; the Dev tail has four accepted and eleven
rejected cases. The fixed pattern inputs deliberately include surprising Schema
results; do not rewrite them to match an assumed backend policy.

The two parser assertions are additional to the 191 comparisons. Parse the exact
JSON texts `{"k":1,"k":2}` and `{} {}`; require duplicate-key and trailing-root
rejection respectively. Neither assertion is a Schema-oracle case.

During continuation review, the specification was independently expanded in a
new local scratch directory and reconciled against the retained historical
corpus, including ordered IDs, versions, entries, numeric spellings, values and
independent expected results. The historical serialization specified above
reproduced 34,151 bytes with SHA-256
`67b93cff6587fa9017a00bbdadb103a403a28274672f247b63561f7033a60b41`.
This digest makes exact corpus recovery checkable after old scratch files are
deleted; semantically equivalent serialization may differ in bytes and should
be compared as typed case records instead. This checks recovery of the existing evidence;
it does not claim a new JVM/AOT experiment or positive Linux isolation. Use the
compile/run commands and evidence limits in
[the original experiment record](schema-validation.md#reproduction-recipe) when
an actual rerun is needed. No original scratch corpus is required after this
specification is integrated.
