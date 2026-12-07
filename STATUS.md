# Status

`AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

| Milestone | State |
|---|---|
| READY FOR INDEPENDENT REVIEW | **YES** |
| INDEPENDENTLY REVIEWED | **NO** (0 attestations) |
| INDEPENDENTLY REPLICATED | **NO** (0 external reproductions) |
| EXTERNAL SECURITY AUDIT | **NOT COMMISSIONED** |

## Verification state (2026-12-07 UTC)

| Layer | Result | Scope |
|---|---|---|
| Record integrity (hashes, Merkle binding) | PASS in tested repositories | see `REPRODUCIBILITY_MATRIX.json` |
| OMEGA seal signatures | 710/710 valid against pinned key | full seal set in `cain-42-verifier-kits` |
| Key fingerprint consistency | PASS | issuer endpoint matches pinned file |
| A–O tamper suite | 15/15 rejected | one real bundle + one real seal |
| Full-profile bundle verifiers | **758 PASS · 5 known FAIL · 11 BLOCKED · 0 unexplained** | seven repositories; overall verdict **BLOCKED**, not PASS |
| Clean-host portability | **60 PASS + 4 BLOCKED** on `cain-42-governed-shared-memory` | four verifiers hard-code vendor host paths (F14) |
| Reference-results comparison | see `results/` | disagreements are reported, not edited |
| KSR-83 headline statistics | PASS (recomputed) | means/p reproduce from raw records; no compounding vs reset/frozen/2× compute |
| Scientific validity | **NOT ESTABLISHED** | no independent replication |
| Engine correctness | **NOT TESTABLE** | source withheld |

## What changed on 2026-12-07

- Added a status taxonomy that refuses to turn a timeout or missing dependency into `PASS`.
- Pinned key trust metadata with fingerprints, roles, rotation and revocation policy.
- Added a 15-class adversarial tamper suite that runs only on temporary copies.
- Added reference-results comparison that never edits `REFERENCE_RESULTS.json`.
- Added a clean-environment runner with recorded commit SHAs and dependency versions.
- Added a CI gate that fails when the tamper suite or the full-profile audit fails.
- Documented circular validation, negative results, and the trust bootstrap assumption.

## What has not changed

- No scientific claim was upgraded.
- No failed experiment was replaced.
- No historical evidence or OMEGA seal was modified.
- No external reviewer or replication was invented.

## Open blockers

1. No independent key attestation; the trust anchor is vendor-published.
2. No external reviewer has signed a review.
3. No external reproduction of any RSI claim.
4. Engine source remains withheld, so engine correctness is untestable publicly.
5. Cross-domain transfer results conflict across public studies (KSR-83 vs E383).
6. No external security audit has been commissioned.

## Deep KSR-83 / KSR-92 re-analysis (2026-12-07)

`ksr-deep-audit/` vendors the complete KSR-83 and KSR-92 published records and re-analyses them with a second,
independent statistics implementation.

| Check | Result |
|---|---|
| KSR-83 vendor verifier (manifest, Merkle, prereg, contrasts) | 22/22 |
| KSR-92 vendor verifier | 15/15 |
| Every KSR-83 contrast recomputed | means and p reproduce |
| Every KSR-92 contrast recomputed | means, p and decision class reproduce |
| Phase 3 factorial coverage | 9/10 present or approximate; `SINGLE-GENERATION` missing |
| Tamper detection (byte flip, delete, manifest rewrite, Merkle rewrite) | 4/4 rejected |
| Fully self-consistent forgery | **ACCEPTED** — structural limit, documented |
| Statistics calibration | type-I 0.04875; uncorrected 7-test FWER 0.3075; Holm 0.047; optional-stopping 0.248 |

The science state does not change: first-order inheritance is supported but preliminary; second-order
meta-improvement and compounding are not demonstrated; AGI and Level E are not established. External reviewers: 0.
External replications: 0.
