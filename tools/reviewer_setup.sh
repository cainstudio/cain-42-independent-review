#!/usr/bin/env bash
# One-command reviewer setup.  Creates an isolated virtual environment, pins
# dependencies, confirms key trust, and runs the fast cryptographic audit.
set -euo pipefail

cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"

echo "[1/5] checking $PY"
"$PY" -c 'import sys; print(sys.version)'

echo "[2/5] creating .audit-venv"
if [ ! -d .audit-venv ]; then
  "$PY" -m venv .audit-venv
fi
# shellcheck disable=SC1091
. .audit-venv/bin/activate

echo "[3/5] installing pinned dependencies"
python -m pip install --upgrade pip >/dev/null
python -m pip install -r requirements-audit.txt

echo "[4/5] key trust"
python tools/key_trust.py --trust keys/key-trust.json \
  --issuer-url https://cainstudio.online/fabric/omega-seal --json | tee results/key-trust-setup.json

echo "[5/5] fast evidence audit (use --profile full for every verifier)"
python tools/verify_evidence.py --quick --profile fast --seed "${CAIN_AUDIT_SEED:-audit-3min}"

echo "done. See results/ for the machine-readable output."
echo "Reminder: cryptographic integrity is not scientific correctness, and no external review has occurred."
