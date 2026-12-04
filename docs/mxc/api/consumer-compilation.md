# Independent Java and Kotlin consumer compilation

Evidence level: **consumer_compiled**. Product implementation is not authorized.

## Distribution amendment and evidence boundary

This record preserves the declaration identity and **two-module** experiment
performed before MXC-C01 revision 2. The current contract publishes one module
and renames the unpublished `RuntimeInfo.classifier()` component to
`runtimeId()`. The old successful 763-symbol run is not evidence that this revised
catalog or its one-JAR packaging was tested on Java 25/Kotlin. The original
recipe and outcomes below remain historical, rather than being silently relabeled.

The [single-artifact audit](../research/single-artifact-distribution.md) records
the bounded current packaging/signature checks. The later
[E-SINGLE-02 retry](../research/single-artifact-jvm-aot.md) resolves the Maven
network prerequisite and adds bounded Java 25 real-native packaging evidence;
its small probe declarations do not compile this entire catalog or Kotlin.
Product task MXC-CONSUMERS must regenerate the complete
current catalog into one module, compile every declaration and independent
consumer on the selected Java 25/Kotlin baseline, and repeat Javadoc and negative
encapsulation cases before acceptance. Stable and Dev consumers each require only
`io.github.izuloom.korda.mxc`; the old separate Dev module is not a current input.

## Result and scope

The then-current prospective API, preserved by the historical digest below, compiled as two
separate declaration-only Java 25 modules. Independent Java and Kotlin consumers
then referenced **all 763 catalog symbols across 86 public types**, including
record constructors/accessors/value methods, enum constants and generated enum
methods. This proves that the proposed declarations are coherent and consumable
with the specified Java and Kotlin compilers. It does not prove any SDK runtime,
resource, cancellation, validation, FFM, sandbox or Native Image behavior.

The declarations were generated only in a local scratch directory. Their method
bodies were deliberately nonfunctional; methods and constructors threw
`UnsupportedOperationException` except the minimal superclass constructor calls
needed to compile exception declarations. No consumer invoked these classes.
The Java consumer compiled against JARs rather than the declaration source tree.
The Kotlin consumer likewise compiled against those JARs. Neither consumer used
package-private implementation access. All generated source, JARs, Javadoc output
and compiler diagnostics remain local and are not repository deliverables.

The checked declaration identity is SHA-256
`44c0bb8c9a326a08c914e69fa66c4609f90ec2c364d103554afc2e04d058cec7`.
Compute it from the ordered catalog symbols by serializing an array containing
only each symbol's `id` and `signature`, in that key order, using Python JSON
`ensure_ascii=True`, separators `(',', ':')`, followed by one LF. This identity
tracks declaration changes independently of source-coverage additions and
prose edits. A changed declaration identity requires consumer recompilation.

## Recorded environment

| Input | Observed value |
| --- | --- |
| Host | Linux 6.18.64, x86_64 |
| Native source reference | Microsoft MXC v1.1.0, `c66201839d63cae2239db5e92f1f1d6076cf5181`; no native engine was loaded by this experiment |
| Java compiler | `javac 25.0.5.1`, `--release 25` |
| JDK distribution | GraalVM CE 25.6.5.1+2.1, OpenJDK build `25.0.5.1+2-jvmci-25.6-b29` |
| Kotlin compiler | `kotlinc-jvm 2.5.0`, `-jvm-target 25`, the same JDK selected explicitly |
| Nullness API | `org.jspecify:jspecify:1.0.0` |
| Nullness JAR SHA-256 | `1fad6e6be7557781e4d33729d49ae1cdc8fdda6fe477bb0cc68ce351eafdfbab` |
| Public packages | `io.github.izuloom.korda.mxc`, `.config`, `.dev`, each `@NullMarked` |
| Stable module | `io.github.izuloom.korda.mxc`; exports the root and `.config` packages |
| Dev module | `io.github.izuloom.korda.mxc.dev`; exports `.dev`, requires the stable module transitively |
| Nullness JPMS requirement | Both declaration modules use `requires static transitive org.jspecify` |

These local declaration modules intentionally contain no runtime dependency on
Jackson or native libraries. The actual Maven/JPMS dependency, packaging and
Native Image design is governed by MXC-C02, MXC-C05 and MXC-C06. This experiment
does not replace those separate packaged-runtime experiments.

## Acceptance cases actually run

All fourteen command cases completed with their expected result.

| Cases | Expected result | Observed result |
| --- | --- | --- |
| Stable module `javac`, then stable JAR creation | Success | Both passed |
| Dev module `javac`, then Dev JAR creation | Success | Both passed |
| Independent Java classpath consumer | All 763 symbol references plus representative usage compile | Passed |
| Independent Java JPMS consumer | Separate named module can use both exported API modules | Passed |
| Independent Kotlin classpath consumer | All 763 symbol references plus representative usage compile at target 25 | Passed |
| Java: `containment("bubblewrap")` | Reject a string in place of the sealed containment type | Rejected for incompatible type |
| Java: consumer-defined implementation of sealed `Containment` | Reject an unpermitted implementation | Rejected for sealed-type restriction |
| Java: import a package-private internal marker | Reject inaccessible implementation state | Rejected for visibility |
| Kotlin: `Mxc.create(null)` | Reject null for `ClientOptions` | Rejected for non-null type |
| Kotlin: `Environment.replace(listOf(null))` | Reject null collection element | Rejected for type mismatch |
| Stable Javadoc with `-Werror -Xdoclint:all` | No documentation errors or warnings | Passed |
| Dev Javadoc with `-Werror -Xdoclint:all` | No documentation errors or warnings | Passed |

The internal marker existed only in the scratch declaration module to make the
visibility rejection meaningful. It is not an extra public SDK type or a product
implementation class. The negative cases verify actual compiler rejection, not
a test assertion that merely predicts rejection. Strict Javadoc includes checks
for missing documentation; it does not use `-missing` to suppress that category.

The positive usage cases cover immutable request builders, typed policy values,
exact-duration authoring, Java try-with-resources, Kotlin `use`, typed consent
presenter lambdas, explicit Dev authorization, read-only completion views,
bounded input, PTY resize/resizeAsync, observation timeout and cached `poll()`.
Compilation does not assert their intended runtime behavior.

After the final PTY, query-lease, lifecycle-cancellation and equality clarifications,
the scratch declaration comments were refreshed directly from the current catalog.
All 86 type comments and 367 existing member comments were updated, and 278
already-cataloged record/Object member shapes were made explicit with throwing
fixture bodies so their current Javadoc was also checked. Both stable and Dev
`-Werror -Xdoclint:all` runs passed again. The declaration identity above remained
unchanged; this refresh does not implement or verify those behaviors. The original
full consumer compilation suite was not repeated for prose-only changes.

## Reproduction of the historical experiment

Choose a new local experiment directory outside both formal repositories. Obtain
the exact JDK, Kotlin compiler and JSpecify artifact above. Do not add generated
declarations, consumers, logs or JARs to either repository or upload them as
Actions artifacts.

For the original result, read `docs/mxc/api/public-api.json` from the immutable
Design commit `8eb6737ca90fc00a0343dd4c393ea1e0f6abf8c6` and verify the historical
declaration digest above before generating anything. The current catalog has
declaration digest `17aa1f6c4191d237b67a6669e843d0f7e22c6d0dcab8347708d314b7c380261e`
and must not be substituted while claiming to reproduce the old result. For
current product acceptance, use the current catalog and C01's single module in
steps 1 and 4; MXC-CONSUMERS owns that separate acceptance gate.

The pinned catalog is sufficient to regenerate declarations mechanically:

1. Group rows by `owner`; type rows give the exact kind, name, generic parameters,
   superclass, interfaces, permits clause and record component list. Nest types
   whose owner is another public type, and place each top-level public type in
   its matching Java source file. A root or `.config` type belongs to the stable
   module; a `.dev` type belongs to Dev.
2. Render exact method and constructor signatures, imports, enum constants and
   constant declarations. Record and enum members marked `compiler_generated`
   need not be redundantly declared, except the explicit canonical constructor
   used for the deliberately throwing fixture. Retain every such member in the
   independently generated consumer so it still receives a compile reference.
3. Give all nonabstract executable fixture bodies an explicit throwing body.
   Exception fixtures call the declared superclass constructor. Classes without
   a catalog public constructor receive a private constructor. Interfaces retain
   their abstract declarations; static interface methods receive throwing bodies.
   Implement inherited abstract methods when a concrete record implements an
   interface, such as `JsonValue.toJson()`.
4. Preserve generic declarations, `@Nullable Object` on value equality, checked
   throws clauses and package `@NullMarked`. Copy the catalog Javadoc to explicit
   declarations and supply package/module descriptions. Add the stable/Dev module
   descriptors described above. Public method shape must not be inferred from
   method naming conventions or from another language's SDK.
5. For each type symbol, generate a class-literal reference in a separate consumer.
   For every constructor, method, enum value and constant, generate one typed
   reference using declared argument types. Instance methods receive a typed
   receiver parameter; static methods and constants use their declaring type.
   Consumer wrapper methods may declare `throws Exception`; they are compiled,
   never executed. Instantiate the generic operation receiver with `Object` for
   Java and `Any` for Kotlin. Kotlin maps primitives, arrays and nullable Object
   in the usual explicit way (`Int`, `Long`, `Boolean`, `ByteArray`, `Any?`).
6. Add representative independent usages and the five negative cases listed
   above. Keep failed compilation outputs separate from positive consumer
   outputs. Recreate output directories before each complete run so an obsolete
   class cannot mask a missing declaration. Each positive case must exit zero;
   each negative case must fail for its named diagnostic category.

Use task-specific shell variables such as `MXC_API_PROBE`, `MXC_JDK` and
`MXC_KOTLINC`; `JSP` below is the JSpecify JAR. Source argument files list the
generated stable or Dev `.java` files, one path per line. The commands used are
equivalent to the following portable layout:

```bash
"$MXC_JDK/bin/javac" --release 25 --module-path "$JSP" \
  -d "$MXC_API_PROBE/classes/stable" @"$MXC_API_PROBE/stable-sources.txt"
"$MXC_JDK/bin/jar" --create --file "$MXC_API_PROBE/jars/stable.jar" \
  -C "$MXC_API_PROBE/classes/stable" .
"$MXC_JDK/bin/javac" --release 25 \
  --module-path "$JSP:$MXC_API_PROBE/classes/stable" \
  -d "$MXC_API_PROBE/classes/dev" @"$MXC_API_PROBE/dev-sources.txt"
"$MXC_JDK/bin/jar" --create --file "$MXC_API_PROBE/jars/dev.jar" \
  -C "$MXC_API_PROBE/classes/dev" .
```

Set `MXC_API_CP` to the stable JAR, Dev JAR and JSpecify JAR separated by `:`.
Then compile the independent consumers; the JPMS source tree contains its own
`consumer/module-info.java` requiring both public SDK modules.

```bash
"$MXC_JDK/bin/javac" --release 25 -classpath "$MXC_API_CP" \
  -d "$MXC_API_PROBE/classes/java-consumer" \
  "$MXC_API_PROBE/consumers/AllPublicJava.java" \
  "$MXC_API_PROBE/consumers/JavaExamples.java"
"$MXC_JDK/bin/javac" --release 25 --module-path "$MXC_API_CP" \
  --module-source-path "$MXC_API_PROBE/consumers/jpms" \
  -d "$MXC_API_PROBE/classes/jpms" -m consumer
JAVA_HOME="$MXC_JDK" "$MXC_KOTLINC" -jdk-home "$MXC_JDK" -jvm-target 25 \
  -classpath "$MXC_API_CP" -d "$MXC_API_PROBE/classes/kotlin-consumer" \
  "$MXC_API_PROBE/consumers/AllPublicKotlin.kt" \
  "$MXC_API_PROBE/consumers/KotlinExamples.kt"
"$MXC_JDK/bin/javadoc" -quiet -Werror -Xdoclint:all --release 25 \
  --module-path "$JSP" -d "$MXC_API_PROBE/javadoc/stable" \
  @"$MXC_API_PROBE/stable-sources.txt"
"$MXC_JDK/bin/javadoc" -quiet -Werror -Xdoclint:all --release 25 \
  --module-path "$JSP:$MXC_API_PROBE/classes/stable" \
  -d "$MXC_API_PROBE/javadoc/dev" @"$MXC_API_PROBE/dev-sources.txt"
```

Compile each negative case separately with the same compiler/classpath and
require a nonzero exit plus the intended type/nullness/sealed/visibility error.
Do not execute the declaration JARs. Later product acceptance must repeat these
consumer cases against the real product JARs and separately execute the behavior
tests assigned in the [coverage links](coverage-links.json) and MXC-C07.
