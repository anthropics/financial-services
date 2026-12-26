# 14 — Deployment plan and acceptance gates

## 14.1 Purpose

The objective is a controlled transition in which users can adopt PQ authorization, programs can verify PQ application messages where needed, and consensus can preserve its stated safety and liveness properties.

This chapter proposes engineering gates. It does not announce a Solana release schedule.

## 14.2 Phase 0 — Specification and threat review

Deliverables:
- threat model;
- canonical transaction and signer specification;
- account registration state machine;
- migration rules by account class;
- program verification API;
- consensus dependency map;
- soundness ledger.

Exit gate: independent reviewers agree that all authority paths and downgrade cases are represented.

## 14.3 Phase 1 — Reference implementation

Deliverables:
- canonical parser and serializer;
- typed signer verification;
- address derivation;
- migration state-machine model;
- reference test vectors;
- fuzz harnesses;
- reproducible microbenchmarks.

Exit gate: all vectors pass, no unresolved parser disagreement, and performance budgets are documented.

## 14.4 Phase 2 — Independent clients and test cluster

Deliverables:
- second implementation;
- differential testing;
- wallet and custody integrations;
- RPC, explorer, and indexer support;
- program-level verifier prototype;
- high-load and adversarial network testing.

Exit gate: independent clients agree on every corpus item and remain within resource limits under stress.

## 14.5 Phase 3 — Controlled activation

Deliverables:
- feature activation procedure;
- validator release matrix;
- monitoring dashboards;
- incident playbook;
- migration support and user communication;
- recovery drills.

Exit gate: activation is deterministic, all supported clients meet minimum versions, and emergency procedures are rehearsed.

## 14.6 Phase 4 — Legacy deprecation

Legacy authorization should not be disabled merely because a calendar date has arrived. Deprecation requires:
- measured migration coverage;
- explicit treatment of dormant and lost-key accounts;
- contract and multisig review;
- institutional custody readiness;
- public notice and recovery window;
- a separately reviewed protocol change.

## 14.7 Acceptance checklist

- [ ] Every transaction signer has a canonical scheme and key binding.
- [ ] Unknown schemes fail closed.
- [ ] PQ policy cannot silently downgrade.
- [ ] Registration and rotation are replay-resistant.
- [ ] Imported-key and program-controlled accounts have documented paths.
- [ ] Program-level signatures are domain-separated.
- [ ] Verification is deterministically metered.
- [ ] Consensus safety and liveness assumptions are explicit.
- [ ] All validator clients pass differential tests.
- [ ] Wallet backup and recovery have been rehearsed.
- [ ] Raw benchmark data and test vectors are published.
- [ ] Soundness claims are independently reviewed.

## 14.8 Final position

The practical measure of a successful post-quantum transition is not the presence of a new algorithm in a codebase. It is whether every relevant authority path has a secure, usable, testable migration; whether validators agree on the rules; and whether the network can preserve both safety and availability under the new resource profile.
