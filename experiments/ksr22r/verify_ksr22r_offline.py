#!/usr/bin/env python3
"""Offline verifier for KSR-22R. No CAIN engine import. No network."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

HYP = {
    "H1_cfa_vs_prior": ("CFA", "PRIOR", "heldout"),
    "H3_cfa_vs_compute": ("CFA", "COMPUTE_MATCHED", "heldout"),
    "H4_cfa_vs_random": ("CFA", "RANDOM_ADMIT", "heldout"),
    "H6_compounding": ("CFA", None, "lateearly"),
    "H7_cfa_vs_frozen": ("CFA", "FROZEN", "heldout"),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(hashes):
    level = list(hashes)
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [sha((level[i] + level[i + 1]).encode()) for i in range(0, len(level), 2)]
    return level[0]


def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def t_cdf(t, df):
    if t == 0:
        return 0.5
    if t < 0:
        return 1 - t_cdf(-t, df)
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    n = 2000
    h = t / n
    s = 0.0
    for i in range(n + 1):
        x = i * h
        w = 1 if i in (0, n) else (4 if i % 2 else 2)
        s += w * (1 + x * x / df) ** (-(df + 1) / 2)
    return 0.5 + c * s * h / 3


def p_two(t, df):
    return 2 * (1 - t_cdf(abs(t), df))


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    m, s = mean(d), sd(d)
    se = s / math.sqrt(len(d))
    t = m / se if se else 0.0
    return {"mean": m, "p": p_two(t, len(d) - 1)}


def corr(xs, ys):
    n = len(xs)
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx and dy else 0.0


def resid(y, z):
    mz, my = mean(z), mean(y)
    vz = sum((x - mz) ** 2 for x in z)
    b = sum((x - mz) * (v - my) for x, v in zip(z, y)) / vz if vz else 0.0
    return [v - my - b * (x - mz) for x, v in zip(z, y)]


def partial_r(x, y, z):
    return corr(resid(x, z), resid(y, z))


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []

    def add(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    entries = []
    for line in (d / "MANIFEST.sha256").read_text().splitlines():
        if line.strip():
            h, n = line.split("  ", 1)
            entries.append((h, n))
    add("manifest_files_present", all((d / n).exists() for _, n in entries))
    add("manifest_hashes_match", all(sha((d / n).read_bytes()) == h for h, n in entries))
    add("merkle_root_matches", merkle([h for h, _ in entries]) == (d / "MERKLE_ROOT.txt").read_text().strip())

    res = json.loads((d / "RESULTS.json").read_text())
    add("status_line", res["status_line"] ==
        "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
    add("preregistration_hash", sha((d / "PREREGISTRATION.json").read_bytes()) ==
        res["provenance"]["preregistration_sha256"])
    commit = json.loads((d / "SALT_COMMITMENT.json").read_text())
    add("salt_commitment", sha(res["provenance"]["salt_revealed"].encode()) == commit["sha256"])
    add("no_external_review", res["provenance"]["external_review"] == "NOT OBTAINED")
    add("no_external_replication", res["provenance"]["external_replication"] == "NONE")

    raw = res["raw_runs"]
    for name, (a, b, mode) in HYP.items():
        if mode == "heldout":
            got = paired([r["heldout"] for r in raw[a]], [r["heldout"] for r in raw[b]])
        else:
            def le(arm):
                return [mean(r["curve"][-2:]) - mean(r["curve"][:2]) for r in raw[arm]]
            vals = le(a)
            m, s = mean(vals), sd(vals)
            se = s / math.sqrt(len(vals))
            t = m / se if se else 0.0
            got = {"mean": m, "p": p_two(t, len(vals) - 1)}
        pub = res["tests"][name]
        add(f"{name}:mean_diff", abs(got["mean"] - pub["mean_diff"]) < 1e-9,
            f"{got['mean']:.12f} vs {pub['mean_diff']:.12f}")
        add(f"{name}:p", abs(got["p"] - pub["p_two_sided"]) < 1e-6,
            f"{got['p']:.3e} vs {pub['p_two_sided']:.3e}")

    # H2 relative capability per evaluation
    cpe = {a: [r["heldout"] / max(r["evals"], 1) for r in raw[a]] for a in ("CFA", "PRIOR")}
    rel = [(c - p) / p if p else 0.0 for c, p in zip(cpe["CFA"], cpe["PRIOR"])]
    add("H2_mean_relative_diff", abs(mean(rel) - res["tests"]["H2_capability_per_eval"]["mean_relative_diff"]) < 1e-12)

    # H5 partial correlation
    obs = res["signal_records"]
    pr_val = partial_r([o["val"] for o in obs], [o["future"] for o in obs], [o["difficulty"] for o in obs])
    add("H5_partial_r_val", abs(pr_val - res["tests"]["H5_signal_gate"]["partial_r_val"]) < 1e-6,
        f"{pr_val:.9f} vs {res['tests']['H5_signal_gate']['partial_r_val']:.9f}")

    ok = all(c["ok"] for c in checks)
    print(json.dumps({"status": "PASS" if ok else "FAIL", "checks": checks}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
