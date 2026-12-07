# CAIN-42 — Independent Review Kit

**Status line (not negotiable):** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

This repository exists so that an unaffiliated researcher can inspect, challenge, reproduce, and try to falsify
CAIN-42's published evidence **without** access to FIRME AI CORPORATION engine source, private signing keys,
vendor dashboards, or the original operators.

It is not a claim that anyone has reviewed CAIN-42. It is the infrastructure for a review that has **not yet
happened**.

## Three milestones that must never be collapsed

| Milestone | Current state | Meaning |
|---|---|---|
| `READY FOR INDEPENDENT REVIEW` | **YES** (this repo) | The evidence, keys, verifiers, tamper tests and instructions are public and runnable. |
| `INDEPENDENTLY REVIEWED` | **NO** | No external reviewer has completed and signed a review. Attestations to date: **0**. |
| `INDEPENDENTLY REPLICATED` | **NO** | No external party has reproduced a scientific result. External reproductions: **0**. |

A cryptographic verifier passing says the bytes are authentic and internally consistent. It does **not** say the
science is correct, the benchmark is fair, or that recursive self-improvement occurred.

## What was actually executed (2026-12-07 UTC)

From a clean temporary directory, against public `github.com/cainstudio` repositories:

- Seven repositories shallow-cloned; commit SHAs recorded in `REPRODUCIBILITY_MATRIX.json`.
- Pinned standalone verifier run in `python3 -I` isolated mode.
- `cain-42-governed-shared-memory`: **64/64 bundles PASS in full profile** (every bundle's own verifier re-run).
- Fast profile across the remaining repositories: no unexplained evidence failure; slow verifiers not sampled are
  reported `PARTIAL`, never `PASS`.
- Pinned OMEGA decision key fingerprint recomputed and matched against the issuer endpoint.
- A–O adversarial tamper suite: **15/15 attacks rejected** on a temporary copy.
- KSR-83 headline contrasts recomputed from the public per-seed records: the published means and p-values reproduce
  exactly, while the same records do **not** show a gain over reset, frozen-meta, or 2× compute after correction.
- Source evidence repositories were not modified.

Raw results are in `results/`. The full seven-repository run is recorded there; if a result is missing, it is
because the command did not finish, and that is reported as `BLOCKED`, not as success.

## Deep KSR-83 / KSR-92 re-analysis (`ksr-deep-audit/`)

A second, self-contained audit layer vendors the complete published KSR-83 and KSR-92 records and re-analyses
them with a separate statistics implementation. It adds:

- an independent recomputation of **every** KSR-83 and KSR-92 contrast (t, p, 95% CI, bootstrap CI, exact
  sign-flip where n ≤ 16, Holm correction, decision class);
- a Phase 3 factorial coverage report: 9 of 10 RSI cells are present or approximate, `SINGLE-GENERATION` is
  missing;
- a tamper suite that demonstrates a **fully self-consistent forgery is accepted** by the record-level verifier
  (`T6`); this is a structural limit, not a bug;
- a contamination/leakage heuristic;
- a known-ground-truth calibration of the statistics (type-I error, family-wise error, optional-stopping
  inflation, power).

Run it independently:

```bash
cd ksr-deep-audit
./setup.sh
```

Key result: the published contrasts reproduce numerically, but the scientific conclusion does not upgrade.
Second-order meta-improvement and generational compounding remain **not demonstrated**; KSR-83's measured
late−early slope is **−0.225**.

See `ksr-deep-audit/STATUS.md`, `ksr-deep-audit/analysis/REANALYSIS_RESULTS.json` and
`ksr-deep-audit/docs/CLAIM_CHALLENGE_REGISTER.md`.

## Quick start

```bash
git clone --depth 1 https://github.com/cainstudio/cain-42-independent-review
cd cain-42-independent-review
python3 -m venv .audit-venv
. .audit-venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-audit.txt

# fast profile (minutes): hashes + Merkle + fast verifiers + seeded sample
python3 tools/verify_evidence.py --quick --profile fast --seed my-seed

# complete profile for the two core repositories (runs every bundle verifier)
python3 tools/verify_evidence.py --quick --profile full --seed my-seed

# complete profile across all seven public repositories
python3 tools/verify_evidence.py --profile full --seed my-seed
```

Exit codes: `0` all applicable checks passed; `1` an unexplained verification failure; `2` incomplete
(`PARTIAL`/`BLOCKED`); `3` reference-results disagreement only.

## What a reviewer can verify here

1. **Authenticity / integrity** — Ed25519 signatures, canonical serialization, hashes, Merkle roots, OMEGA seal
   binding, key pinning, revocation.
2. **Adversarial resistance** — 15 tamper classes, each asserted to be rejected.
3. **Reproducibility of the verification record** — exact commands, SHAs, dependency versions, exit codes and raw
   output.
4. **Scientific challenge surface** — claim register, circular-validation register, preregistered RSI design,
   statistical tools, negative-results register, benchmark specifications.

## What this kit cannot establish

- Engine correctness. The engine source is withheld as FIRME AI CORPORATION IP.
- Scientific correctness of any claim. Signatures authenticate records, not conclusions.
- Independence of the issuer. The keys are published by the same organisation that produced the evidence.
- External replication. None has occurred.

See `SECURITY_LIMITATIONS.md` for the full list. See `AUDIT_REPRODUCTION.md` for the exact commands and key-pinning
procedure.

## Repository map

| Path | Purpose |
|---|---|
| `REVIEWER_HANDBOOK.md` | How to review without CAIN engine access |
| `AUDIT_REPRODUCTION.md` | Exact clean-environment commands and key pinning |
| `SECURITY_LIMITATIONS.md` | Honest limits, including vendor control |
| `RSI_CLAIM_REGISTER.md` | Every material claim, mapped to evidence and classification |
| `CIRCULAR_VALIDATION_REGISTER.md` | Where CAIN grades its own work, and the mitigations |
| `RSI_EXPERIMENT_SPEC.md` | Preregistered design that would distinguish RSI from fixed-curriculum learning |
| `STATISTICAL_VALIDATION.md` | Required statistics and reusable tools |
| `NEGATIVE_RESULTS.md` | Negative and partial findings kept visible |
| `BENCHMARK_SPECIFICATIONS.md` | External and constructed benchmarks, contamination risks |
| `SECURITY_REVIEW_SCOPE.md` | Scope for a real external security review (not yet commissioned) |
| `THIRD_PARTY_REVIEW_TEMPLATE.md` | What a reviewer signs, and what it does and does not mean |
| `REPRODUCIBILITY_MATRIX.json` | Machine-readable per-repo verification state |
| `SCIENTIFIC_EVIDENCE_INDEX.json` | Claim → artifact index |
| `tools/` | Verifier, key-trust, tamper suite, statistics |
| `keys/` | Pinned trust metadata and revocation list |
| `results/` | Actual generated audit output |
| `AUDIT_ACCEPTANCE.md` | Literal pass/partial/fail/blocked table for the audit criteria |
| `THIRD_PARTY_AUDIT_REPORT.md` | **Vendor-run pre-submission infrastructure audit — not an independent third-party audit** |
| `FINDINGS.md` | Findings and remediation from that vendor-run audit |
| `ksr-deep-audit/` | Companion deep re-analysis of KSR-83/KSR-92, calibration, and the self-consistent-forgery limit |

## Honest bottom line

The infrastructure is ready for hostile examination. The science is not established. If a reviewer finds a
failure, publish it here as readily as a pass. A failed check is more useful than a flattering one.

Current vendor-run infrastructure verdict: **`BLOCKED`** — 766 PASS, 5 known FAIL, 3 BLOCKED, 0 unexplained.
Scientific validity: **`NOT ESTABLISHED`**. Independent review: **0 attestations**. See
`AUDIT_ACCEPTANCE.md` and `THIRD_PARTY_AUDIT_REPORT.md`.
