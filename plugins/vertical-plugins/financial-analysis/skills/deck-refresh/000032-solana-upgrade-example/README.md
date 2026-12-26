# A Post-Quantum Transition Architecture for Solana

**Research note · 26 December 2026 · Draft 0.1**

This repository studies how Solana can move from elliptic-curve authorization toward post-quantum (PQ) authorization without creating a discontinuity in asset ownership, transaction processing, or consensus safety.

The work is deliberately framed as a *transition architecture*, not a claim that one signature primitive makes an entire distributed system quantum-safe. It treats account authorization, transaction transport, program-level verification, validator consensus, wallet recovery, and operational rollout as separate but coupled engineering problems.

## Development Wallet

A dedicated development wallet is maintained for testing, deployment experiments, and validation of the proposed post-quantum cryptographic infrastructure.

**Development Wallet Address:**
`ANTkHAbQ1tUH8ZFqbeSXvEssfa5d992Pv7GNiFXoMHRN`

> **Network Disclaimer:** This wallet is currently active on **Solana Devnet only**. It is intended exclusively for development, research, and testing purposes. It has no production authority, does not secure Mainnet assets, and must not be interpreted as evidence of a Mainnet deployment. All associated transactions and activities are strictly limited to the Devnet environment.

## Executive summary

Solana's public roadmap already describes a substantial post-quantum effort. As of this note's research cut-off, the Foundation has described native post-quantum transaction signing, an Ed25519-PoKoS ownership proof for seed-derived keys, a post-quantum signature registry, a consensus-safety layer, and the longer-term Quantumglow design. The December 17 update reports a February 2027 target for post-quantum asset security and consensus safety, with Quantumglow following later. These are roadmap statements, not guarantees of delivery.

This repository therefore does **not** propose replacing that work. It provides an independent review framework and a set of complementary design requirements:

1. Model the complete cryptographic trust boundary, including fee payers, account owners, program signers, consensus messages, and recovery.
2. Define explicit typed-signer semantics and domain separation.
3. Treat legacy-key migration as a state transition with replay, race, and recovery protections.
4. Require resource accounting for large PQ signatures and verification.
5. Specify program-level verification without confusing application signatures with transaction authorization.
6. Make validator rollout safe across heterogeneous clients and mixed-version clusters.
7. Turn claims into testable properties, vectors, benchmarks, and a public soundness ledger.

## Reading order

| Chapter | Subject |
|---|---|
| [01 — Threat model](01-threat-model.md) | What a quantum attacker can and cannot do |
| [02 — System architecture](02-architecture.md) | The complete cryptographic surface |
| [03 — Typed transaction signers](03-typed-signers.md) | Scheme agility and signer identity |
| [04 — Key registration](04-key-registration.md) | Durable PQ recovery authorization |
| [05 — Legacy-key migration](05-legacy-migration.md) | Safe transition from Ed25519 |
| [06 — Program verification](06-program-verification.md) | On-chain verification and CPI boundaries |
| [07 — Consensus and finality](07-consensus.md) | Validator signatures and finality safety |
| [08 — Wire format](08-wire-format.md) | Serialization, domains, and compatibility |
| [09 — Fees and throughput](09-performance.md) | Packet size, compute, and denial-of-service |
| [10 — Wallet and custody](10-wallets-custody.md) | Human recovery and operational key custody |
| [11 — Validator rollout](11-validator-rollout.md) | Activation and mixed-client operation |
| [12 — Adversarial testing](12-testing.md) | Vectors, fuzzing, differential testing |
| [13 — Open questions](13-open-questions.md) | Decisions that need review |
| [14 — Deployment plan](14-deployment.md) | Staged path to production |

Supporting material: [requirements](REQUIREMENTS.md), [soundness ledger](SOUNDNESS.md), [references](references.md), [glossary](glossary.md), [wire-format sketch](spec/typed-signer-v0.md), and [appendix A: migration state machine](appendices/a-migration-state-machine.md).

## Scope and status

This is a research proposal and review scaffold. It contains no production cryptographic implementation, no audited validator patch, no accepted SIMD, and no claim of formal verification. The wire-format sketch is illustrative and must not be used to sign real transactions.

The project uses NIST-standardized ML-DSA (FIPS 204) and SLH-DSA (FIPS 205) as reference families when discussing PQ signatures. The choice of a particular parameter set for each Solana role requires measured engineering and cryptographic review. A scheme is not suitable merely because it is standardized.

## Design principles

- **No silent downgrade.** A PQ-authorized account must not silently fall back to a legacy scheme.
- **No ambiguous signer identity.** A signer address must commit unambiguously to the scheme and public key.
- **No migration by assumption.** Legacy ownership, seed derivation, imported keys, multisig, and program-controlled assets need distinct paths.
- **Bound verification work.** Every byte and every cryptographic operation must have deterministic resource accounting.
- **Consensus before convenience.** Validator clients must agree on canonical parsing and verification outcomes.
- **Recoverability is part of security.** A key that cannot be safely restored is not a robust migration path.
- **Claims must be falsifiable.** Every security statement is paired with assumptions, tests, and an owner for unresolved work.

## Repository map

```text
.
├── README.md
├── 01-...md … 14-...md
├── REQUIREMENTS.md
├── SOUNDNESS.md
├── references.md
├── glossary.md
├── figures/
├── spec/
└── appendices/
```

## Citation convention

Links in this repository distinguish:
- **Primary protocol material:** Solana Foundation posts, Solana Improvement Documents, and developer documentation.
- **Standards:** NIST publications.
- **Research:** papers and implementation notes that require independent review.

Roadmap dates are reported as published targets and must be rechecked before implementation decisions.
