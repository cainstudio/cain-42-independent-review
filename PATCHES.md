# Remediation branches

Pushed on 2026-12-07. Each branch is additive and does not rewrite historical evidence, seals, or reference results.
Merge to `main` only after the repository's audit gate passes.

| Repository | Branch | Commit | What it changes |
|---|---|---|---|
| cain-42-verifier-kits | `audit/remediation-2026-12-07` | `5a0b36b` | Pinned key-trust metadata, revocations, `verify_key_trust.py`, `audit_kit/` tamper suite, pinned deps, CI audit gate |
| cain-42-governed-shared-memory | `audit/remediation-2026-12-07` | `7458bf7` | `verify_all.py` status taxonomy + reference comparison, `requirements-audit.txt`, `AUDIT.md`, CI gate |
| cain-42-early-rsi-e129-e300 | `audit/remediation-2026-12-07` | `c27cf2f` | same |
| cain-42-sia-discovery-science | `audit/remediation-2026-12-07` | `96a8f7f` | same |
| cain-42-superorganism-quorum-laws | `audit/remediation-2026-12-07` | `d539fd2` | same |
| cain-42-omega-seal-and-pbft-anchoring | `audit/remediation-2026-12-07` | `e3fd332` | same |
| cain-42-inheritance-organisms | `audit/remediation-2026-12-07` | `454f962` | same |

## Behaviour changes

- A missing optional dependency is `BLOCKED`, not `FAIL`.
- A verifier timeout is `BLOCKED`, not `FAIL` and never `PASS`.
- A slow verifier not sampled in the fast profile is `PARTIAL`.
- A current bundle absent from `REFERENCE_RESULTS.json` makes the reference comparison `PARTIAL`.
- Exit codes: `0` all pass, `1` unexplained fail, `2` incomplete, `3` reference disagreement.

## What the branches do not do

- They do not edit any bundle, manifest, Merkle root, OMEGA seal, or `REFERENCE_RESULTS.json`.
- They do not rotate or revoke a key.
- They do not merge themselves.
- They do not create independent trust.

## Merge gate

The branch CI runs the complete profile and fails on an unexplained `FAIL`. A `BLOCKED` or `PARTIAL` result fails the
gate by design: incomplete verification is not a pass. If a repository has a known published issue (for example a
withheld IP source), the gate still records it as `FAIL` and the reviewer must read the published explanation; it is
not silently waived.
