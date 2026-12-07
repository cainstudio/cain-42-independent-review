# Audit acceptance criteria

> **Scope note (2026-12-07):** This is a vendor-run pre-submission audit. It is
> not an independent third-party audit, and no unaffiliated reviewer has signed
> it. Criteria that require an external party are marked `FAIL`/`BLOCKED`, not
> papered over.

This is the literal acceptance table. A criterion is `PASS` only if it was actually executed and met. `PARTIAL`,
`FAIL`, and `BLOCKED` are used where they apply. There is no overall green badge.

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | All required repositories are accessible | **PASS** | 7/7 shallow clones, commit SHAs in `REPRODUCIBILITY_MATRIX.json` |
| 2 | Issuer trust is independently established | **FAIL** | Keys are vendor-published; no external attestation. Consistency with the issuer endpoint is not independence. |
| 3 | Signatures validate against pinned keys | **PASS** | 710/710 OMEGA seals verified in this audit |
| 4 | Applicable manifest hashes match | **PASS** (tested set) | Full-profile run; see `MANIFEST_VERIFICATION.json` |
| 5 | Applicable Merkle roots match | **PASS** (sealed set) | See `MERKLE_VERIFICATION.json`; 102/147 early-RSI bundles have a local seal mapping, the rest are in the global index |
| 6 | OMEGA references validate | **PASS** | 710/710 seals; authorizing seals correctly reported outside their 30 s window |
| 7 | Reference results match actual outputs | **FAIL** | `cain-42-superorganism-quorum-laws` reference covers 119 of 344 bundles; 225 are unreferenced |
| 8 | No unexplained verifier failures remain | **PASS** | 0 after fixing the OMEGA seal dispatch; known failures remain visible |
| 9 | Every required tamper test is rejected | **PASS** | 15/15 A–O attacks rejected; source tree unchanged |
| 10 | Original evidence remains unchanged | **PASS** | Tamper tests run on temporary copies; source hashes unchanged |
| 11 | Clean-environment reproduction succeeds | **PASS** | `cain-42-governed-shared-memory` 64/64 in full profile from a clean clone |
| 12 | CI gates enforce the same requirements | **PASS** | Gate caught two real false-PASS bugs (unknown `--seed` treated as filter; exit code masked by `tee`); it now fails on incomplete or unreferenced results |
| 13 | All remaining limitations are disclosed | **PASS** | `KNOWN_LIMITATIONS.md`, `SECURITY_LIMITATIONS.md`, `FINDINGS.md` |

## Overall declaration

- **Infrastructure audit: `PARTIAL`.** Record-level integrity and tamper resistance are demonstrated for the tested
  set; independent key trust and reference completeness are not.
- **Scientific audit: `NOT ESTABLISHED`.** No independent replication; no external reviewer.
- **Independent replication: `NOT ESTABLISHED`.** 0 external reproductions.

The mission's own rule applies: if a criterion cannot be met, report `PARTIAL`, `FAIL`, or `BLOCKED`. Do not
manufacture a pass.

## What would move each failing criterion

1. **Independent key trust** — a second legal entity pins the OMEGA fingerprint out of band and publishes a signed
   attestation, or the key is published through an independent transparency log.
2. **Reference completeness** — regenerate `REFERENCE_RESULTS.json` for all 344 quorum bundles, keep the original,
   and publish the new file with a dated provenance note.
3. **Scientific validity** — an external researcher supplies a hidden task set and an independent scorer and runs
   `RSI_EXPERIMENT_SPEC.md`.
4. **External review** — a named, unaffiliated reviewer publishes a signed review under their own control.
