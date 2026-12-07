# Reviewer verifier kit

Standalone, offline verifier for CAIN-42 evidence bundles. It imports **no CAIN
engine code** and makes **no network calls**.

## What it proves

| Result | Meaning |
|---|---|
| `PASS` | Manifest, file hashes, Merkle root, a pinned-key Ed25519 signature and the OMEGA seal reference all verify. |
| `PARTIAL` | Integrity verified, but a required authenticity or index component is absent (e.g. no detached signature, or a manifest-only bundle). |
| `FAIL` | A required integrity or authenticity check failed. |
| `BLOCKED` | Verification could not run (missing pinned-key file or `cryptography`). |
| `UNSUPPORTED` | The directory is not a bundle format this verifier implements. |

A `PASS` is **integrity and authenticity only**. It is not scientific truth, not
independent review, and not replication. A seal is not a truth oracle.

## What it does not prove

- That the experiment was designed or executed correctly.
- That the result is scientifically true.
- That the signer is independent of the publisher.
- That the pinned key is owned by the entity it claims. The trust bootstrap is a
  documented assumption, not a solved problem.

## Run

```bash
python3 -I verifier/cain_verify.py evidence/ksr92 --keys verifier/pinned_keys.json
python3 -I verifier/cain_verify.py evidence/ksr92 --keys verifier/pinned_keys.json --json
```

Exit codes: `0` PASS, `3` PARTIAL, `1` FAIL, `2` BLOCKED, `4` UNSUPPORTED.

## Bundle format

```
bundle/
  MANIFEST.sha256     # "<64-hex>  <relative/path>" lines
  MERKLE_ROOT.txt     # root over manifest hashes, in manifest order
  INDEX.json          # optional: experiment_id, files[], record_hashes{}
  SIGNATURES.json     # optional: key_id, algorithm, signature_b64
  OMEGA_SEAL.json     # optional: seal_label, verdict, bundle_merkle_root
```

Two Merkle schemes are accepted and the matched scheme is reported:
`hex_concat` (used by the published KSR-83/KSR-92 bundles) and
`binary_domain_sep` (RFC 6962-style, used by this kit's fixtures).

The signature payload is the canonical JSON of:

```json
{"domain":"cain42.evidence.bundle.v1","experiment_id":"...","merkle_root":"...","index_sha256":"..."}
```

A key inside the bundle is **never** trusted. Trust anchors come only from
`--keys`.

## Tamper suite

```bash
python3 verifier/tamper_suite.py
```

18 cases: single-byte mutation, manifest mutation, signature mutation, Merkle
leaf/root mutation, record substitution, deletion, duplication, file
substitution, untrusted key, revoked key, repaired-manifest stale signature,
path traversal, malformed JSON, cross-bundle substitution, bundle-supplied key,
self-consistent forgery with a *pinned test key*, and a clean control. The
suite uses a deterministic **TEST-ONLY** key and never touches real evidence.

## One-command audit

```bash
python3 verifier/verify_all.py --profile fast
python3 verifier/verify_all.py --profile full
```

Writes `verifier/AUDIT_RESULTS.json`. It distinguishes infrastructure execution
from scientific evidence; see `AUDIT_RESULTS.json.interpretation`.

## Operator attestation (2026-12-07)

The operator used the active pinned key `cain42/evidence/2026-12` to sign two
review-time copies. The historical bundles and their OMEGA seals are unchanged;
the signature is a separate envelope over the existing Merkle root.

- Public key: `pmnOnd2Ea1+vWtXpAbzjIYFwU4bWPHWgj92Af4UVsPQ=`
- SHA-256 fingerprint: `a614abfea40591c67723e08d63f03dedfb824865a2ca614c4131cd81664c9256`
- Attested copies: `evidence/ksr83-attested/`, `evidence/ksr92-attested/`
- Payload domain: `cain42.evidence.bundle.v1`

```bash
python3 -I verifier/cain_verify.py evidence/ksr92-attested \
  --keys verifier/pinned_keys.json --require-signature
```

| Copy | Result | Why |
|---|---|---|
| `ksr83-attested` | **PASS** | manifest, hashes, Merkle root, pinned-key signature and ALLOWED seal `OMEGA-000002072` all verify |
| `ksr92-attested` | **PASS** | manifest, hashes, Merkle root, pinned-key signature and ALLOWED seal `OMEGA-000002065` all verify |

The signature proves that the operator held the key and attested this record.
It does **not** make the operator independent. KSR-83's original seal
`OMEGA-000002051` was a packaging denial; it is archived, not erased, and the
current seal `OMEGA-000002072` is an ALLOWED re-verification after the four
presentation files were added to the manifest.

## Current honest state

- Original `evidence/ksr83` and `evidence/ksr92`: `PARTIAL` — no detached
  signature and no `INDEX.json`.
- Signed copies: `ksr83-attested` **PASS** and `ksr92-attested` **PASS**, both
  with ALLOWED seals and a valid pinned-key signature.
- The pins are operator-controlled. `pinned_keys.json` records
  `external_pinning: false`. A public fingerprint is not independent attestation.
