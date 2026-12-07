# Security review scope

**Status: NOT COMMISSIONED.** No external security review has been performed. This document is the scope an
independent firm would receive; it is not a finding.

## In scope

1. Key management: generation, storage, rotation, revocation, recovery, separation of duties.
2. Signature validation: Ed25519, canonical serialization, domain separation, replay resistance.
3. Manifest substitution: cross-bundle manifests, path traversal, duplicate entries, missing files.
4. Merkle verification: leaf construction, root recomputation, inclusion proofs, second-preimage handling.
5. Authorization enforcement: fail-closed behaviour, unknown/error handling, capability single-use.
6. Evidence provenance: record → seal → publication chain, supersession, immutability.
7. Supply chain: pinned dependencies, lockfiles, build reproducibility, CI provenance.
8. Verifier isolation: `python3 -I`, no CAIN imports, no network requirement for offline checks.
9. Dependency vulnerabilities: `cryptography`, `numpy`, `sympy`, Python runtime.
10. Privilege boundaries: reviewer cannot escalate to signer; bundle cannot establish its own authority.
11. Tamper resistance: bytes, manifests, signatures, roots, records, keys, revocation.
12. Audit-log integrity: WORM claims, append-only claims, deletion resistance.

## Out of scope

- Scientific correctness of RSI claims.
- Engine source correctness (withheld).
- Cloud provider physical security.
- Legal admissibility.

## Severity model

| Severity | Definition |
|---|---|
| CRITICAL | A forged or substituted evidence record can be made to verify, or authorization can be bypassed. |
| HIGH | A required check can be skipped while the tool exits success, or a key can be substituted without detection. |
| MEDIUM | A reproducibility or denial-of-verification issue with a practical workaround. |
| LOW | Hygiene, documentation, or defence-in-depth gap. |
| INFORMATIONAL | Observation with no direct security impact. |

## Remediation evidence required

Every finding needs: reproduction steps, affected commit SHA, fix commit SHA, a retest command, and the retest
output. A finding is not "resolved" until the retest passes. A fix that changes the threat model must say so.

## Independence

The review firm must not be paid contingent on a passing result, must control its own test environment, and must be
free to publish a negative finding. The vendor must not be the sole reviewer of the reviewer.
