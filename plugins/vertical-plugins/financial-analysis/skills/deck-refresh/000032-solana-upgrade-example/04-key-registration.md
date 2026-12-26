# 04 — Post-quantum key registration

## 4.1 Registration is a security protocol

A backup key is useful only if it was registered by the rightful owner, remains bound to the correct account, and cannot be replaced by an attacker during a race. The registry must be treated as a security-critical authorization system, not a convenience directory.

A registration record should contain at least:
- account or authority identifier;
- PQ scheme and parameter-set identifier;
- PQ public key or canonical commitment;
- policy version and monotonic sequence number;
- activation and recovery semantics;
- chain-domain binding;
- registration provenance and proof type;
- optional threshold or guardian policy.

The exact on-chain storage representation is an implementation decision. The security properties are not optional.

## 4.2 Registration state machine

A minimal state machine is:

`UNREGISTERED → PENDING → ACTIVE → ROTATING → ACTIVE`

A record may also enter `RECOVERY_PENDING` or `REVOKED`, but those states must have explicit authorization rules. A transition must be atomic with respect to the account policy it changes.

Registration must not be considered active merely because a transaction was submitted. It becomes active only at the protocol-defined commitment point, with finality semantics clearly stated.

## 4.3 Proof of legacy ownership

The Foundation has described Ed25519-PoKoS as a zero-knowledge proof of ownership of seed-derived Ed25519 keys that reveals neither the key nor its secret and can be used after a curve break. This is a valuable migration path for supported seed-derived keys. It should not be generalized to imported keys, arbitrary program authorities, or every wallet derivation scheme without evidence.

A production specification must define:
- which derivation paths are covered;
- how the proof binds to a specific Solana account;
- how chain and account domains are encoded;
- how duplicate registration is prevented;
- how proof malleability is handled;
- what happens when the original seed phrase is lost;
- how custodians prove authority over pooled or omnibus accounts.

## 4.4 Replacement and rotation

Rotation must require authorization under the currently active policy, not merely a signature from the proposed replacement key. Otherwise an attacker who can submit a candidate key may seize the recovery path.

A robust rotation protocol should include:
1. a monotonic policy sequence;
2. explicit old-policy authorization;
3. optional time delay for high-value authorities;
4. notification or monitoring hooks;
5. cancellation only by the currently authorized policy;
6. a finalization step that invalidates stale proposals.

Emergency recovery is a separate operation. It should not be hidden inside ordinary key rotation.

## 4.5 Registry denial-of-service

Large public keys and proof objects can create storage and compute pressure. The registry needs:
- strict size caps;
- bounded proof verification;
- rent and storage economics;
- duplicate commitment detection;
- rate limiting or fees for repeated failed registration;
- bounded history or a verifiable accumulator for old policies.

## 4.6 Open issue: universal recovery

No single registration mechanism safely covers every account type. A seed-derived user key, imported hardware key, multisig vault, exchange omnibus wallet, program-derived authority, and upgrade authority have different ownership semantics. The protocol should expose common primitives but preserve account-specific migration rules.
