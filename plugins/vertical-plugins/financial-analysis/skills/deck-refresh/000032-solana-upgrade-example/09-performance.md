# 09 — Fees, packet size, and throughput

## 9.1 Signature size changes the network economics

An Ed25519 signature is 64 bytes. ML-DSA-44 has a 1,312-byte public key and a 2,420-byte signature in the FIPS 204 parameter set. A typed-signer envelope may also carry a scheme byte, derivation data, and framing. One PQ signer can therefore consume a substantial portion of a transaction's byte budget.

This is not merely a wallet concern. It affects packet propagation, block packing, fee markets, memory pressure, RPC limits, archival storage, and denial-of-service economics.

## 9.2 Cost model

A benchmark must report at least:

| Metric | Why it matters |
|---|---|
| Serialized bytes per signer | Packet and block capacity |
| Parse time | CPU cost before verification |
| Verify time | Validator hot path |
| Peak memory | Adversarial transaction pressure |
| Compute units charged | Fee fairness and metering |
| Bytes propagated per second | Network bandwidth |
| Sign latency | Wallet usability |
| Batch scaling | Multi-signer and multisig behavior |
| Failure-path cost | Invalid-signature DoS resistance |

Do not extrapolate from a single signature microbenchmark to block-level throughput.

## 9.3 Admission control

A validator should reject impossible or over-budget transactions before allocating large buffers or running expensive cryptography. The protocol should define deterministic maximums for:
- transaction bytes;
- number of typed signers;
- total public-key bytes;
- total signature bytes;
- verification operations;
- per-transaction and per-block verification budget.

The limits must be identical across validator clients.

## 9.4 Fee alignment

If PQ verification consumes more CPU or bandwidth than legacy verification, fees should reflect the marginal resource cost. Underpricing PQ verification invites spam; overpricing it can make the security upgrade inaccessible.

Fee design should distinguish:
- bytes consumed;
- compute consumed;
- state written for key registration;
- one-time migration cost;
- recurring transaction cost.

The system should not assume that the largest signature always has the largest compute cost, or vice versa.

## 9.5 Benchmark plan

Run benchmarks on reference validator hardware and at least two independent implementations. Include valid and invalid signatures, cold and warm caches, concurrent verification, maximum-size messages, and mixed legacy/PQ blocks.

Report median, p95, p99, and worst-case bounded cost. Publish raw data and exact software revisions. Performance claims without reproducible workloads are not evidence.

## 9.6 Design trade-offs

Potential optimizations include batching, precomputation, more efficient hashing, and carefully designed signature aggregation. Each optimization changes the security or implementation surface. Aggregation must not be assumed available for every signature family, and a proof-compression layer introduces its own assumptions and verification cost.

The first release should prefer simple, independently verifiable semantics over clever compression that has not been audited.
