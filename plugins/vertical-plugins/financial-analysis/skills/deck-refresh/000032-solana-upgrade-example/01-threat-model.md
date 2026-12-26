# 01 — Threat model and security objectives

## 1.1 The question

A sufficiently capable fault-tolerant quantum computer running Shor's algorithm would threaten the discrete-logarithm assumptions behind Ed25519 and BLS12-381. That does not mean every Solana account is instantly compromised today, nor does it mean every component fails in the same way. The relevant engineering question is: **which authority can an attacker forge, at what point in the protocol, and what recovery path remains?**

This chapter defines the adversary before selecting mechanisms.

## 1.2 Assets and authority

The protected assets are not limited to SOL balances. They include:
- authority over system accounts and token accounts;
- mint, freeze, close, delegate, and upgrade authorities;
- program upgrade and governance authorities;
- stake and vote-account control;
- durable nonce and fee-payer authority;
- validator identity, vote, and consensus messages;
- off-chain wallet recovery material and custody workflows;
- historical transaction authenticity and software supply-chain attestations.

A PQ transaction signature protects only the authorization path it actually covers. It does not automatically repair a program that accepts forged application signatures, a compromised wallet, a vulnerable recovery registry, or a consensus protocol with classical assumptions.

## 1.3 Adversary capabilities

We consider four attacker classes.

**A. Classical network attacker.** Can observe, delay, reorder, replay, and selectively drop messages; can submit malformed transactions and exploit parser disagreement.

**B. Harvest-now, decrypt/forge-later attacker.** Can archive public keys, signatures, account histories, and governance data now, then exploit a future cryptanalytic capability. For signatures, the long-term risk is forgery once the relevant public key and quantum capability are available.

**C. Quantum-capable key-recovery attacker.** Can derive a private key from a public elliptic-curve key under a sufficiently capable quantum computer. This attacker may target exposed keys first, but the protocol must not rely on public-key exposure being rare.

**D. Operational attacker.** Can compromise a wallet device, signing service, HSM, validator host, RPC provider, or deployment pipeline. PQ cryptography does not prevent endpoint compromise, coercion, malicious firmware, or social engineering.

## 1.4 Security objectives

The transition should preserve the following properties:

1. **Authorization unforgeability:** an attacker without an authorized secret cannot create a valid spend under the active scheme.
2. **No downgrade:** once an account has committed to a PQ policy, a legacy signature alone cannot authorize a state change.
3. **Migration continuity:** a legitimate owner can move from legacy authorization to PQ authorization without exposing a window in which an attacker can seize the account.
4. **Replay resistance:** registration and migration proofs are bound to chain identity, account identity, policy version, and a freshness mechanism.
5. **Canonical verification:** all validator implementations accept and reject the same byte strings.
6. **Bounded resource use:** malformed or oversized inputs cannot trigger unbounded memory, compute, or allocation.
7. **Recovery integrity:** loss or rotation of a primary key does not silently erase the recovery policy or create an unauthorized recovery path.
8. **Consensus safety:** a classical signature break must not allow an attacker to violate the stated finality guarantees.
9. **Availability:** verification costs and packet sizes must not make the chain practically unusable under ordinary load.

## 1.5 Out of scope

This note does not claim to solve quantum attacks on symmetric cryptography, hash functions, random-number generation, hardware entropy, or every application protocol. Grover's algorithm changes the security margin of generic search; it does not have the same effect as Shor's algorithm on elliptic-curve discrete logarithms. Hash output sizes and parameter choices must be evaluated separately.

It also does not promise that old signatures become trustworthy after a key-recovery breakthrough. A chain can preserve historical records while losing the ability to distinguish a legitimate old signature from a forged one created after the cryptographic break.

## 1.6 Threat-model diagram

![Threat surface across wallets, transactions, programs, and consensus](figures/threat-surface.svg)

## 1.7 Acceptance criteria

A proposal is not ready because a signature verifies in a unit test. It is ready for further review only when:
- the attacker model is explicit;
- each authority path is mapped to a verifier;
- downgrade and replay cases have negative tests;
- mixed-version validator behavior is specified;
- performance limits are measured on reference hardware;
- migration and recovery have been tested with adversarial scheduling.

See [SOUNDNESS.md](SOUNDNESS.md) for the claim-by-claim evidence ledger.
