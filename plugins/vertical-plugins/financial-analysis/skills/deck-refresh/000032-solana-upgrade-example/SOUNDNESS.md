# Soundness ledger

This file separates claims supported by published sources from design recommendations and unverified assumptions.

| Claim | Status | Evidence / limitation |
|---|---|---|
| Ed25519 is used for Solana transaction signatures | Source-backed | Solana transaction documentation |
| Solana documents native Ed25519, secp256k1, and secp256r1 precompiles | Source-backed | Developer documentation |
| ML-DSA is standardized in NIST FIPS 204 | Source-backed | NIST FIPS 204 |
| SLH-DSA is standardized in NIST FIPS 205 | Source-backed | NIST FIPS 205 |
| Solana has publicly described typed transaction signers with ML-DSA-44 | Source-backed | SIMD-0759 proposal and Foundation update |
| Solana has publicly described Ed25519-PoKoS for seed-derived key ownership proofs | Source-backed | Foundation roadmap post |
| Solana has publicly described a PQ signature registry and consensus work | Source-backed | Foundation roadmap updates |
| The February 2027 target will be met | Unverified future event | Roadmap target only; re-check current status |
| A specific registry design is secure | Not established | Requires formal specification and audit |
| A specific address derivation is safe | Not established | Illustrative only in this repository |
| PQ program verification can meet current compute budgets | Not established | Requires implementation and benchmarks |
| Full PQ consensus preserves Solana throughput | Not established | Requires independent benchmark and protocol analysis |
| This repository is formally verified | False | No formal proof is included |
| This repository is an official Solana or Anthropic proposal | False | Independent research draft |

## Required proof obligations

1. **Signature unforgeability:** state the security game, parameter set, and reduction assumptions.
2. **Address binding:** show that a valid signature cannot be replayed under a different signer identity or chain domain.
3. **No downgrade:** show that active PQ policy cannot be bypassed by legacy authorization.
4. **Migration safety:** model competing updates, forks, stale proofs, and recovery.
5. **Parser agreement:** show canonical parsing across clients and fuzz malformed encodings.
6. **Resource boundedness:** establish deterministic upper bounds for bytes, memory, and verification work.
7. **Consensus safety/liveness:** state the protocol assumptions and prove or model-check the relevant properties.

## Evidence policy

A roadmap announcement is evidence that a team has publicly stated a plan. It is not evidence that the feature is deployed, audited, or secure. A standard is evidence that an algorithm is specified; it is not evidence that a particular integration is correct.
