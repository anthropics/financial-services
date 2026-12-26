# Appendix A — Migration state machine

## State definitions

- `LEGACY_ONLY`: only the legacy authorization policy is active.
- `PQ_PENDING`: a candidate PQ key has been registered but is not yet authoritative.
- `PQ_ACTIVE`: PQ authorization is active under a specific policy sequence.
- `ROTATION_PENDING`: a replacement PQ key is awaiting authorization/finalization.
- `RECOVERY_PENDING`: a recovery process has been initiated under a separately defined policy.
- `FROZEN`: no ordinary spend is permitted while a security incident or recovery dispute is resolved.

## Transition table

| From | Event | Required authorization | To |
|---|---|---|---|
| LEGACY_ONLY | Register PQ key | Supported legacy ownership proof or current account policy | PQ_PENDING |
| PQ_PENDING | Finalize registration | Registration proof, freshness, sequence check | PQ_ACTIVE |
| PQ_PENDING | Cancel | Same authority that initiated registration | LEGACY_ONLY |
| PQ_ACTIVE | Rotate key | Current PQ policy | ROTATION_PENDING |
| ROTATION_PENDING | Finalize | Current policy plus candidate confirmation | PQ_ACTIVE |
| PQ_ACTIVE | Start recovery | Explicit recovery policy | RECOVERY_PENDING |
| RECOVERY_PENDING | Complete recovery | Threshold/guardian or other defined recovery proof | PQ_ACTIVE |
| Any | Security incident | Protocol-defined emergency authority | FROZEN |

## Invariants

1. Policy sequence numbers strictly increase on every successful policy change.
2. A stale registration or rotation cannot overwrite a newer sequence.
3. `PQ_ACTIVE` never accepts legacy-only authorization.
4. A candidate key cannot authorize itself merely by being registered.
5. Cancellation is authorized by the active policy, not by an untrusted candidate.
6. Recovery is not an implicit bypass of the normal policy.
7. A fork that does not contain a finalized registration cannot treat that registration as active.

## Model-checking scenarios

- two registrations race in the same slot;
- an attacker submits a candidate key immediately before the owner;
- a rotation is finalized while a stale spend is in flight;
- the client restores an old wallet backup;
- a transaction is replayed on another cluster;
- a fork rolls back a pending but not finalized registration;
- a recovery guardian is unavailable;
- the active PQ scheme is later disabled.

## Unresolved parameters

This appendix does not choose finality depth, delay lengths, guardian thresholds, or emergency governance. Those values require protocol-level review and must not be guessed by an application.
