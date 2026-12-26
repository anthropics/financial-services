# 13 — Open questions and design decisions

This chapter deliberately records unresolved decisions instead of disguising them as settled engineering.

## 13.1 Signature scheme selection

**Question:** Which PQ signature scheme and parameter set should be used for transaction authorization, program-level verification, and consensus?

ML-DSA-44 offers a standardized lattice-based option with substantially larger keys and signatures than Ed25519. SLH-DSA offers a stateless hash-based alternative with different size and performance trade-offs. Falcon has attractive signature-size characteristics but requires careful implementation and standardization-status review. Scheme selection must consider security level, side-channel resistance, implementation maturity, hardware support, and validator cost.

**Required evidence:** independent cryptanalysis review, reference implementation, constant-time audit, cross-client tests, and workload benchmarks.

## 13.2 Address derivation

**Question:** Should non-classical signers be represented by a PDA derived from a scheme and public-key commitment, or by another address abstraction?

The choice affects account identity, program compatibility, address lookup, and recovery. The derivation must be collision-resistant, domain-separated, canonical, and stable across clients.

## 13.3 Seed-derived migration coverage

**Question:** Which wallet derivation standards and paths can be covered by Ed25519-PoKoS, and what is the migration story for imported keys?

**Required evidence:** formal statement of covered derivations, interoperable wallet vectors, and a separate imported-key plan.

## 13.4 Registration policy

**Question:** Is a registry global, account-local, or represented by a system-level mapping? How are policy changes authenticated and made atomic?

The answer must consider account closure, rent, forks, replay, archival history, and recovery.

## 13.5 Program verifier interface

**Question:** Should PQ application verification be implemented as new native precompiles, runtime syscalls, or another primitive?

The interface must preserve deterministic compute charging and avoid unsafe CPI result reuse.

## 13.6 Consensus transition

**Question:** What is the minimum PQ safety layer, and what is required for full PQ liveness?

The published roadmap distinguishes consensus safety work from Quantumglow. The exact protocol semantics, assumptions, and activation details should be reviewed from the canonical proposals before this repository attempts to specify them.

## 13.7 Fees and block limits

**Question:** How should byte limits and compute budgets evolve as PQ adoption grows?

A protocol can be cryptographically sound yet operationally unusable if signature payloads crowd out ordinary transactions or create an attractive denial-of-service vector.

## 13.8 Governance and emergency action

**Question:** Who can disable a compromised scheme, and how can the network avoid making the emergency mechanism a new centralization or censorship point?

This requires explicit authority, transparency, time bounds, and an adversarial review.

## 13.9 Required decision record

For each question, maintain:
- decision owner;
- alternatives considered;
- security consequences;
- performance consequences;
- compatibility consequences;
- evidence required;
- review date;
- dissenting analysis.

No open question should be silently converted into an implementation assumption.
