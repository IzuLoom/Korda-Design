# skills · public declarations

HNS-01 revision 2. Declaration revision 1. Java 25 floor. A host-supplied immutable source and trust policy suffice. No AI or process API is referenced.

This catalog fixes the Java surface. Every fenced declaration is a separate compilation unit. Placeholder method bodies are solely for signature compilation. No SDK, consumer or runtime behavior is delivered here. All public record constructors, accessors, enum constants and interface operations are included in the section’s acceptance mapping. Each handwritten declaration must document its purpose, validation, concurrency, failure and ownership at the declaration site.

## Scope, bytes and trust

All values are immutable snapshots. Reject null elements, blank identity fields, negative lengths/revisions and noncanonical paths on construction. Use lowercase SHA-256 hex, exact opaque origins and immutable versions. Optional compatibility is absent when unspecified. Order files by path and permissions lexically for canonical signing. Names, Unicode, file and package limits follow HNS-01. Expose only safe IDs and digests in diagnostics.

**Consumer checks** SK-T01, SK-T02, SK-T03.

```java
package io.github.izuloom.korda.skills;

public record SkillId(String origin, String name, String version) {}
```

```java
package io.github.izuloom.korda.skills;

import java.util.Set;

public record Scope(String subject, String namespace, Set<String> permissions, long grantRevision) {}
```

```java
package io.github.izuloom.korda.skills;

public record SkillFile(String path, long length, String sha256) {}
```

```java
package io.github.izuloom.korda.skills;

import java.util.List;
import java.util.Optional;
import java.util.Set;

public record Manifest(SkillId id, String digest, List<SkillFile> files, Set<String> requiredPermissions, Optional<String> compatibility, String trustRef) {}
```

```java
package io.github.izuloom.korda.skills;

import java.util.Map;
import java.util.Optional;

public record SkillHeader(SkillId id, String digest, String description, Optional<String> compatibility, Map<String,String> metadata, long revision, boolean active) {}
```

```java
package io.github.izuloom.korda.skills;

public record Verification(SkillId id, String digest, long verifiedBytes, int verifiedFiles) {}
```

```java
package io.github.izuloom.korda.skills;

import java.util.Set;

public record ResolvedSkill(SkillHeader header, Set<String> requiredPermissions, Verification verification) {}
```

An activation is an issuer-bound reference. Reconstructing a record grants no authority. Validate its identity against the live catalog on every read.

```java
package io.github.izuloom.korda.skills;

public record Activation(SkillId id, String digest, long revision, String scopeDigest) {}
```

```java
package io.github.izuloom.korda.skills;

public enum SkillOperation { DISCOVER, INSPECT, VERIFY, RESOLVE, ACTIVATE, DISABLE, READ }
```

Blocking methods run on the catalog executor. Return at most 128 manifests. Open only immutable entries matching the exact manifest and scope. The catalog consumes and closes each returned stream.

```java
package io.github.izuloom.korda.skills;

import java.io.IOException;
import java.io.InputStream;
import java.util.List;

public interface SkillSource {
    List<Manifest> list(Scope scope) throws IOException;
    InputStream open(SkillId id, String digest, String path, Scope scope) throws IOException;
}
```

Authenticate external provenance, validate compatibility, scope, operation and current grant. A missing result or exception denies the operation. Never trust package instructions as authorization.

```java
package io.github.izuloom.korda.skills;

public interface TrustPolicy {
    boolean permits(Manifest manifest, Scope scope, SkillOperation operation);
}
```

## Catalog and failures

Open borrows all arguments. Invalid shape fails synchronously, I/O and policy errors complete stages exceptionally with SkillException. Discovery and inspection disclose headers only. Verify checks all pinned bytes. Resolve requires matching digest. Activate and disable increment one expected revision atomically from zero. Read reauthorizes at delivery and returns a fresh read-only buffer. Concurrent close is idempotent, invalidates activations, interrupts owned reads and rejects further operations. Cancelled observers receive no data.

**Consumer checks** SK-T01, SK-T02, SK-T03, SK-T04, SK-T05.

```java
package io.github.izuloom.korda.skills;

public enum SkillError { CLOSED, CONFLICT, UNSAFE_SOURCE, UNTRUSTED, DENIED, INCOMPATIBLE, MALFORMED, LIMIT, DIGEST_CHANGED, NOT_FOUND, IO }
```

Use the inherited getMessage for the sanitized diagnostic. Never include a source path, script or token.

```java
package io.github.izuloom.korda.skills;

public final class SkillException extends RuntimeException {
    private static final long serialVersionUID = 1L;
    public SkillException(SkillError code, String safeMessage) { throw new UnsupportedOperationException(); }
    public SkillError code() { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.skills;

import java.util.concurrent.Executor;

public final class SkillCatalogs {
    private SkillCatalogs() { throw new UnsupportedOperationException(); }
    public static SkillCatalog open(SkillSource source, TrustPolicy trust, Executor io) { throw new UnsupportedOperationException(); }
}
```

```java
package io.github.izuloom.korda.skills;

import java.nio.ByteBuffer;
import java.util.List;
import java.util.concurrent.CompletionStage;

public interface SkillCatalog extends AutoCloseable {
    CompletionStage<List<SkillHeader>> discover(Scope scope);
    CompletionStage<SkillHeader> inspect(SkillId id, Scope scope);
    CompletionStage<Verification> verify(SkillId id, Scope scope);
    CompletionStage<ResolvedSkill> resolve(SkillId id, String digest, Scope scope);
    CompletionStage<Activation> activate(ResolvedSkill skill, long expectedRevision, Scope scope);
    CompletionStage<Long> disable(SkillId id, long expectedRevision, Scope scope);
    CompletionStage<ByteBuffer> read(Activation activation, String relativePath, Scope scope);
    void close();
}
```
