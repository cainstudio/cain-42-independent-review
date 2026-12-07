# Security and scientific limitations

This file is deliberately uncomfortable. It is the list a hostile reviewer should start from.

## 1. Withheld engine source

The FIRME AI CORPORATION engine source is not public. Independent verifiers import no CAIN code, but they can only
check the **records**, not whether the engine that produced them is correct, unbiased, or free of defects. Any claim
about engine behaviour is `NOT TESTABLE` from public artifacts alone.

## 2. Vendor-operated infrastructure and self-published keys

- The OMEGA decision key is served from `cainstudio.online` and pinned in a repository owned by the same
  organisation that produced the evidence.
- The keystone record key and the PBFT cluster keys are also vendor-published.
- No external certificate authority, transparency log, or third party attests these keys.

Consequently, a valid signature proves "the vendor's key signed this record", not "an independent party vouches for
this record". The bootstrap assumption is stated in `keys/key-trust.json`. If you cannot pin the fingerprint
out-of-band, record the trust step as `BLOCKED`.

## 3. Shared administrative control

The same organisation generates tasks, runs experiments, scores results, selects which experiments to publish,
issues seals, and operates the verification endpoints. This is a circular-validation risk, catalogued in
`CIRCULAR_VALIDATION_REGISTER.md`. Cryptographic separation of hosting from signing is **not** currently
demonstrated.

## 4. Single-domain and constructed tasks

Many results are measured on tasks constructed by the same team, on one CPU host, with zero external model calls
and zero weight updates. Constructed tasks can be valid experiments, but they are not evidence of general
capability. External benchmarks that do appear (for example CLADDER and ARC-AGI-2) must be checked for
contamination, prompt tuning, and selective reporting.

## 5. Heuristic and synthetic benchmarks

Where a task generator, scorer, or "oracle" is written by the authors, a positive result can reflect the generator's
assumptions. Independent review must include:

- a hidden held-out split the authors could not tune on;
- a scorer implemented independently;
- negative controls (random, frozen, shuffled-memory, no-inheritance);
- a domain shift the method was not designed for.

## 6. Statistical limitations

- Repeated measurements of the same lineage are not independent samples.
- Multiple comparisons require correction; uncorrected p-values are exploratory.
- Statistical significance is not practical significance.
- A flat generational curve is not compounding.
- A single-generation gain is not recursive self-improvement.
- `E383` H5 (Python AST repair) reports `20/20` vs `17/20`, `holm_p = 0.250437`: this is **not** statistically
  supported at the stated threshold.
- `E383` H8 (external reproduction) is explicitly `BLOCKED`.

## 7. Missing independent attestations

- External reviewers: **0**.
- External reproductions: **0**.
- Independent blinded novelty judges: **0**.
- Third-party security audits: **0**.
- SOC 2 / ISO 42001 certifications: **0**.

No document in this repository should be read as implying otherwise.

## 8. Independence is not created by running a verifier locally

A reviewer who runs a vendor-written verifier on their own machine has performed an independent **execution**, not
an independent **replication**. Independence requires independent task selection, scoring, and analysis. The
review kit makes that possible; it does not make it have happened.

## 8a. A fully self-consistent forgery is accepted by the record-level verifier

The tamper suite rejects partial tampering: a flipped byte, a changed manifest hash, a rewritten Merkle root, a
deleted file, a substituted record, an unknown key. It does **not** reject a party who controls the entire record and
recomputes raw data, statistics, manifest, and Merkle root consistently. The independent deep-audit addendum
(`ksr-deep-audit/adversarial/TAMPER_TEST_RESULTS.json`, test T6) demonstrates this: a self-consistent forgery passes
the vendor verifier 22/22.

The OMEGA seal is the intended defence, because the forgery would also need the issuer's private key. That defence is
only as strong as the key's custody, and the key is vendor-controlled. Therefore:

- record integrity is relative to a trusted key and a trusted first publication;
- it is not proof that the underlying science is true;
- it is not independent replication.

A reviewer should record whether they verified against a pinned key obtained out of band, and whether the first
publication time is independently attested. In this audit it is not.

## 8b. Evaluator calibration

The deep-audit addendum also runs a known-ground-truth calibration of the analysis pipeline
(`ksr-deep-audit/benchmarks/evaluator_calibration/RESULTS.json`):

- a single preregistered test holds its nominal 5% rate (observed 4.875%);
- an uncorrected family of seven tests has a 30.75% family-wise error rate;
- Holm correction brings it to 4.7%;
- optional stopping inflates the false-positive rate to 24.8%.

Any claim selected after peeking, or reported without a family-wide correction, is downgraded in the claim register.
This is a statistical fact about the analysis, not a statement about the engine.

## 9. What the 2026-12-07 run does and does not show

Shown:

- Public repositories are cloneable and their commit SHAs are recorded.
- `cain-42-governed-shared-memory` passed a full-profile run of every bundle verifier (64/64) in this environment.
- The pinned OMEGA key fingerprint recomputes and matches the issuer endpoint.
- 15/15 A–O tamper attacks were rejected on a temporary copy.
- Reference results were not rewritten.

Not shown:

- That any scientific claim is true.
- That the engine is correct.
- That the issuer is independent.
- That any external party has reviewed or replicated the work.
- That the full seven-repository run completed if a `results/` directory for it is absent or marked `BLOCKED`.

## 10. A fully self-consistent forgery is accepted by the record-level verifier

`ksr-deep-audit/adversarial/tamper_suite.py` test `T6` modifies the published KSR-83 raw curves, recomputes the
statistics, updates the report verdict, rewrites the manifest and the Merkle root, and the vendor verifier accepts
the result **22/22**. This is not a bug in that verifier; it is the definition of a record-level check.

What it means:

- Hashes and Merkle roots prove internal consistency, not correspondence to reality.
- A party that controls the entire record can forge a self-consistent record.
- An operator-controlled seal does not close this gap. A seal proves who signed, not that the signed statement is
  true.
- The mitigation is external anchoring: a public timestamp of the raw record, a transparency-log entry, or an
  independent custodian. A stronger hash cannot fix it.

This finding does not invalidate the evidence that was actually published. It bounds what a verifier pass means.
It is recorded as `R-01` in `ksr-deep-audit/security/FINDINGS_REGISTER.json` and in `FINDINGS.md`.

## 11. Reporting a vulnerability

Security contact: `security@cainstudio.online`. Do not include secrets, customer data, or raw PII. Do not open a
public issue for a suspected vulnerability. A security finding is not evidence that a scientific claim is true or
false.
