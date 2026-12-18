# Executor review protocol

Read the [registry](../contracts/index.json) from a clean checkout. Pick one
official client scenario for each transport pair, an illegal request and a
replay fault. Trace each through registration, HTTP admission, decoding,
dispatch, delivery and disposal. For each decision find a single contract
owner, observable output, bound and test. Match every signature to the
consumer examples and every pinned link to an actual source path.

The post-PR review must record the sampled revision, concrete disagreements,
resolutions and unverified claims. A review of source and probes cannot grant
Java compatibility or publication approval.
