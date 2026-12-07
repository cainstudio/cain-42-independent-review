# Audit reproduction

Everything here was executed on 2026-12-07 UTC from a temporary Linux directory with outbound HTTPS. No local
vendor working tree was used. The commands below are the same ones that produced `results/`.

## Environment

```text
Python       3.14.4
cryptography 51.0.1
numpy        2.5.5
sympy        1.14.0
git          shallow clone (--depth 1 --single-branch)
```

A reviewer may use Python 3.11+; record your actual versions. `requirements-audit.txt` pins the versions used in
this run. `numpy` and `sympy` are required by a minority of bundle verifiers; without them those checks are
`BLOCKED`, not `FAIL`.

## Clean setup

```bash
tmp=$(mktemp -d /tmp/cain42-review-XXXXXX)
cd "$tmp"
git clone --depth 1 https://github.com/cainstudio/cain-42-independent-review
cd cain-42-independent-review
python3 -m venv .audit-venv
. .audit-venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-audit.txt
python -V
python -c "import cryptography,numpy,sympy;print(cryptography.__version__,numpy.__version__,sympy.__version__)"
```

## Key pinning (do this before the run)

```bash
python3 tools/key_trust.py --trust keys/key-trust.json \
  --issuer-url https://cainstudio.online/fabric/omega-seal --json
```

Expected on 2026-12-07:

- schema `cain42.key_trust.v1`, no trust issues;
- OMEGA decision key `8fcdf85b4a675f0e`;
- fingerprint `8fcdf85b4a675f0ebe3915613ec958ea6e02369c2ad26cb70c9fe42fed87569c`;
- issuer endpoint returns the same key.

That is **consistency**, not independent trust. The bootstrap assumption is written in `keys/key-trust.json`: a
human must pin the fingerprint out of band. No third party has attested it.

Fetch the other two issuer sources and record them:

```bash
curl -sS https://cainstudio.online/keystone/public-key
curl -sS https://cainstudio.online/.well-known/cain-keys.json
```

The keystone key signs execution-record hashes. The `.well-known` keys are PBFT cluster replicas. Neither is the
OMEGA publication key.

## Fast profile

```bash
CAIN_AUDIT_SEED=audit-3min python3 tools/verify_evidence.py --quick --profile fast --seed audit-3min
```

Record: repo SHAs, counts by status, unexplained failures, reference disagreements, key status, tamper status.
`PARTIAL` means slow verifiers were not sampled. It is not a pass.

## Complete profile

```bash
python3 tools/verify_evidence.py --quick --profile full --seed audit-3min-full
python3 tools/verify_evidence.py --profile full --seed audit-3min-full
```

The first covers `cain-42-verifier-kits` and `cain-42-governed-shared-memory` and runs every bundle verifier. The
second covers all seven public evidence repositories. Expect this to take longer than three minutes; a strict
three-minute deadline must not be allowed to turn a timeout into a pass.

## Raw verifier (without the runner)

Each evidence repository ships its own `verify_all.py`. The runner copies a pinned verifier
(`tools/verify_all_v2.py`, SHA-256 recorded in `results/*/AUDIT_RESULTS.json`) into a temporary clone. A reviewer may
instead run the repository's own file:

```bash
git clone --depth 1 https://github.com/cainstudio/cain-42-governed-shared-memory
cd cain-42-governed-shared-memory
python3 -I verify_all.py --profile full
```

Statuses and exit codes are documented at the top of that file.

## Tamper suite

```bash
python3 tools/tamper_suite.py \
  --bundle <evidence-repo>/bundles/e380m-shared-memory-2026-11-26 \
  --seal <verifier-kits>/omega-publication-seals/seals/ace-autonomous-cognitive-evolution-2026-11-29.json \
  --trust keys/key-trust.json \
  --other-bundle <evidence-repo>/bundles/e383m-durable-memory-2026-11-26 \
  --json tamper.json
```

The source tree is hashed before and after. `original_unchanged` must be `true`.

## Statistical recomputation

```bash
python3 tools/stat_tools.py demo
python3 tools/stat_tools.py paired paired.json
```

Input format: `{"a": [...], "b": [...]}` with paired observations. The tool returns the paired t statistic,
two-sided p, Cohen's dz, bootstrap CI, sign test, Holm-adjusted p-values, and approximate power. It does not choose
your hypotheses; that must be preregistered.

## Recording a review

Copy `THIRD_PARTY_REVIEW_TEMPLATE.md` to `reviews/<date>-<reviewer>.md`, fill it with actual commands and outputs,
and open a pull request. A review that reports a failure is as welcome as one that reports a pass. Do not edit an
existing review; supersede it with a new dated file.
