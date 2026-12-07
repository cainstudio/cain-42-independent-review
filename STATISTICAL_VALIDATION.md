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

## Reporting rule

A result may be labelled `SUPPORTED-PRELIM` only when the raw records allow an independent recomputation and the
preregistered primary contrast survives correction. Otherwise it is `PARTIAL` or `NOT-DEMONSTRATED`.
