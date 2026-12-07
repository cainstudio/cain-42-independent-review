# KSR-22B preregistration (draft to be frozen before the confirmatory salt)

**Status line:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

This is the preregistration for the confirmatory KSR-22B run. It is **not frozen yet**:
the freeze hash must be committed before the confirmatory salt is revealed. The 12+12
world signal validation in `RESULTS.json` is the dev evidence that justifies the run.

## Question

Does a selector trained on **future first-order gain** produce better future first-order
improvements than the KSR-21 diagnosis prior under equal compute, and does that advantage
survive across ten generations on fresh worlds?

## Design

- 150 fresh worlds (seeds), split by salt into the confirmatory set only.
- 10 generations per world.
- 13 arms:
  1. `NO_INHERITANCE`
  2. `RESET_EVERY_GENERATION`
  3. `FROZEN_KSR21`
  4. `HUMAN_DESIGNED_IMPROVER`
  5. `RANDOM_IMPROVER`
  6. `NO_FAILURE_MEMORY`
  7. `SHUFFLED_FAILURE_MEMORY`
  8. `NO_CAUSAL_DIAGNOSIS`
  9. `NO_AUTONOMOUS_INVENTION`
  10. `FROZEN_META_SELECTOR`
  11. `RANDOM_META_SELECTOR`
  12. `COMPUTE_MATCHED_NONRECURSIVE`
  13. `FULL_RECURSIVE_META_IMPROVER`
- Equal candidate-evaluation budgets, identical task draws, paired seeds.
- Every candidate evaluation, pool construction, validation, and verification is charged
  to a single cost meter. No uncharged pre-scoring.

## Primary endpoint

**G10 snapshot vs G1 snapshot from the same fresh L0 on unseen worlds.**

A snapshot is the learned selector context (library, structural failure memory, and the
frozen model parameters). Both snapshots are evaluated from the same L0 with the same
budget on the same held-out worlds. The endpoint is the paired difference in capability
after one improvement generation.

This is deliberately not the generation score. A rising G1→G10 curve is not evidence of
second-order improvement.

## Secondary endpoints

- Future-gain policy vs diagnosis prior.
- Cross-family transfer (held-out families).
- Compute efficiency (capability per charged evaluation).
- Reliability (false-identification rate, regression rate).
- Failure-memory contribution (no/blinded/shuffled/random/frozen/recency/causal).
- Second-order snapshot comparison (G10 vs G1, G5 vs G1).

## Selector-signal gate

Before the confirmatory salt:

- Fit the selector on a development salt.
- Validate on a disjoint validation salt.
- Require out-of-sample Spearman ρ > 0.2 against realized future gain and a policy gain
  over the diagnosis prior with a bootstrap 95% CI excluding 0.
- Freeze the model, features, thresholds, and code hash.
- Publish the dev result and the freeze hash.

The dev gate in `RESULTS.json` passes: ρ = 0.787, R² = 0.755, policy +0.0313, p = 6.8e-06.
That justifies the run; it does not guarantee the confirmatory result.

## Power and SESOI

From the dev paired difference (mean +0.0052, SD 0.0818), 150 seeds give:

- 95% CI half-width: **0.0131**
- 80% power MDE: **0.0187**

Set SESOI = **0.02**. A result below 0.02 is reported as `SIGNIFICANT_BELOW_SESOI` or
`NOT_SUPPORTED`, never promoted.

## Multiplicity and stopping

- Holm over the primary family (H1–H5).
- No optional stopping. All 150 seeds are run.
- No exclusions after seeing outcomes; exclusion rules are fixed before the salt.
- All primary and secondary outcomes reported, including nulls.

## What will not be claimed

- AGI, Level E, established RSI, or a superorganism.
- Independent review or independent replication. External reproduction remains `0`
  until an unaffiliated party completes it.
- Any result from the dev salt as confirmatory.

## Freeze checklist

- [ ] commit the harness, features, thresholds, and arm definitions;
- [ ] publish the SHA-256 of the frozen tree;
- [ ] commit the confirmatory salt commitment before the run;
- [ ] run all 150 seeds;
- [ ] publish raw per-seed rows, cost ledger, failures, and the offline verifier;
- [ ] publish the result even if null.
