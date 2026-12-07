# Known limitations

This is the short list. The full security and trust limitations are in `SECURITY_LIMITATIONS.md`.

## Scientific

1. **No independent replication.** External reproductions: 0.
2. **No independent blinded novelty judge.** PENDING.
3. **Constructed benchmarks.** Most RSI tasks were built by the authors.
4. **Cross-study conflict.** KSR-83 reports negative far transfer; E383 reports positive transfers. Both are
   public; neither is independently reproduced.
5. **No compounding in KSR-83.** The treated system does not beat reset, frozen-meta, or 2× compute after
   correction; late−early is negative.
6. **Diagnosis content not isolated.** `FULL` vs shuffled failure memory is null (p=0.712).
7. **E383 H5 not significant.** `20/20` vs `17/20`, `holm_p=0.250437`.
8. **Engine withheld.** Engine correctness is not testable.

## Infrastructure

9. **Vendor-published keys.** The OMEGA key and issuer endpoints are controlled by the same organisation.
10. **No external key attestation.** The trust bootstrap is a human out-of-band pin.
11. **No external security audit.**
12. **Some bundles exceed a 120 s verifier timeout** (for example `e155`, `e156` in the early-RSI repository). They
    are reported `BLOCKED`, not `PASS`. A longer budget may complete them.
13. **Some bundles ship no standalone verifier** (`e145`, `e146`, `e147`). They are `UNSUPPORTED`, not `PASS`.
14. **Stale reference results.** `cain-42-superorganism-quorum-laws` ships `REFERENCE_RESULTS.json` covering 119 of
    344 current bundles. The reference was not edited; the discrepancy is published.
15. **Timing file was global.** All evidence repositories shipped the same 698-entry `VERIFY_TIMING.json`; it is
    advisory, not repository-specific.

## Legal / organisational

16. No patent, no SOC 2, no ISO 42001.
17. No independent legal opinion on evidence admissibility.

A limitation is not a failure of the verifier. It is a boundary on what the verifier can establish.
