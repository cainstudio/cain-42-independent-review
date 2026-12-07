# KSR-22B — selector-signal validation (2026-12-07)

**Status line:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

This directory publishes the first honest gate for KSR-22B: a held-out test of whether a
pre-decision context predicts the **future first-order gain** of a mode choice. It is not a
confirmatory RSI result, and it does not claim independent review or replication.

## Result

Trained on 12 development worlds, tested on 12 fresh worlds, 10 generations each, three
modes (`shared`, `bank`, `compose`). Features are pre-decision only. The target is the
capability gain in the **next** generation, not the current score.

| Model | Spearman ρ | R² | Top-quartile future gain |
|---|---:|---:|---:|
| Future-gain context model | **0.787** | **0.755** | 0.169 |
| Difficulty-only baseline (`n_unsolved`) | 0.548 | 0.508 | 0.141 |

Off-policy mode choice using the learned model:

| Policy | Mean future gain |
|---|---:|
| Learned context policy | **0.0793** |
| Diagnosis prior | 0.0481 |
| Oracle over the logged modes | 0.0826 |

Learned policy − diagnosis prior: **+0.0313**, p = **6.8e-06**.

## What this means

- A pre-decision context signal **does** predict future first-order gain on held-out
  worlds, better than a difficulty-only baseline. This clears the selector-signal gate
  that the earlier mode-probe selector failed.
- It does **not** establish second-order RSI. It establishes that a selector with a
  future-gain objective is worth testing at higher power.

## What this does not mean

- No confirmatory 150-seed result is claimed here.
- No external reviewer or replication.
- The engine that generated these worlds is withheld; the harness requires the private
  engine or an auditor-only escrow copy to re-run. `RESULTS.json` and the samples are
  public so the statistics can be recomputed.

## The earlier pilots (negative and null)

- The KSR-21 `+0.1033` headline reproduces exactly from raw rows
  (`KSR21_REPRODUCTION.json`), but it is not a gain over the strongest fixed operator, the
  2× compute control, or the no-selection ablation.
- The charged probe is a net tax: 23.5 evals/gen, 8.4% of budget, 27.1% tied probes, net
  **−0.0113**.
- Candidate-level cross-fitted admission at 12 worlds looked positive (+0.0469), but at
  24 worlds it was **+0.0052, p=0.758** (`SELECTOR_CFA_N24.json`). The 12-world result
  was noise.
- Power at 150 seeds: 95% CI half-width 0.0131; 80% MDE 0.0187. A 150-seed run can rule
  out effects ≥0.019.

## Gate for the 150-seed run

The signal gate passes. The confirmatory run should be preregistered with the future-gain
objective, a frozen rule, 150 seeds, and the primary endpoint **G10 snapshot vs G1
snapshot from the same L0 on fresh worlds**. External replication remains the one item
only an outside party can satisfy.

## Reproduce the statistics

`RESULTS.json` contains the summary plus every dev/test sample. `signal_validation.py` is
the harness. Re-running the harness requires the withheld `cain/ksr20` and `cain/ksr21`
engine modules; an auditor can run it under escrow. The public statistics can be
recomputed from `RESULTS.json` without the engine.
