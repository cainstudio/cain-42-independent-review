#!/usr/bin/env python3
"""KSR-22B selector-signal validation.

Question: does a pre-decision context predict the FUTURE first-order gain of a
mode choice on held-out worlds, better than a difficulty-only baseline?

For every world/generation we branch every available mode from the same state,
then run one further generation with the diagnosis prior and record the future
capability gain. Features are pre-decision only (no branch outcome). The model is
fit on the dev salt and evaluated on a fresh test salt.
"""
import copy
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from statistics import mean, stdev

sys.path.insert(0, "/root/cain-studio-platform")
import numpy as np
import cain.ksr20.engine as E
import cain.ksr21.improver as K

ORIG = K.diagnose
DEV_SALT = "ksr22b-signal-dev-2026-12-07"
TEST_SALT = "ksr22b-signal-test-2026-12-07"
GENS = 10
BUDGET = 180
TRAIN_N = 48
MODES = ("compose", "bank", "shared")


def clone_ctx(ctx):
    return K.Ctx(world=ctx.world, rng=copy.deepcopy(ctx.rng),
                 memory=dict(ctx.memory), negative=set(ctx.negative),
                 bank=list(ctx.bank), bank_cap=ctx.bank_cap)


def forced(mode):
    def f(world, items, dev, bank):
        d = ORIG(world, items, dev, bank)
        d["recommended"] = mode
        return d
    return f


def cap(world, lib):
    return E.capability(world.prims + lib, world.sealed[:TRAIN_N])


def available_modes(world, lib, ctx, gen):
    items = world.prims + lib
    uns = K.unsolved(world, items, world.dev(gen))
    union_t = [(f, t) for f, t in world.dev(gen)] + list(ctx.bank)
    union_h = {E.h(t) for _, t in union_t}
    uns_h = {E.h(t) for _, t in uns}
    pools = {"shared": K._pool_shared(items, uns, uns_h)}
    if ctx.bank:
        pools["bank"] = K._pool_bank(items, ctx.bank, union_h)
        pools["compose"] = K._pool_compose(items, ctx.bank, union_h, ctx.rng)
    return [m for m in MODES if pools.get(m)], {m: len(pools.get(m, [])) for m in MODES}


def run_one(world, lib, ctx, gen, mode, selection=False):
    K.diagnose = forced(mode)
    try:
        bctx = clone_ctx(ctx)
        imp = K.K21Improver(bctx, BUDGET, selection=selection, k_admit=8)
        new, st = imp.run(list(lib), world.dev(gen), gen)
        return new, st, bctx
    finally:
        K.diagnose = ORIG


def prior_mode(world, lib, ctx, gen):
    d = ORIG(world, world.prims + lib, world.dev(gen), ctx.bank)
    modes, _ = available_modes(world, lib, ctx, gen)
    return d["recommended"] if d["recommended"] in modes else modes[0]


def collect_world(args):
    salt, w = args
    world = E.World(salt, w)
    ctx = K.Ctx(world=world, rng=E.rng_for(salt, w, "signal"))
    lib = []
    samples = []
    for g in range(1, GENS + 1):
        d = ORIG(world, world.prims + lib, world.dev(g), ctx.bank)
        modes, pool_sizes = available_modes(world, lib, ctx, g)
        base = cap(world, lib)
        for m in modes:
            new, st, bctx = run_one(world, lib, ctx, g, m)
            after = cap(world, lib + new)
            future = 0.0
            if g < GENS:
                pm = prior_mode(world, lib + new, bctx, g + 1)
                new2, st2, _ = run_one(world, lib + new, bctx, g + 1, pm)
                future = cap(world, lib + new + new2) - after
            else:
                future = after - base
            samples.append({
                "salt": salt, "world": w, "gen": g, "mode": m,
                "features": {
                    "n_unsolved": d["n_unsolved"],
                    "shared_frac": d["shared_frac"],
                    "bank_size": d["bank_size"],
                    "bank_gain": d["bank_gain"],
                    "compose_gain": d["compose_gain"],
                    "pool_size": pool_sizes.get(m, 0),
                    "generation": g,
                },
                "immediate_gain": after - base,
                "future_gain": future,
            })
        # Advance the main trajectory with the diagnosis prior.
        chosen = d["recommended"] if d["recommended"] in modes else modes[0]
        new, st, ctx = run_one(world, lib, ctx, g, chosen)
        lib = lib + new
    return samples


def featurize(s, mode=True):
    f = s["features"]
    x = [f["n_unsolved"], f["shared_frac"], f["bank_size"], f["bank_gain"],
         f["compose_gain"], f["pool_size"], f["generation"]]
    if mode:
        x += [1.0 if s["mode"] == m else 0.0 for m in MODES]
    return x


def fit_and_eval(dev, test):
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.dummy import DummyRegressor
    from scipy import stats

    Xtr = [featurize(s) for s in dev]
    ytr = [s["future_gain"] for s in dev]
    Xte = [featurize(s) for s in test]
    yte = [s["future_gain"] for s in test]

    model = RandomForestRegressor(n_estimators=300, max_depth=4,
                                  min_samples_leaf=5, random_state=0)
    model.fit(Xtr, ytr)
    pred = [float(v) for v in model.predict(Xte)]

    # Difficulty-only baseline: only n_unsolved.
    base = RandomForestRegressor(n_estimators=300, max_depth=3,
                                 min_samples_leaf=5, random_state=0)
    base.fit([[s["features"]["n_unsolved"]] for s in dev], ytr)
    bpred = [float(v) for v in base.predict([[s["features"]["n_unsolved"]] for s in test])]

    def metrics(p):
        rho, pval = stats.spearmanr(p, yte)
        ss_res = sum((a - b) ** 2 for a, b in zip(yte, p))
        ss_tot = sum((a - mean(yte)) ** 2 for a in yte)
        r2 = 1 - ss_res / ss_tot if ss_tot else 0.0
        order = np.argsort(p)
        k = max(1, len(p) // 4)
        low = mean(yte[i] for i in order[:k])
        high = mean(yte[i] for i in order[-k:])
        return {"spearman_rho": float(rho), "p": float(pval), "r2": float(r2),
                "top_quartile_gain": high, "bottom_quartile_gain": low,
                "quartile_lift": high - low}

    # Off-policy mode choice: pick argmax predicted future gain per (world, gen).
    groups = {}
    for i, s in enumerate(test):
        groups.setdefault((s["world"], s["gen"]), []).append(i)
    policy, prior, oracle = [], [], []
    for key, idxs in groups.items():
        best_i = max(idxs, key=lambda i: pred[i])
        policy.append(test[best_i]["future_gain"])
        prior_i = next((i for i in idxs if test[i]["mode"] == "shared"), idxs[0])
        # The main trajectory used the diagnosis prior; approximate it by the
        # shared mode when present, else the first available mode.
        prior.append(test[prior_i]["future_gain"])
        oracle.append(max(test[i]["future_gain"] for i in idxs))
    diffs = [a - b for a, b in zip(policy, prior)]
    return {
        "n_train": len(dev), "n_test": len(test),
        "model": metrics(pred),
        "difficulty_baseline": metrics(bpred),
        "policy_future_gain": mean(policy),
        "prior_future_gain": mean(prior),
        "oracle_future_gain": mean(oracle),
        "policy_minus_prior": mean(diffs),
        "policy_minus_prior_sd": stdev(diffs) if len(diffs) > 1 else 0.0,
        "policy_minus_prior_p": float(2 * stats.t.sf(
            abs(mean(diffs) / (stdev(diffs) / math.sqrt(len(diffs)))), len(diffs) - 1))
        if len(diffs) > 1 and stdev(diffs) > 0 else 1.0,
    }


def main():
    n_dev = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    n_test = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    with ProcessPoolExecutor(min(6, max(n_dev, n_test))) as ex:
        dev = list(ex.map(collect_world, [(DEV_SALT, w) for w in range(n_dev)]))
        test = list(ex.map(collect_world, [(TEST_SALT, w) for w in range(n_test)]))
    dev = [s for rows in dev for s in rows]
    test = [s for rows in test for s in rows]
    out = {"dev_salt": DEV_SALT, "test_salt": TEST_SALT,
           "n_dev_worlds": n_dev, "n_test_worlds": n_test,
           "generations": GENS, **fit_and_eval(dev, test)}
    print(json.dumps(out, indent=1))
    with open("/tmp/opencode/ksr22b_signal_results.json", "w") as f:
        json.dump({"summary": out, "dev_samples": dev, "test_samples": test}, f, indent=1)


if __name__ == "__main__":
    main()
