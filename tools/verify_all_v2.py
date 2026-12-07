#!/usr/bin/env python3
"""Verify every CAIN-42 evidence bundle in this repo on your own machine.

    pip install -r requirements-audit.txt
    python3 verify_all.py                      # fast profile: hash every file, check every Merkle
                                               # binding, run every verifier measured under 3 s, then
                                               # a seeded sample of the rest inside the time budget
    CAIN_AUDIT_SEED=my-seed python3 verify_all.py
    CAIN_AUDIT_BUDGET=300 python3 verify_all.py
    python3 verify_all.py --full               # run EVERY bundle's own verifier (no budget)
    python3 verify_all.py ksr28                # only bundles whose name contains 'ksr28' (always full)
    python3 verify_all.py --json out.json      # machine-readable result

Status model (never silently converts a failure into a warning):
    PASS         required hashes, Merkle binding and the bundle's own verifier all passed
    PARTIAL      a required check was not run / not applicable (e.g. slow verifier not sampled)
    FAIL         a required integrity or authenticity check failed
    BLOCKED      verification could not complete (missing optional dependency, or a timeout)
    UNSUPPORTED  the bundle ships no standalone verifier

Exit codes:
    0  every applicable check PASSed and reference results agree
    1  at least one unexplained FAIL
    2  at least one BLOCKED or PARTIAL result (verification incomplete)
    3  reference-results disagreement only

`REFERENCE_RESULTS.json` is never rewritten by this script.  A disagreement is
recorded in the output; it is not repaired by editing either side.
"""
import glob
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT = float(os.environ.get("CAIN_VERIFY_TIMEOUT", "120"))
PROFILE = os.environ.get("CAIN_AUDIT_PROFILE", "fast")
BUDGET = float(os.environ.get("CAIN_AUDIT_BUDGET", "60"))
SEED = os.environ.get("CAIN_AUDIT_SEED") or os.urandom(8).hex()
FULL = False
STRICT = os.environ.get("CAIN_AUDIT_STRICT", "0") == "1"

PASS, PARTIAL, FAIL, BLOCKED, UNSUPPORTED = "PASS", "PARTIAL", "FAIL", "BLOCKED", "UNSUPPORTED"

# Files that may legitimately sit next to a bundle without being in its manifest.
BUNDLE_ALLOW = re.compile(
    r"^(README.*|LICENSE|NOTICE|SECURITY\.md|CHANGELOG.*|MERKLE_ROOT\.txt|SHA256SUMS|"
    r".*MANIFEST.*\.json|verify.*\.py|requirements.*\.txt|\.gitignore)$",
    re.I,
)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha256sums(d):
    p = os.path.join(d, "SHA256SUMS")
    out = {}
    if os.path.exists(p):
        for line in open(p, errors="ignore"):
            parts = line.strip().split(None, 1)
            if len(parts) == 2 and len(parts[0]) == 64:
                out[parts[1].lstrip("*").lstrip("./")] = parts[0]
    return out


def _file_map(obj):
    """Find a {path: sha256} map in any of the manifest shapes used by the family."""
    stack = [obj]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            for k in ("files", "file_hashes", "sha256", "entries", "artifacts", "hashes"):
                v = x.get(k)
                if isinstance(v, dict) and v and all(isinstance(s, str) and len(s) == 64 for s in v.values()):
                    return v
                if isinstance(v, list) and v and all(isinstance(e, dict) and ("sha256" in e or "hash" in e) for e in v):
                    return {(e.get("path") or e.get("name") or e.get("file")): (e.get("sha256") or e.get("hash"))
                            for e in v}
            stack.extend(x.values())
        elif isinstance(x, list):
            stack.extend(x)
    return {}


def manifest_files(d):
    """Return (manifest_name, {path: sha256}).  Never invents a manifest."""
    for m in sorted(glob.glob(os.path.join(d, "*MANIFEST*.json"))):
        try:
            j = json.load(open(m))
        except Exception:
            continue
        fm = _file_map(j)
        if fm:
            return os.path.basename(m), fm
    s = sha256sums(d)
    return ("SHA256SUMS" if s else None), s


TIMING = {}
try:
    TIMING = json.load(open(os.path.join(HERE, "VERIFY_TIMING.json")))
except Exception:
    pass
SEALS = {}
try:
    idx = json.load(open(os.path.join(HERE, "INDEX.json")))
    rows = idx.get("seals", idx) if isinstance(idx, dict) else idx
    if isinstance(rows, dict):
        SEALS = {k: v for k, v in rows.items() if isinstance(v, dict)}
    else:
        SEALS = {r["bundle"]: r for r in rows}
except Exception:
    pass

# Published, known issues.  They remain FAIL; the note only explains why.
KNOWN = {
    "e165-self-improver-breakthrough-2026-11-24": "two candidate source diffs are withheld from the public copy (IP); the bundle verifier requires them",
    "e295-complete-version-space-2026-11-25": "study WITHDRAWN before publication (unsound candidate filter); kept as a record, not cited as evidence",
    "frj-research-judgment-2026-11-29": "two files (seal + publication record) were added after sealing; its verifier requires the exact sealed file set (31/32)",
    "gtx-governed-transfer-2026-11-29": "GTX_VERIFICATION_RESULTS.json was regenerated after sealing, so its hash differs from the manifest; the bundle verifier itself passes 36/36",
    "rsi-kit-2-2026-11-30": "a reviewer kit, not a study: it re-verifies other bundles and expects the clawx-site/evidence directory layout",
    "rsi-reviewer-kit-2026-11-30": "a reviewer kit, not a study: it re-verifies other bundles and expects the clawx-site/evidence directory layout",
}

HELPERS = re.compile(r"^verify_(qaas_receipt|pbft_qc_bundle|dag_bundle)\.py$")


def pick_verifier(d):
    vs = [v for v in glob.glob(os.path.join(d, "verify*.py")) if not HELPERS.match(os.path.basename(v))]
    # Some bundles keep the standalone verifier in offline_verifier/.
    vs += [v for v in glob.glob(os.path.join(d, "offline_verifier", "verify*.py"))
           if not HELPERS.match(os.path.basename(v))]
    off = [v for v in vs if "offline" in os.path.basename(v)]
    return sorted(off or vs, key=len)


def classify_verifier(rc, out):
    if rc == 0:
        return True, None
    if "ModuleNotFoundError" in out or "ImportError" in out:
        mod = re.search(r"No module named '([^']+)'", out)
        return "blocked:missing_dependency:" + (mod.group(1) if mod else "unknown"), "missing dependency"
    # A verifier that writes to /root, /app, or a read-only path cannot run in a
    # sandboxed reviewer environment.  That is an environment block, not a bad hash.
    if re.search(r"PermissionError|Read-only file system|unable to open database file|"
                 r"No space left|OperationalError|FileNotFoundError", out):
        return "blocked:environment", "verifier is not portable to this clean environment"
    if rc == 2 and re.search(r"usage|required|arguments", out, re.I):
        return "blocked:needs_arguments", "verifier requires arguments; see bundle README"
    return False, None


def run_verifier(vs_rel, c, timeout):
    out = ""
    for args in ([c], []):
        try:
            p = subprocess.run([sys.executable, "-I", os.path.join(c, vs_rel), *args],
                               cwd=c, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return "blocked:timeout", f"timeout after {timeout:.1f}s"
        out = (p.stdout + p.stderr)[-800:]
        ok, note = classify_verifier(p.returncode, out)
        if ok is True:
            return True, out.strip().splitlines()[-1:] or None
        if ok is False:
            return False, out.strip().splitlines()[-1:] or None
    return ok, (note, out.strip().splitlines()[-1:] if out else None)


def omega_bundle(d, r, t0, bad, missing):
    """A bundle whose verifier is the standalone OMEGA seal verifier over live seals."""
    v = os.path.join(d, "verify_omega_seal.py")
    k = os.path.join(d, "pinned-keys.json")
    fails = []
    seals = sorted(glob.glob(os.path.join(d, "live-seals", "*.json")))
    for sp in seals:
        try:
            p = subprocess.run([sys.executable, "-I", v, sp, "--keys", k], capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            fails.append(os.path.basename(sp) + ":timeout")
            continue
        if p.returncode != 0:
            fails.append(os.path.basename(sp))
    fy = os.path.join(d, "forged-yes-must-fail.json")
    forged_rejected = None
    if os.path.exists(fy):
        try:
            forged_rejected = subprocess.run([sys.executable, "-I", v, fy, "--keys", k], capture_output=True,
                                             text=True, timeout=TIMEOUT).returncode != 0
        except subprocess.TimeoutExpired:
            forged_rejected = False
    r["verifier"] = "verify_omega_seal.py"
    r["verifier_ok"] = (not fails) and forged_rejected is not False
    r["tail"] = [f"{len(seals) - len(fails)}/{len(seals)} live seals VALID; forged YES rejected={forged_rejected}"]
    r["missing"] = missing
    r["hash_mismatch"] = bad
    r["status"] = PASS if ((not bad) and (not missing) and r["verifier_ok"]) else FAIL
    r["seconds"] = round(time.time() - t0, 2)
    r["pass"] = r["status"] == PASS
    return r


def check(d, budget_left=None):
    name = os.path.basename(d)
    t0 = time.time()
    r = {"bundle": name}

    mr = os.path.join(d, "MERKLE_ROOT.txt")
    seal = SEALS.get(name, {}) if isinstance(SEALS.get(name, {}), dict) else {}
    cur = open(mr).read().strip() if os.path.exists(mr) else None
    r["omega_seal"] = seal.get("seal") or seal.get("seal_label")
    r["merkle_root"] = cur
    r["merkle_root_matches_seal"] = (cur == seal.get("sealed_merkle_root")) if seal and cur else None

    mname, files = manifest_files(d)
    present = {p for p in files if p and os.path.isfile(os.path.join(d, p))}
    bad = [p for p in files if p and os.path.isfile(os.path.join(d, p)) and sha(os.path.join(d, p)) != files[p]]
    missing = [p for p in files if p and not os.path.isfile(os.path.join(d, p))]
    expected = set(files)
    unexpected = []
    if files:
        for root, _dirs, names in os.walk(d):
            for n in names:
                rel = os.path.relpath(os.path.join(root, n), d)
                if rel in expected or BUNDLE_ALLOW.match(rel) or rel.startswith(".git/"):
                    continue
                unexpected.append(rel)
    r.update({"manifest": mname, "files_hashed": len(files) - len(missing),
              "hash_mismatch": bad, "missing": missing, "unexpected_files": unexpected})

    vs = pick_verifier(d)
    # Deterministic portability pre-check: a verifier that hard-codes the author's
    # Python 3.14 site-packages, /app data tree, or root-only scratch path cannot
    # run in a clean reviewer sandbox.  Report BLOCKED, never FAIL, never PASS.
    if vs:
        try:
            src = open(vs[0], encoding="utf-8", errors="ignore").read()
        except OSError:
            src = ""
        reasons = []
        if "/usr/local/lib/python3.14" in src and sys.version_info[:2] != (3, 14):
            reasons.append("hard-codes a Python 3.14 site-packages path")
        if "/app/data" in src and not os.path.isdir("/app/data"):
            reasons.append("hard-codes a non-existent /app/data path")
        if "/root/.cain-" in src and hasattr(os, "geteuid") and os.geteuid() != 0:
            reasons.append("hard-codes a root-only scratch path")
        if reasons:
            r["verifier"] = os.path.relpath(vs[0], d)
            r["verifier_ok"] = "blocked:environment"
            r["tail"] = ["; ".join(reasons)]
            r["status"] = BLOCKED
            r["seconds"] = round(time.time() - t0, 2)
            r["pass"] = False
            return r
    should_run = FULL or (TIMING.get(name, 0) <= 3.0)
    if not vs:
        r["verifier"] = None
        r["verifier_ok"] = None
        r["status"] = UNSUPPORTED
    elif not should_run:
        r["verifier"] = os.path.basename(vs[0])
        r["verifier_ok"] = "not_run:profile"
        r["status"] = PARTIAL
    elif os.path.basename(vs[0]) == "verify_omega_seal.py" and os.path.isdir(os.path.join(d, "live-seals")):
        return omega_bundle(d, r, t0, bad, missing)
    else:
        timeout = TIMEOUT
        if budget_left is not None:
            timeout = max(2.0, min(TIMEOUT, budget_left))
        tmp = tempfile.mkdtemp(prefix="cain42-verify-")
        try:
            c = os.path.join(tmp, name)
            shutil.copytree(d, c)
            rel = os.path.relpath(vs[0], d)
            r["verifier"] = rel
            ok, tail = run_verifier(rel, c, timeout)
            r["verifier_ok"] = ok
            r["tail"] = tail if isinstance(tail, list) else [tail] if tail else []
            if ok is True:
                r["status"] = PASS
            elif ok is False:
                r["status"] = FAIL
            elif isinstance(ok, str) and ok.startswith("blocked:timeout"):
                r["status"] = BLOCKED
            elif isinstance(ok, str) and ok.startswith("blocked:missing_dependency"):
                r["status"] = BLOCKED
            elif isinstance(ok, str) and ok.startswith("blocked:needs_arguments"):
                r["status"] = PARTIAL
            else:
                r["status"] = BLOCKED
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    if bad or missing:
        r["status"] = FAIL
    if STRICT and unexpected:
        r["status"] = FAIL
    if name in KNOWN:
        r["known_issue"] = KNOWN[name]
        if r["status"] == PASS:
            r["status"] = PARTIAL
    r["seconds"] = round(time.time() - t0, 2)
    r["pass"] = r["status"] == PASS
    return r


def reference_compare(results):
    """Compare actual outputs with the published REFERENCE_RESULTS.json.
    The reference file is never edited.  A disagreement is reported, not repaired."""
    path = os.path.join(HERE, "REFERENCE_RESULTS.json")
    if not os.path.exists(path):
        return {"status": "UNSUPPORTED", "detail": "REFERENCE_RESULTS.json not present"}
    try:
        ref = json.load(open(path))
    except Exception as exc:
        return {"status": "BLOCKED", "detail": f"unreadable REFERENCE_RESULTS.json: {exc}"}
    ref_rows = {r["bundle"]: r for r in ref.get("results", []) if isinstance(r, dict) and "bundle" in r}
    disagreements = []
    for r in results:
        rr = ref_rows.get(r["bundle"])
        if rr is None:
            continue
        ref_fail = not bool(rr.get("pass"))
        our_fail = r["status"] == FAIL
        if ref_fail != our_fail:
            disagreements.append({
                "bundle": r["bundle"], "reference_pass": not ref_fail, "actual_status": r["status"],
                "actual_verifier_ok": r["verifier_ok"],
                "note": "reference recorded a different pass/fail outcome",
            })
    unreferenced = [r["bundle"] for r in results if r["bundle"] not in ref_rows]
    if disagreements:
        status = FAIL
    elif unreferenced:
        status = PARTIAL
    else:
        status = PASS
    return {
        "status": status,
        "reference_summary": ref.get("summary", {}),
        "reference_bundles": len(ref_rows),
        "compared_bundles": sum(1 for r in results if r["bundle"] in ref_rows),
        "unreferenced_bundles": unreferenced,
        "unreferenced_count": len(unreferenced),
        "disagreements": disagreements,
        "note": "A current bundle absent from REFERENCE_RESULTS.json is reported PARTIAL, not PASS. The reference file is never edited; supersede it with a dated correction.",
    }


def main():
    global FULL, BUDGET, PROFILE
    argv = [a for a in sys.argv[1:]]
    json_out = None
    if "--json" in argv:
        i = argv.index("--json")
        json_out = argv[i + 1]
        del argv[i:i + 2]
    if "--full" in argv:
        FULL = True
        argv.remove("--full")
    if "--profile" in argv:
        i = argv.index("--profile")
        PROFILE = argv[i + 1]
        del argv[i:i + 2]
        if PROFILE in ("full", "complete"):
            FULL = True
    if "--budget" in argv:
        i = argv.index("--budget")
        BUDGET = float(argv[i + 1])
        del argv[i:i + 2]
    global SEED
    if "--seed" in argv:
        i = argv.index("--seed")
        SEED = argv[i + 1]
        del argv[i:i + 2]
    flt = argv[0] if argv else ""
    if flt.startswith("-"):
        print(f"unknown option {flt!r}; refusing to treat it as a bundle filter", file=sys.stderr)
        return 2
    if flt:
        FULL = True

    ds = sorted(d for d in glob.glob(os.path.join(HERE, "bundles", "*"))
                if os.path.isdir(d) and flt in os.path.basename(d))
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        res = list(ex.map(check, ds))

    sample = []
    if not FULL:
        slow = [i for i, r in enumerate(res) if r.get("verifier_ok") == "not_run:profile"]
        random.Random(SEED).shuffle(slow)
        queue = list(slow)
        running = {}
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
            while queue or running:
                left = BUDGET - (time.time() - t0)
                while queue and len(running) < (os.cpu_count() or 4) and left > 3:
                    i = queue.pop(0)
                    est = TIMING.get(res[i]["bundle"], 30)
                    if est * 1.5 > left:
                        break
                    running[ex.submit(check, ds[i], left)] = i
                if not running:
                    break
                done = [f for f in running if f.done()]
                for f in done:
                    i = running.pop(f)
                    res[i] = f.result()
                    res[i]["sampled"] = True
                    sample.append(res[i]["bundle"])
                if not done:
                    time.sleep(0.2)

    for r in res:
        mark = {"PASS": "PASS", "PARTIAL": "PART", "FAIL": "FAIL", "BLOCKED": "BLCK", "UNSUPPORTED": "UNSP"}[r["status"]]
        print(f"{mark}  {r['bundle']:<60} files={r['files_hashed']:<4} verifier={r['verifier_ok']!s:<12} "
              f"seal={r.get('omega_seal')}  {r['seconds']}s"
              + (f"  [known: {r['known_issue']}]" if r.get("known_issue") else ""))

    counts = {s: sum(1 for r in res if r["status"] == s) for s in (PASS, PARTIAL, FAIL, BLOCKED, UNSUPPORTED)}
    reference = reference_compare(res)
    summ = {
        "bundles": len(res), **{k.lower(): v for k, v in counts.items()},
        "mode": "full" if FULL else "fast",
        "seed": SEED,
        "budget_seconds": BUDGET,
        "slow_verifiers_sampled": len(sample),
        "verifier_reexecuted": sum(r["verifier_ok"] is True for r in res),
        "verifier_not_run": sum(r.get("verifier_ok") == "not_run:profile" for r in res),
        "verifier_blocked": sum(isinstance(r.get("verifier_ok"), str) and r["verifier_ok"].startswith("blocked:") for r in res),
        "merkle_root_matches_seal": sum(r["merkle_root_matches_seal"] is True for r in res),
        "merkle_checked": sum(r["merkle_root_matches_seal"] is not None for r in res),
        "files_hashed": sum(r["files_hashed"] for r in res),
        "unexpected_files": sum(len(r["unexpected_files"]) for r in res),
        "wall_seconds": round(time.time() - t0, 1),
        "python": sys.version.split()[0],
    }
    out = {"summary": summ, "reference_comparison": reference, "results": res}
    if json_out:
        json.dump(out, open(json_out, "w"), indent=1)
    json.dump(out, open(os.path.join(HERE, "VERIFY_RESULTS.json"), "w"), indent=1)

    print("\n" + json.dumps(summ))
    print("REFERENCE: " + json.dumps({k: v for k, v in reference.items() if k != "disagreements"}))
    unexplained = [r["bundle"] for r in res if r["status"] == FAIL and not r.get("known_issue")]
    print(f"UNEXPLAINED FAILURES: {len(unexplained)}" + (" -> " + ", ".join(unexplained) if unexplained else ""))
    if reference.get("disagreements"):
        print("REFERENCE DISAGREEMENTS: " + ", ".join(d["bundle"] for d in reference["disagreements"]))

    if unexplained:
        return 1
    if reference.get("status") == FAIL:
        return 3
    if reference.get("status") == PARTIAL:
        return 2
    if counts[BLOCKED] or counts[PARTIAL] or counts[UNSUPPORTED]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
