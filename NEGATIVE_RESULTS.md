# Negative and partial results

A review kit that only shows wins is not a review kit. These findings are part of the public record and must remain
visible.

## KSR-83 (record published; official seal `OMEGA-000002051` **DENIED**)

The earlier label `OMEGA-000002016` was never issued for KSR-83 (it belongs to KSR-46). The official
record is a signed denial at the `verifier` stage, not an approval.

| Objective | Published verdict |
|---|---|
| autonomous primitive invention | PASS |
| new object-level capability | PASS |
| failure-directed invention | PARTIAL |
| research efficiency | **FAIL** — cost per admitted primitive 1.14× frozen baseline (rule ≤ 0.8) |
| second-order meta-improvement | **FAIL** — headroom +0.0069 < 0.10; preregistered BLOCKED |
| knowledge inheritance | PASS |
| cross-domain transfer | **FAIL** — S3 far transfer −0.047 vs frozen, n.s. |
| generational compounding | **FAIL** — late − early −0.225; not better than reset (+0.020, n.s.) |
| anti-plateau effectiveness | PARTIAL |
| reliability | PASS |
| independent novelty | **PENDING** |
| independent reproduction | **PENDING** |

Honest headline from the record: object-level invention and failure-directed learning are causally demonstrated
internally; second-order recursive meta-improvement is **not**.

## E383 (closed-loop meta-RSI and Python AST repair)

- H5 (real Python AST repair): `20/20` vs random `17/20`, `holm_p = 0.250437` → **NOT SUPPORTED** at the stated
  threshold.
- H8 (external reproduction): **BLOCKED** (`READY_FOR_EXTERNAL_REPRODUCTION`).
- Engine source withheld; tasks and verifier written by the same team.
- One CPU host, 0 GPUs, 0 paid model calls, 0 weight updates. This bounds what "improvement" can mean.
- Overall verdict: `CLOSED_LOOP_META_RSI_AND_PYTHON_AST_REPAIR_PARTIAL` (6/7 testable hypotheses supported, H8
  blocked).

## Cross-study conflict

KSR-83 reports cross-domain transfer as a failure. E383 H6 reports `4/4` positive non-identity transfers. Both are
public. This kit does **not** reconcile them by choosing the flattering one. A reviewer should treat the transfer
claim as `CONFLICTING / NOT-REPRODUCED` until an independent, preregistered, cross-domain test resolves it.

## Withdrawn or corrected records

- E295 was withdrawn before publication (unsound candidate filter) and is retained as a record, not cited as
  evidence.
- E165 withholds two candidate source diffs under IP rules; its public verifier cannot pass in full. This is a
  disclosed `FAIL`, not hidden.
- E148 is sealed NO because its agent source was withdrawn from public serving.

## Rule

Corrections supersede; they do not rewrite. Historical negative results stay in the public record with the same
prominence as positive ones.
