# CAIN-42 research overview

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

## What is being studied

CAIN-42 investigates whether a governed agent system can improve its own *ability to improve* across generations,
rather than only improving performance on a fixed curriculum. The public evidence is organised as sealed studies
(KSR-xx, E-xxx) with preregistration, raw per-seed records, a standalone verifier, a Merkle root, and an OMEGA seal.

The program also publishes trust-fabric engineering evidence (Byzantine agreement, evidence anchoring, governed
memory). Those are infrastructure results and are kept separate from the RSI claims.

## What is public

- Per-seed records for KSR-83 and KSR-86 (`cain42-rsi-datasets`).
- Sealed bundle records and standalone verifiers across seven evidence repositories.
- OMEGA seal records and a standalone seal verifier (`cain-42-verifier-kits`).
- Negative and partial results, including compounding and second-order FAILs.
- This review kit: pinned keys, tamper suite, claim register, reproduction runner.

## What is withheld

- FIRME AI CORPORATION engine source.
- Private signing credentials.
- Some candidate source diffs (IP guard), which makes a few historical bundles non-verifiable in full. Those are
  disclosed as `FAIL` with an explanation, not hidden.

## What the evidence supports

- Record-level authenticity and internal consistency: verifiable from public artifacts.
- Object-level invention and failure-directed learning in KSR-83: supported against the authors' ablations, but not
  against reset, frozen-meta, or 2× compute after correction.
- Reliability of the KSR-83 lineages: supported internally.
- **Not** recursive compounding, **not** positive far transfer, **not** second-order meta-improvement in KSR-83.
- E383 reports positive second-order and transfer results internally, but the engine and scorer are the authors',
  and H8 (external reproduction) is `BLOCKED`.

## What the evidence does not support

- AGI, Level E autonomy, or independent novelty.
- Engine correctness.
- Generalisation beyond constructed benchmarks.
- Any claim of independent review or replication.

## How to challenge it

1. Recompute the published contrasts from the raw per-seed records (`tools/recompute_ksr83.py`).
2. Run the full-profile verifier on a clean clone.
3. Run the A–O tamper suite.
4. Supply your own held-out task set and scorer, and run the design in `RSI_EXPERIMENT_SPEC.md`.
5. Publish the result, positive or negative, in `reviews/`.

A valid seal does not make a scientific claim true. The only thing that can do that is an independent experiment
that survives an attempt to falsify it.
