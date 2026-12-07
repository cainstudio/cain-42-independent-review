# Benchmark specifications and contamination risks

## External benchmarks referenced by public evidence

| Benchmark | Public repository | What it can support | What it cannot |
|---|---|---|---|
| CLADDER v1 | `cain-42-frontier-cladder-1` | compositional reasoning on a published task set | general intelligence; RSI |
| ARC-AGI-2 | `cain-42-frontier-arc2-1` | abstract pattern induction on public tasks | transfer beyond the benchmark |
| AgentBench-style tasks | `CAIN42_AGENTBENCH_RESULTS.json` | agent task completion under stated harness | autonomy or self-improvement |

A benchmark score is a measurement on a benchmark. It is not a capability certificate. Report the exact split,
prompt, scorer, and whether the model or agent saw the test items during development.

## Constructed benchmarks used in RSI studies

Many studies use locally constructed task families (token operators, AST repair, curriculum supply, HMM chains).
These are legitimate for a controlled mechanism test if:

1. the task generator is published or its distribution is specified;
2. the evaluation split is locked before the run and its hash is published;
3. a hidden split exists that the authors did not tune on;
4. random, frozen, and shuffled-memory controls are run at matched compute;
5. the scorer is specified precisely enough to be reimplemented.

They are **not** evidence of open-world capability or cross-domain generality.

## Contamination checklist

- [ ] Are test items present in any training corpus, prompt, or retrieval index?
- [ ] Was the model or agent selected after seeing test performance?
- [ ] Were prompts tuned on the test split?
- [ ] Is the "hidden" split derived from the same generator seed as training?
- [ ] Does the scorer share code or state with the proposer?
- [ ] Are failed task families omitted from the published table?
- [ ] Is the baseline given the same search budget and the same number of generations?
- [ ] Are results reported per seed, not only as a pooled mean?

An unchecked box is an open contamination risk, not a neutral unknown.

## Minimum publication schema for a benchmark result

```json
{
  "benchmark": "name/version",
  "split_hash": "sha256 of the locked evaluation set",
  "n_tasks": 0,
  "n_seeds": 0,
  "per_seed": [{"seed": 0, "score": 0.0, "compute": 0}],
  "arms": [{"name": "treatment", "cmd": "...", "commit": "..."}],
  "scorer": {"implementation": "path or spec", "independent": false},
  "contamination_notes": "...",
  "negative_controls": ["random", "frozen", "shuffled_memory"]
}
```

If `independent` is `false`, the result is at most `SUPPORTED-PRELIM`.
