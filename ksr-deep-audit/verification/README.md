# Verification

- `build_index.py` — rebuilds `SCIENTIFIC_EVIDENCE_INDEX.json` from the vendored
  files, including hashes, manifests, Merkle roots and seal references.
- `verify_chain.py` — one-command check of every hash, manifest, Merkle root,
  preregistration hash and vendor verifier. Output:
  `VERIFICATION_REPORT.json`.

Run `../setup.sh` for the full sequence.
