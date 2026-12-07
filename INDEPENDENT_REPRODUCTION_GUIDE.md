# Independent reproduction guide

This guide separates what can be reproduced from public artifacts from what cannot.

## A. Cryptographic / record-level reproduction (fully public)

```bash
git clone --depth 1 https://github.com/cainstudio/cain-42-independent-review
cd cain-42-independent-review
python3 -m venv .audit-venv && . .audit-venv/bin/activate
python -m pip install -r requirements-audit.txt
python tools/verify_evidence.py --quick --profile full --seed my-seed
```

This will:

1. shallow-clone the evidence repositories;
2. record their commit SHAs;
3. hash every manifest-listed file;
4. compare Merkle roots and OMEGA seal bindings;
5. run every bundle's own verifier in `python3 -I`;
6. compare the result with `REFERENCE_RESULTS.json` without editing it;
7. run the A–O tamper suite on a temporary copy.

What it establishes: the records are authentic and internally consistent, and the verifier rejects the tested
tampering. What it does not establish: that any scientific claim is true.

## B. Statistical reproduction of KSR-83 (fully public)

The per-seed records are public.

```bash
git clone --depth 1 https://github.com/cainstudio/cain42-rsi-datasets
python3 tools/recompute_ksr83.py --data cain42-rsi-datasets/ksr83/confirm.jsonl \
  --out results/ksr83/STATISTICAL_RECOMPUTATION.json
```

The published headline means and p-values reproduce exactly. The same records show no gain over reset, frozen-meta,
or 2× compute after correction, a negative generational change, and negative far transfer. Read the output, not the
press summary.

To go further, implement your own scorer from `EXPERIMENTAL_METHODOLOGY.md` and compare per-seed outputs. If your
scorer disagrees with the published one, publish the disagreement.

## C. Engine-level reproduction (NOT possible from public artifacts)

The engine source is withheld. You cannot reproduce the original execution. You can:

- reproduce the *statistical analysis* from raw records;
- reproduce the *record verification*;
- re-run the design on your own engine or a reimplementation;
- test whether the published result survives a different implementation.

Do not describe (A) or (B) as a reproduction of the engine or of the scientific claim.

## D. A genuinely independent scientific test

Use `RSI_EXPERIMENT_SPEC.md`. You must supply:

- a hidden task set the authors did not see;
- an independent scorer;
- a preregistered analysis;
- compute-matched baselines, including reset, frozen-meta, and 2× compute;
- a second domain;
- negative controls.

Only then can you say whether the improvement is recursive or ordinary learning.

## E. What to publish

Open a pull request adding `reviews/YYYY-MM-DD-<reviewer>.md` using `THIRD_PARTY_REVIEW_TEMPLATE.md`. Include commands,
exit codes, key fingerprints and how you obtained them, raw output paths, and separate verdicts for cryptographic
integrity, reproducibility, and scientific validity. A negative result is a valid contribution.

## F. What not to claim

- Do not claim CAIN-42 is AGI, RSI-established, or Level E.
- Do not claim you replicated a scientific result if you only ran the verifier.
- Do not claim the keys are independent if you obtained them from the vendor.
- Do not claim an external security audit unless an external firm performed one.
