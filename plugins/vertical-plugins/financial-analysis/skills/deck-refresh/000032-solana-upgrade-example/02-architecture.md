# 02 — System architecture

## 2.1 A chain-wide transition, not a primitive swap

Solana's cryptographic surface has multiple layers. Ed25519 is used for transaction authorization; program precompiles expose signature verification to programs; elliptic-curve cryptography also appears in validator and consensus designs. A PQ signature added to a transaction format does not automatically replace application-level signature checks or consensus cryptography.

The architecture separates six planes:

| Plane | Question | Required property |
|---|---|---|
| Transaction authorization | Who authorized this message? | Typed, canonical, downgrade-resistant signatures |
| Account policy | Which keys may control this account? | Explicit, durable policy and recovery |
| Program verification | What signatures do programs accept? | Metered native verification and domain separation |
| Consensus | Which votes/messages finalize a block? | PQ safety and eventually PQ liveness |
| Wallet/custody | Can owners securely create, store, rotate, recover keys? | Auditable key lifecycle |
| Operations | Can all clients activate consistently? | Versioned rollout and deterministic behavior |

## 2.2 Reference architecture

The diagram below is a conceptual target, not a statement of the exact implementation selected by Solana core developers.

![Reference architecture for a layered PQ transition](figures/architecture.svg)

A transaction arrives with one or more typed signatures. The validator parses a canonical signer descriptor, checks that the descriptor resolves to the account address expected by the message, and verifies the signature using the selected scheme. The resulting signer privilege is consumed by the runtime in the same way as other signer privileges, subject to the message's account and instruction constraints.

For account recovery, a separate registry or account policy records a PQ authorization path before a cryptographic emergency. That registry must not be treated as an ordinary mutable metadata field: it is a security-critical state machine with explicit registration, replacement, revocation, and recovery rules.

Programs may still need application-level verification for off-chain authorizations, permits, orders, or bridge messages. Those checks must use a supported native verification interface with deterministic compute metering. A program's application signature is not the same thing as a transaction signer.

Consensus requires its own transition. A transaction signature scheme does not make validator voting, quorum certificates, or finality proofs PQ-secure.

## 2.3 Relationship to current Solana work

The Solana Foundation's December 2026 roadmap describes:
- typed transaction signing with ML-DSA-44 as the first native PQ scheme;
- Ed25519-PoKoS, a proof intended to demonstrate ownership of seed-derived Ed25519 keys without revealing the secret;
- a post-quantum signature registry for backup-key registration;
- an additional post-quantum consensus-safety layer;
- Quantumglow, a longer-term hash-based consensus design.

The December 17 update reports a February 2027 target for PQ asset security and consensus safety, and a later target for Quantumglow. This repository treats those as external roadmap facts, not as implementation guarantees.

## 2.4 Architectural invariants

**Invariant A — authority is explicit.** A signer is identified by a scheme identifier and public-key commitment, not inferred from an arbitrary byte length.

**Invariant B — policy is monotonic by default.** Moving to a stronger policy must not accidentally reopen a legacy authorization path. Any emergency rollback requires an explicit, delayed, auditable governance mechanism.

**Invariant C — verification is deterministic.** Given the same transaction bytes, feature set, and state snapshot, every conforming validator reaches the same verification result.

**Invariant D — each plane has independent evidence.** A wallet migration test cannot stand in for a consensus safety proof; a consensus proof cannot stand in for a program precompile audit.

## 2.5 Design choice: hybrid versus migration

A hybrid signature can require both a classical and a PQ signature. This can provide defense in depth during a transition if both signatures are correctly bound and both are mandatory. It also increases transaction size and verification cost, and it retains the operational burden of two key systems.

A migration model instead changes the account's active authorization policy from a classical key to a PQ key. It is simpler after migration, but the transition itself becomes critical. A seed-derived ownership proof may help owners establish control after a classical curve break, but imported keys and program-controlled accounts require separate handling.

Neither model should be described as universally superior. The correct choice depends on the threat window, account type, recovery assumptions, and performance budget.

## 2.6 Non-goals

This architecture does not require every program to understand every PQ algorithm. It requires the runtime and transaction layer to expose a small, versioned set of canonical verification mechanisms, while programs opt into only the schemes they need.
