# 10 — Wallets, hardware, and institutional custody

## 10.1 Cryptography reaches users through key management

A theoretically sound signature scheme can fail operationally if wallets generate weak entropy, mishandle backups, display ambiguous addresses, or silently fall back to legacy signing. Migration UX is part of the security boundary.

## 10.2 Wallet requirements

A wallet that supports PQ accounts should:
- display the active signature scheme and policy version;
- clearly distinguish registered backup keys from active spend keys;
- generate keys using a cryptographically secure random source;
- support secure backup and restoration;
- verify the derived account address before displaying it;
- refuse silent fallback to a weaker scheme;
- show transaction size and fee changes before approval;
- support rotation and revocation;
- warn when a legacy-only account remains unmigrated;
- make chain identity and signer context visible to the signing device.

## 10.3 Hardware-wallet requirements

Hardware wallets need a versioned protocol for:
- PQ key generation or import;
- secure key storage;
- deterministic display of the transaction's intent;
- signing-context verification;
- firmware update and rollback policy;
- backup and recovery;
- independent test vectors;
- failure-safe behavior when the device does not support a requested scheme.

A host computer must not be able to downgrade the request to Ed25519 without an explicit user decision.

## 10.4 Custodians and exchanges

Custodians often control assets through omnibus accounts, internal ledgers, MPC, HSMs, or policy engines. A public-key migration may not map one-to-one to customer balances. The migration plan must preserve customer attribution, withdrawal controls, audit trails, and segregation of duties.

Institutional acceptance criteria should include:
- proof of control over each on-chain authority;
- a mapping from internal account to on-chain account and PQ policy;
- dual-control approval for bulk migration;
- reconciliation before and after activation;
- tested disaster recovery;
- a public incident contact and status process.

## 10.5 Multisig and threshold systems

A multisig policy is not automatically PQ-safe because one signer uses a PQ scheme. The threshold rule must specify whether all signers, a threshold of signers, or a hybrid combination is required. Partial migration must not lower the threshold or create an alternate classical-only path.

MPC protocols may depend on their own assumptions and transcript formats. A PQ signature output does not necessarily make the underlying distributed key-generation protocol PQ-secure.

## 10.6 Recovery UX

Recovery should be rehearsed before a user needs it. A wallet should support a dry-run restore that proves the backup can derive the expected public key without exposing the secret. Recovery material should be protected against both theft and accidental loss.

The user interface should avoid the phrase “quantum-proof” as an absolute guarantee. Prefer precise language such as “this account currently requires ML-DSA-44 authorization under policy version N.”
