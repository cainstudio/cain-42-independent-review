#!/usr/bin/env bash
# One-command independent review setup.
# Requires Python 3.10+ and git. No network, no API key, no CAIN package.
set -euo pipefail

cd "$(dirname "$0")"

PY="${PYTHON:-python3}"
if ! command -v "$PY" >/dev/null 2>&1; then
  echo "ERROR: $PY not found. Install Python 3.10+." >&2
  exit 2
fi

"$PY" - <<'PY'
import sys
if sys.version_info < (3, 10):
    sys.exit("ERROR: Python 3.10+ required; found %s" % sys.version.split()[0])
PY

echo "== 1/7 build evidence index =="
"$PY" verification/build_index.py

echo "== 2/7 independent re-analysis of KSR-83 and KSR-92 =="
"$PY" analysis/reanalyse_ksr.py

echo "== 3/7 Phase 3 factorial coverage =="
"$PY" analysis/phase3_factorial.py

echo "== 4/7 tamper and self-consistent-forgery suite =="
"$PY" adversarial/tamper_suite.py

echo "== 5/7 contamination scan (heuristic) =="
"$PY" adversarial/contamination_scan.py

echo "== 6/7 statistical calibration =="
"$PY" benchmarks/evaluator_calibration/simulate.py >/dev/null
echo "calibration written to benchmarks/evaluator_calibration/RESULTS.json"

echo "== 7/7 full chain verification =="
"$PY" verification/verify_chain.py

echo
echo "READY FOR INDEPENDENT REVIEW (infrastructure)."
echo "NOT independently reviewed. NOT independently replicated."
echo "External reviewers: 0. External replications: 0."
echo
echo "Reports:"
echo "  verification/VERIFICATION_REPORT.json"
echo "  analysis/REANALYSIS_RESULTS.json"
echo "  analysis/PHASE3_FACTORIAL_GAP.json"
echo "  adversarial/TAMPER_TEST_RESULTS.json"
echo "  adversarial/CONTAMINATION_SCAN.json"
echo "  benchmarks/evaluator_calibration/RESULTS.json"
