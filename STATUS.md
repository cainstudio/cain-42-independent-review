# Review Status — literal, not aspirational

**Status line:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Generated:** 2026-12-07

---

## Milestone table

| Milestone | Required evidence | Current | Notes |
|---|---|---|---|
| **READY FOR INDEPENDENT REVIEW** | Public evidence, executable verification, reproduction instructions, claim register, negative results, limitations, reviewer templates, no dependence on engine source or vendor infrastructure. | **YES** | This package. Verified by `verification/verify_chain.py`. |
| **INDEPENDENTLY REVIEWED** | At least one unaffiliated researcher completed a documented review, published under their own control. | **NO** | 0 reviewers. No names, affiliations, quotes or badges are claimed. |
| **INDEPENDENTLY REPLICATED** | An unaffiliated party re-ran the experiment under a protocol fixed in advance and obtained a consistent result, or a clearly bounded partial reproduction. | **NO** | 0 replications. Record-level re-analysis is not replication. |

A fourth state is sometimes useful:

| State | Current |
|---|---|
| **RECORD-LEVEL REPRODUCED (same package, same team)** | Yes: vendor verifiers 22/22 (KSR-83) and 15/15 (KSR-92); independent re-analysis matches. |
| **EXTERNALLY REVIEWED** | No. |
| **EXTERNALLY REPLICATED** | No. |

---

## What was actually executed for this package

| Check | Result | Where |
|---|---|---|
| KSR-83 manifest, Merkle root, prereg hash, 22 checks | PASS 22/22 | `verification/VERIFICATION_REPORT.json` |
| KSR-92 manifest, Merkle root, prereg hash, 15 checks | PASS 15/15 | `verification/VERIFICATION_REPORT.json` |
| Full chain verification (includes seal hash, verdict and seal-root binding) | PASS 32/32 | `verification/VERIFICATION_REPORT.json` |
| Detached Ed25519 review-time attestation | KSR-83 PASS; KSR-92 PASS | `ATTESTATION.md`, `verifier/` |
| Independent recomputation of every KSR-83 contrast | PASS (mean and p within tolerance) | `analysis/REANALYSIS_RESULTS.json` |
| Independent recomputation of every KSR-92 contrast | PASS (mean, p, decision class) | `analysis/REANALYSIS_RESULTS.json` |
| Phase 3 factorial coverage | 9 of 10 cells present or approximate; SINGLE-GENERATION missing | `analysis/PHASE3_FACTORIAL_GAP.json` |
| Tamper detection (byte flip, delete, manifest rewrite, Merkle rewrite) | 4/4 rejected | `adversarial/TAMPER_TEST_RESULTS.json` |
| Fully self-consistent forgery accepted by the record-level verifier | Yes (documented limitation) | `adversarial/TAMPER_TEST_RESULTS.json` T6 |
| Stats calibration (type I, family-wise error, optional stopping) | See results | `benchmarks/evaluator_calibration/RESULTS.json` |
| External review | Not performed | — |
| External replication | Not performed | — |

---

## Exact science-state declarations

These are the only allowed headline declarations for this package:

1. **AGI: NOT ESTABLISHED.** No claim in the register meets a general-intelligence
   bar. Constructed benchmark gains do not change this.
2. **RSI: EXPERIMENTAL.** First-order inheritance is supported but preliminary on
   constructed substrates. Second-order meta-improvement and generational
   compounding are not demonstrated; KSR-83's measured late−early slope is
   negative.
3. **LEVEL E: NOT ESTABLISHED.** No Level E claim is made or supported.

Do not collapse these into one "PASS". Do not convert "ready for review" into
"reviewed". Do not convert "record-level reproduced" into "independently
replicated".

### Seal status (not a pass/fail badge)

| Record | Official seal | Verdict | `authorizes` |
|---|---|---|---|
| KSR-83 | `OMEGA-000002072` | **ALLOWED** (after 2026-12-07 packaging fix) | **true** |
| KSR-92 | `OMEGA-000002065` | ALLOWED | true |

The earlier KSR-83 receipt `OMEGA-000002051` was **DENIED** at the `verifier`
stage because four presentation files were outside the manifest. That denial is
archived, not erased, in `evidence/ksr83-history/OMEGA-000002051-DENIED.json`.
The current seal is `OMEGA-000002072` after the files were added to the manifest
and the bundle verified 22/22. This is a packaging correction, not a scientific
reversal, and the seal remains operator-issued. The earlier `OMEGA-000002016`
label was never issued for KSR-83.

---

## Open blockers to a stronger scientific status

| Blocker | Type | Consequence |
|---|---|---|
| No external reviewer | Participation | Cannot claim INDEPENDENTLY REVIEWED. |
| No external replication | Participation | Cannot claim INDEPENDENTLY REPLICATED. |
| Engine source withheld | IP | Cannot re-execute the invention engine; only record-level analysis. |
| Task generator internal | Design | Held-out status is asserted, not independently provable. |
| One host / one programme | Design | Common-mode and selection risks remain. |
| No external timestamp of preregistrations | Provenance | Ordering of freeze vs run is asserted by the operator. |
| No blinded external novelty judge | Evaluation | KSR-83 novelty is exact but internal. |
| Self-consistent forgery accepted | Cryptographic limit | Seals and manifests prove integrity relative to an anchor, not truth. |

Each blocker is mapped to a mitigation or a required next experiment in
`docs/KNOWN_LIMITATIONS.md` and `docs/CIRCULAR_VALIDATION_REGISTER.md`.
