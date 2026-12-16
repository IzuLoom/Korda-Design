# harness-mcp · public declarations

HBT-01 revision 4, MCP-01 revision 1. Declaration revision 2. The adapter binds a scope-limited catalog to a JDK-only harness handler. Inputs are the public harness-api, mcp-client and mcp-core. The protocol server appears only in separate acceptance. Exclude the ADK and Google SDKs from this artifact.

This catalog fixes the Java surface. Every fenced declaration is a separate compilation unit. Placeholder method bodies are solely for signature compilation. No SDK, consumer or runtime behavior is delivered here. All public record constructors, accessors, enum constants and interface operations are included in the section’s acceptance mapping. Each handwritten declaration must document its purpose, validation, concurrency, failure and ownership at the declaration site.

## Discovery and calls

Public values are deeply immutable snapshots. Null or malformed factory inputs fail synchronously. A host supplies a borrowed peer already bound to the authenticated origin, credential scope and policy epoch. Preserve exact remote keys and opaque directory revisions. The selected key type is the MCP ToolKey, distinct from the harness registry key. Check allowlists before advertising any descriptor. A changed directory, policy or schema invalidates the entire binding. Never substitute a peer. Report asynchronous discovery errors via McpFailure. Reject stale calls before transport.

**Consumer checks** HM-T01, HM-T02, HM-T03, HM-T04, HM-T05, HM-6, HM-R01, HM-R02.

Require a nonblank origin, explicitly granted keys from that origin, nonnegative epoch and current expiry. Empty allowed set yields an empty catalog. No wildcards.

```java
package io.github.izuloom.korda.harness.mcp;

import io.github.izuloom.korda.mcp.ToolKey;
import java.time.Instant;
import java.util.Set;

public record McpSelection(String origin, Set<ToolKey> allowed, long policyEpoch, Instant expiresAt) {}
```

Local names use the HBT-01 length-prefixed hash mapping. Directory revision is copied from McpPeer, compared exactly across all pages and rechecked atomically at dispatch. A reconstructed record cannot grant permission.

```java
package io.github.izuloom.korda.harness.mcp;

import io.github.izuloom.korda.mcp.ToolDef;
import java.time.Instant;

public record McpBinding(ToolDef definition, String schemaDigest, String localName, String scopeDigest, String directoryRevision, long policyEpoch, Instant expiresAt) {}
```

Verify current subject, policy, scope, approval digest and expiry against trusted host records for this exact call. Any failure or result other than true denies dispatch. A remote hint has no effect on this decision.

```java
package io.github.izuloom.korda.harness.mcp;

import java.time.Instant;
import java.util.concurrent.CompletionStage;

public interface McpGrantGate {
    CompletionStage<Boolean> permits(McpBinding binding, String argumentsDigest, String toolCallId,
            io.github.izuloom.korda.harness.RunId runId, String effectKey,
            io.github.izuloom.korda.harness.CallContext caller, Instant deadline);
}
```

Discover follows at most 32 pages, 512 entries and 2 MiB, discarding incomplete results. Handler accepts one strict JSON object as text and returns bounded, validated JSON output and safe model text through a harness ToolResult. It invokes peer.call with the frozen directoryRevision once after intent. Terminate the progress subscription on completion or cancellation. At most one cancellation request. Uncertain outcome remains UNKNOWN pending an independently authorized receipt. Never close the borrowed peer or restart a tool.

```java
package io.github.izuloom.korda.harness.mcp;

import io.github.izuloom.korda.harness.CallContext;
import io.github.izuloom.korda.harness.ToolHandler;
import io.github.izuloom.korda.mcp.client.McpPeer;
import java.util.List;
import java.util.concurrent.CompletionStage;

public final class McpTools {
    private McpTools() { throw new UnsupportedOperationException(); }
    public static CompletionStage<List<McpBinding>> discover(McpPeer peer, McpSelection selection, CallContext caller) { throw new UnsupportedOperationException(); }
    public static io.github.izuloom.korda.harness.RegisteredTool<String,String> registration(
            McpPeer peer, McpBinding binding, McpGrantGate gate,
            io.github.izuloom.korda.harness.ToolDefinition<String,String> definition,
            String policyDigest) { throw new UnsupportedOperationException(); }
    public static ToolHandler<String,String> handler(McpPeer peer, McpBinding binding, McpGrantGate gate) { throw new UnsupportedOperationException(); }
}
```

`registration` creates an ONCE binding with the HBT-01 local preparation algorithm, trusted policy hash and the same guarded handler. It accepts only an issued binding for this peer and its exact mapped key and schemas. The host retains ownership. Pass the full immutable run and per-tool effect identity, trusted scoped caller and minimum deadline to the gate. Only an independently stored matching intent and fresh authority can pass. The raw handler cannot grant an exemption.
