#!/usr/bin/env python3
"""One-command verification of the independent review package.

Checks, without importing any CAIN module:

  1. the review index is internally coherent;
  2. every SHA-256 recorded in SCIENTIFIC_EVIDENCE_INDEX.json recomputes;
  3. every vendored bundle's MANIFEST.sha256 verifies and its Merkle root
     recomputes;
  4. each bundle's own record-level verifier passes in an isolated interpreter
     (`python3 -I`) from a clean temporary copy;
  5. the package does not claim external review or external replication;
  6. the independent re-analysis output exists and agrees with the published
     numbers (if it has been generated).

Output: verification/VERIFICATION_REPORT.json
Exit code 0 only if every required check passes.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "SCIENTIFIC_EVIDENCE_INDEX.json"
OUT = ROOT / "verification" / "VERIFICATION_REPORT.json"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle(hashes: list[str]) -> str:
    level = list(hashes)
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256((level[i] + level[i + 1]).encode()).hexdigest()
                 for i in range(0, len(level), 2)]
    return level[0]


def check_manifest(bundle: Path) -> dict:
    mf = bundle / "MANIFEST.sha256"
    if not mf.exists():
        return {"ok": False, "error": "no MANIFEST.sha256"}
    lines = [ln for ln in mf.read_text().splitlines() if ln.strip()]
    entries = []
    for ln in lines:
        h, name = ln.split("  ", 1)
        entries.append((h, name))
    missing = [name for _, name in entries if not (bundle / name).exists()]
    mismatched = [(name, sha(bundle / name), h) for h, name in entries
                  if (bundle / name).exists() and sha(bundle / name) != h]
    listed = {name for _, name in entries}
    extra = sorted(str(p.relative_to(bundle)) for p in bundle.rglob("*")
                   if p.is_file() and str(p.relative_to(bundle)) not in listed)
    root = merkle([h for h, _ in entries])
    claimed = (bundle / "MERKLE_ROOT.txt").read_text().strip() if (bundle / "MERKLE_ROOT.txt").exists() else None
    return {
        "ok": not missing and not mismatched and root == claimed,
        "n_files": len(entries),
        "missing": missing,
        "mismatched": [{"path": n, "found": f, "expected": e} for n, f, e in mismatched],
        "unlisted_files": extra,
        "merkle_root_recomputed": root,
        "merkle_root_claimed": claimed,
        "merkle_root_matches": root == claimed,
    }


def run_verifier(bundle: Path, verifier_name: str) -> dict:
    verifier = bundle / verifier_name
    if not verifier.exists():
        return {"ok": False, "error": f"missing {verifier_name}"}
    tmp = Path(tempfile.mkdtemp(prefix="cain-review-"))
    try:
        dst = tmp / bundle.name
        shutil.copytree(bundle, dst)
        cp = subprocess.run([sys.executable, "-I", verifier_name, "."], cwd=dst,
                            capture_output=True, text=True, timeout=900)
        tail = (cp.stdout + cp.stderr).strip().splitlines()[-8:]
        ok = cp.returncode == 0 and (
            "PASS" in cp.stdout or "checks passed" in cp.stdout
        )
        return {"ok": ok, "returncode": cp.returncode, "tail": tail}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    index = json.loads(INDEX.read_text())
    report = {
        "schema": "cain42.independent_review.verification_report.v1",
        "status_line": index["status_line"],
        "checks": [],
        "verifier_runs": [],
        "milestones": index["review_milestones"],
    }

    def add(name: str, ok: bool, detail=None):
        report["checks"].append({"check": name, "ok": bool(ok), "detail": detail})

    add("status_line_present",
        index["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
    add("no_external_reviewers_claimed", index["review_milestones"]["external_reviewers"] == [])
    add("not_claimed_independently_reviewed",
        index["review_milestones"]["independently_reviewed"] is False)
    add("not_claimed_independently_replicated",
        index["review_milestones"]["independently_replicated"] is False)

    verifiers = {"KSR-83": "verify_ksr83_offline.py",
                 "KSR-92": "verify_ksr92_offline.py"}

    for e in index["experiments"]:
        eid = e["experiment_id"]
        bundle = ROOT / e["path"]
        add(f"{eid}:path_exists", bundle.is_dir(), str(bundle))
        if not bundle.is_dir():
            continue
        # recorded hashes
        for key in ("preregistration", "dataset", "raw_record"):
            obj = e.get(key) or {}
            p = obj.get("path")
            recorded = obj.get("sha256")
            if p and recorded:
                fp = ROOT / p
                add(f"{eid}:{key}:sha256", fp.exists() and sha(fp) == recorded)
        rf = e.get("result_fingerprint")
        if isinstance(rf, str) and len(rf) == 64:
            pass  # fingerprint is recorded, not independently recomputed here
        # manifest
        if (bundle / "MANIFEST.sha256").exists():
            mi = check_manifest(bundle)
            add(f"{eid}:manifest", mi["ok"], mi)
        # prereg txt
        pt = bundle / "prereg_sha256.txt"
        if pt.exists() and (e.get("preregistration") or {}).get("path"):
            recorded = (e["preregistration"].get("committed_in_prereg_sha256_txt") or "").strip()
            add(f"{eid}:prereg_txt_matches",
                recorded == sha(ROOT / e["preregistration"]["path"]))
        # seal sanity
        seal = e.get("seal") or {}
        if seal.get("present"):
            add(f"{eid}:seal_has_label_and_limitation",
                bool(seal.get("seal_label")) and bool(seal.get("limitation")))
        # vendor verifier
        if eid in verifiers:
            r = run_verifier(bundle, verifiers[eid])
            report["verifier_runs"].append({"experiment_id": eid, **r})
            add(f"{eid}:vendor_verifier_passes", r["ok"])

    # independent reanalysis
    ra = ROOT / "analysis" / "REANALYSIS_RESULTS.json"
    if ra.exists():
        d = json.loads(ra.read_text())
        ok = all(d["result"].values())
        add("independent_reanalysis_matches_published", ok, d["result"])
        report["reanalysis"] = d["result"]
    else:
        add("independent_reanalysis_matches_published", False, "missing REANALYSIS_RESULTS.json")

    # adversarial results
    tamper = ROOT / "adversarial" / "TAMPER_TEST_RESULTS.json"
    if tamper.exists():
        d = json.loads(tamper.read_text())
        report["tamper_results"] = d.get("summary")
        add("tamper_suite_executed", True, d.get("summary"))

    report["all_required_checks_pass"] = all(c["ok"] for c in report["checks"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({"all_required_checks_pass": report["all_required_checks_pass"],
                      "n_checks": len(report["checks"]),
                      "failures": [c for c in report["checks"] if not c["ok"]]}, indent=1))
    print("WROTE", OUT)
    return 0 if report["all_required_checks_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
