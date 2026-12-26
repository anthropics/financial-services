# References

Research cut-off: **26 December 2026**. Links and roadmap status should be rechecked before implementation.

## Solana primary sources

1. Solana Foundation, [Solana Is Going Post-Quantum: Lands on Mainnet by March 2027](https://solana.com/news/solana-is-going-post-quantum) (3 December 2026). Describes Ed25519-PoKoS, asset security work, and the consensus roadmap.
2. Solana Foundation, [Solana Accelerates Post-Quantum to February, Including Consensus](https://solana.com/news/solana-accelerates-post-quantum-roadmap-to-february-including-consensus) (17 December 2026). Updated public targets and distinction between consensus safety and Quantumglow.
3. Solana Foundation, [SIMD-0759: Typed Transaction Signers](https://github.com/solana-foundation/solana-improvement-documents/blob/main/proposals/0759-typed-transaction-signers.md). Typed transaction format proposal; consult the canonical revision for normative details.
4. Solana Foundation, [Post-Quantum Transaction Signing](https://solana.com/upgrades/post-quantum-transaction-signing). Transaction v2 and typed signer overview.
5. Solana Developers, [Precompiled Programs](https://solana.com/developers/docs/core/programs/precompiles). Existing native signature verification precompiles and CPI limitations.
6. Solana Developers, [Transaction Structure](https://solana.com/developers/docs/core/transactions/transaction-structure). Transaction message and signature structure.

## Standards

7. NIST, [FIPS 204 — Module-Lattice-Based Digital Signature Standard (ML-DSA)](https://nvlpubs.nist.gov/nistpubs/fips/NIST.FIPS.204.pdf) (13 August 2024).
8. NIST, [FIPS 205 — Stateless Hash-Based Digital Signature Standard (SLH-DSA)](https://csrc.nist.gov/pubs/fips/205/final) (13 August 2024).
9. NIST, [IR 8547 — Transition to Post-Quantum Cryptography Standards](https://doi.org/10.6028/NIST.IR.8547) (October 2026). Transition planning and algorithm status.

## Reference design style

10. Anthropic, [crypto-notes: 000011 — Notes on a design for a Bitcoin cryptography upgrade](https://github.com/anthropics/crypto-notes/tree/main/notes/000011-bitcoin-upgrade). Used as an editorial and structural reference only. This repository is independent and is not authored or endorsed by Anthropic.

## Reading cautions

- A SIMD proposal can change. Always pin the exact revision used for implementation.
- A Solana Foundation roadmap post reports targets at publication time; it does not guarantee delivery.
- NIST standardization does not replace implementation review, side-channel analysis, or protocol-specific security proofs.
