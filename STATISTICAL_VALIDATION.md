# Statistical validation requirements

This is the minimum a reviewer should demand before treating a CAIN-42 contrast as evidence.

## Required for every major claim

1. Null and alternative hypotheses, written before the run.
2. Experimental design and the unit of independence (seed, lineage, task).
3. Evaluation population and how the held-out split was created.
4. All baselines, including random, frozen, and no-inheritance controls.
5. Primary outcome, named in advance.
6. Sample size per arm and any exclusions.
7. Effect size, not only a p-value.
8. Confidence interval.
9. Corrected p-value when more than one contrast is tested.
10. Raw per-seed observations sufficient to recompute the contrast.
11. Failed and abandoned runs, preserved.
12. Explicit statement of what would have falsified the claim.

## Common failure modes to check

- **Pseudoreplication.** Many measurements from one lineage are not many independent samples.
- **Uncorrected multiplicity.** Testing many arms and reporting the best uncorrected p-value.
- **Optional stopping.** Stopping when the result looks good.
- **Post-hoc endpoint shift.** Changing the primary outcome after seeing the data.
- **Compute imbalance.** The treatment arm gets more search or more generations.
- **Contamination.** Held-out tasks leaked into training or prompt selection.
- **Oracle leakage.** The scorer sees the answer or the arm label.
- **Significance inflation.** A large n makes a trivial effect significant; report dz and practical relevance.
- **Selective publication.** Negative arms omitted from the summary.

## Reusable tools

`tools/stat_tools.py` implements, with the standard library only:

- paired t test and two-sided p-value;
- Cohen's dz;
- Holm-Bonferroni correction;
- seeded percentile bootstrap CI;
- exact two-sided sign test;
- approximate power for a paired design.

```bash
python3 tools/stat_tools.py demo
python3 tools/stat_tools.py paired paired.json
```

Input: `{"a": [...], "b": [...]}` where `a[i]` and `b[i]` are paired observations (for example, the same seed under
treatment and control). The tool never chooses the hypothesis and never decides which arms to keep.

## Worked example from the public record

KSR-83 reports a failure-directed invention contrast against shuffled memory of `+0.016` (not significant) while the
contrast against no-diagnosis is `+0.435` (p = 2.5e-09). The correct reading is: the method beats *no diagnosis*, but
the specific causal ingredient (diagnosis content vs shuffled content) is not isolated by that comparison. A reviewer
should require the shuffled-memory contrast to be the primary test of the mechanism claim.

E383 H5 reports `20/20` vs `17/20` with `holm_p = 0.250437`. The correct reading is **not supported** at the stated
threshold, regardless of the raw count. Do not round it up.

## Recomputation from the public raw KSR-83 data (executed 2026-12-07)

Input: `cain42-rsi-datasets/ksr83/confirm.jsonl` — 16 seeds × 10 arms, one record per lineage. Code:
`tools/recompute_ksr83.py`. Output: `results/ksr83/STATISTICAL_RECOMPUTATION.json`. This used no CAIN engine code
and did not read the summary JSON for the numbers.

The published headline contrasts **reproduce exactly** on the `late_success` metric:

| Contrast vs `FULL_RECURSIVE_META` | Published | Recomputed | Paired t | p | Cohen's dz |
|---|---|---|---|---|---|
| vs `NO_INHERITANCE` | +0.398, p=3.2e-08 | +0.3984, p=3.23e-08 | 10.34 | 3.23e-08 | 2.58 |
| vs `NO_DIAGNOSIS` | +0.435, p=2.5e-09 | +0.4349, p=2.53e-09 | 12.48 | 2.53e-09 | 3.12 |
| vs `SHUFFLED_FAILURE_MEMORY` | +0.016, n.s. | +0.0156, p=0.712 | 0.38 | 0.712 | 0.09 |
| late − early (generational) | −0.225 | −0.2253, p=6.85e-07 | −8.15 | 6.85e-07 | −2.04 |
| far transfer vs frozen best | −0.047 | −0.0469, p=0.319 | — | 0.319 | −0.26 |

### What this does and does not support

**Supported:** the means and p-values in the headline are not fabricated; they recompute from the raw records.
The system beats the no-inheritance and no-diagnosis ablations with a large effect.

**Not supported by the same data:**

- `FULL` vs `SHUFFLED_FAILURE_MEMORY` is null (p=0.712). The specific *content* of failure diagnosis is not isolated
  by the headline comparison.
- `FULL` vs `RESET_META` is not significant after Holm correction (raw p=0.289).
- `FULL` vs `META_FROZEN_BEST` is not significant (raw p=0.629).
- `FULL` vs `COMPUTE_2X_NONRECURSIVE` is not significant after Holm correction (`all_success` raw p=0.0416,
  Holm 0.292) — the result may be explained by compute.
- The generational change is **negative** (−0.225), and far transfer is **negative** (−0.047, n.s.).

The sealed record already reports compounding and second-order meta-improvement as FAIL. This recomputation is
consistent with those FAILs and does not support a claim of recursive compounding. It also means the stronger
headline ("object-level invention is causally demonstrated") is supported only against the ablations the authors
chose, not against reset, frozen-meta, or compute-matched baselines.

## Reporting rule

A result may be labelled `SUPPORTED-PRELIM` only when the raw records allow an independent recomputation and the
preregistered primary contrast survives correction. Otherwise it is `PARTIAL` or `NOT-DEMONSTRATED`.
