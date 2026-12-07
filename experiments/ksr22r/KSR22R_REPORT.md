# KSR-22R — candidate-level cross-fitted admission and the signal gate

Generated: 2026-12-07T13:37:26Z  
Status: **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Verdict

**The selector-signal gate FAILS.** Validation score does not predict realized future gain once generation difficulty is controlled (partial r = -0.0686, bootstrap p = 0.630). The CFA arm is worse than the diagnosis prior, and random admission achieves the highest held-out coverage. This is a negative result for candidate-level validation on this substrate.

## Arms (held-out family 4, 150 seeds)

| Arm | Held-out | Evals | Capability/eval | Library |
|---|---:|---:|---:|---:|
| RANDOM_ADMIT | 0.8350 | 9000 | 0.000093 | 60.0 |
| PRIOR | 0.7347 | 4950 | 0.000148 | 60.0 |
| CHARGED_PROBE | 0.7267 | 5700 | 0.000127 | 60.0 |
| COMPUTE_MATCHED | 0.7267 | 5700 | 0.000127 | 60.0 |
| CFA_NO_VALIDATION | 0.7267 | 4500 | 0.000161 | 60.0 |
| CFA | 0.5357 | 5221 | 0.000103 | 51.0 |
| CFA_SHUFFLED_VALIDATION | 0.0323 | 7262 | 0.000004 | 9.6 |
| FROZEN | 0.0000 | 0 | 0.000000 | 0.0 |

## Hypotheses

| ID | Contrast | Δ | p (Holm) | Verdict |
|---|---|---:|---:|---|
| H1_cfa_vs_prior | H1 cfa vs prior | -0.1990 | 5.38e-26 | **NEGATIVE** |
| H3_cfa_vs_compute | H3 cfa vs compute | -0.1910 | 6.67e-41 | **NEGATIVE** |
| H4_cfa_vs_random | H4 cfa vs random | -0.2993 | 7.79e-35 | **NEGATIVE** |
| H6_compounding | H6 compounding | +0.3006 | 2.09e-43 | **CONFIRMED** |
| H7_cfa_vs_frozen | H7 cfa vs frozen | +0.5357 | 3.06e-75 | **CONFIRMED** |
| H2 | CFA capability per evaluation vs prior | -30.032% | 0.000 | **NOT SUPPORTED** |
| H5 | signal gate | partial r -0.0686 | 0.630 | **NOT SUPPORTED** |

## Signal gate detail

- Observations: **7649** candidate-generation records.
- Partial r(validation, future | difficulty) = **-0.0686**.
- Partial r(fit, future | difficulty) = **-0.0682**.
- R² difficulty only = 0.0079; + validation = 0.0126; incremental = **+0.0047**.
- A valid selector must beat the difficulty-only baseline. This one does not.

## Why the CFA arm lost

Within-task cross-fitting filters aliases, but it also **rejects most candidates**, so the library grows more slowly than the prior or random admission. On this substrate, held-out coverage is dominated by how many correct mechanisms were admitted, not by the precision of admission. `RANDOM_ADMIT` is the highest arm for exactly that reason. The result is a coverage/precision tradeoff, not a second-order gain.

## Corrections made during this run (disclosed)

1. Cross-fitting was initially applied across *different hidden tasks*, which is ill-posed for task-specific mechanisms. It was corrected to within-task cross-fitting.
2. The future-gain calculation initially compared a library containing the candidate with itself, giving zero for every observation. It now removes the candidate for the counterfactual baseline.
3. The held-out family is never used before the final test; the future probe at the last generation uses family 3, not family 4.

## What this establishes

- Inheritance/coverage works: CFA > FROZEN and the curve rises (first-order accumulation).
- Candidate-level validation does **not** predict future gain here, and is worse than the prior on held-out capability and capability per evaluation.
- No second-order RSI. No Level E. No AGI. No independent replication.

## Reproduction

```bash
python3 experiments/ksr22r/ksr22r.py experiments/ksr22r/REVEALED_SALT.json
python3 -I experiments/ksr22r/verify_ksr22r_offline.py experiments/ksr22r
```
