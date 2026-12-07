# CAIN-42 RSI claim register

Every material claim, mapped to public evidence and classified. Classifications are deliberately narrow.

Legend:

- **DEMONSTRATED** — independently reproducible from public artifacts *and* independently replicated. None of the
  scientific claims reach this level.
- **RECORD-LEVEL VERIFIED** — the bytes, hashes and Merkle roots verify in this package, but the run is same-team
  and has no detached third-party signature. Infrastructure only; not a scientific or independent classification.
- **SUPPORTED-PRELIM** — the authors' own verifier and records support it; no independent replication.
- **PARTIAL** — some prespecified gates pass, others fail or are blocked.
- **NOT-DEMONSTRATED** — the evidence does not support the claim.
- **CONTRADICTED** — public evidence points against it.
- **NOT-REPRODUCED** — no external party has reproduced it (applies in addition to the above).
- **NOT-TESTABLE** — the required artifact (engine source, proprietary weights) is withheld.

| ID | Claim | Public evidence | Internal result | Classification |
|---|---|---|---|---|
| C01 | CAIN-42 is AGI | All public status lines | Explicitly `NOT ESTABLISHED` | **NOT-DEMONSTRATED** |
| C02 | CAIN-42 has reached Level E autonomy | `reviewer_kit_level_e/`, status pages | `LEVEL E: NOT ESTABLISHED` | **NOT-DEMONSTRATED** |
| C03 | Bounded object-level primitive invention (KSR-83) | `cain42-ksr83`; official seal `OMEGA-000002051` **DENIED** (the earlier label `OMEGA-000002016` was never issued for KSR-83) | 16/16 seeds admitted an out-of-closure primitive | **SUPPORTED-PRELIM / NOT-REPRODUCED** |
| C04 | Failure-directed invention (KSR-83) | KSR-83 record | vs no-diagnosis +0.435 (p=2.5e-09); vs shuffled memory +0.016 n.s. | **PARTIAL / NOT-REPRODUCED** |
| C05 | Second-order meta-improvement (KSR-83) | KSR-83 record | headroom +0.0069 < 0.10; preregistered `BLOCKED` | **NOT-DEMONSTRATED** |
| C06 | Level-3 second-order AST meta-RSI (E383 H3) | `E383/`, seal `OMEGA-000000438` | `P_evolved` +0.2906, p=0.00025, 20/20 wins | **SUPPORTED-PRELIM**, conflicts with C05; **NOT-REPRODUCED** |
| C07 | Closed-loop Level-4 replication and unseen-target adaptation (E383 H4) | `E383/` | 3/4 primary, 4/4 replication, +0.3163 on 12 unseen targets | **SUPPORTED-PRELIM / NOT-REPRODUCED** |
| C08 | Cross-domain transfer | KSR-83 and E383 H6 | KSR-83 far transfer −0.047 n.s.; E383 reports 4/4 positive transfers | **CONFLICTING / NOT-REPRODUCED** |
| C09 | Generational compounding | KSR-83 | late − early −0.225; not better than reset (+0.020 n.s.) | **NOT-DEMONSTRATED** |
| C10 | Knowledge inheritance | KSR-83, `cain-42-inheritance-organisms` | same causal contrast as capability | **SUPPORTED-PRELIM / NOT-REPRODUCED** |
| C11 | Reliability (160/160 lineages, exact admission) | KSR-83 | 160/160, no seed dropped | **SUPPORTED-PRELIM / NOT-REPRODUCED** |
| C12 | Independent novelty | KSR-83 | `PENDING`, no blinded external judge | **NOT-DEMONSTRATED** |
| C13 | Real executable Python AST repair (E383 H5) | `E383/` | 20/20 vs 17/20 random, `holm_p = 0.250437` | **NOT-DEMONSTRATED** (fails stated threshold) |
| C14 | External reproduction | All repositories | `external_reproductions: 0`, H8 `BLOCKED` | **NOT-REPRODUCED** |
| C15 | Engine correctness | Withheld source | Not inspectable | **NOT-TESTABLE** |
| C16 | Benchmark contamination resistance | No public contamination audit | Not tested | **NOT-DEMONSTRATED** |
| C17 | Evidence integrity (record level) | This kit, 2026-12-07 run | 758 PASS, 5 known FAIL, 11 BLOCKED, 0 unexplained across seven repos; 64/64 on `cain-42-governed-shared-memory` on the vendor host; 15/15 tamper rejected; key fingerprint matched | **RECORD-LEVEL VERIFIED (same-team run)**; 4 host-coupled verifiers are BLOCKED on a clean host |
| C18 | Agentic-75 "75/75 verified artifacts" | Product review repos | Vendor self-test | **SUPPORTED-PRELIM / NOT-REPRODUCED** |
| C19 | Cryptographic authenticity of OMEGA seals | `cain-42-verifier-kits` | 710/710 seals verified in this audit against the pinned key | **RECORD-LEVEL VERIFIED (same-team run)**; trust bootstrap vendor-published |
| C20 | Independent security audit | — | None commissioned | **NOT-DEMONSTRATED** |
| C21 | Beats reset / frozen-meta / compute-matched baseline | KSR-83 raw records, `results/ksr83/` | not significant after Holm (reset raw p=0.289; frozen p=0.629; 2× compute raw p=0.042, Holm 0.292) | **NOT-DEMONSTRATED** |

## Recomputation note (2026-12-07)

The public raw KSR-83 records were re-analysed with `tools/recompute_ksr83.py` (no CAIN engine code). The headline
means and p-values for no-inheritance (+0.398, p=3.23e-08) and no-diagnosis (+0.435, p=2.53e-09) reproduce exactly.
The same records show that the full system does **not** beat reset, frozen-meta, or 2× compute after correction, that
the generational change is negative (−0.225), and that far transfer is negative (−0.047, n.s.). This is consistent
with the project's own FAIL verdicts on compounding and second-order meta-improvement. It does not support C05, C09,
or a claim of recursive compounding.

## Reading rule

C17 and C19 are infrastructure claims. They say the records are authentic and internally consistent. They do **not**
support C01–C16. Do not let a green verifier bleed into a scientific verdict.

## Evidence index

Machine-readable mapping: `SCIENTIFIC_EVIDENCE_INDEX.json`.
