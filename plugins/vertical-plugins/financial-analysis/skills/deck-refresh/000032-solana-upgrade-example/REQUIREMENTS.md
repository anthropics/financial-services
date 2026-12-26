# Requirements and reproducibility

This repository is a design document set. It currently contains no production signer, validator patch, benchmark executable, or cryptographic test-vector generator.

## Documentation checks

Recommended local checks:

```sh
# Check relative Markdown links (install markdown-link-check first)
markdown-link-check README.md

# Search for unresolved normative language
grep -RInE 'TODO|TBD|MUST NOT|MUST' --include='*.md' .
```

## Future implementation requirements

A future implementation repository should pin:
- Rust toolchain and target triples;
- cryptographic library versions and feature flags;
- validator client commit hashes;
- test-vector generator commit;
- benchmark hardware profile;
- protocol feature-set identifiers.

## Reproducible benchmark record

Every reported benchmark should include:

```text
commit:
client:
compiler:
target_cpu:
operating_system:
scheme:
parameter_set:
message_bytes:
public_key_bytes:
signature_bytes:
concurrency:
iterations:
warmup:
median_ns:
p95_ns:
p99_ns:
peak_memory:
compute_units:
command:
raw_output_sha256:
```

## Security note

Do not use the illustrative wire format or any pseudocode in this repository to protect real funds. Production use requires a normative specification, audited implementations, independent cryptographic review, and protocol activation through Solana's established process.
