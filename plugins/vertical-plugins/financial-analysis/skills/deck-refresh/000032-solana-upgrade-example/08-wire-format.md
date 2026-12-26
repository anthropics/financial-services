# 08 — Wire format, canonicalization, and compatibility

## 8.1 Canonical bytes are consensus-critical

Every validator must agree on the exact bytes that are parsed, signed, hashed, and verified. In a distributed system, parser ambiguity is a consensus risk. A format that accepts multiple encodings for the same logical message can create signature malleability and cross-client disagreement.

## 8.2 Versioning

A versioned transaction envelope should distinguish legacy messages from typed-signer messages without relying on heuristic parsing. Version selection must be unambiguous and must fail closed for unsupported versions.

A scheme registry should not reuse identifiers. Parameter-set changes should be explicit; changing the meaning of an existing identifier is a consensus-breaking change.

## 8.3 Message boundaries

The signed message must exclude only fields that are intentionally outside the authorization commitment. If signature bytes are excluded to avoid circularity, the message must still bind the signer ordering and the scheme descriptors. Otherwise an attacker may reorder or substitute signer metadata without invalidating the signature.

The canonical message should include:
- format version;
- chain/genesis domain;
- signer count and ordering;
- scheme identifiers and public-key commitments;
- fee payer identity;
- account keys and privileges;
- blockhash or durable nonce;
- compiled instructions;
- lookup-table references and resolved semantics;
- policy version where account authorization depends on state.

## 8.4 Length prefixes and limits

All variable-length fields need canonical length encoding and strict upper bounds. The parser must reject:
- overlong encodings;
- truncated fields;
- trailing bytes where forbidden;
- duplicate fields;
- integer overflow;
- invalid offsets;
- out-of-range instruction references;
- inconsistent signature and signer counts.

Limits must be enforced before allocation and before expensive cryptographic work.

## 8.5 Transaction identifiers and indexing

If the transaction identifier is derived from a signature, introducing multiple signature schemes changes assumptions about size, uniqueness, and indexing. The canonical identifier rule must be documented for RPC providers, explorers, block storage, archival systems, and transaction-status APIs.

A scheme tag or public-key field should not be silently omitted from the identity commitment if doing so creates ambiguity. The format must also state how duplicate signature bytes across schemes are handled.

## 8.6 Compatibility

Legacy transactions should retain their defined interpretation. A new transaction version must not reinterpret old bytes. Feature activation must specify:
- minimum client versions;
- RPC and SDK behavior;
- archival encoding;
- block reconstruction;
- transaction simulation;
- hardware-wallet and custody support;
- deprecation policy.

See [spec/typed-signer-v0.md](spec/typed-signer-v0.md) for a review sketch, not a normative format.
