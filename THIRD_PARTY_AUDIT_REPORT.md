# CAIN-42 pre-submission infrastructure audit (vendor-run, not third-party)

> **Correction (2026-12-07):** This document is a **vendor-run pre-submission
> infrastructure audit**, not an independent third-party audit. It was produced
> by CAIN-42's own tooling in the vendor environment with vendor-pinned keys. No
> unaffiliated reviewer performed, reviewed or signed it. The filename
> `THIRD_PARTY_AUDIT_REPORT.md` is retained for link stability. The independent
> milestone is still **NOT REVIEWED: 0 external attestations**.

**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

- Run started (UTC): `2026-12-07T10:09:33Z`
- Run finished (UTC): `2026-12-07T10:39:43Z`
- Python: `3.14.4`
- Platform: `Linux-7.0.0-43-generic-x86_64-with-glibc2.43`
- Pinned verifier SHA-256: `2c3ee4db6ea8bf6fe3791f754c5842e997960e3e70c6ab5be57ff9fafa4c7d74`
- Seed: `audit-3min-final`
- Profile: `full`
- Raw run directory: `results/20261207T100933Z`

## Verdict

**Infrastructure verdict: `BLOCKED`**

This verdict covers record-level integrity, key pinning consistency, and adversarial rejection. It does **not** cover scientific correctness, engine correctness, or independent replication.

A `BLOCKED` verdict here is not a hash mismatch. In this run every hashed file and every checked Merkle binding matched. The verdict is `BLOCKED` because three bundles could not complete (two import the withheld engine; one exceeded 600 s) and one repository's `REFERENCE_RESULTS.json` covers only 119 of 344 current bundles. `PARTIAL` marks repositories whose only failures are published, explained known issues.

The audited SHA may be a remediation-branch commit because the branch carries the verifier fixes used for the run; the published main SHA is shown separately for provenance.

| Layer | Result |
|---|---|
| Cryptographic record integrity | `BLOCKED` |
| Pinned key trust | `PASS` |
| A–O tamper resistance | `PASS` (15/15 rejected) |
| Experimental reproducibility | see per-repository full profile below |
| Scientific validity | `NOT ESTABLISHED` |
| Independent replication | `NOT ESTABLISHED` (0 external reproductions) |

## Repositories and commit SHAs

| Repository | Published main SHA | Audited SHA | Status | PASS | FAIL | BLOCKED | PARTIAL | Reference | Unreferenced |
|---|---|---|---|---|---|---|---|---|---|
| `cain-42-verifier-kits` | `4f9196a0ce4f080ea4f59a87f39e6d829b65eed1` | `4f9196a0ce4f080ea4f59a87f39e6d829b65eed1` | `PASS` | 0 | 0 | 0 | 0 | `UNSUPPORTED` | - |
| `cain-42-governed-shared-memory` | `8d687cc006283c8e7d11830129a154cb1cd23647` | `12cb70ea76df025d52c7f2d4477f3ab144257787` | `PASS` | 64 | 0 | 0 | 0 | `PASS` | 0 |
| `cain-42-early-rsi-e129-e300` | `bc4e4aeb44779f16137b91579b769ecb81756269` | `91fc81b574df15b5a955210d90725987ecf0c002` | `PARTIAL` | 145 | 2 | 0 | 0 | `PASS` | 0 |
| `cain-42-sia-discovery-science` | `d29d4ad44e1665ab143f17281f130013822fc499` | `4aecac8b2e3a796601d0f304d5ad5e972327f586` | `PASS` | 78 | 0 | 0 | 0 | `PASS` | 0 |
| `cain-42-superorganism-quorum-laws` | `b52b004efcfd9b425a61f31e1a0935ddc58c2a69` | `65cfcb453db4e40c4db1ad3938a1378fd0265740` | `BLOCKED` | 343 | 1 | 0 | 0 | `PARTIAL` | 225 |
| `cain-42-omega-seal-and-pbft-anchoring` | `3b57b2af71ab198a589952f5012dfc8a084c07ba` | `49f0fbabc0ca28b7159ac759f1c53154dcfc6bcb` | `PARTIAL` | 50 | 2 | 0 | 0 | `PASS` | 0 |
| `cain-42-inheritance-organisms` | `cee3e5f3ec2a28fff45fd04cd704de2ff2af47cc` | `7d7b066761947c84b2a8c1791aae45e3c7464955` | `BLOCKED` | 86 | 0 | 3 | 0 | `PASS` | 0 |

## Key trust

- Trust issues: `0`
- Issuer endpoint consistency: `PASS`
- Bootstrap assumption: The verifier trusts the public keys in this file because a human pinned them out of band. Fetching the same keys from cainstudio.online only proves the issuer still serves them; it does not create independent trust. No third party has attested these keys.
- No third party has attested the keys. Consistency with the issuer endpoint is not independent trust.

## Tamper suite

- Attacks: 15; rejected: 15; not rejected: `[]`
- Original repository unchanged: `True`

## Unexplained failures

None. This does not mean every verifier ran; see `BLOCKED` and `PARTIAL` counts.

## Known failures, blocked checks, and unsupported bundles

- `e165-self-improver-breakthrough-2026-11-24` — `FAIL` (known: two candidate source diffs are withheld from the public copy (IP); the bundle verifier requires them) — two candidate source diffs are withheld from the public copy (IP); the bundle verifier requires them
- `e295-complete-version-space-2026-11-25` — `FAIL` (known: study WITHDRAWN before publication (unsound candidate filter); kept as a record, not cited as evidence) — study WITHDRAWN before publication (unsound candidate filter); kept as a record, not cited as evidence
- `e295-complete-version-space-2026-11-25` — `FAIL` (known: study WITHDRAWN before publication (unsound candidate filter); kept as a record, not cited as evidence) — study WITHDRAWN before publication (unsound candidate filter); kept as a record, not cited as evidence
- `rsi-kit-2-2026-11-30` — `FAIL` (known: a reviewer kit, not a study: it re-verifies other bundles and expects the clawx-site/evidence directory layout) — a reviewer kit, not a study: it re-verifies other bundles and expects the clawx-site/evidence directory layout
- `rsi-reviewer-kit-2026-11-30` — `FAIL` (known: a reviewer kit, not a study: it re-verifies other bundles and expects the clawx-site/evidence directory layout) — a reviewer kit, not a study: it re-verifies other bundles and expects the clawx-site/evidence directory layout
- `cmp-composition-2026-11-29` — `BLOCKED` — ['missing dependency', ["ModuleNotFoundError: No module named 'cain'"]]
- `e464-evg-bounded-memory-2026-11-28` — `BLOCKED` — timeout after 600.0s
- `meta-meta-recursive-improvement-2026-11-29` — `BLOCKED` — ['missing dependency', ["ModuleNotFoundError: No module named 'cain'"]]

## Reference-results discrepancies

- `cain-42-superorganism-quorum-laws`: 225 current bundles are absent from `REFERENCE_RESULTS.json` (which covers 119). The reference file was not edited; this is a published discrepancy.

## Environment failures distinguished from evidence failures

A `BLOCKED` result means a missing optional dependency, a timeout, or a sandbox incompatibility, not a bad hash. A `PARTIAL` result means a slow verifier was not run in the chosen profile. Neither is a pass. The complete profile runs every verifier and removes the `PARTIAL` class for the repositories it covers.

The CI gate on Python 3.12 additionally found four `cain-42-governed-shared-memory` verifiers bound to the author's host (hard-coded `/root`, `/app`, and Python 3.14 `site-packages` paths). They are reported `BLOCKED:environment`, not `FAIL`; see `FINDINGS.md` F14. The same bytes pass on the author's Python 3.14 root host, which is itself a reproducibility finding.

## KSR-83 statistical recomputation (from public raw records)

- Input: `/root/audit-tmp/cain42-rsi-datasets/ksr83/confirm.jsonl`; 16 seeds x 10 arms.
- Code: `tools/recompute_ksr83.py`; output: `results/ksr83/STATISTICAL_RECOMPUTATION.json`.

| Contrast vs FULL | Published | Recomputed | p |
|---|---|---|---|
| vs NO_INHERITANCE | 0.398 | 0.3984 | 3.23e-08 |
| vs NO_DIAGNOSIS | 0.435 | 0.4349 | 2.53e-09 |
| vs SHUFFLED_FAILURE_MEMORY | 0.016 | 0.0156 | 0.712 |

Recomputed interpretation: Diagnosis content is not isolated: FULL vs SHUFFLED_FAILURE_MEMORY is null. The full system is not better than RESET or FROZEN meta under Holm correction, and the generational change is negative. This is consistent with the sealed record's own FAIL verdicts on compounding and second-order meta-improvement; it does not support a claim of recursive compounding.

## Scope and limitations

- Engine source is withheld. Engine correctness is `NOT TESTABLE`.
- The issuer controls the keys and the evidence hosting. Independence is `PARTIAL` at best.
- No external reviewer has signed a review. No external party has reproduced a scientific result.
- A valid signature authenticates a record; it does not validate a scientific conclusion.
- Scientific claims are classified in `RSI_CLAIM_REGISTER.md`; infrastructure results here do not upgrade them.

## Reproduction

See `AUDIT_REPRODUCTION.md`. The exact command for this run was:

```bash
python3 tools/verify_evidence.py --profile full --seed audit-3min
```

