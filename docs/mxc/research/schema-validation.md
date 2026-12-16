# Static schema validation on JVM and Native Image

## Decision and evidence boundary

A small build-time generator can translate the exact pinned MXC Draft 7 schema subset into ordinary Java validation methods. Jackson Core supplies JSON token parsing; the generated validators need no runtime schema compiler, Databind, reflective model construction, or schema-resource discovery. This is the selected mechanism supporting MXC-C04. The local experiment compiled all schema nodes and checked representative positive/negative inputs on Java 25 and in an actual Native Image executable.

Evidence is `mechanism_verified`. The generated scratch validators return a Boolean result over a JSON value tree; they are not the public Java model implementation, the complete production diagnostic formatter, or an accepted implementation of every field. A valid schema instance is not automatically supported by the Linux backend, and no sandbox was started in this experiment. Linux capability policy and native execution retain their separate contracts and gates.

## Fixed inputs

Upstream is MXC v1.1.0, full commit `c66201839d63cae2239db5e92f1f1d6076cf5181`. The generator read these unmodified files from that checkout:

| Schema | Source path | SHA-256 of original file bytes |
| --- | --- | --- |
| Stable 0.9 | `schemas/stable/mxc-config.schema.0.9.0-alpha.json` | `b5839fea7c6fa50aa829c2ebcfb4d8097f4da3693652129a218ccd41d582a7ea` |
| Stable 1.0 | `schemas/stable/mxc-config.schema.1.0.0.json` | `207254fa94966a800fa70f01a2da73ae813d27fe8847200c92f4dd0e219649c2` |
| Dev 1.1 | `schemas/dev/mxc-config.schema.1.1.0-alpha.json` | `f897524e847d9798d5d95e1005f8871d3c8460872232da5ee916cfba2a49cffd` |

The execution environment was the Debian 13/glibc 2.41 x86_64 host described in [FFM research](ffm-aot.md). Toolchain: Java 25.0.5.1; GraalVM Community 25.6.5.1+2.1; Jackson Core 3.3.0; Python `jsonschema` 4.26.0 for the independent comparison. Neither a minimum-Ubuntu-image run nor AArch64 execution occurred here. The document-CI dependency pin is independent from this scratch experiment's comparison tool.

The official [Draft 7 validation specification](https://json-schema.org/draft-07/draft-handrews-json-schema-validation-01) defines the keyword semantics. The [JSON Schema reference guidance](https://json-schema.org/understanding-json-schema/structuring) explains that Draft 4–7 ignore siblings of `$ref`; newer draft behavior must not be substituted. The Python comparison used the [Draft7Validator API](https://python-jsonschema.readthedocs.io/en/stable/validate/), retaining the root resolution context when evaluating a fragment.

## Generated mechanism

The local generator traversed 1,108 schema objects and Boolean schema nodes across the three input documents. It emitted one static Java predicate per node, with direct method calls for local references and one version-specific entry switch. This is a count of generated nodes, not a claim of 1,108 independently exercised behaviors.

The recognized assertion subset was the actual input set: local `$ref` and `definitions`, `type`, `properties`, `additionalProperties`, `required`, `items`, `minItems`, `minLength`, `maxLength`, `minimum`, `maximum`, `enum`, `const`, `allOf`, `oneOf`, `not`, `if`, `then`, `else`, and `pattern`. Schema identification, titles, descriptions, and comments were annotations. Unknown keywords, unknown local references, or an unsupported literal form stopped generation. The generator did not turn an unknown rule into unconditional success.

The generated predicates used these specific semantics:

| Area | Implemented experiment rule |
| --- | --- |
| References | Resolve local JSON Pointers against the exact document, with `~0`/`~1` decoding; a Draft 7 `$ref` replaces evaluation of its sibling assertions. |
| Objects | Use `containsKey` to distinguish missing properties from explicit null; evaluate required properties and additional-property schemas independently. |
| JSON numbers | Parse into `BigDecimal`; compare bounds and numeric enum/const values mathematically; classify integral decimal values such as `1.0` as integers, while excluding Booleans. |
| Strings | Count Unicode code points for length assertions; compile the three fixed source patterns without rewriting their text; use a search operation rather than imposing an extra full-string match. |
| Arrays | Validate the lower length bound and every item against the fixed item schema. |
| Compositions | Require every `allOf` branch, exactly one `oneOf` branch, negation for `not`, and the selected `then`/`else` branch after `if`. |
| Boolean schemas | Emit unconditional acceptance/rejection only for explicit schema `true`/`false`. |
| Keyword applicability | Number, object, array, and string keywords act on their applicable JSON type; they do not silently add a missing `type` assertion. |

Jackson's streaming parser built a bounded tree of maps, lists, strings, Booleans, null, and `BigDecimal` values. Strict duplicate detection was enabled. The probe also rejected a second JSON root after the first value. Its scratch limits were nesting depth 256, string length 1,048,576, and numeric token length 1,000; these probe settings do not replace the normative production limits in MXC-C04.

The three unique patterns occur at `ProcessContainerCapability`, `ImageReference`, and `W365AgentsGuid`. The probe preserved the exact decoded pattern strings, including their escaping, and compared concrete cases. It did not prove general Java/Python/ECMAScript regular-expression equivalence. Production generation must recognize these reviewed pattern identities and stop for an unfamiliar expression until its semantics are reviewed. A future upstream pattern cannot silently inherit compatibility from this finite experiment.

## Executed comparisons

Each test case carried the schema version, a root or local definition pointer, its JSON value, and an expected Boolean obtained independently from `Draft7Validator`. For fragment cases, the comparison used the original document's validator and evolved its active schema to the fragment, preserving root reference resolution. Java did not read the schemas at runtime or call the Python validator.

| Version | Accepted cases | Rejected cases | Total |
| --- | ---: | ---: | ---: |
| `0.9.0-alpha` | 22 | 37 | 59 |
| `1.0.0` | 22 | 37 | 59 |
| `1.1.0-alpha` | 26 | 47 | 73 |
| Total | 70 | 121 | 191 |

The cases covered a minimal request, omitted containment, wrong root JSON types, missing required fields, wrong/unknown versions and containment, unknown fields, empty/null process and command forms, a Unicode command, phase variants, and version-specific Dev fields. Numeric cases included negative/zero/maximum/out-of-range process timeouts, integral decimal `1.0`, fractional `1.5`, Boolean and string impostors, and port endpoints 0/1/65535/65536. Arrays and object cases covered process environment values and empty/invalid network-rule lists. Pattern cases included literal backslashes, comma-containing capabilities, Unicode, final newlines, valid/invalid GUIDs, and image-reference forms. Lifecycle stop examples used the schema's `sandboxId`, not an invented `containerId` key.

Additional parser assertions rejected duplicate object keys and trailing root JSON. All 191 schema comparisons and both parser assertions passed after Java compilation with `--release 25 -Xlint:all -Werror`.

The same compiled classes and case file then built with Native Image `-O2 -march=compatibility`, without application reflection configuration, Databind, or a shared-arena compiler workaround. The generated executable ran the same 191 comparisons and duplicate/trailing-input assertions successfully. Only the case corpus was read at execution time; no schema files were packaged or loaded. This was an actual executable run, not a compile-only result or a JVM fallback.

## Reproduction recipe

Recreate the generator and corpus in a temporary directory outside Design and Plan. Do not commit the generator prototype, generated Java, case JSONL, logs, dependency JAR, or executable to either formal repository. The maintained production generator and comprehensive tests are future implementation tasks.

1. Check out the fixed upstream commit and verify the three original-byte hashes above. Run `Draft7Validator.check_schema` on each input. Assign a deterministic node ID during a pointer-ordered traversal of definitions, properties, the single-schema keywords, and composition arrays; preserve the schema's array order.
2. Emit three package-private Java classes, one per version. Emit the assertion rules in the mechanism table as static methods. Resolve each local reference to its method ID. Stop on a keyword outside the listed subset. Compile fixed patterns once. Helpers perform exact numeric equality, integer classification, and bounded Jackson token parsing; they do not use reflection to select classes.
3. Expand the exact ordered groups, root mutations, fragment pointers, literal values and version-specific tails in [the historical corpus specification](schema-corpus-recipe.md). It defines all 191 inputs, including distinct `1`/`1.0` numeric spellings and newline/backslash cases, without relying on an old scratch file. Obtain each expected result from the independent Python validator with the original root resolution context and store one case per line in scratch JSONL.
4. Compile Java with the fixed Jackson Core JAR and run the corpus. Assert 191 comparisons, the accepted/rejected split in the table, duplicate-key rejection, and trailing-value rejection. A count mismatch or one result disagreement fails the probe.
5. Build and execute the Native Image consumer using the same compiled classes and corpus. Keep its observations separate from JVM results and from native MXC validation.

After regenerating the sources and corpus, the command shapes are:

```bash
"$JAVA_TOOLCHAIN/bin/javac" --release 25 -Xlint:all -Werror \
  -cp "$JACKSON_CORE_JAR" -d "$RESEARCH_DIR/classes" \
  "$RESEARCH_DIR/src/research/schema/"*.java
"$JAVA_TOOLCHAIN/bin/java" \
  -cp "$RESEARCH_DIR/classes:$JACKSON_CORE_JAR" \
  research.schema.SchemaProbe "$RESEARCH_DIR/cases.jsonl"
"$JAVA_TOOLCHAIN/bin/native-image" -O2 -march=compatibility \
  -J-Xmx2g --parallelism=2 --initialize-at-run-time=research.schema \
  -cp "$RESEARCH_DIR/classes:$JACKSON_CORE_JAR" \
  research.schema.SchemaProbe "$RESEARCH_DIR/schema-probe"
"$RESEARCH_DIR/schema-probe" "$RESEARCH_DIR/cases.jsonl"
```

No native-access permission is needed by this schema-only probe because it makes no foreign calls. The full SDK consumer still requires the explicit permission described by MXC-C05.

## Remaining implementation acceptance

This experiment resolves the feasibility of static generation with the selected standard parser and AOT toolchain. It does not waive exhaustive field/disposition coverage, exact Java model mapping, native-parser comparison, version-specific omission/default behavior, bounded structured diagnostics, invalid UTF-16/NUL handling, or all keyword and pattern edge cases. A generated method count is not a coverage percentage. Maintain those gates against the fixed source manifests and public API catalog, and reject source drift before regenerating an apparently compatible SDK.
