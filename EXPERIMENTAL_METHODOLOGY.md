# Experimental methodology

This is the methodology a reviewer should hold CAIN-42 to. It is also the methodology used in the 2026-12-07
statistical recomputation of KSR-83.

## Unit of analysis

The unit is a **seed**, not an individual task or an individual generation. Measurements from the same lineage are
dependent and must not be treated as independent samples.

## Arms

A credible RSI comparison includes, at minimum:

- treatment (the full recursive system);
- no-inheritance;
- no-diagnosis;
- shuffled-failure-memory (content control);
- reset (no carry-over);
- frozen meta (inheritance without adaptation);
- compute-matched non-recursive baseline (for example 2× search);
- random meta change.

A treatment that beats only the weakest ablation has not shown much. In KSR-83 the treatment beats no-inheritance
and no-diagnosis, but not reset, frozen-meta, or 2× compute after Holm correction.

## Metrics

- `early_success`, `late_success`, `all_success`.
- transfer to near and far domains.
- cost (solver calls, diagnoses, fits, probe tasks, units).
- wall-clock time.
- per-generation curve, not only a pooled mean.

`late_success` is the metric used by the published KSR-83 headline. Always state which metric a headline uses.

## Controls

- Random and frozen baselines at matched compute.
- Shuffled memory to isolate the *content* of diagnosis.
- No-inheritance to isolate carry-over.
- Negative transfer guard.
- Held-out split locked before the run.

## Statistics

- Paired t test on per-seed differences, two-sided.
- Cohen's dz.
- Seeded bootstrap 95% CI.
- Exact sign test.
- Holm-Bonferroni across the contrast family.
- Report raw and adjusted p-values.
- A result that is significant only before correction is exploratory.

## Preregistration

Lock the design, seeds, arms, endpoints, and stopping rule before the first run; publish a SHA-256 of the canonical
design. Any change after that is a new dated design. Do not move the primary endpoint after seeing the data.

## Blinding

The scorer should not know the arm label. Where a second scorer implementation is feasible, use it and report
disagreement. A single vendor scorer is not independent validation.

## Reproduction

Publish per-seed records, the exact command, the commit SHA, dependency versions, and the raw output. A summary
JSON is not a substitute for raw records.

## Reporting exclusions

Every dropped seed, abandoned arm, or excluded task must be listed with a reason. Silent exclusions invalidate the
contrast.

## What counts as evidence of RSI

A positive `RECURSIVE-META − NO-META` contrast on a hidden split, surviving correction and a domain shift, with a
preregistered minimum effect size. A flat or negative generational curve is not compounding, regardless of how
large the single-generation gain is.
