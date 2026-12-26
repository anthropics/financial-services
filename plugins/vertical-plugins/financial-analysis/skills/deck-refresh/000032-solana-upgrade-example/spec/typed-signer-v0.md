# Typed signer v0 — non-normative wire-format sketch

> **Status: illustrative only.** This is not a SIMD, not a compatible implementation of SIMD-0759, and not suitable for signing real transactions. Consult the canonical Solana proposal for the actual format.

## Goals

- explicit scheme identification;
- canonical signer ordering;
- unambiguous public-key binding;
- strict length bounds;
- domain-separated signing;
- forward-compatible versioning.

## Conceptual envelope

```text
TransactionV2
├── version: u8
├── message_length: canonical-varint
├── message: bytes
└── typed_signatures:
    ├── signer_count: canonical-varint
    └── signer[0..n]:
        ├── scheme_id: u8
        ├── parameter_set: u8
        ├── key_commitment: [u8; 32]
        ├── public_key_length: canonical-varint
        ├── public_key: bytes
        ├── signature_length: canonical-varint
        └── signature: bytes
```

## Verification pseudocode

```text
verify_transaction(tx, feature_set):
    parsed = parse_canonical(tx)
    require parsed.version is enabled
    require parsed.signer_count == message.required_signer_count

    for signer in parsed.signers:
        scheme = registry.lookup(signer.scheme_id, signer.parameter_set)
        require scheme exists and is enabled
        require lengths_within_limits(signer, scheme)
        require hash(signer.public_key) == signer.key_commitment
        require derive_signer_address(signer) == expected_message_address
        require scheme.verify(
            public_key = signer.public_key,
            message = canonical_signing_message(parsed, signer),
            signature = signer.signature,
            context = chain_and_protocol_context(parsed)
        )

    charge_deterministic_resources(parsed)
    return authorized_signer_set(parsed)
```

This pseudocode omits transaction fee validation, blockhash checks, account loading, runtime semantics, and exact Solana serialization rules. It is not a complete validator algorithm.

## Normative questions

1. Is the public key carried inline or only its commitment?
2. Which fields are included in the signed message?
3. How is signer ordering committed without circularly signing signature bytes?
4. How are transaction IDs computed?
5. What is the exact canonical integer encoding?
6. Which scheme and parameter-set IDs are reserved?
7. How do address lookup tables interact with signer descriptors?
8. What are the exact per-transaction and per-block limits?

## Required negative tests

- unknown scheme;
- unknown parameter set;
- non-canonical varint;
- key commitment mismatch;
- address derivation mismatch;
- wrong chain context;
- wrong message length;
- trailing bytes;
- signature substitution;
- disabled feature;
- resource budget exceeded.
