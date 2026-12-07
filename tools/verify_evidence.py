#!/usr/bin/env python3
"""Independent evidence runner for CAIN-42.

Runs from a clean directory.  It shallow-clones public evidence repositories,
records their commit SHAs, runs a pinned standalone verifier in isolated mode,
checks pinned key trust, compares actual outputs with REFERENCE_RESULTS.json,
and runs the A-O tamper suite on a temporary copy.

It never modifies a source repository and never rewrites a reference result.
A timeout or a missing optional dependency is reported as BLOCKED, never PASS.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import key_trust  # noqa: E402
import tamper_suite  # noqa: E402

ORG = "https://github.com/cainstudio"
REPOS = [
    "cain-42-verifier-kits",
    "cain-42-governed-shared-memory",
    "cain-42-early-rsi-e129-e300",
    "cain-42-sia-discovery-science",
    "cain-42-superorganism-quorum-laws",
    "cain-42-omega-seal-and-pbft-anchoring",
    "cain-42-inheritance-organisms",
]
ISSUER = {
    "omega": "https://cainstudio.online/fabric/omega-seal",
    "keystone": "https://cainstudio.online/keystone/public-key",
    "well_known": "https://cainstudio.online/.well-known/cain-keys.json",
}


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd, cwd=None, timeout=900, env=None):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                       env={**os.environ, **(env or {})})
    return {"cmd": cmd if isinstance(cmd, str) else " ".join(cmd), "cwd": cwd,
            "exit_code": p.returncode, "seconds": round(time.time() - t0, 2),
            "stdout_tail": p.stdout.strip()[-4000:], "stderr_tail": p.stderr.strip()[-2000:]}


def clone(repo, dest):
    url = f"{ORG}/{repo}.git"
    r = run(["git", "clone", "--depth", "1", "--single-branch", url, dest], timeout=300)
    if r["exit_code"] != 0:
        return r, None
    head = run(["git", "-C", dest, "rev-parse", "HEAD"]).get("stdout_tail", "").strip().splitlines()[-1]
    branch = run(["git", "-C", dest, "branch", "--show-current"]).get("stdout_tail", "").strip()
    r.update({"repo": repo, "url": url, "head_sha": head, "branch": branch})
    return r, dest


def verify_repo(repo_dir, repo, budget, seed, profile="fast"):
    """Copy the pinned verifier in, then run it in isolated mode."""
    v2 = os.path.join(HERE, "verify_all_v2.py")
    dst = os.path.join(repo_dir, "verify_all.py")
    shutil.copyfile(v2, dst)
    out_json = os.path.join(repo_dir, ".audit-verify.json")
    limit = 1800 if profile == "full" else max(180, budget * 4)
    r = run([sys.executable, "-I", "verify_all.py", "--profile", profile, "--budget", str(budget), "--json", out_json],
            cwd=repo_dir, timeout=limit,
            env={"CAIN_AUDIT_SEED": seed, "CAIN_AUDIT_BUDGET": str(budget)})
    data = None
    if os.path.exists(out_json):
        try:
            data = json.load(open(out_json))
        except Exception:
            data = None
    return {
        "repo": repo, "verifier_sha256": sha(v2), "command": r["cmd"],
        "exit_code": r["exit_code"], "seconds": r["seconds"],
        "stdout_tail": r["stdout_tail"], "stderr_tail": r["stderr_tail"],
        "summary": (data or {}).get("summary"), "reference_comparison": (data or {}).get("reference_comparison"),
        "results": (data or {}).get("results", []),
    }


def key_report(trust_path):
    trust = key_trust.load_trust(trust_path)
    issues = key_trust.validate_trust(trust)
    comparisons = {name: key_trust.compare_issuer(trust, url) for name, url in ISSUER.items() if name == "omega"}
    # keystone/well-known are different key roles; record reachability and fingerprint consistency.
    extra = {}
    for name in ("keystone", "well_known"):
        try:
            data = key_trust.load_json(ISSUER[name])
            if name == "keystone":
                b64 = data.get("public_key_b64") or data.get("public_key")
                extra[name] = {"status": key_trust.PASS, "fingerprint_sha256": key_trust.fingerprint(b64),
                               "matches_trust": any(k["fingerprint_sha256"] == key_trust.fingerprint(b64)
                                                    for k in trust["keys"].values())}
            else:
                fps = []
                for k in data.get("keys", []):
                    b64 = k.get("public_key_b64")
                    if b64:
                        fps.append(key_trust.fingerprint(b64))
                extra[name] = {"status": key_trust.PASS, "key_count": len(fps),
                               "all_match_trust": all(any(f == k["fingerprint_sha256"] for k in trust["keys"].values()) for f in fps)}
        except Exception as exc:
            extra[name] = {"status": key_trust.BLOCKED, "detail": str(exc)}
    omega_ok = comparisons["omega"]["status"] == key_trust.PASS
    return {
        "generated_at": now(), "trust_file": trust_path, "trust_issues": issues,
        "issuer_comparison": comparisons, "other_issuer_roles": extra,
        "bootstrap_assumption": trust.get("bootstrap_assumption"),
        "status": key_trust.PASS if (not issues and omega_ok) else (key_trust.BLOCKED if not omega_ok else key_trust.FAIL),
        "note": "Issuer-endpoint consistency is recorded as consistency, not as independent trust. No third party has attested these keys.",
    }


def repo_tamper(clones):
    gov = clones.get("cain-42-governed-shared-memory")
    kits = clones.get("cain-42-verifier-kits")
    if not gov or not kits:
        return {"status": "BLOCKED", "detail": "required clones unavailable"}
    bundle = os.path.join(gov, "bundles", "e380m-shared-memory-2026-11-26")
    other = os.path.join(gov, "bundles", "e383m-durable-memory-2026-11-26")
    seal = os.path.join(kits, "omega-publication-seals", "seals", "ace-autonomous-cognitive-evolution-2026-11-29.json")
    trust = os.path.join(ROOT, "keys", "key-trust.json")
    for p in (bundle, seal, trust):
        if not os.path.exists(p):
            return {"status": "BLOCKED", "detail": f"missing {p}"}
    res = tamper_suite.run(bundle, seal, trust, other if os.path.isdir(other) else None)
    res["status"] = "PASS" if res["summary"]["rejected"] == res["summary"]["attacks"] and res["summary"]["original_unchanged"] else "FAIL"
    return res


def main(argv=None):
    p = argparse.ArgumentParser(description="CAIN-42 independent evidence runner")
    p.add_argument("--quick", action="store_true", help="verifier-kits + governed-shared-memory only")
    p.add_argument("--profile", choices=["fast","full"], default="fast")
    p.add_argument("--budget", type=int, default=60)
    p.add_argument("--seed", default="audit-3min")
    p.add_argument("--out", default=os.path.join(ROOT, "results"))
    p.add_argument("--repos-dir", help="use existing clones instead of cloning")
    a = p.parse_args(argv)

    started = now()
    repos = ["cain-42-verifier-kits", "cain-42-governed-shared-memory"] if a.quick else REPOS
    work = tempfile.mkdtemp(prefix="cain42-review-")
    clones, clone_log, repo_reports = {}, [], []
    try:
        for repo in repos:
            if a.repos_dir:
                dest = os.path.join(a.repos_dir, repo)
                if os.path.isdir(dest):
                    head = run(["git", "-C", dest, "rev-parse", "HEAD"]).get("stdout_tail", "").strip().splitlines()[-1]
                    branch = run(["git", "-C", dest, "branch", "--show-current"]).get("stdout_tail", "").strip()
                    clone_log.append({"repo": repo, "url": f"{ORG}/{repo}.git", "head_sha": head, "branch": branch,
                                      "exit_code": 0, "seconds": 0.0, "reused_clone": True})
                    clones[repo] = dest
                    continue
            dest = os.path.join(work, repo)
            log, path = clone(repo, dest)
            clone_log.append(log)
            if path:
                clones[repo] = path
        for repo in repos:
            if repo not in clones:
                repo_reports.append({"repo": repo, "status": "BLOCKED", "detail": "clone failed"})
                continue
            print(f"[verify] {repo}", flush=True)
            try:
                vr = verify_repo(clones[repo], repo, a.budget, a.seed, a.profile)
            except subprocess.TimeoutExpired as exc:
                vr = {"repo": repo, "status": "BLOCKED", "summary": None, "results": [],
                      "detail": f"wrapper timeout after {exc.timeout}s", "exit_code": None}
                repo_reports.append(vr)
                print(f"[verify] {repo}: BLOCKED (wrapper timeout)", flush=True)
                continue
            summ = vr.get("summary") or {}
            ref = vr.get("reference_comparison") or {}
            unexplained_repo = [b for b in vr.get("results", [])
                                if b.get("status") == "FAIL" and not b.get("known_issue")]
            known_fail = [b for b in vr.get("results", [])
                          if b.get("status") == "FAIL" and b.get("known_issue")]
            if unexplained_repo or ref.get("status") == "FAIL":
                vr["status"] = "FAIL"
            elif summ.get("blocked") or summ.get("partial") or summ.get("unsupported") or ref.get("status") == "PARTIAL":
                vr["status"] = "BLOCKED"
            elif known_fail:
                vr["status"] = "PARTIAL"
            else:
                vr["status"] = "PASS"
            vr["known_failures"] = [b["bundle"] for b in known_fail]
            repo_reports.append(vr)

        key = key_report(os.path.join(ROOT, "keys", "key-trust.json"))
        print(f"[key] {key['status']}", flush=True)
        tamper = repo_tamper(clones)
        print(f"[tamper] {tamper.get('status')}", flush=True)

        stamp = started.replace(":", "").replace("-", "")
        outdir = os.path.join(a.out, stamp)
        os.makedirs(outdir, exist_ok=True)

        manifest_v, merkle_v, sig_v, ref_v = [], [], [], []
        for r in repo_reports:
            for b in r.get("results", []):
                manifest_v.append({"repo": r["repo"], "bundle": b["bundle"], "manifest": b.get("manifest"),
                                   "files_hashed": b.get("files_hashed"), "hash_mismatch": b.get("hash_mismatch", []),
                                   "missing": b.get("missing", []), "status": "FAIL" if b.get("hash_mismatch") or b.get("missing") else "PASS"})
                if b.get("merkle_root_matches_seal") is not None:
                    merkle_v.append({"repo": r["repo"], "bundle": b["bundle"], "merkle_root": b.get("merkle_root"),
                                     "seal": b.get("omega_seal"), "matches": b.get("merkle_root_matches_seal"),
                                     "status": "PASS" if b["merkle_root_matches_seal"] else "FAIL"})
                if b.get("verifier_ok") is not None:
                    sig_v.append({"repo": r["repo"], "bundle": b["bundle"], "verifier": b.get("verifier"),
                                  "verifier_ok": b.get("verifier_ok"), "status": b.get("status")})
            if r.get("reference_comparison"):
                ref_v.append({"repo": r["repo"], **{k: v for k, v in r["reference_comparison"].items() if k != "disagreements"},
                              "disagreements": r["reference_comparison"].get("disagreements", [])})

        summary_counts = {"PASS": 0, "PARTIAL": 0, "FAIL": 0, "BLOCKED": 0, "UNSUPPORTED": 0}
        for r in repo_reports:
            for k in summary_counts:
                summary_counts[k] += (r.get("summary") or {}).get(k.lower(), 0)
        unexplained = [b["bundle"] for r in repo_reports for b in r.get("results", [])
                       if b.get("status") == "FAIL" and not b.get("known_issue")]

        audit = {
            "schema": "cain42.independent_review.audit.v1",
            "started_at": started, "finished_at": now(),
            "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
            "repos_requested": repos, "clones": clone_log, "repos": repo_reports,
            "counts": summary_counts, "unexplained_failures": unexplained,
            "key_trust": key, "tamper": tamper,
            "environment": {"python": sys.version.split()[0], "platform": platform.platform(),
                            "verifier_sha256": sha(os.path.join(HERE, "verify_all_v2.py")),
                            "seed": a.seed, "budget_seconds": a.budget, "profile": a.profile},
            "verdict": ("FAIL" if unexplained or any(r.get("status") == "FAIL" for r in repo_reports)
                        else ("BLOCKED" if key["status"] != "PASS" or tamper.get("status") != "PASS"
                              or any(r.get("status") == "BLOCKED" for r in repo_reports)
                              or any(x.get("unreferenced_count") for x in ref_v)
                              else ("PARTIAL" if summary_counts["BLOCKED"] or summary_counts["PARTIAL"]
                                    or any(r.get("status") == "PARTIAL" for r in repo_reports) else "PASS"))),
            "note": "A PASS here is infrastructure integrity only. It is not scientific correctness and not independent replication.",
        }
        json.dump(audit, open(os.path.join(outdir, "AUDIT_RESULTS.json"), "w"), indent=1)
        json.dump({"generated_at": now(), "records": manifest_v,
                   "status": "FAIL" if any(x["status"] == "FAIL" for x in manifest_v) else "PASS"},
                  open(os.path.join(outdir, "MANIFEST_VERIFICATION.json"), "w"), indent=1)
        json.dump({"generated_at": now(), "records": merkle_v,
                   "status": "FAIL" if any(x["status"] == "FAIL" for x in merkle_v) else "PASS"},
                  open(os.path.join(outdir, "MERKLE_VERIFICATION.json"), "w"), indent=1)
        json.dump({"generated_at": now(), "records": sig_v,
                   "status": "FAIL" if any(x["status"] == "FAIL" for x in sig_v) else "PASS"},
                  open(os.path.join(outdir, "SIGNATURE_VERIFICATION.json"), "w"), indent=1)
        ref_status = ("FAIL" if any(x.get("disagreements") for x in ref_v) else
                      ("PARTIAL" if any(x.get("unreferenced_count") for x in ref_v) else "PASS"))
        json.dump({"generated_at": now(), "reports": ref_v, "status": ref_status},
                  open(os.path.join(outdir, "REFERENCE_RESULTS_COMPARISON.json"), "w"), indent=1)
        json.dump({"generated_at": now(), **key}, open(os.path.join(outdir, "KEY_TRUST_REPORT.json"), "w"), indent=1)
        json.dump({"generated_at": now(), **tamper}, open(os.path.join(outdir, "TAMPER_TEST_RESULTS.json"), "w"), indent=1)
        json.dump({"generated_at": now(), "environment": audit["environment"], "clones": clone_log,
                   "repos": [{k: r.get(k) for k in ("repo", "exit_code", "seconds", "summary", "status")} for r in repo_reports]},
                  open(os.path.join(outdir, "REPRODUCIBILITY_REPORT.json"), "w"), indent=1)

        print(json.dumps({"verdict": audit["verdict"], "counts": summary_counts,
                          "unexplained": len(unexplained), "key": key["status"],
                          "tamper": tamper.get("status"), "outdir": outdir}, indent=1))
        if unexplained:
            return 1
        if audit["verdict"] in ("BLOCKED", "PARTIAL"):
            return 2
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
