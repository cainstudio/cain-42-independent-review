# KSR-22 Phase 0 — Forensic Reconstruction and Selector Diagnosis

**Status line:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Date:** 2026-12-07
**Scope:** reproduce KSR-21 from raw rows; diagnose the meta-selector failure; test two
candidate selector fixes on fresh pilot salts. This is not a confirmatory KSR-22 run and
does not claim recursive self-improvement.

---

## 1. KSR-21 reproduction from raw rows

Source: `artifacts/ksr21/KSR21_ROWS_C1.json` and `KSR21_ROWS_C2.json` (48 paired worlds).
No CAIN verifier was used for the recomputation; arm means and paired contrasts were
recomputed directly from the per-world rows.

| Arm | Train mean | Transfer mean |
|---|---:|---:|
| A_frozen | 0.5360 | 0.3333 |
| F_strong | 0.5977 | 0.3585 |
| C_random | 0.5221 | 0.2856 |
| D_double_compute | 0.6068 | 0.3524 |
| B_ksr20_meta | 0.4922 | 0.2752 |
| G_full | 0.6393 | 0.3880 |
| G_no_diagnosis | 0.5985 | 0.3481 |
| G_no_memory | 0.5881 | 0.3663 |
| G_no_selection | 0.6506 | 0.4019 |
| G_no_invention | 0.5881 | 0.3663 |

Paired contrasts (48 worlds, two-sided t):

| Contrast | Mean Δ | 95% CI | p |
|---|---:|---|---:|
| G_full − A_frozen | **+0.1033** | [+0.0699, +0.1367] | 1.27e-07 |
| G_full − F_strong | +0.0417 | — | 0.00127 |
| G_full − D_double_compute | +0.0326 | — | 0.0392 |
| G_full − G_no_selection | **−0.0113** | — | 0.0322 |
| G_full − G_no_diagnosis | +0.0408 | — | 1.05e-04 |

**Result:** the headline **+0.1033** reproduces exactly. It is not a gain over the
strongest fixed operator, the 2× compute control, or the no-selection ablation.
`G_no_memory` and `G_no_invention` are numerically identical (0.5881 / 0.3663), so the
published memory and invention ablations are not independent execution paths. That is a
design defect in the KSR-21 ablation ladder, not a positive result.

---

## 2. Why the meta-selector failed

The selector (`cain/ksr21/improver.py`) probes two finalist modes with 12 candidate
evaluations each and picks the higher held-out probe capability. Across the 48 confirmatory
worlds:

| Statistic | Value |
|---|---:|
| Generations | 144 |
| Generations where the selector ran | 96 (66.7%) |
| Probe runs with tied scores | 26 (27.1% of runs) |
| Times selected mode ≠ diagnosis prior | 16 (16.7%) |
| Mean selection cost | 23.5 evals |
| Mean candidate evals after selection | 164.9 |
| Budget lost to selection | **8.4%** |
| Mean effect of selection | **−0.0113** |

**Diagnosis:** the selector is a tax, not a decision. It spends ~8.4% of the candidate
budget on a 12-evaluation, often-tied probe; it overrides the diagnosis prior in only
16.7% of generations; and the mode advantage it can discover is smaller than the budget
it consumes. The signal is low-resolution and not predictive of full-budget future gain.

A secondary code defect: `diagnose()` can recommend `"residual"`, which is not an
executable pool; when that happens the prior silently falls back to `modes[0]`. A pilot
that maps `"residual"` to `"shared"` produced **Δ = 0.0000** on 24 fresh worlds, because
`"residual"` occurs only in generation 1, where `compose` is not yet in the pool. The
defect is real but not active on this substrate.

---

## 3. Two candidate selector fixes, both negative

### 3.1 Diagnosis-prior mapping fix

Fresh pilot salt `ksr22-pilot-selector-2026-12-07`, 24 worlds, 3 generations.

| Arm | Train | Transfer |
|---|---:|---:|
| Original diagnosis prior | 0.67014 | 0.38368 |
| Fixed `residual → shared` | 0.67014 | 0.38368 |

Δ = **0.0000**, p = 1. The mapping is not the cause of the selector loss.

### 3.2 Counterfactual mode selection (CMS)

Fresh dev salt `ksr22-cms-dev-2026-12-07` (12 worlds, 3 generations, all modes run from
the same state to label the best gain per evaluation). A depth-2 decision tree was fit on
diagnosis features and frozen before the fresh test salt
`ksr22-cms-test-2026-12-07` (16 worlds).

Learned tree:

```
bank_gain <= 1.50 -> shared
bank_gain > 1.50 and bank_size <= 35.50 -> compose
bank_gain > 1.50 and bank_size > 35.50 -> bank
```

| Arm on test salt | Train | Transfer |
|---|---:|---:|
| CMS (learned tree) | 0.52604 | 0.40104 |
| Diagnosis prior | 0.67578 | 0.47135 |
| Charged probe | 0.66797 | 0.46094 |

CMS vs diagnosis prior: **−0.14974**, p = 0.00091.
CMS vs charged probe: **−0.14193**, p = 0.00165.

**Result:** counterfactual mode selection is substantially worse. The counterfactual
labels are noisy and the shallow tree overfits them. This rules out mode-level learned
selection as the fix.

---

## 4. What the existing KSR-22 (2026-12-02) established

The existing KSR-22 is an honest negative, not a success:

| Demand | Existing KSR-22 result |
|---|---|
| Reproduce KSR-21 | KSR-21 +0.1033 reproduces (above) |
| Better meta-selection | H08 second-order efficacy **−0.0007**, not supported |
| Causal failure memory | H09 +0.0055, not supported; H10 partial at +0.0008 |
| Second-order improver | G7 snapshot vs G1 snapshot **−0.0007**, not supported |
| 10-generation inheritance | 7 generations only; no second-order gain |
| Unseen families | H15 +0.0013, H16 +0.0071, both not supported |
| Beat human/compute controls | Strong fixed 0.2127 > KSR-22 full 0.1920; NR matched +0.0080 n.s. |
| Generational compounding | G1 0.0692 → G7 0.1920 is within-run improvement, not second-order compounding |
| Independent evidence | 0 external reproductions; same-team record-level only |

Preregistered hypotheses: **2/18 supported** (H03 random-invention comparison and H05
structural novelty). The rest are null or partial.

---

## 4b. KSR-22B selector-signal gate (candidate-level cross-fitted admission)

Fresh salt `ksr22r-cfa-pilot-2026-12-07`, 10 generations, three arms:
diagnosis prior (no probe), charged probe (KSR-21 selector), and candidate-level
cross-fitted admission (CFA: fit half scores, validation half admits, validation
cost charged inside the 180/eval budget).

| n worlds | CFA train | Prior train | Probe train | CFA − prior | p | CFA evals | Prior evals |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 12 | 0.7170 | 0.6701 | 0.6615 | +0.0469 | 0.0587 | 1616 | 1826 |
| 24 | 0.7300 | 0.7248 | 0.7118 | **+0.0052** | **0.758** | — | — |

The n=12 positive did not survive doubling the worlds. At n=24 the CFA arm is
statistically indistinguishable from the diagnosis prior.

A mechanical signal check gives Spearman ρ = 0.89 between validation gain and
realized generation gain, but that is **not** a valid selector-signal test:
both quantities rise on easier generations, so the correlation is driven by
generation difficulty. A valid test must predict *future first-order gain* from
pre-generation context on held-out worlds, with a difficulty-only baseline.

Power analysis from the observed paired difference (mean +0.0052, SD 0.0818):

| Seeds | 95% CI half-width | 80% power MDE |
|---:|---:|---:|
| 24 | 0.0327 | 0.0468 |
| 30 | 0.0293 | 0.0418 |
| **150** | **0.0131** | **0.0187** |

A 150-seed run of this design can rule out effects ≥0.019. It cannot detect the
observed +0.005. If the target is a 5-point (0.05) gain, 150 seeds has ample
power; if the observed effect is the truth, the run will be a precise null.

**Gate verdict:** the current selector signal does **not** clear the gate. Do not
run the 150-seed campaign as a positive bet. Either run it as a preregistered
powered null, or redesign the signal around a meta-model trained on future
first-order gain with a held-out-world validation.

## 5. Conclusion for KSR-22R

The selector problem is not solved by:
- fixing the `residual` mapping;
- learning mode choice from diagnosis features;
- adding more probe budget to the same mode-level signal.

The evidence points to a different level: **candidate-level cross-fitted admission**, not
mode-level selection. The current improver ranks candidates by `_gain` on the same
unsolved set it will be scored on; the selector then spends budget choosing among pools.
A KSR-22R selector should instead:

1. Split development data into fit/validation halves.
2. Score each candidate on the fit half.
3. Validate the top candidates on the validation half.
4. Admit only if the validation gain exceeds a cost-aware threshold.
5. Carry a causal failure bank keyed by the structural cause of the miss, not by task identity.
6. Freeze the rule before the confirmatory salt.

This is a new experiment. It is not a re-run of KSR-22, and it is not guaranteed to
produce a positive result. The KSR-22 brief explicitly accepts a negative result.

**No claim of Level E, established RSI, AGI, or independent reproduction is made here.**
