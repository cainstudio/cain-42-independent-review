#!/usr/bin/env python3
"""Package KSR-22R: report, salt reveal, manifest, Merkle root, index, signature."""
from __future__ import annotations

import base64
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REG = ROOT / "private" / "signing-keys" / "KEY_REGISTRY.private.json"
DOMAIN = "cain42.evidence.bundle.v1"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def canonical(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def merkle(hashes):
    level = list(hashes)
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256((level[i] + level[i + 1]).encode()).hexdigest()
                 for i in range(0, len(level), 2)]
    return level[0]


def key():
    reg = json.loads(REG.read_text())
    meta = next(m for m in reg["active"] if m["id"] == "cain42/evidence/2026-12")
    k = serialization.load_pem_private_key((ROOT / meta["private_path"]).read_bytes(), password=None)
    pub = k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    assert base64.b64encode(pub).decode() == meta["public_key_b64"]
    return meta, k


def main():
    salt = Path("/tmp/ksr22r_salt.txt").read_text().strip()
    (HERE / "REVEALED_SALT.json").write_text(json.dumps({
        "schema": "cain42.ksr22r.revealed_salt.v1", "salt": salt,
        "commitment_sha256": json.loads((HERE / "SALT_COMMITMENT.json").read_text())["sha256"],
        "revealed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }, indent=1) + "\n")

    r = json.loads((HERE / "RESULTS.json").read_text())
    s = r["summary"]
    t = r["tests"]
    sig = t["H5_signal_gate"]

    L = []
    L.append("# KSR-22R — candidate-level cross-fitted admission and the signal gate\n")
    L.append(f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}  ")
    L.append("Status: **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**\n")
    L.append("## Verdict\n")
    L.append("**The selector-signal gate FAILS.** Validation score does not predict realized "
             "future gain once generation difficulty is controlled (partial r = "
             f"{sig['partial_r_val']:+.4f}, bootstrap p = {sig['p_bootstrap_one_sided']:.3f}). "
             "The CFA arm is worse than the diagnosis prior, and random admission achieves the "
             "highest held-out coverage. This is a negative result for candidate-level validation "
             "on this substrate.\n")
    L.append("## Arms (held-out family 4, 150 seeds)\n")
    L.append("| Arm | Held-out | Evals | Capability/eval | Library |")
    L.append("|---|---:|---:|---:|---:|")
    for a, v in sorted(s.items(), key=lambda kv: -kv[1]["heldout_mean"]):
        L.append(f"| {a} | {v['heldout_mean']:.4f} | {v['evals_mean']:.0f} | "
                 f"{v['capability_per_eval']:.6f} | {v['library_mean']:.1f} |")
    L.append("\n## Hypotheses\n")
    L.append("| ID | Contrast | Δ | p (Holm) | Verdict |")
    L.append("|---|---|---:|---:|---|")
    for k in ("H1_cfa_vs_prior", "H3_cfa_vs_compute", "H4_cfa_vs_random",
              "H6_compounding", "H7_cfa_vs_frozen"):
        v = t[k]
        L.append(f"| {k} | {k.replace('_', ' ')} | {v['mean_diff']:+.4f} | {v['p_holm']:.2e} | **{v['decision']}** |")
    L.append(f"| H2 | CFA capability per evaluation vs prior | {t['H2_capability_per_eval']['mean_relative_diff']:+.3%} | {t['H2_capability_per_eval']['p_two_sided']:.3f} | **{t['H2_capability_per_eval']['decision']}** |")
    L.append(f"| H5 | signal gate | partial r {sig['partial_r_val']:+.4f} | {sig['p_bootstrap_one_sided']:.3f} | **{sig['decision']}** |")
    L.append("\n## Signal gate detail\n")
    L.append(f"- Observations: **{sig['n_observations']}** candidate-generation records.")
    L.append(f"- Partial r(validation, future | difficulty) = **{sig['partial_r_val']:+.4f}**.")
    L.append(f"- Partial r(fit, future | difficulty) = **{sig['partial_r_fit']:+.4f}**.")
    L.append(f"- R² difficulty only = {sig['r2_difficulty_only']:.4f}; + validation = {sig['r2_plus_val']:.4f}; incremental = **{sig['incremental_r2_val']:+.4f}**.")
    L.append("- A valid selector must beat the difficulty-only baseline. This one does not.\n")
    L.append("## Why the CFA arm lost\n")
    L.append("Within-task cross-fitting filters aliases, but it also **rejects most candidates**, so "
             "the library grows more slowly than the prior or random admission. On this substrate, "
             "held-out coverage is dominated by how many correct mechanisms were admitted, not by "
             "the precision of admission. `RANDOM_ADMIT` is the highest arm for exactly that reason. "
             "The result is a coverage/precision tradeoff, not a second-order gain.\n")
    L.append("## Corrections made during this run (disclosed)\n")
    L.append("1. Cross-fitting was initially applied across *different hidden tasks*, which is "
             "ill-posed for task-specific mechanisms. It was corrected to within-task cross-fitting.")
    L.append("2. The future-gain calculation initially compared a library containing the candidate "
             "with itself, giving zero for every observation. It now removes the candidate for the "
             "counterfactual baseline.")
    L.append("3. The held-out family is never used before the final test; the future probe at the "
             "last generation uses family 3, not family 4.\n")
    L.append("## What this establishes\n")
    L.append("- Inheritance/coverage works: CFA > FROZEN and the curve rises (first-order accumulation).")
    L.append("- Candidate-level validation does **not** predict future gain here, and is worse than "
             "the prior on held-out capability and capability per evaluation.")
    L.append("- No second-order RSI. No Level E. No AGI. No independent replication.\n")
    L.append("## Reproduction\n")
    L.append("```bash\npython3 experiments/ksr22r/ksr22r.py experiments/ksr22r/REVEALED_SALT.json\n"
             "python3 -I experiments/ksr22r/verify_ksr22r_offline.py experiments/ksr22r\n```")
    (HERE / "KSR22R_REPORT.md").write_text("\n".join(L) + "\n")

    exclude = {"MANIFEST.sha256", "MERKLE_ROOT.txt", "INDEX.json", "SIGNATURES.json"}
    files = sorted(p.name for p in HERE.iterdir()
                   if p.is_file() and p.name not in exclude and not p.name.startswith("."))
    entries = sorted((sha(HERE / n), n) for n in files)
    (HERE / "MANIFEST.sha256").write_text("".join(f"{h}  {n}\n" for h, n in entries))
    root = merkle([h for h, _ in entries])
    (HERE / "MERKLE_ROOT.txt").write_text(root + "\n")
    (HERE / "INDEX.json").write_text(json.dumps({
        "schema": "cain42.evidence.index.v1", "experiment_id": "KSR-22R",
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": [n for _, n in entries],
        "record_hashes": {n: h for h, n in entries},
        "status": "UNSEALED_CONFIRMATORY_NEGATIVE_ON_SELECTOR_SIGNAL",
        "note": "No OMEGA seal is claimed.",
    }, indent=1) + "\n")
    meta, k = key()
    payload = {"domain": DOMAIN, "experiment_id": "KSR-22R", "merkle_root": root,
               "index_sha256": sha(HERE / "INDEX.json")}
    sigbytes = k.sign(canonical(payload))
    (HERE / "SIGNATURES.json").write_text(json.dumps({
        "schema": "cain42.evidence.signatures.v1", "algorithm": "Ed25519",
        "key_id": meta["id"], "signer": "FIRME AI CORPORATION (key holder)",
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "payload": payload, "signature_b64": base64.b64encode(sigbytes).decode(),
        "means": "Vendor-signed publication integrity, not independent review, not scientific truth.",
    }, indent=1) + "\n")

    cp = subprocess.run([sys.executable, "-I", str(HERE / "verify_ksr22r_offline.py"), str(HERE)],
                        capture_output=True, text=True)
    print(cp.stdout[-800:])
    return cp.returncode


if __name__ == "__main__":
    sys.exit(main())
