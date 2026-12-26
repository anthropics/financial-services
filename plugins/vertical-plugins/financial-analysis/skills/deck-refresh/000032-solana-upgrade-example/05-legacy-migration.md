# 05 — Legacy-key migration and continuity

## 5.1 Migration is the highest-risk interval

A cryptographic transition can fail even when the new signature scheme is sound. The dangerous interval is the period when an account still relies on a classical key but is expected to acquire a PQ authorization path.

The migration design must answer: who can initiate the transition, what evidence is accepted, when the new policy becomes authoritative, and whether an attacker can race a legitimate owner.

## 5.2 Account classes

At minimum, migration must distinguish:

| Account class | Likely ownership evidence | Unresolved concern |
|---|---|---|
| Seed-derived wallet | Seed-based proof such as a supported PoKoS construction | Derivation-path coverage and wallet interoperability |
| Imported private key | Existing secret-key possession before a break | No seed-derived proof after the key is lost or compromised |
| Hardware wallet | Device-backed signing plus recovery procedure | Firmware, backup, and device lifecycle |
| Multisig vault | Threshold authorization under existing policy | Partial signer migration and threshold continuity |
| Program-derived authority | Program-specific state transition | PDA has no private key; program logic controls authority |
| Exchange/custodian | Internal ledger and custody policy | Omnibus ownership and customer-level reconciliation |
| Upgrade authority | Governance or multisig process | Program upgrade and governance compromise |

## 5.3 Atomicity and race resistance

A migration operation must be atomic with respect to account authorization. It must not:
- accept a new PQ key but leave a legacy-only fallback active unintentionally;
- allow two competing registrations to overwrite each other;
- accept an old proof after a newer policy sequence has finalized;
- permit a transaction signed under an obsolete policy to execute after policy activation;
- strand an account between two incompatible policy versions.

A monotonically increasing policy sequence is a simple defense against stale updates. The account state must record the active sequence and every authorization operation must bind to it.

## 5.4 Legacy fallback

A fallback is not harmless. If the account remains spendable by Ed25519 after PQ registration, the quantum attacker still has an authorization path. If fallback is removed immediately, a wallet that failed to retain its PQ secret may lose access.

The protocol must make the trade-off explicit:
- dual authorization during a bounded transition window;
- immediate PQ-only activation;
- delayed enforcement with a published deadline;
- guardian or multisig recovery;
- account-specific exceptions for contracts that cannot migrate automatically.

No option is universally safe. The correct policy depends on whether the account owner can prove possession of a PQ secret and whether contracts can preserve their invariants.

## 5.5 Migration state machine

![Legacy-to-PQ migration state machine](figures/migration-state.svg)

The state machine in [appendices/a-migration-state-machine.md](appendices/a-migration-state-machine.md) is a starting point for formal modeling. It intentionally leaves exact timing and authority rules open.

## 5.6 Contracts and timelocks

Programs that rely on pre-signed transactions, escape hatches, timelocks, payment channels, or unilateral exits need a *coverage condition*: every safety-critical action that can be taken under the old authorization path must remain possible under the new path, without giving another party new spending authority.

A program must not assume that a wallet's normal transaction path is the only path by which its assets can move. Delayed claims, liquidation, governance, and emergency exits must be reviewed independently.
