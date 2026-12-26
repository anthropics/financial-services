# 11 — Validator rollout and network activation

## 11.1 Activation is a protocol event

A post-quantum feature changes which transactions are valid. Every validator must activate the same rules at the same protocol boundary. Local configuration flags, environment-specific defaults, or client-specific interpretations are unacceptable as consensus inputs.

## 11.2 Staged rollout

A conservative sequence is:

1. **Specification freeze:** canonical wire format, error behavior, limits, and test vectors are published.
2. **Reference implementation:** one implementation passes vectors and fuzzing.
3. **Independent implementation:** another client reproduces the same behavior without copying the same parser code.
4. **Public test cluster:** wallets, RPCs, indexers, custodians, and programs test realistic workloads.
5. **Shadow verification:** validators verify PQ data in parallel without changing transaction validity, where operationally safe.
6. **Feature activation:** a protocol-defined activation mechanism changes validity rules.
7. **Monitoring window:** dashboards track rejection rates, CPU, bandwidth, block propagation, and client divergence.
8. **Deprecation:** only after ecosystem readiness and a separate governance process.

The actual schedule must follow the canonical Solana governance and release process. This list is a proposed discipline, not an announced Solana timeline.

## 11.3 Mixed-client requirements

Agave and Firedancer, plus any other conforming validator implementation, must agree on:
- transaction parsing;
- signer-address derivation;
- signature verification;
- compute charging;
- error precedence;
- feature activation;
- block serialization and replay.

Differential tests should run the same corpus through every client and compare outputs byte-for-byte where applicable.

## 11.4 Monitoring

Track:
- proportion of transactions using each scheme;
- PQ verification CPU and memory;
- transaction and block size distributions;
- failed signature and malformed-input rates;
- fee-payer rejection rates;
- RPC parsing failures;
- client disagreement;
- key-registration and migration completion;
- wallet restore and rotation failures.

Telemetry must not expose private keys, sensitive recovery data, or unnecessary user-level identifiers.

## 11.5 Rollback

A rollback after activation is not equivalent to reverting an ordinary application release. If the network has accepted state under new signature semantics, removing those semantics may strand accounts or create divergent histories.

The release plan must distinguish:
- pre-activation rollback;
- feature-gate postponement;
- emergency disablement of a broken optional scheme;
- recovery of accounts whose active scheme is defective;
- consensus emergency coordination.

An emergency disablement must not silently restore a known-broken classical authorization path.
