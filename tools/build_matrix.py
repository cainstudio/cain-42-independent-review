#!/usr/bin/env python3
"""Build REPRODUCIBILITY_MATRIX.json from an actual results run.

No numbers are entered by hand.  If a run is missing, the matrix says so.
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
    audit = json.load(open(os.path.join(run_dir, "AUDIT_RESULTS.json")))
    key = audit.get("key_trust", {})
    tamper = audit.get("tamper", {})
    rows = []
    for r in audit.get("repos", []):
        summ = r.get("summary") or {}
        ref = r.get("reference_comparison") or {}
        rows.append({
            "repo": r.get("repo"),
            "status": r.get("status"),
            "exit_code": r.get("exit_code"),
            "seconds": r.get("seconds"),
            "profile": (audit.get("environment") or {}).get("profile"),
            "seed": (audit.get("environment") or {}).get("seed"),
            "counts": {k: summ.get(k) for k in ("bundles", "pass", "partial", "fail", "blocked", "unsupported") if k in summ},
            "reference_status": ref.get("status"),
            "reference_bundles": ref.get("reference_bundles"),
            "compared_bundles": ref.get("compared_bundles"),
            "unreferenced_count": ref.get("unreferenced_count"),
            "reference_disagreements": len(ref.get("disagreements", [])),
        })
    clones = {c.get("repo"): {"head_sha": c.get("head_sha"), "url": c.get("url"), "branch": c.get("branch")}
              for c in audit.get("clones", []) if c.get("repo")}
    matrix = {
        "schema": "cain42.reproducibility_matrix.v1",
        "generated_at": audit.get("finished_at"),
        "run_dir": os.path.relpath(run_dir, ROOT),
        "status_line": audit.get("status_line"),
        "verdict": audit.get("verdict"),
        "environment": audit.get("environment"),
        "clones": clones,
        "repositories": rows,
        "key_trust": {"status": key.get("status"), "trust_issues": key.get("trust_issues"),
                       "issuer_status": (key.get("issuer_comparison", {}).get("omega", {}) or {}).get("status"),
                       "bootstrap": key.get("bootstrap_assumption")},
        "tamper": {"status": tamper.get("status"), **(tamper.get("summary") or {})},
        "verdicts": {
            "cryptographic_integrity": "PASS" if all(r["status"] == "PASS" for r in rows) and key.get("status") == "PASS" else "FAIL/BLOCKED",
            "tamper_resistance": tamper.get("status"),
            "experimental_reproducibility": "NOT TESTED" if not any(r.get("profile") == "full" for r in rows) else "SEE PER-REPO FULL PROFILE",
            "scientific_validity": "NOT ESTABLISHED",
            "independent_replication": "NOT ESTABLISHED (0 external reproductions)",
        },
        "note": "A PASS is record-level integrity only. It is not scientific correctness and not independent replication.",
    }
    out = os.path.join(ROOT, "REPRODUCIBILITY_MATRIX.json")
    json.dump(matrix, open(out, "w"), indent=1)
    print(json.dumps({"wrote": out, "verdict": matrix["verdict"],
                      "repos": [{k: r[k] for k in ("repo", "status", "counts", "reference_status", "unreferenced_count")} for r in rows]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
