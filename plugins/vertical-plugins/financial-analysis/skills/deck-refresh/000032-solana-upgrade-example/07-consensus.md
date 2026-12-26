# 07 — Consensus, finality, and validator identity

## 7.1 Asset security is not consensus security

A wallet may use PQ signatures while the consensus layer still relies on classical cryptography. Conversely, a PQ finality safeguard may prevent a finalized block from being reverted while the network's ability to keep producing blocks still depends on a classical primitive.

The Foundation's December 2026 roadmap distinguishes an additional PQ consensus-safety layer from Quantumglow, a longer-term hash-based consensus design intended to address consensus cryptography more comprehensively. This distinction matters: *safety* and *liveness* are separate properties.

## 7.2 Safety and liveness

- **Safety:** two conflicting histories cannot both be finalized under the protocol's assumptions.
- **Liveness:** the network can continue to make progress and finalize new blocks under the stated synchrony and participation assumptions.

A signature replacement that preserves safety but makes messages too large or verification too slow may damage liveness. A design that preserves throughput but permits forged quorum messages may damage safety.

## 7.3 Consensus migration questions

A consensus PQ design must specify:
- which messages are signed;
- whether signatures are individual, aggregated, or proof-compressed;
- how validator identity maps to PQ keys;
- how keys rotate and recover;
- how stake-weighted quorum rules interact with signature verification;
- how old and new validator software interoperate;
- how equivocation evidence is represented;
- what happens when a validator misses the activation boundary;
- whether historical certificates remain verifiable.

## 7.4 Hash-based signatures

Hash-based signatures are attractive because their security rests primarily on hash-function assumptions rather than elliptic-curve discrete logarithms. Stateless schemes avoid the catastrophic state-reuse failure associated with some stateful constructions, but can have large signatures and meaningful verification costs.

FIPS 205 standardizes SLH-DSA, a stateless hash-based signature standard based on SPHINCS+. The standard is a candidate building block, not a drop-in consensus protocol. The protocol must still specify aggregation, quorum representation, message domains, and resource limits.

## 7.5 Validator-set transition

A safe rollout should make the active verification policy a deterministic function of finalized protocol state. Validators must not locally choose a preferred algorithm based on configuration once the feature is activated.

During a mixed-version period:
- old clients must not produce blocks that new clients interpret differently;
- new clients must not accept signatures that old clients reject if doing so changes consensus validity;
- activation must be gated by a defined stake or feature mechanism;
- rollback must be impossible after a state transition that would create divergent histories, unless a formally specified recovery procedure exists.

## 7.6 Required evidence

Before activation, publish:
- a consensus state-machine specification;
- safety and liveness assumptions;
- model-checking or formal verification artifacts;
- adversarial network simulations;
- throughput and bandwidth benchmarks;
- differential tests across independent validator clients;
- an incident and recovery plan.

No wallet-level benchmark can substitute for this evidence.
