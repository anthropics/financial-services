# 03 — Typed transaction signers

## 3.1 Why typed signers

A fixed-size signature array assumes one algorithm and one signature encoding. Post-quantum signatures are materially larger than Ed25519 signatures, and future schemes may have different public-key sizes, signature sizes, and context requirements. A typed signer format makes the algorithm choice explicit and creates a controlled path for future scheme additions.

The public Solana SIMD-0759 proposal describes a v2 transaction format with typed signatures and ML-DSA-44 as the first additional scheme. This chapter analyzes design requirements around that direction; it is not a substitute for the canonical SIMD text.

## 3.2 Signer descriptor

A typed signer descriptor should unambiguously commit to:

- scheme identifier;
- scheme version or parameter-set identifier;
- public-key bytes or a commitment to them;
- any derivation bump or address-binding field required by the address scheme;
- signing context and message-domain version.

A descriptor must be canonical. Alternate encodings of the same logical key create malleability, cache inconsistency, and cross-client risk.

## 3.3 Address derivation

For non-Ed25519 signers, an address may be derived from a domain-separated hash over:
`"solana-typed-signer" || chain-domain || scheme || public-key-commitment || derivation-data`.

The exact derivation must be standardized. It must not be guessed from this sketch. If a PDA-based construction is used, it must respect Solana's seed-length and off-curve constraints and be verified identically by all clients.

The address is an identifier, not a secret. The transaction must prove possession of the private key corresponding to the public key committed by that identifier.

## 3.4 Message binding

Every signature must bind to the complete canonical transaction message, including:
- network or genesis-hash domain;
- message version;
- recent blockhash or durable nonce;
- fee payer and account metas;
- compiled instructions and program IDs;
- address-table references where applicable;
- any signer-policy version required by the protocol.

A signature that omits chain identity can be replayed across environments. A signature that omits policy version can be valid under an unintended authorization interpretation.

## 3.5 Algorithm registry

The registry must be allow-listed and feature-gated. Unknown scheme identifiers must fail closed; they must not be interpreted as Ed25519 or treated as opaque signatures that count as valid.

For each scheme, the registry should define:
- canonical public-key and signature lengths;
- parameter-set identifier;
- context-string rules;
- verification algorithm and version;
- maximum number of signatures per transaction;
- compute and memory budget;
- activation feature and deprecation policy;
- test-vector suite and known-answer vectors.

NIST FIPS 204 standardizes ML-DSA. FIPS 205 standardizes SLH-DSA. Their existence does not automatically establish the best Solana parameter set or runtime integration.

## 3.6 Failure behavior

The validator must reject:
- unknown scheme IDs;
- wrong key or signature lengths;
- non-canonical encodings;
- invalid parameter-set IDs;
- mismatched signer address derivations;
- invalid signatures;
- duplicate or conflicting signer descriptors where disallowed;
- a scheme disabled by the active feature set;
- resource-limit violations before expensive verification.

Failure must be deterministic and must not leak secret-dependent timing information through wallet or signer interfaces.

## 3.7 Illustrative processing flow

![Typed signer verification flow](figures/typed-signer-flow.svg)

See [spec/typed-signer-v0.md](spec/typed-signer-v0.md) for an intentionally non-normative serialization sketch.
