# 12 — Adversarial testing and verification

## 12.1 Test the protocol, not just the cryptographic library

A library known-answer test confirms that a primitive implementation matches vectors. It does not test transaction parsing, address derivation, domain separation, policy state, fee charging, or consensus agreement.

The test program should be layered.

## 12.2 Test-vector categories

Publish vectors for:
- valid signatures for every enabled scheme and parameter set;
- invalid signatures with one-bit mutations;
- wrong public key and wrong signer address;
- wrong chain domain;
- wrong program or action domain;
- malformed and non-canonical encodings;
- truncated and overlong lengths;
- duplicate signer descriptors;
- unknown and disabled scheme identifiers;
- stale policy sequence;
- expired migration proof;
- replayed registration transaction;
- invalid rotation and recovery attempts;
- maximum-size transaction and block boundary.

Each vector should include input bytes, expected result, expected error class, and the protocol version under which it is valid.

## 12.3 Differential testing

Run the same serialized corpus through all supported validator clients and SDK implementations. Compare:
- parser output;
- signer list;
- derived addresses;
- verification result;
- error class;
- compute charge;
- transaction ID;
- replay result.

Any mismatch is a release blocker until explained and resolved.

## 12.4 Fuzzing

Fuzz:
- transaction envelope parsing;
- variable-length fields;
- signer ordering;
- public-key and signature decoding;
- address derivation;
- migration registry state transitions;
- proof verification input;
- program instruction parsing;
- block replay and archival decoding.

Use coverage-guided fuzzing plus structure-aware generators. Seed corpora should include every published vector and every historical regression.

## 12.5 State-machine testing

Model migration, rotation, revocation, and recovery under adversarial transaction ordering. Explore:
- two competing registrations;
- a rotation racing a spend;
- a stale proof after a policy update;
- a fork that includes one registration but not another;
- a wallet restored from an old backup;
- a custodian with partially migrated signers;
- a validator restart at the activation boundary.

## 12.6 Performance and fault injection

Test invalid signatures, intentionally expensive inputs, memory pressure, packet loss, delayed propagation, partial validator upgrades, and RPC overload. Include high-concurrency conditions rather than relying on serial microbenchmarks.

## 12.7 Reproducibility

Every benchmark and test report should identify:
- source commit;
- compiler and dependency versions;
- hardware and operating system;
- feature set and protocol version;
- exact command;
- raw output;
- expected versus observed results.

No test suite in this repository currently claims production validation. The requirements are a blueprint for building one.
