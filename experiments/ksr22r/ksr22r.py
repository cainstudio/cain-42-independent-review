#!/usr/bin/env python3
"""KSR-22R: candidate-level cross-fitted admission (CFA) with a signal gate.

The question is not "is the arm score higher?" but "does the validation score
predict realized future gain after controlling for generation difficulty?"
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ksr22"))
import ksr22 as K  # noqa: E402

SEEDS = list(range(3001, 3151))
SESOI = 0.05
ARMS = ["CFA", "PRIOR", "CHARGED_PROBE", "FROZEN", "RANDOM_ADMIT",
        "COMPUTE_MATCHED", "CFA_NO_VALIDATION", "CFA_SHUFFLED_VALIDATION"]


def salt_rng(salt, seed):
    h = int(hashlib.sha256(f"{salt}:{seed}".encode()).hexdigest()[:16], 16)
    return random.Random(h)


def lib_success(library, tasks):
    hits = 0
    for t in tasks:
        for m in library:
            if K.consistent(m, t["train"]):
                if K.query_ok(m, t["query"]):
                    hits += 1
                break
    return hits / len(tasks)


def gain(m, tasks):
    return sum(1 for t in tasks if K.consistent(m, t["train"]) and K.query_ok(m, t["query"]))


def depth(m):
    return len(K.MECHS[m])


def fit_gain(m, tasks):
    return sum(1 for t in tasks if K.consistent(m, t["train"][:3]))


def val_gain(m, tasks):
    n = 0
    for t in tasks:
        if not K.consistent(m, t["train"][:3]):
            continue
        if K.consistent(m, t["train"][3:]) and K.query_ok(m, t["query"]):
            n += 1
    return n


def val_gain_shuffled(m, tasks):
    n = 0
    for i, t in enumerate(tasks):
        if not K.consistent(m, t["train"][:3]):
            continue
        other = tasks[(i + 1) % len(tasks)]
        if K.consistent(m, other["train"][3:]) and K.query_ok(m, other["query"]):
            n += 1
    return n


def run(arm, seed, salt):
    rng = salt_rng(salt, seed)
    library = set()
    curve = []
    evals = 0
    signal = []
    for g in range(K.GENS):
        fam = K.GEN_FAMILY[g]
        nxt = K.GEN_FAMILY[g + 1] if g + 1 < K.GENS else K.GEN_FAMILY[-1]
        dev = [K.make_task(rng, fam, f"d{g}-{i}") for i in range(K.TASKS)]
        probe = [K.make_task(rng, fam, f"p{g}-{i}") for i in range(6)]
        future = [K.make_task(rng, nxt, f"f{g}-{i}") for i in range(6)]
        pool = [m for m in range(len(K.MECHS)) if m not in library]

        if arm == "FROZEN":
            pass
        else:
            fit_scores = {m: fit_gain(m, dev) for m in pool}
            evals += len(pool) * len(dev)
            if arm in ("CFA", "CFA_SHUFFLED_VALIDATION"):
                top = sorted(pool, key=lambda m: (-fit_scores[m], m))[:6]
                scorer = val_gain if arm == "CFA" else val_gain_shuffled
                vs = {m: scorer(m, dev) for m in top}
                evals += len(top) * len(dev)
                admitted = [m for m in top if vs[m] >= 1]
                library.update(admitted)
                if arm == "CFA":
                    base = set(library)
                    with_all = lib_success(base, future)
                    for m in admitted:
                        without = lib_success(base - {m}, future)
                        signal.append({"fit": fit_scores[m] / len(dev),
                                       "val": vs[m] / len(dev),
                                       "future": with_all - without,
                                       "difficulty": without})
            elif arm == "CFA_NO_VALIDATION":
                top = sorted(pool, key=lambda m: (-fit_scores[m], m))[:6]
                library.update(top)
            elif arm == "PRIOR":
                def prior(m):
                    return (0.0 if m in library else 1.0) - 0.2 * depth(m)
                top = sorted(pool, key=lambda m: (-prior(m), m))[:6]
                evals += len(pool)
                library.update(top)
            elif arm == "CHARGED_PROBE":
                by_fit = sorted(pool, key=lambda m: (-fit_scores[m], m))[:6]
                by_novel = sorted(pool, key=lambda m: (0 if m in library else -1, depth(m), m))[:6]
                fscore = sum(val_gain(m, dev) for m in by_fit)
                nscore = sum(val_gain(m, dev) for m in by_novel)
                evals += (len(by_fit) + len(by_novel)) * len(dev)
                library.update(by_fit if fscore >= nscore else by_novel)
            elif arm == "COMPUTE_MATCHED":
                top = sorted(pool, key=lambda m: (-fit_scores[m], m))[:12]
                evals += len(top) * len(dev)
                library.update(top[:6])
            elif arm == "RANDOM_ADMIT":
                evals += len(pool) * len(dev)
                library.update(rng.sample(pool, min(6, len(pool))))

        curve.append(lib_success(library, probe))

    test = [K.make_task(rng, K.TEST_FAMILY, f"t-{i}") for i in range(20)]
    heldout = lib_success(library, test)
    return {"arm": arm, "seed": seed, "curve": curve, "heldout": heldout,
            "evals": evals, "library": len(library), "signal": signal}


def mean(xs):
    return sum(xs) / len(xs)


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


def r2(y, predictors):
    # OLS R^2 with an intercept via normal equations (small p)
    import itertools
    n = len(y)
    my = mean(y)
    X = [[1.0] + [p[i] for p in predictors] for i in range(n)]
    p = len(X[0])
    XtX = [[sum(X[i][a] * X[i][b] for i in range(n)) for b in range(p)] for a in range(p)]
    Xty = [sum(X[i][a] * (y[i] - my) for i in range(n)) for a in range(p)]
    # Gaussian elimination
    A = [row[:] + [Xty[a]] for a, row in enumerate(XtX)]
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(A[r][c]))
        A[c], A[piv] = A[piv], A[c]
        if abs(A[c][c]) < 1e-12:
            continue
        for r in range(p):
            if r != c:
                f = A[r][c] / A[c][c]
                for k in range(c, p + 1):
                    A[r][k] -= f * A[c][k]
    beta = [A[i][p] / A[i][i] if abs(A[i][i]) > 1e-12 else 0.0 for i in range(p)]
    pred = [sum(beta[a] * X[i][a] for a in range(p)) for i in range(n)]
    ss_res = sum((y[i] - my - pred[i]) ** 2 for i in range(n))
    ss_tot = sum((v - my) ** 2 for v in y)
    return 1 - ss_res / ss_tot if ss_tot else 0.0


def paired(a, b):
    t = K.stats.paired_t_test(a, b)
    t["mean_diff"] = K.stats.mean([x - y for x, y in zip(a, b)])
    t["ci95_t"] = K.stats.t_ci(a, b)
    t["dz"] = K.stats.effect_size_dz(a, b)
    return t


def main():
    salt = Path(sys.argv[1]).read_text().strip() if len(sys.argv) > 1 else Path("/tmp/ksr22r_salt.txt").read_text().strip()
    runs = {arm: [run(arm, s, salt) for s in SEEDS] for arm in ARMS}
    held = {a: [r["heldout"] for r in runs[a]] for a in ARMS}
    evals = {a: [r["evals"] for r in runs[a]] for a in ARMS}

    def late(a):
        return [mean(r["curve"][-2:]) for r in runs[a]]

    def early(a):
        return [mean(r["curve"][:2]) for r in runs[a]]

    tests = {
        "H1_cfa_vs_prior": paired(held["CFA"], held["PRIOR"]),
        "H3_cfa_vs_compute": paired(held["CFA"], held["COMPUTE_MATCHED"]),
        "H4_cfa_vs_random": paired(held["CFA"], held["RANDOM_ADMIT"]),
        "H6_compounding": paired(late("CFA"), early("CFA")),
        "H7_cfa_vs_frozen": paired(held["CFA"], held["FROZEN"]),
    }
    # capability per evaluation, relative
    cfa_cpe = [h / max(e, 1) for h, e in zip(held["CFA"], evals["CFA"])]
    prior_cpe = [h / max(e, 1) for h, e in zip(held["PRIOR"], evals["PRIOR"])]
    rel = [(c - p) / p if p else 0.0 for c, p in zip(cfa_cpe, prior_cpe)]
    tests["H2_capability_per_eval"] = {
        "mean_relative_diff": mean(rel),
        "ci95": K.stats.t_ci(rel, [0.0] * len(rel)),
        "p_two_sided": K.stats.one_sample_t_test(rel)["p_two_sided"],
        "sesoi": 0.10,
        "decision": "SUPPORTED" if mean(rel) >= 0.10 and K.stats.one_sample_t_test(rel)["p_two_sided"] < 0.05 else "NOT SUPPORTED",
    }
    pv = [v["p_two_sided"] for k, v in tests.items() if k != "H2_capability_per_eval"]
    for k, h in zip([k for k in tests if k != "H2_capability_per_eval"], K.stats.holm(pv)):
        tests[k]["p_holm"] = h
        tests[k]["sesoi"] = SESOI
        tests[k]["decision"] = K.stats.decide(tests[k]["mean_diff"], h, SESOI, len(SEEDS),
                                              tests[k].get("sd_diff") or 0.0)

    # signal gate
    obs = [o for r in runs["CFA"] for o in r["signal"]]
    val = [o["val"] for o in obs]
    fit = [o["fit"] for o in obs]
    fut = [o["future"] for o in obs]
    dif = [o["difficulty"] for o in obs]
    pr_val = partial_r(val, fut, dif)
    pr_fit = partial_r(fit, fut, dif)
    rng = random.Random(4242)
    boot = []
    for _ in range(2000):
        idx = [rng.randrange(len(obs)) for _ in range(len(obs))]
        boot.append(partial_r([val[i] for i in idx], [fut[i] for i in idx], [dif[i] for i in idx]) -
                    partial_r([fit[i] for i in idx], [fut[i] for i in idx], [dif[i] for i in idx]))
    p_signal = sum(1 for b in boot if b <= 0) / len(boot)
    r2_base = r2(fut, [dif])
    r2_val = r2(fut, [dif, val])
    r2_fit = r2(fut, [dif, fit])
    tests["H5_signal_gate"] = {
        "n_observations": len(obs),
        "partial_r_val": pr_val, "partial_r_fit": pr_fit, "diff": pr_val - pr_fit,
        "p_bootstrap_one_sided": p_signal,
        "r2_difficulty_only": r2_base, "r2_plus_val": r2_val, "r2_plus_fit": r2_fit,
        "incremental_r2_val": r2_val - r2_base, "incremental_r2_fit": r2_fit - r2_base,
        "decision": "CONFIRMED" if pr_val > 0 and p_signal < 0.05 else "NOT SUPPORTED",
    }

    slopes = {}
    for a in ARMS:
        vals = []
        for r in runs[a]:
            c = r["curve"]
            n = len(c)
            mx = (n - 1) / 2
            my = mean(c)
            vals.append(sum((i - mx) * (y - my) for i, y in enumerate(c)) /
                        sum((i - mx) ** 2 for i in range(n)))
        slopes[a] = {"mean_slope": mean(vals), "positive_seeds": sum(1 for v in vals if v > 0), "n": len(vals)}

    out = {
        "schema": "cain42.ksr22r.results.v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
        "provenance": {
            "salt_commitment_sha256": json.loads((HERE / "SALT_COMMITMENT.json").read_text())["sha256"],
            "salt_revealed": salt,
            "preregistration_sha256": hashlib.sha256((HERE / "PREREGISTRATION.json").read_bytes()).hexdigest(),
            "seeds": SEEDS, "generations": K.GENS, "arms": ARMS,
            "external_review": "NOT OBTAINED", "external_replication": "NONE",
        },
        "summary": {a: {"heldout_mean": mean(held[a]), "heldout_sd": K.stats.sd(held[a]),
                        "evals_mean": mean(evals[a]),
                        "capability_per_eval": mean([h / max(e, 1) for h, e in zip(held[a], evals[a])]),
                        "curve_mean": [mean([r["curve"][g] for r in runs[a]]) for g in range(K.GENS)],
                        "library_mean": mean([r["library"] for r in runs[a]])}
                    for a in ARMS},
        "tests": tests,
        "slopes": slopes,
        "signal_observations": len(obs),
        "signal_records": obs,
        "raw_runs": {a: [{"seed": r["seed"], "heldout": r["heldout"], "curve": r["curve"],
                          "evals": r["evals"], "library": r["library"]}
                         for r in runs[a]] for a in ARMS},
        "headline": {},
    }
    h = out["headline"]
    for k in ("H1_cfa_vs_prior", "H3_cfa_vs_compute", "H4_cfa_vs_random",
              "H6_compounding", "H7_cfa_vs_frozen"):
        h[k] = "SUPPORTED" if tests[k]["p_holm"] < 0.05 and tests[k]["mean_diff"] >= SESOI else "NOT SUPPORTED"
    h["H2_capability_per_eval"] = tests["H2_capability_per_eval"]["decision"]
    h["H5_signal_gate"] = tests["H5_signal_gate"]["decision"]
    (HERE / "RESULTS.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"headline": h,
                      "tests": {k: {"diff": round(v.get("mean_diff", v.get("diff", 0)), 4),
                                    "p": round(v.get("p_holm", v.get("p_two_sided", v.get("p_bootstrap_one_sided", 1))), 6),
                                    "decision": v["decision"]} for k, v in tests.items()},
                      "heldout": {k: round(v["heldout_mean"], 4) for k, v in out["summary"].items()},
                      "cpe": {k: round(v["capability_per_eval"], 6) for k, v in out["summary"].items()},
                      "signal": {k: (round(v, 4) if isinstance(v, float) else v)
                                 for k, v in tests["H5_signal_gate"].items()}}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
