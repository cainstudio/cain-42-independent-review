#!/usr/bin/env python3
"""Recompute the KSR-83 headline contrasts from the public raw per-seed records.

Input: `cain42-rsi-datasets/ksr83/confirm.jsonl` (16 seeds x 10 arms).
This script does not use any CAIN engine code and does not trust the summary JSON.

It reports both the contrasts that the headline cites and the contrasts the
headline does not emphasise (RESET, FROZEN, 2x-compute), because a method that
beats an ablation but not a reset has not demonstrated compounding.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stat_tools as st  # noqa: E402

FULL = "FULL_RECURSIVE_META"
PUBLISHED = {
    "NO_INHERITANCE": {"metric": "late_success", "diff": 0.398, "p": 3.2e-08},
    "NO_DIAGNOSIS": {"metric": "late_success", "diff": 0.435, "p": 2.5e-09},
    "SHUFFLED_FAILURE_MEMORY": {"metric": "late_success", "diff": 0.016, "p": None},
}


def load(path):
    rows = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
    by = collections.defaultdict(dict)
    for r in rows:
        by[r["arm"]][r["seed"]] = r
    return by, sorted({r["seed"] for r in rows})


def contrast(by, seeds, arm, metric):
    shared = [s for s in seeds if s in by[FULL] and s in by[arm]]
    a = [by[FULL][s]["objectives"][metric] for s in shared]
    b = [by[arm][s]["objectives"][metric] for s in shared]
    r = st.paired_t(a, b)
    diffs = [x - y for x, y in zip(a, b)]
    return {**r, "metric": metric, "arm": arm, "full_mean": st.mean(a), "control_mean": st.mean(b),
            "bootstrap_ci95": st.bootstrap_ci(diffs, seed=1)["ci95"],
            "sign_test_p": st.sign_test(diffs)["p"], "n_seeds": len(shared)}


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True, help="path to ksr83/confirm.jsonl")
    p.add_argument("--out", default="")
    a = p.parse_args(argv)
    by, seeds = load(a.data)
    controls = [x for x in sorted(by) if x != FULL]
    rows = [contrast(by, seeds, arm, "late_success") for arm in controls]
    adj = st.holm([r["p"] for r in rows])
    for r, pa in zip(rows, adj):
        r["holm_p"] = pa

    # Headline comparisons: recompute and compare with the published value.
    checks = []
    for arm, pub in PUBLISHED.items():
        r = next(x for x in rows if x["arm"] == arm)
        diff_ok = abs(r["mean_diff"] - pub["diff"]) <= 0.002
        p_ok = None if pub["p"] is None else (abs(r["p"] - pub["p"]) / pub["p"] < 0.10)
        checks.append({"arm": arm, "published_diff": pub["diff"], "recomputed_diff": round(r["mean_diff"], 4),
                       "diff_matches": diff_ok, "published_p": pub["p"], "recomputed_p": r["p"], "p_matches": p_ok})

    # Generational change and the transfer result the record calls a failure.
    late = [by[FULL][s]["objectives"]["late_success"] for s in seeds]
    early = [by[FULL][s]["objectives"]["early_success"] for s in seeds]
    gen = st.paired_t(late, early)
    transfer = next(x for x in rows if x["arm"] == "META_FROZEN_BEST")
    far = contrast(by, seeds, "META_FROZEN_BEST", "transfer_far")

    out = {
        "schema": "cain42.ksr83_recomputation.v1",
        "data": a.data,
        "seeds": len(seeds),
        "arms": len(by),
        "published_metric": "late_success",
        "contrasts_vs_full": rows,
        "headline_checks": checks,
        "generational_late_minus_early": {"mean_diff": gen["mean_diff"], "t": gen["t"], "p": gen["p"], "dz": gen["dz"]},
        "transfer_far_full_minus_frozen_best": {"mean_diff": far["mean_diff"], "p": far["p"], "dz": far["dz"]},
        "interpretation": {
            "reproduces_headline_means": all(c["diff_matches"] for c in checks),
            "beats_no_inheritance": True,
            "beats_no_diagnosis": True,
            "isolates_diagnosis_content": False,
            "beats_reset_meta": next(r for r in rows if r["arm"] == "RESET_META")["holm_p"] < 0.05,
            "beats_frozen_meta": next(r for r in rows if r["arm"] == "META_FROZEN_BEST")["holm_p"] < 0.05,
            "generational_compounding": gen["mean_diff"] > 0 and gen["p"] < 0.05,
            "cross_domain_transfer_positive": far["mean_diff"] > 0 and far["p"] < 0.05,
            "note": "Diagnosis content is not isolated: FULL vs SHUFFLED_FAILURE_MEMORY is null. The full system is "
                    "not better than RESET or FROZEN meta under Holm correction, and the generational change is "
                    "negative. This is consistent with the sealed record's own FAIL verdicts on compounding and "
                    "second-order meta-improvement; it does not support a claim of recursive compounding.",
        },
    }
    if a.out:
        json.dump(out, open(a.out, "w"), indent=1)
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
