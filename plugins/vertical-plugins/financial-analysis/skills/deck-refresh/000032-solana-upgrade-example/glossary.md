# Glossary

- **Account policy:** The on-chain rules that define which key or set of keys can authorize an account action.
- **Classical cryptography:** Cryptographic schemes believed secure against known classical computers, including Ed25519.
- **Consensus safety:** The property that conflicting histories cannot both be finalized under stated assumptions.
- **Consensus liveness:** The property that the network can continue making progress under stated assumptions.
- **Domain separation:** Including a context identifier in signed or hashed data so that a proof for one purpose cannot be reused for another.
- **Ed25519-PoKoS:** A proof construction described by Solana's roadmap for proving ownership of supported seed-derived Ed25519 keys without revealing the secret.
- **Hybrid signature:** A policy requiring signatures from more than one cryptographic family.
- **ML-DSA:** Module-Lattice-Based Digital Signature Algorithm, standardized in NIST FIPS 204.
- **PDA:** Program-derived address; an address derived deterministically from seeds and a program ID.
- **Post-quantum cryptography (PQC):** Cryptographic constructions designed to resist attacks by cryptographically relevant quantum computers.
- **Quantumglow:** A hash-based consensus design described in Solana's public post-quantum roadmap.
- **SLH-DSA:** Stateless Hash-Based Digital Signature Algorithm, standardized in NIST FIPS 205.
- **Typed signer:** A signer whose signature scheme is explicitly identified in the transaction format.
- **Downgrade:** A transition or fallback that causes a system to accept a weaker authorization scheme than the active policy requires.
