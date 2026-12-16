# Configuration and common immutable values

[API index and common rules](types-and-members.md) | [Exact catalog](public-api.json)

Every declaration inherits its catalog semantic policy and Javadoc. Records explicitly override value methods where defensive copies, array content equality or redaction require it.


### io.github.izuloom.korda.mxc.config.Containment

```java
public sealed interface Containment permits Containment.Process, Containment.Bubblewrap, Containment.Lxc
```

Closed authoring selection for local isolation. Process resolves to Bubblewrap on Linux, Seatbelt on macOS, and ProcessContainer on Windows.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static Containment.Process process()` | Returns the default OS-native selection and serializes containment `process`. |
| `public static Containment.Bubblewrap bubblewrap()` | Returns an explicit Bubblewrap selection. |
| `public static Containment.Lxc lxc(String distribution, String release)` | Returns an explicit LXC selection without allocating a container. |

### io.github.izuloom.korda.mxc.config.Containment.Process

```java
public record Process() implements Containment
```

OS-native process containment resolves to Bubblewrap on Linux, Seatbelt on macOS, and ProcessContainer on Windows.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public Process()` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.Containment.Bubblewrap

```java
public record Bubblewrap() implements Containment
```

Explicit Linux Bubblewrap containment; absence or unusable isolation fails closed.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public Bubblewrap()` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.Containment.Lxc

```java
public record Lxc(String distribution, String release) implements Containment
```

Explicit Linux LXC containment with required distribution and release; no undocumented image choice is made.

**Validation:** Distribution and release are nonempty well-formed Unicode strings without NUL. Native backend validation and host prerequisites remain authoritative.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public Lxc(String distribution, String release)` | Creates an immutable value. Distribution and release are nonempty well-formed Unicode strings without NUL. Native backend validation and host prerequisites remain authoritative. |
| `public String distribution()` | Required nonempty distribution name. Returns the immutable component without native access. |
| `public String release()` | Required nonempty release identifier. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.Environment

```java
public sealed interface Environment permits Environment.BackendDefault, Environment.Replace, Environment.Overlay
```

Exact authoring distinction between backend defaults, replacement and ordered overlay. No implicit host environment merge occurs.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static Environment.BackendDefault backendDefault()` | Returns the omission/default choice. |
| `public static Environment.Replace replace(List<EnvironmentEntry> entries)` | Returns replacement semantics; an empty list requests an empty environment. |
| `public static Environment.Overlay overlay(List<EnvironmentEntry> entries)` | Returns explicit backend-default overlay semantics. |

### io.github.izuloom.korda.mxc.config.Environment.BackendDefault

```java
public record BackendDefault() implements Environment
```

Omits process.env and process.inheritDefaultEnv; the pinned backend selects its own default environment.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public BackendDefault()` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.Environment.Replace

```java
public record Replace(List<EnvironmentEntry> entries) implements Environment
```

Emits process.env, including an explicitly empty list, with inheritDefaultEnv false.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public Replace(List<EnvironmentEntry> entries)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public List<EnvironmentEntry> entries()` | Ordered immutable entries; duplicates are retained and later entries win under native normalization. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.Environment.Overlay

```java
public record Overlay(List<EnvironmentEntry> entries) implements Environment
```

Emits ordered entries with inheritDefaultEnv true, layering over the backend default without reading the Java process environment.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public Overlay(List<EnvironmentEntry> entries)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public List<EnvironmentEntry> entries()` | Ordered immutable entries; duplicates are retained and later entries win under native normalization. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.EnvironmentEntry

```java
public record EnvironmentEntry(String name, String value)
```

An ordered environment assignment. Values are never printed by toString.

**Validation:** Reject empty keys, equals in keys, NUL, or malformed UTF-16. Preserve spelling, ordering, duplicates and empty values.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public EnvironmentEntry(String name, String value)` | Creates an immutable value. Reject empty keys, equals in keys, NUL, or malformed UTF-16. Preserve spelling, ordering, duplicates and empty values. |
| `public String name()` | Nonempty environment key without equals or NUL. Returns the immutable component without native access. |
| `public String value()` | Exact value, which may contain equals and newline but never NUL. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.JsonValue

```java
public sealed interface JsonValue permits JsonValue.NullValue, JsonValue.BooleanValue, JsonValue.NumberValue, JsonValue.StringValue, JsonValue.ArrayValue, JsonValue.ObjectValue
```

Closed immutable JSON value algebra for annotation and extension payloads.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static JsonValue parse(String json)` | Parses one complete value. Rejects duplicate object keys, malformed UTF-16/JSON, trailing data, unsupported numeric syntax or budget excess with IllegalArgumentException. The complete input is limited to 4194304 UTF-8 bytes, with at most 64 nested containers, 1048576 UTF-8 bytes per string and 1024 characters per number token; escaped NUL remains valid JSON data. Embedding the value in a native request reapplies the separate 1048576-byte aggregate request limit. |
| `public String toJson()` | Returns deterministic compact JSON with preserved object insertion order and valid escaping; no arbitrary object reflection is involved. |

### io.github.izuloom.korda.mxc.config.JsonValue.NullValue

```java
public enum NullValue implements JsonValue
```

Singleton JSON null.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final JsonValue.NullValue INSTANCE` | The JSON null literal; it is a non-null Java value. |
| `public static JsonValue.NullValue[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static JsonValue.NullValue valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |

### io.github.izuloom.korda.mxc.config.JsonValue.BooleanValue

```java
public record BooleanValue(boolean value) implements JsonValue
```

Exact JSON boolean.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public BooleanValue(boolean value)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public boolean value()` | Exact JSON boolean. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.JsonValue.NumberValue

```java
public record NumberValue(BigDecimal value) implements JsonValue
```

Exact finite decimal JSON number. Equality compares numeric value using BigDecimal.compareTo, independent of scale; hashing uses the canonical coefficient and long adjusted scale specified below. The stored BigDecimal component is not expanded or rounded. Explicit equals/hashCode overrides are required.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public NumberValue(BigDecimal value)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public BigDecimal value()` | Returns the stored exact BigDecimal without expansion, rounding or normalization. Numeric equality and hashing use the separately specified canonical numeric-value semantics. |
| `public boolean equals(@Nullable Object other)` | Returns true only for another NumberValue whose BigDecimal value compares as zero with this value using compareTo. Decimal scale and trailing-zero spelling do not affect numeric equality. Null and another type compare false. |
| `public int hashCode()` | Canonicalize to coefficient=value.unscaledValue() and a long scale=value.scale(). Zero uses coefficient BigInteger.ZERO and scale 0. For nonzero values, remove every factor of ten from the coefficient with exact BigInteger division and decrement the long scale for each removed factor. Return 31 * coefficient.hashCode() + Long.hashCode(scale), using ordinary Java int overflow. Do not expand to a plain decimal string or rely on BigDecimal.stripTrailingZeros(), which can overflow its int scale. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

The hash's adjusted scale is a `long` so valid `BigDecimal` values at the signed
32-bit scale boundary remain hashable without expanding their decimal exponent.
A local Java 25.0.5.1 JShell probe confirmed the motivating boundary: the two
values below compare as numerically equal, while `a.stripTrailingZeros()` throws
`ArithmeticException` with message `Overflow`. This is a JDK mechanism check,
not an implemented SDK equality test. Reproduce with the recorded JDK's `jshell`:

```java
var a = new java.math.BigDecimal(new java.math.BigInteger("100"), Integer.MIN_VALUE);
var b = new java.math.BigDecimal(new java.math.BigInteger("1000"), Integer.MIN_VALUE + 1);
a.compareTo(b); // 0
a.stripTrailingZeros(); // ArithmeticException: Overflow
```

The normative canonical pair for both is coefficient `1` and adjusted scale
`-2147483650L`. Zero always uses `(0, 0)`. Tests must cover equal values with
different scales, zero scales, negative coefficients and both extreme scale
directions, while retaining the original immutable component for `value()`.

### io.github.izuloom.korda.mxc.config.JsonValue.StringValue

```java
public record StringValue(String value) implements JsonValue
```

Well-formed Unicode JSON string; escaped U+0000 is allowed here.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public StringValue(String value)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public String value()` | Well-formed Unicode JSON string; escaped U+0000 is allowed here. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.JsonValue.ArrayValue

```java
public record ArrayValue(List<JsonValue> values) implements JsonValue
```

Ordered, deeply immutable JSON array.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public ArrayValue(List<JsonValue> values)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public List<JsonValue> values()` | Ordered, deeply immutable JSON array. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.JsonValue.ObjectValue

```java
public record ObjectValue(Map<String, JsonValue> values) implements JsonValue
```

Insertion-ordered, deeply immutable JSON object with non-null well-formed Unicode keys.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public ObjectValue(Map<String, JsonValue> values)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public Map<String, JsonValue> values()` | Insertion-ordered, deeply immutable JSON object with non-null well-formed Unicode keys. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.NetworkAction

```java
public enum NetworkAction
```

Explicit network policy action. Omission is represented by Optional.empty and keeps native default-deny semantics.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final NetworkAction ALLOW` | Exact wire value: allow. |
| `public static final NetworkAction DENY` | Exact wire value: deny. |
| `public static NetworkAction[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static NetworkAction valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |
| `public String wireName()` | Returns this constant's exact, case-sensitive wire spelling. This value is never inferred from enum.name(). |

### io.github.izuloom.korda.mxc.config.NetworkProtocol

```java
public enum NetworkProtocol
```

Transport selector with exact lower-case wire names.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final NetworkProtocol TCP` | Exact wire value: tcp. |
| `public static final NetworkProtocol UDP` | Exact wire value: udp. |
| `public static final NetworkProtocol ICMP` | Exact wire value: icmp. |
| `public static final NetworkProtocol ANY` | Exact wire value: any. |
| `public static NetworkProtocol[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static NetworkProtocol valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |
| `public String wireName()` | Returns this constant's exact, case-sensitive wire spelling. This value is never inferred from enum.name(). |

### io.github.izuloom.korda.mxc.config.ClipboardPolicy

```java
public enum ClipboardPolicy
```

Cross-platform UI intent retained for structural coverage. Upstream Bubblewrap/LXC ignore it; Java rejects every explicit ui object before execution with POLICY_VALIDATION.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static final ClipboardPolicy NONE` | Exact wire value: none. |
| `public static final ClipboardPolicy READ` | Exact wire value: read. |
| `public static final ClipboardPolicy WRITE` | Exact wire value: write. |
| `public static final ClipboardPolicy ALL` | Exact wire value: all. |
| `public static ClipboardPolicy[] values()` | Returns a fresh array of constants in declaration order; modifying it cannot modify the enum. |
| `public static ClipboardPolicy valueOf(String name)` | Resolves an exact Java enum constant name, not the wire spelling; unknown names throw IllegalArgumentException. |
| `public String wireName()` | Returns this constant's exact, case-sensitive wire spelling. This value is never inferred from enum.name(). |

### io.github.izuloom.korda.mxc.config.NetworkPeer

```java
public record NetworkPeer(String cidr, Optional<List<String>> except)
```

A network peer and optional CIDR exclusions.

**Validation:** Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public NetworkPeer(String cidr, Optional<List<String>> except)` | Creates an immutable value. Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative. |
| `public String cidr()` | Required CIDR text; no DNS lookup or address-family conversion is performed by Java. Returns the immutable component without native access. |
| `public Optional<List<String>> except()` | Omitted or explicitly empty exclusions remain distinct. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static NetworkPeer of(String cidr)` | Creates a peer with omitted exclusions. |

### io.github.izuloom.korda.mxc.config.NetworkPort

```java
public record NetworkPort(Optional<NetworkProtocol> protocol, Optional<Integer> port, Optional<Integer> endPort)
```

Protocol and optional port/range selector.

**Validation:** Each present port is 1..65535; endPort requires port and must be >= port. ICMP cannot carry port or endPort. Invalid combinations throw IllegalArgumentException.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public NetworkPort(Optional<NetworkProtocol> protocol, Optional<Integer> port, Optional<Integer> endPort)` | Creates an immutable value. Each present port is 1..65535; endPort requires port and must be >= port. ICMP cannot carry port or endPort. Invalid combinations throw IllegalArgumentException. |
| `public Optional<NetworkProtocol> protocol()` | Omission preserves the native protocol default. Returns the immutable component without native access. |
| `public Optional<Integer> port()` | Optional inclusive start port in 1..65535. Returns the immutable component without native access. |
| `public Optional<Integer> endPort()` | Optional inclusive end port in 1..65535; requires port and cannot precede it. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.NetworkRule

```java
public record NetworkRule(Optional<List<NetworkPeer>> to, Optional<List<NetworkPort>> ports)
```

A typed outbound rule preserving omitted selectors.

**Validation:** Present to and ports lists must be nonempty. No null elements. An entirely empty rule is preserved for native semantic validation.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public NetworkRule(Optional<List<NetworkPeer>> to, Optional<List<NetworkPort>> ports)` | Creates an immutable value. Present to and ports lists must be nonempty. No null elements. An entirely empty rule is preserved for native semantic validation. |
| `public Optional<List<NetworkPeer>> to()` | Absent means no peer selector; a present list must be nonempty. Returns the immutable component without native access. |
| `public Optional<List<NetworkPort>> ports()` | Absent means no port selector; a present list must be nonempty. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.NetworkEgress

```java
public record NetworkEgress(Optional<NetworkAction> defaultAction, Optional<List<NetworkRule>> allow, Optional<List<NetworkRule>> deny)
```

Typed directional egress policy; native precedence and backend limits are retained.

**Validation:** Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public NetworkEgress(Optional<NetworkAction> defaultAction, Optional<List<NetworkRule>> allow, Optional<List<NetworkRule>> deny)` | Creates an immutable value. Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative. |
| `public Optional<NetworkAction> defaultAction()` | Exact egress.default choice or omission. Returns the immutable component without native access. |
| `public Optional<List<NetworkRule>> allow()` | Ordered allow rules; an explicit empty list is preserved. Returns the immutable component without native access. |
| `public Optional<List<NetworkRule>> deny()` | Ordered deny rules; an explicit empty list is preserved. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.NetworkIngress

```java
public record NetworkIngress(Optional<NetworkAction> defaultAction, Optional<NetworkAction> hostLoopback)
```

Typed ingress and host-loopback intent.

**Validation:** Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public NetworkIngress(Optional<NetworkAction> defaultAction, Optional<NetworkAction> hostLoopback)` | Creates an immutable value. Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative. |
| `public Optional<NetworkAction> defaultAction()` | Exact ingress.default action or omission. Returns the immutable component without native access. |
| `public Optional<NetworkAction> hostLoopback()` | Exact hostLoopback action or omission. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.NetworkPolicy

```java
public record NetworkPolicy(Optional<NetworkEgress> egress, Optional<NetworkIngress> ingress)
```

Directional network policy. No omitted field grants unrestricted networking.

**Validation:** Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public NetworkPolicy(Optional<NetworkEgress> egress, Optional<NetworkIngress> ingress)` | Creates an immutable value. Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative. |
| `public Optional<NetworkEgress> egress()` | Optional egress object; an empty present object remains present. Returns the immutable component without native access. |
| `public Optional<NetworkIngress> ingress()` | Optional ingress object; an empty present object remains present. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static NetworkPolicy defaults()` | Returns a value whose optional fields are all omitted; it does not rewrite omission to permissive values. |

### io.github.izuloom.korda.mxc.config.NetworkRuntimeConfig

```java
public record NetworkRuntimeConfig(Optional<URI> networkProxy)
```

Runtime proxy input, separate from network policy. Native Linux locality, routing and enforcement validation remains authoritative.

**Validation:** Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public NetworkRuntimeConfig(Optional<URI> networkProxy)` | Creates an immutable value. Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative. |
| `public Optional<URI> networkProxy()` | Explicit cooperative proxy URI or omission; serialize its supplied textual spelling. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static NetworkRuntimeConfig defaults()` | Returns a value whose optional fields are all omitted; it does not rewrite omission to permissive values. |

### io.github.izuloom.korda.mxc.config.LifecyclePolicy

```java
public record LifecyclePolicy(Optional<Boolean> destroyOnExit, Optional<Boolean> preservePolicy)
```

One-shot teardown choices; they do not enable generic lifecycle phases on Bubblewrap or LXC.

**Validation:** Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public LifecyclePolicy(Optional<Boolean> destroyOnExit, Optional<Boolean> preservePolicy)` | Creates an immutable value. Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative. |
| `public Optional<Boolean> destroyOnExit()` | Optional one-shot destroyOnExit value. Returns the immutable component without native access. |
| `public Optional<Boolean> preservePolicy()` | Optional one-shot preservePolicy value. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static LifecyclePolicy defaults()` | Returns a value whose optional fields are all omitted; it does not rewrite omission to permissive values. |

### io.github.izuloom.korda.mxc.config.TelemetryOptions

```java
public record TelemetryOptions(Optional<Boolean> enabled)
```

Per-request instrumentation preference, independent of experimental authorization.

**Validation:** Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public TelemetryOptions(Optional<Boolean> enabled)` | Creates an immutable value. Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative. |
| `public Optional<Boolean> enabled()` | Optional request telemetry compatibility preference; not a permission to collect on Linux. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static TelemetryOptions defaults()` | Returns a value whose optional fields are all omitted; it does not rewrite omission to permissive values. |

### io.github.izuloom.korda.mxc.config.LegacyFallback

```java
public record LegacyFallback(Optional<Boolean> allowDaclMutation)
```

Compatibility-only field. It never authorizes reduced isolation or unsandboxed execution.

**Validation:** Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public LegacyFallback(Optional<Boolean> allowDaclMutation)` | Creates an immutable value. Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative. |
| `public Optional<Boolean> allowDaclMutation()` | Legacy compatibility-only value; the pinned parser ignores it for normalized runtime policy. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static LegacyFallback defaults()` | Returns a value whose optional fields are all omitted; it does not rewrite omission to permissive values. |

### io.github.izuloom.korda.mxc.config.UiPolicy

```java
public record UiPolicy(Optional<Boolean> disable, Optional<ClipboardPolicy> clipboard, Optional<Boolean> injection)
```

Complete common UI Schema shape. The pinned Bubblewrap/LXC source accepts and ignores a present ui object; Java deliberately fails invocation with POLICY_VALIDATION before native entry for any present object, including empty/default values.

**Validation:** Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public UiPolicy(Optional<Boolean> disable, Optional<ClipboardPolicy> clipboard, Optional<Boolean> injection)` | Creates an immutable value. Non-null Optional wrappers and immutable-value rules apply; native semantic validation remains authoritative. |
| `public Optional<Boolean> disable()` | Optional UI disable intent; upstream Linux does not enforce this field. Returns the immutable component without native access. |
| `public Optional<ClipboardPolicy> clipboard()` | Optional clipboard intent; upstream Linux does not enforce this field. Returns the immutable component without native access. |
| `public Optional<Boolean> injection()` | Optional input injection intent; upstream Linux does not enforce this field. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static UiPolicy defaults()` | Returns a value whose optional fields are all omitted; it does not rewrite omission to permissive values. |

### io.github.izuloom.korda.mxc.config.FilesystemPolicy

```java
public record FilesystemPolicy(Optional<List<Path>> readonlyPaths, Optional<List<Path>> readwritePaths, Optional<List<Path>> deniedPaths)
```

Complete common filesystem policy; Java preserves input path spelling and does not resolve symlinks or expand access.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public FilesystemPolicy(Optional<List<Path>> readonlyPaths, Optional<List<Path>> readwritePaths, Optional<List<Path>> deniedPaths)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public Optional<List<Path>> readonlyPaths()` | Optional ordered read-only paths. Returns the immutable component without native access. |
| `public Optional<List<Path>> readwritePaths()` | Optional ordered read-write paths. Returns the immutable component without native access. |
| `public Optional<List<Path>> deniedPaths()` | Optional ordered denied paths. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public static FilesystemPolicy defaults()` | Returns all three path lists omitted. |
| `public static FilesystemPolicy.Builder builder()` | Creates a new builder with all path lists omitted. |

### io.github.izuloom.korda.mxc.config.FilesystemPolicy.Builder

```java
public final class Builder
```

Mutable filesystem authoring builder; build snapshots all lists.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public FilesystemPolicy.Builder readonlyPaths(List<Path> paths)` | Sets readonlyPaths without normalization, canonicalization or implicit union. |
| `public FilesystemPolicy.Builder omitReadonlyPaths()` | Resets readonlyPaths to omission. |
| `public FilesystemPolicy.Builder readwritePaths(List<Path> paths)` | Sets readwritePaths without normalization, canonicalization or implicit union. |
| `public FilesystemPolicy.Builder omitReadwritePaths()` | Resets readwritePaths to omission. |
| `public FilesystemPolicy.Builder deniedPaths(List<Path> paths)` | Sets deniedPaths without normalization, canonicalization or implicit union. |
| `public FilesystemPolicy.Builder omitDeniedPaths()` | Resets deniedPaths to omission. |
| `public FilesystemPolicy build()` | Returns an immutable independent filesystem value; subsequent builder edits have no effect. |

### io.github.izuloom.korda.mxc.config.FilesystemPolicyFragment

```java
public record FilesystemPolicyFragment(List<Path> readonlyPaths, List<Path> readwritePaths)
```

A composable discovery result which grants no access by itself.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public FilesystemPolicyFragment(List<Path> readonlyPaths, List<Path> readwritePaths)` | Creates an immutable value. Non-null and immutable-value rules apply. |
| `public List<Path> readonlyPaths()` | Ordered discovered read-only paths. Returns the immutable component without native access. |
| `public List<Path> readwritePaths()` | Ordered discovered read-write paths. Returns the immutable component without native access. |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |

### io.github.izuloom.korda.mxc.config.FilesystemPolicies

```java
public final class FilesystemPolicies
```

Pure Linux policy helpers matching the pinned Rust source.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public static FilesystemPolicyFragment availableTools()` | Reads PATH (then Path), plus the exact pinned SDK-variable registry. Split list variables on colon, omit empty entries, lexically resolve against cwd, preserve first-seen order, deduplicate, keep existing directories, and remove the pinned system-critical directory set. No Windows ACL/PowerShell behavior occurs. This overload explicitly snapshots the current host environment. |
| `public static FilesystemPolicyFragment availableTools(List<EnvironmentEntry> environment)` | Reads PATH (then Path), plus the exact pinned SDK-variable registry. Split list variables on colon, omit empty entries, lexically resolve against cwd, preserve first-seen order, deduplicate, keep existing directories, and remove the pinned system-critical directory set. No Windows ACL/PowerShell behavior occurs. Uses only the supplied entries. |
| `public static FilesystemPolicyFragment userProfile()` | Returns existing HOME/.local/bin and HOME/.local/lib directories as read-only in that order; read-write paths are empty. No home expansion or system-user lookup substitutes for an absent HOME. This overload explicitly snapshots the current host environment. |
| `public static FilesystemPolicyFragment userProfile(List<EnvironmentEntry> environment)` | Returns existing HOME/.local/bin and HOME/.local/lib directories as read-only in that order; read-write paths are empty. No home expansion or system-user lookup substitutes for an absent HOME. Uses only the supplied entries. |
| `public static FilesystemPolicyFragment temporaryFiles()` | Returns existing TMPDIR as one read-write path, or /tmp only when TMPDIR is absent. A set-but-empty or nonexistent TMPDIR gives an empty fragment; it is not replaced by /tmp. This overload explicitly snapshots the current host environment. |
| `public static FilesystemPolicyFragment temporaryFiles(List<EnvironmentEntry> environment)` | Returns existing TMPDIR as one read-write path, or /tmp only when TMPDIR is absent. A set-but-empty or nonexistent TMPDIR gives an empty fragment; it is not replaced by /tmp. Uses only the supplied entries. |

### io.github.izuloom.korda.mxc.config.ContainerRequest

```java
public final class ContainerRequest
```

Immutable stable 1.0.0 Linux request authoring value with complete common fields.

**Validation:** Nonempty commandLine; reject NUL/malformed UTF-16 in command, environment and ABI-bound path/text. Timeout is an integer 0..4294967295 milliseconds; 0 requests no deadline. Do not normalize commandLine into a new shell invocation.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public boolean equals(@Nullable Object other)` | Uses structural value equality; arrays compare by content. Null and another type compare false. |
| `public int hashCode()` | Returns the structural hash corresponding to equals, using array content where applicable. |
| `public String toString()` | Returns a diagnostic type/shape summary without environment values, input/output bytes, JSON contents or raw native messages. |
| `public String commandLine()` | Exact upstream commandLine; Java does not add an extra shell or tokenize/requote it. |
| `public Containment containment()` | Default Process, which resolves to the platform's process containment backend. |
| `public Optional<String> containerId()` | Optional caller-selected container identifier; native validates syntax and backend meaning. |
| `public Optional<Path> workingDirectory()` | Optional exact working directory; no automatic canonicalization. |
| `public Environment environment()` | Default backend environment; replacement and overlay preserve ordered entries. |
| `public Optional<Long> timeoutMillis()` | Omitted uses the backend contract default; 0 means unlimited; maximum 4294967295. |
| `public Optional<FilesystemPolicy> filesystem()` | Optional typed common filesystem policy. |
| `public Optional<NetworkPolicy> network()` | Optional typed directional network policy. |
| `public Optional<NetworkRuntimeConfig> runtimeConfig()` | Optional runtime proxy object, separate from network restrictions. |
| `public Optional<UiPolicy> ui()` | Structurally retained UI intent. Every present object is rejected by Java Linux execution preflight; upstream itself accepts and ignores it. |
| `public Optional<LifecyclePolicy> lifecycle()` | Optional one-shot lifecycle choices. |
| `public Optional<TelemetryOptions> telemetry()` | Optional instrumentation preference. |
| `public Optional<LegacyFallback> fallback()` | Optional legacy compatibility value with no runtime policy effect. |
| `public Optional<URI> schema()` | Optional editor $schema annotation; it cannot alter the accepted version. |
| `public Optional<JsonValue> comment()` | Optional arbitrary JSON annotation, including explicit JsonValue.NullValue. |
| `public String contractVersion()` | Returns the fixed stable exact contract version 1.0.0. |
| `public String toJson()` | Serializes the complete exact 1.0.0 document deterministically with omitted fields absent and ordered environment/list values retained. Enforces the complete 1048576-byte UTF-8 request limit and common depth/string/number budgets; excess throws IllegalArgumentException rather than truncation. It does not load native code. |
| `public static ContainerRequest.Builder builder(String commandLine)` | Creates a builder with Process containment, backend-default environment and every optional field omitted. |
| `public ContainerRequest.Builder toBuilder()` | Returns an independent mutable copy of this request; no native resources are retained. |

### io.github.izuloom.korda.mxc.config.ContainerRequest.Builder

```java
public final class Builder
```

Mutable stable request builder with explicit omission methods.

**Validation:** Non-null and immutable-value rules apply.

**Defaults:** No implicit default.

| Public member | Required behavior |
| --- | --- |
| `public ContainerRequest.Builder commandLine(String commandLine)` | Sets commandLine. Exact upstream commandLine; Java does not add an extra shell or tokenize/requote it. |
| `public ContainerRequest.Builder containment(Containment containment)` | Sets containment. Default Process, which resolves to the platform's process containment backend. |
| `public ContainerRequest.Builder containerId(String containerId)` | Sets containerId. Optional caller-selected container identifier; native validates syntax and backend meaning. |
| `public ContainerRequest.Builder omitContainerId()` | Resets containerId to omission, without changing other fields. |
| `public ContainerRequest.Builder workingDirectory(Path workingDirectory)` | Sets workingDirectory. Optional exact working directory; no automatic canonicalization. |
| `public ContainerRequest.Builder omitWorkingDirectory()` | Resets workingDirectory to omission, without changing other fields. |
| `public ContainerRequest.Builder environment(Environment environment)` | Sets environment. Default backend environment; replacement and overlay preserve ordered entries. |
| `public ContainerRequest.Builder timeoutMillis(long timeoutMillis)` | Sets timeoutMillis. Omitted uses the backend contract default; 0 means unlimited; maximum 4294967295. |
| `public ContainerRequest.Builder omitTimeoutMillis()` | Resets timeoutMillis to omission, without changing other fields. |
| `public ContainerRequest.Builder filesystem(FilesystemPolicy filesystem)` | Sets filesystem. Optional typed common filesystem policy. |
| `public ContainerRequest.Builder omitFilesystem()` | Resets filesystem to omission, without changing other fields. |
| `public ContainerRequest.Builder network(NetworkPolicy network)` | Sets network. Optional typed directional network policy. |
| `public ContainerRequest.Builder omitNetwork()` | Resets network to omission, without changing other fields. |
| `public ContainerRequest.Builder runtimeConfig(NetworkRuntimeConfig runtimeConfig)` | Sets runtimeConfig. Optional runtime proxy object, separate from network restrictions. |
| `public ContainerRequest.Builder omitRuntimeConfig()` | Resets runtimeConfig to omission, without changing other fields. |
| `public ContainerRequest.Builder ui(UiPolicy ui)` | Sets ui. Structurally retained UI intent. Every present object is rejected by Java Linux execution preflight; upstream itself accepts and ignores it. |
| `public ContainerRequest.Builder omitUi()` | Resets ui to omission, without changing other fields. |
| `public ContainerRequest.Builder lifecycle(LifecyclePolicy lifecycle)` | Sets lifecycle. Optional one-shot lifecycle choices. |
| `public ContainerRequest.Builder omitLifecycle()` | Resets lifecycle to omission, without changing other fields. |
| `public ContainerRequest.Builder telemetry(TelemetryOptions telemetry)` | Sets telemetry. Optional instrumentation preference. |
| `public ContainerRequest.Builder omitTelemetry()` | Resets telemetry to omission, without changing other fields. |
| `public ContainerRequest.Builder fallback(LegacyFallback fallback)` | Sets fallback. Optional legacy compatibility value with no runtime policy effect. |
| `public ContainerRequest.Builder omitFallback()` | Resets fallback to omission, without changing other fields. |
| `public ContainerRequest.Builder schema(URI schema)` | Sets schema. Optional editor $schema annotation; it cannot alter the accepted version. |
| `public ContainerRequest.Builder omitSchema()` | Resets schema to omission, without changing other fields. |
| `public ContainerRequest.Builder comment(JsonValue comment)` | Sets comment. Optional arbitrary JSON annotation, including explicit JsonValue.NullValue. |
| `public ContainerRequest.Builder omitComment()` | Resets comment to omission, without changing other fields. |
| `public ContainerRequest.Builder timeout(Duration timeout)` | Sets the native execution timeout after exact range and precision validation; rejects submillisecond fractions rather than rounding. Zero disables the native deadline; use omitTimeoutMillis() to preserve omission. |
| `public ContainerRequest build()` | Validates scalar/structural invariants and returns an independent immutable stable request. It does not claim the host can enforce the policy. |
