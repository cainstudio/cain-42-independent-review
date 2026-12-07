# Preregistered RSI experiment specification

**Execution status: NOT RUN.** This is a design a reviewer or the authors can execute. Writing it is not evidence
that it ran. No result in this repository depends on it.

Purpose: distinguish ordinary task learning from genuine recursive self-improvement. A flat generational curve is
not compounding. A single-generation gain is not RSI. A better fixed procedure is not a better *improver*.

## Primary question

Does the system improve its ability to improve across generations, on tasks it has not seen, under matched compute
and an independently held-out evaluation set?

## Arms (all compute-matched)

| Arm | Inheritance | Diagnosis | Meta-procedure | Purpose |
|---|---|---|---|---|
| RESET | no | no | fixed | lower bound |
| RANDOM | no | no | random | chance control |
| FROZEN | yes (frozen snapshot) | no | fixed | inheritance without adaptation |
| ADAPTIVE | yes | no | fixed, adaptive parameters | within-generation optimisation |
| INHERITANCE | yes | no | fixed | knowledge retention |
| NO-META | yes | yes | fixed | diagnosis without meta-learning |
| NO-TRANSFER | yes | yes | meta, no cross-domain transfer | transfer ablation |
| SINGLE-GEN | no | yes | meta, one generation | generation-count control |
| MULTIGEN | yes | yes | meta, multiple generations | compounding test |
| RECURSIVE-META | yes | yes | meta-procedure itself updated | second-order test |

## Design

- **Tasks:** at least two domains, with a hidden evaluation split selected by an independent party or locked by a
  salted hash before any run. Report the hash.
- **Seeds:** at least 20 per arm, fixed before execution. No seed may be dropped after seeing results.
- **Generations:** at least 6, with the same evaluation set at every generation.
- **Compute:** equal total task evaluations and equal wall-clock budget per arm. Record actual usage.
- **Model calls / weights:** state exactly what is trained. If no weights change, say so; a configuration change is
  not a weight update.
- **Blinding:** the scorer does not know the arm label. Where feasible, a second scorer implementation is used.

## Endpoints

Primary: late-generation task success on the hidden split, `MULTIGEN` vs `FROZEN` and vs `RESET`.

Secondary:

- improvement in the improvement mechanism: `RECURSIVE-META` vs `NO-META` on held-out tasks;
- sample efficiency: tasks solved per unit compute;
- transfer: performance on the second domain;
- retention: performance on generation-1 tasks after generation N;
- regression: performance lost on previously solved tasks;
- variance across seeds.

## Statistics

- Paired t test on per-seed paired differences, two-sided, with Cohen's dz.
- Holm-Bonferroni correction across the secondary family.
- Seeded percentile bootstrap 95% CI (10,000 resamples).
- Exact sign test as a distribution-free check.
- Report all arms, including failures; no post-hoc arm removal.

A claim of second-order improvement requires a positive `RECURSIVE-META − NO-META` contrast on the hidden split,
with a corrected confidence interval excluding zero, and a preregistered minimum effect size (suggested dz ≥ 0.5).

## Falsification criteria

The RSI claim is **falsified** if any of the following holds:

1. `MULTIGEN` does not beat `FROZEN` on the hidden split after correction.
2. `RECURSIVE-META` does not beat `NO-META` (the improver did not improve).
3. Gains disappear on the second domain.
4. A random or shuffled-memory control matches the treatment.
5. The effect is explained by more compute or more generations in the treatment arm.
6. The result cannot be reproduced from the raw per-seed records by an independent scorer.

## Reporting template

For each arm: n, mean, sd, paired difference, t, df, raw p, Holm-adjusted p, dz, bootstrap CI, sign-test p,
compute used, and the exact commit SHA of the code that produced the record.

## Preregistration hash

When executed, publish `sha256(canonical JSON of this design + arms + seeds + endpoints + stopping rule)` before
the first run. Any change after that is a new, separately dated design.
