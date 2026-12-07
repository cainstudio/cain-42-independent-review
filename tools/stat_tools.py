#!/usr/bin/env python3
"""Dependency-free statistical checks used by the independent review kit.

Implements, with the Python standard library only:

* paired t test (two-sided p from the Student t distribution)
* Cohen's dz effect size
* Holm-Bonferroni multiple-comparison correction
* seeded percentile bootstrap confidence interval
* exact two-sided sign test
* a small power calculation for a paired design

These are the same primitives a reviewer needs to recompute the published
paired contrasts from raw per-seed records.  They do not validate a claim by
themselves; they only stop a summary from hiding an unreproducible number.
"""
from __future__ import annotations

import json
import math
import random
import sys


def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 200, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, MAXIT):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < EPS:
            break
    return h


def betainc(a, b, x):
    """Regularized incomplete beta I_x(a,b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_beta = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    front = math.exp(ln_beta)  # 1/Beta(a,b)
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(a * math.log(x) + b * math.log1p(-x) - ln_beta) * _betacf(a, b, x) / a
    return 1.0 - math.exp(b * math.log1p(-x) + a * math.log(x) - ln_beta) * _betacf(b, a, 1.0 - x) / b


def t_sf_two_sided(t, df):
    """Two-sided p-value for Student t."""
    if df <= 0:
        return float("nan")
    x = df / (df + t * t)
    return betainc(df / 2.0, 0.5, x)


def paired_t(a, b):
    if len(a) != len(b) or len(a) < 2:
        raise ValueError("paired samples must have equal length >= 2")
    d = [x - y for x, y in zip(a, b)]
    m, s = mean(d), sd(d)
    if s == 0:
        return {"n": len(d), "mean_diff": m, "sd_diff": 0.0, "t": float("inf") if m else 0.0,
                "df": len(d) - 1, "p": 0.0 if m else 1.0, "dz": float("inf") if m else 0.0}
    t = m / (s / math.sqrt(len(d)))
    return {"n": len(d), "mean_diff": m, "sd_diff": s, "t": t, "df": len(d) - 1,
            "p": t_sf_two_sided(t, len(d) - 1), "dz": m / s}


def holm(pvals):
    """Holm-Bonferroni adjusted p-values, preserving input order."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adjusted = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * pvals[i])
        adjusted[i] = min(1.0, running)
    return adjusted


def bootstrap_ci(xs, reps=10000, alpha=0.05, seed=0):
    if not xs:
        raise ValueError("empty sample")
    rng = random.Random(seed)
    n = len(xs)
    stats = sorted(mean([xs[rng.randrange(n)] for _ in range(n)]) for _ in range(reps))
    lo = stats[int((alpha / 2) * reps)]
    hi = stats[min(reps - 1, int((1 - alpha / 2) * reps))]
    return {"mean": mean(xs), "ci95": [lo, hi], "reps": reps, "seed": seed}


def sign_test(xs):
    """Exact two-sided sign test against median 0 (ties dropped)."""
    pos = sum(1 for x in xs if x > 0)
    neg = sum(1 for x in xs if x < 0)
    n = pos + neg
    if n == 0:
        return {"n": 0, "pos": 0, "neg": 0, "p": 1.0}
    k = min(pos, neg)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    return {"n": n, "pos": pos, "neg": neg, "p": min(1.0, 2 * tail)}


def paired_power(dz, n, alpha=0.05):
    """Approximate two-sided power for a paired design (normal approximation)."""
    if n < 2:
        return 0.0
    ncp = abs(dz) * math.sqrt(n)
    z = 1.959963984540054  # two-sided 0.05
    # P(|Z+ncp| > z) with Z standard normal
    phi = lambda v: 0.5 * (1 + math.erf(v / math.sqrt(2)))
    return phi(-z - ncp) + (1 - phi(z - ncp))


def _demo():
    rng = random.Random(42)
    base = [rng.gauss(0.30, 0.15) for _ in range(20)]
    arm = [b + rng.gauss(0.12, 0.18) for b in base]
    res = paired_t(arm, base)
    res["bootstrap_arm"] = bootstrap_ci(arm, seed=42)
    res["sign_test"] = sign_test([a - b for a, b in zip(arm, base)])
    res["holm_demo"] = holm([res["p"], 0.04, 0.20])
    res["power_at_n20"] = paired_power(res["dz"], 20)
    print(json.dumps(res, indent=1))
    return 0


def _main(argv):
    if not argv or argv[0] == "demo":
        return _demo()
    if argv[0] == "paired":
        # paired JSON: {"a": [...], "b": [...]}
        data = json.load(open(argv[1]))
        print(json.dumps(paired_t(data["a"], data["b"]), indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
