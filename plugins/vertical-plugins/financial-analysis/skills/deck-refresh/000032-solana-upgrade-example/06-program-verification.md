# 06 — Program-level verification

## 6.1 Transaction authorization is not application authorization

A transaction signer authorizes a Solana message. A program-level signature may authorize an order, permit, bridge attestation, governance action, or off-chain message. The two are different security domains.

Solana's current precompiled signature-verification programs run natively in validators rather than inside the sBPF virtual machine. The documented precompiles include Ed25519, secp256k1, and secp256r1; the documentation also notes that precompiles are not callable via CPI. PQ support therefore requires a deliberate runtime and program-interface design, not an assumption that existing Ed25519 instructions will accept new signature bytes.

## 6.2 Requirements for a PQ verification interface

A future interface should define:
- supported algorithms and parameter sets;
- message and public-key size limits;
- canonical instruction encoding;
- message-domain separation;
- deterministic compute charging;
- maximum batch size;
- error codes;
- whether verification results can be consumed by downstream instructions;
- whether CPI is supported and, if so, how provenance is preserved.

The result must be bound to the exact signature, public key, and message bytes that were verified. A program must not be able to substitute a different message after verification.

## 6.3 Avoiding signature confusion

Every application signature should carry an explicit domain:
`protocol || version || chain-id || program-id || action || nonce || expiry || payload-hash`.

This prevents a signature intended for one program or action from being replayed in another. The exact encoding must be canonical and versioned.

## 6.4 Compute metering

Large PQ signatures can be expensive to parse, copy, hash, and verify. Metering only the cryptographic primitive is insufficient. The runtime should account for:
- input byte length;
- parsing and canonicalization;
- public-key validation;
- hash and transcript work;
- signature verification;
- batch overhead;
- memory allocation and copying.

A malicious program must not be able to make validators perform unbounded work by presenting nested or repeated proof objects.

## 6.5 CPI semantics

If a verification precompile is not callable via CPI, programs may need to place verification instructions in the same transaction and inspect their results. If a future PQ verifier is CPI-callable, it must preserve the identity of the verified message and prevent a caller from forging or reusing a verification result outside its intended scope.

A verification result should be transaction-scoped and instruction-index-bound, not a global boolean.

## 6.6 Program audit checklist

- Does the program distinguish transaction signer privilege from application signature validity?
- Is the signed message domain-separated?
- Is expiry checked against a trusted clock or slot rule?
- Is a nonce consumed exactly once?
- Is the signature bound to the intended account and program?
- Are public-key and signature lengths bounded before parsing?
- Are all verification failures handled fail-closed?
- Can CPI or instruction reordering change the meaning of a verified message?
- Does the program preserve a safe upgrade and recovery path?
