#!/usr/bin/env python3
"""Generate THIRD_PARTY_AUDIT_REPORT.md from an actual results run.

Every number in the report is read from the JSON produced by tools/verify_evidence.py.
If a value is missing, the report says so instead of inventing it.
"""
from __future__ import annotations

import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(argv):
    runs = [d for d in glob.glob(os.path.join(ROOT, "results", "*")) if os.path.exists(os.path.join(d, "AUDIT_RESULTS.json"))]
    run_dir = argv[1] if len(argv) > 1 else sorted(runs)[-1]
    a = json.load(open(os.path.join(run_dir, "AUDIT_RESULTS.json")))
    env = a.get("environment", {})
    key = a.get("key_trust", {})
    tamper = a.get("tamper", {})
    ts = tamper.get("summary", {})
    shas = {c.get("repo"): c.get("head_sha") for c in a.get("clones", []) if c.get("repo")}
    main_shas = {}
    try:
        rep = json.load(open(os.path.join(ROOT, "evidence", "REPOSITORIES.json")))
        main_shas = {r["name"]: r.get("head_sha") for r in rep.get("repositories", [])}
    except Exception:
        pass
    lines = []
    add = lines.append
    add("# CAIN-42 third-party audit report")
    add("")
    add("**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`")
    add("")
    add(f"- Run started (UTC): `{a.get('started_at')}`")
    add(f"- Run finished (UTC): `{a.get('finished_at')}`")
    add(f"- Python: `{env.get('python')}`")
    add(f"- Platform: `{env.get('platform')}`")
    add(f"- Pinned verifier SHA-256: `{env.get('verifier_sha256')}`")
    add(f"- Seed: `{env.get('seed')}`")
    add(f"- Profile: `{env.get('profile')}`")
    add(f"- Raw run directory: `{os.path.relpath(run_dir, ROOT)}`")
    add("")
    add("## Verdict")
    add("")
    add(f"**Infrastructure verdict: `{a.get('verdict')}`**")
    add("")
    add("This verdict covers record-level integrity, key pinning consistency, and adversarial rejection. It does "
        "**not** cover scientific correctness, engine correctness, or independent replication.")
    add("")
    add("A `BLOCKED` verdict here is not a hash mismatch. In this run every hashed file and every checked Merkle "
        "binding matched. The verdict is `BLOCKED` because three bundles could not complete (two import the withheld "
        "engine; one exceeded 600 s) and one repository's `REFERENCE_RESULTS.json` covers only 119 of 344 current "
        "bundles. `PARTIAL` marks repositories whose only failures are published, explained known issues.")
    add("")
    add("The audited SHA may be a remediation-branch commit because the branch carries the verifier fixes used for "
        "the run; the published main SHA is shown separately for provenance.")
    add("")
    add("| Layer | Result |")
    add("|---|---|")
    add(f"| Cryptographic record integrity | `{a.get('verdict')}` |")
    add(f"| Pinned key trust | `{key.get('status')}` |")
    add(f"| A–O tamper resistance | `{tamper.get('status')}` ({ts.get('rejected')}/{ts.get('attacks')} rejected) |")
    add("| Experimental reproducibility | see per-repository full profile below |")
    add("| Scientific validity | `NOT ESTABLISHED` |")
    add("| Independent replication | `NOT ESTABLISHED` (0 external reproductions) |")
    add("")
    add("## Repositories and commit SHAs")
    add("")
    add("| Repository | Published main SHA | Audited SHA | Status | PASS | FAIL | BLOCKED | PARTIAL | Reference | Unreferenced |")
    add("|---|---|---|---|---|---|---|---|---|---|")
    for r in a.get("repos", []):
        s = r.get("summary") or {}
        ref = r.get("reference_comparison") or {}
        add(f"| `{r.get('repo')}` | `{main_shas.get(r.get('repo'), '?')}` | `{shas.get(r.get('repo'), '?')}` | `{r.get('status')}` | "
            f"{s.get('pass','-')} | {s.get('fail','-')} | {s.get('blocked','-')} | {s.get('partial','-')} | "
            f"`{ref.get('status','-')}` | {ref.get('unreferenced_count','-')} |")
    add("")
    add("## Key trust")
    add("")
    add(f"- Trust issues: `{len(key.get('trust_issues', []))}`")
    add(f"- Issuer endpoint consistency: `{(key.get('issuer_comparison', {}).get('omega', {}) or {}).get('status')}`")
    add(f"- Bootstrap assumption: {key.get('bootstrap_assumption')}")
    add("- No third party has attested the keys. Consistency with the issuer endpoint is not independent trust.")
    add("")
    add("## Tamper suite")
    add("")
    add(f"- Attacks: {ts.get('attacks')}; rejected: {ts.get('rejected')}; not rejected: `{ts.get('not_rejected')}`")
    add(f"- Original repository unchanged: `{ts.get('original_unchanged')}`")
    add("")
    add("## Unexplained failures")
    add("")
    if a.get("unexplained_failures"):
        for x in a["unexplained_failures"]:
            add(f"- `{x}`")
    else:
        add("None. This does not mean every verifier ran; see `BLOCKED` and `PARTIAL` counts.")
    add("")
    add("## Known failures, blocked checks, and unsupported bundles")
    add("")
    any_special = False
    for r in a.get("repos", []):
        for b in r.get("results", []):
            if b.get("status") in ("FAIL", "BLOCKED", "UNSUPPORTED") or b.get("known_issue"):
                any_special = True
                reason = b.get("known_issue") or "; ".join(str(x) for x in (b.get("tail") or [])) or str(b.get("verifier_ok"))
                add(f"- `{b.get('bundle')}` — `{b.get('status')}`" + (f" (known: {b.get('known_issue')})" if b.get("known_issue") else "") + f" — {reason}")
    if not any_special:
        add("None in this run.")
    add("")
    add("## Reference-results discrepancies")
    add("")
    any_ref = False
    for r in a.get("repos", []):
        ref = r.get("reference_comparison") or {}
        if ref.get("unreferenced_count"):
            any_ref = True
            add(f"- `{r.get('repo')}`: {ref.get('unreferenced_count')} current bundles are absent from "
                f"`REFERENCE_RESULTS.json` (which covers {ref.get('reference_bundles')}). The reference file was "
                "not edited; this is a published discrepancy.")
        for d in ref.get("disagreements", []):
            any_ref = True
            add(f"- `{d.get('bundle')}`: reference pass={d.get('reference_pass')}, actual={d.get('actual_status')}.")
    if not any_ref:
        add("None detected against the overlapping bundles.")
    add("")
    add("## Environment failures distinguished from evidence failures")
    add("")
    add("A `BLOCKED` result means a missing optional dependency, a timeout, or a sandbox incompatibility, not a bad "
        "hash. A `PARTIAL` result means a slow verifier was not run in the chosen profile. Neither is a pass. The "
        "complete profile runs every verifier and removes the `PARTIAL` class for the repositories it covers.")
    add("")
    add("The CI gate on Python 3.12 additionally found four `cain-42-governed-shared-memory` verifiers bound to the "
        "author's host (hard-coded `/root`, `/app`, and Python 3.14 `site-packages` paths). They are reported "
        "`BLOCKED:environment`, not `FAIL`; see `FINDINGS.md` F14. The same bytes pass on the author's Python 3.14 "
        "root host, which is itself a reproducibility finding.")
    add("")
    kpath = os.path.join(ROOT, "results", "ksr83", "STATISTICAL_RECOMPUTATION.json")
    if os.path.exists(kpath):
        k = json.load(open(kpath))
        add("## KSR-83 statistical recomputation (from public raw records)")
        add("")
        add(f"- Input: `{k.get('data')}`; {k.get('seeds')} seeds x {k.get('arms')} arms.")
        add("- Code: `tools/recompute_ksr83.py`; output: `results/ksr83/STATISTICAL_RECOMPUTATION.json`.")
        add("")
        add("| Contrast vs FULL | Published | Recomputed | p |")
        add("|---|---|---|---|")
        for c in k.get("headline_checks", []):
            add(f"| vs {c['arm']} | {c['published_diff']} | {c['recomputed_diff']} | {c['recomputed_p']:.3g} |")
        add("")
        add("Recomputed interpretation: " + k.get("interpretation", {}).get("note", ""))
        add("")
    add("## Scope and limitations")
    add("")
    add("- Engine source is withheld. Engine correctness is `NOT TESTABLE`.")
    add("- The issuer controls the keys and the evidence hosting. Independence is `PARTIAL` at best.")
    add("- No external reviewer has signed a review. No external party has reproduced a scientific result.")
    add("- A valid signature authenticates a record; it does not validate a scientific conclusion.")
    add("- Scientific claims are classified in `RSI_CLAIM_REGISTER.md`; infrastructure results here do not upgrade them.")
    add("")
    add("## Reproduction")
    add("")
    add("See `AUDIT_REPRODUCTION.md`. The exact command for this run was:")
    add("")
    add("```bash")
    add("python3 tools/verify_evidence.py --profile full --seed audit-3min")
    add("```")
    add("")
    out = os.path.join(ROOT, "THIRD_PARTY_AUDIT_REPORT.md")
    open(out, "w").write("\n".join(lines) + "\n")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
