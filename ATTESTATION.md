# Detached operator attestation (review-time)

**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

This package now carries a **real Ed25519 signature** over each record bundle,
made with the operator-held key `cain42/evidence/2026-12`. It closes the
detached-signature gap. It does **not** make the signer independent.

## What was signed

| Record | Envelope | Signature result | Seal |
|---|---|---|---|
| KSR-92 | `evidence/ksr92-attested/` | **PASS** | `OMEGA-000002065` ALLOWED |
| KSR-83 | `evidence/ksr83-attested/` | **PASS** | `OMEGA-000002072` ALLOWED |

KSR-83 was originally denied at the `verifier` stage because four presentation
files were outside the manifest. On 2026-12-07 those files were added to the
manifest, the bundle verifies 22/22, and it was re-sealed as
`OMEGA-000002072`. The prior `OMEGA-000002051` **DENIED** receipt is preserved
in `evidence/ksr83-history/OMEGA-000002051-DENIED.json`; it is not erased.

## What is in the envelope

The attested directories are copies of the published record with two added
files:

- `INDEX.json` — experiment id, the manifest file list, every record hash, the
  Merkle root and the manifest SHA-256.
- `SIGNATURES.json` — key id, algorithm, signed payload and signature.

The historical `evidence/ksr83/` and `evidence/ksr92/` directories, their
`MANIFEST.sha256`, `MERKLE_ROOT.txt` and the seal Merkle roots are unchanged.
The signature is over the canonical payload:

```json
{
  "domain": "cain42.evidence.bundle.v1",
  "experiment_id": "KSR83|KSR92",
  "merkle_root": "<bundle Merkle root>",
  "index_sha256": "<sha256 of INDEX.json>"
}
```

## Verify it yourself

No CAIN engine import, no network:

```bash
python3 -I verifier/cain_verify.py evidence/ksr92-attested \
  --keys verifier/pinned_keys.json --require-signature --require-seal
python3 -I verifier/cain_verify.py evidence/ksr83-attested \
  --keys verifier/pinned_keys.json --require-signature --require-seal
```

Expected:

- KSR-92: `PASS` (exit 0).
- KSR-83: `PASS` (exit 0), with `omega_seal_authorizing: verdict=ALLOWED`.

The signed payload and the public key pin are in `INDEX.json` and
`verifier/pinned_keys.json`. The private key is not in this package.

## What this proves — and what it does not

**Proves:** the holder of the pinned operator key signed this record at review
time; the manifest files, Merkle root and index hash match.

**Does not prove:** that the operator is independent, that the experiment was
designed or executed correctly, that the scientific claim is true, or that any
external party reviewed or replicated it. The attestation itself says this in
`SIGNATURES.json`.

External reviews: **0**. External replications: **0**.
