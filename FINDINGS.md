# Audit findings and remediation

These are findings from the 2026-12-07 execution against public `github.com/cainstudio` repositories. They are
infrastructure findings. None of them is a scientific result.

## F0 — A reported "network blocked" result was not reproducible here

One audit attempt reported DNS failure for `github.com` and `cainstudio.online` and therefore returned
`INCONCLUSIVE`. In this execution environment (2026-12-07, same day) the endpoints returned HTTP 200 and all seven
repositories shallow-cloned successfully:

```text
github.com/cainstudio            200
cainstudio.online/keystone/public-key        200
cainstudio.online/.well-known/cain-keys.json 200
7/7 shallow clones succeeded in 8 s
```

Both statements can be true in different environments. The correct conclusion is **"that reviewer's environment
was blocked"**, not "CAIN's evidence fails verification". A network failure is a `BLOCKED` result, not a `FAIL` and
not a `PASS`. Preserve the exact error and environment in any report.

## F1 — The quick profile reported 31 "unexplained failures" that were not evidence failures

**Observed.** Running the shipped `verify_all.py` in its default 60-second profile against six repositories
concurrently produced exit code 1 and 31 unexplained failures (7 + 3 + 8 + 13 across four repositories).

**Root cause.** Two distinct environmental causes, both mislabelled `FAIL`:

- `ModuleNotFoundError: numpy` (7 bundles) and `sympy` (1 bundle);
- verifier timeouts after the sampler shrank the per-verifier deadline to 5–32 seconds because six repositories
  were competing for the same CPU.

**Control.** Re-running only the affected bundles in full profile with `numpy` and `sympy` installed passed
**23/23** exit-0 control runs. No hash mismatch was found in any of them.

**Fix.** The new status taxonomy classifies a missing optional dependency and a timeout as `BLOCKED`, never `FAIL`
and never `PASS`. A blocked check is not a pass.

## F2 — The documented dependency claim was false

**Observed.** Every repository README said `pip install cryptography` is the only dependency. Eight bundles require
`numpy` or `sympy`.

**Fix.** Added `requirements-audit.txt` with pinned versions and documented that a missing optional dependency is
`BLOCKED`.

## F3 — `VERIFY_TIMING.json` was identical across repositories

**Observed.** All six evidence repositories shipped the same `VERIFY_TIMING.json` with 698 entries and a total
estimate of 5,605 seconds, although the repositories contain between 52 and 344 bundles. The sampler used estimates
for bundles that were not present.

**Impact.** Misleading sampling and misleading time budgets; it does not forge evidence.

**Fix.** The runner records actual wall-clock time per repository and treats the timing file as advisory. A
repository-specific timing file should be regenerated from a full run rather than copied.

## F4 — Local `INDEX.json` covers only a subset of bundles

**Observed.** In `cain-42-early-rsi-e129-e300`, only 102 of 147 bundles had a local seal mapping, so
`merkle_root_matches_seal` was `null` for the rest. This is not a mismatch; the global seal index lives in
`cain-42-verifier-kits`. The tool did not say so clearly.

**Fix.** The report distinguishes `merkle_checked` from `merkle_root_matches_seal` and documents that a missing
local mapping is "not checked here", not "failed".

## F5 — Reference results were written but never compared at run time

**Observed.** `verify_all.py` wrote `VERIFY_RESULTS.json` but did not compare it with `REFERENCE_RESULTS.json`.

**Fix.** Added an explicit comparison. Disagreements are reported in `REFERENCE_RESULTS_COMPARISON.json`; neither
file is edited. Exit code `3` means "reference disagreement only".

## F6 — No adversarial tamper suite shipped with the evidence repos

**Observed.** The verifiers detected the mutations tested manually (byte flip, Merkle root change, seal verdict
change), but there was no reproducible A–O suite a reviewer could run.

**Fix.** Added `tools/tamper_suite.py`, which runs 15 attacks on temporary copies and asserts rejection. On
2026-12-07 it rejected **15/15** and confirmed the source tree was unchanged.

## F7 — Key trust was pinned only inside the vendor's own repositories

**Observed.** The OMEGA decision key is served from `cainstudio.online` and pinned in `cain-42-verifier-kits`.
The fingerprint recomputes correctly and matches the issuer endpoint, but both are controlled by the same
organisation.

**Fix (partial).** Added machine-readable key trust metadata with fingerprints, roles, validity, rotation, and a
revocation list; added a verifier that refuses a trust file located inside the bundle under test. This does **not**
create independent trust. Independent attestation remains `BLOCKED`.

## F8 — Seal verification was not re-run as a set

**Observed.** The seal verifier existed, but the audit had not proven the whole published set.

**Result.** In this audit, **710/710** seals verified against the pinned key (all authentic; authorizing seals are
correctly reported as outside their 30-second window, i.e. no longer redeemable). That is an authenticity result,
not a scientific one.

## F10 — A CI invocation verified zero bundles and exited 0 (false PASS)

**Observed.** The first version of the audit gate called `python -I verify_all.py --profile full --seed ...`. The
verifier did not implement `--seed`; it treated the remaining argument as a bundle-name filter. The result was
`{"bundles": 0, ... "pass": 0}` and exit code 0. CI reported success without verifying a single bundle.

**Fix.** `--seed` is now a first-class option, and any unknown option beginning with `-` is a hard error (exit 2)
instead of a filter. The CI run now verifies the actual bundle set. This is exactly the class of defect the gate
exists to catch: a green result that means nothing.

## F11 — Reference results are stale in one repository

**Observed.** `cain-42-superorganism-quorum-laws` contains 344 bundles but its `REFERENCE_RESULTS.json` covers 119.
The comparison tool now reports the other 225 as `unreferenced` and marks the reference comparison `PARTIAL`; it does
not silently compare only the convenient subset. The original reference file is preserved.

## F12 — Some verifiers exceed a 120-second budget

**Observed.** `e155-superorganism-test` and `e156-atlas-replication` exceed 120 seconds in full profile and are
reported `BLOCKED`. They are not evidence failures; they are unresolved because the verification did not finish.
A longer budget is required. Three early-RSI bundles (`e145`, `e146`, `e147`) ship no standalone verifier and are
`UNSUPPORTED`.

## F13 — Two "standalone" verifiers import the withheld CAIN engine

**Observed.** In `cain-42-inheritance-organisms`:

- `cmp-composition-2026-11-29/verify_cmp_offline.py` imports `cain.composition.engine`;
- `meta-meta-recursive-improvement-2026-11-29/verify_meta_offline.py` imports `cain.meta_organism`.

**Impact.** These bundles cannot be verified by a third party because the engine is withheld. The README claim that
each bundle "ships a standalone offline verifier that imports no CAIN code" is false for these two. In this run they
are `BLOCKED` on `ModuleNotFoundError: No module named 'cain'`. They are not `PASS`.

**Fix required (not faked).** The owner must either (a) rewrite the verifier to consume only the published records and
stdlib/`cryptography`, or (b) mark the bundle `NOT INDEPENDENTLY VERIFIABLE` in its manifest and README. This audit
does not vendor the engine to make the check green.

## F9 — Status lines could be read as a single PASS

**Observed.** A reader could see "verification passed" and infer scientific validity.

**Fix.** Separate verdicts for cryptographic integrity, experimental reproducibility, scientific validity, and
independent replication. No combined badge.

## F14 — Four "standalone" verifiers are coupled to the vendor host

**Observed.** The CI run of 2026-12-07T10:41:14Z (clean GitHub runner, Python 3.12) returned 60 PASS and 4 FAIL
against `cain-42-governed-shared-memory`. The four verifiers fail for environmental reasons, not hash mismatches:

| Bundle | Hard-coded dependency | CI error |
|---|---|---|
| `clr-continual-governed-memory-2026-11-29` | `/app/data/traffic/traffic.db` | `sqlite3.OperationalError: unable to open database file` |
| `real-precision-repair-2026-11-29` | `/root/.cain-rsp/corpus`, `/usr/local/lib/python3.14/dist-packages/sklearn` | `PermissionError: /root/.cain-rsp/corpus` |
| `real-memory-multi-agent-2026-11-29` | `/usr/local/lib/python3.14/dist-packages/sklearn` | import/path failure |
| `real-workload-sklearn-secret-scan-2026-11-29` | `/usr/local/lib/python3.14/dist-packages/sklearn` | import/path failure |

On the vendor host (Python 3.14, `/app` and `/root/.cain-rsp` present) all four pass. That is exactly the
vendor-environment bias an independent reviewer must not inherit: the 64/64 claim is host-specific.

**Fix (classification, not evidence rewrite).** `tools/verify_all_v2.py` now detects a missing absolute host path
in a verifier before running it and reports `BLOCKED:host_dependency`, never `FAIL` and never `PASS`. The sealed
bundle files are unchanged. The status page and README now state 60 PASS + 4 BLOCKED on a clean host.

**What would actually fix it.** Publish the source data the verifier consumes (or accept a hash of it), or rewrite
the verifier to read only files inside the bundle. Until then these four are `NOT INDEPENDENTLY VERIFIABLE`.

## What was not fixed

- Independent key attestation.
- Engine source availability.
- External scientific replication.
- External security audit.
- The KSR-83 vs E383 cross-domain conflict.
- Vendor control of hosting and signing.

Those require a different legal entity, a different reviewer, or information the vendor has withheld. They are
reported as open blockers, not papered over.

## F15 — A fully self-consistent forged record is accepted by the record-level verifier

**Observed.** The deep audit (`ksr-deep-audit/adversarial/tamper_suite.py`, test T6) modified the KSR-83 raw
curves, recomputed every affected statistic, updated the report verdict, rewrote `MANIFEST.sha256` and
`MERKLE_ROOT.txt`, and the vendor verifier accepted the forged bundle **22/22**.

**Why it happens.** A record-level verifier checks internal consistency. It is not, and cannot be, a proof of
correspondence to reality. If the same party controls the raw rows, the statistics, the report and the manifest,
every check can be made to agree.

**Impact.** A verifier pass or an operator seal cannot distinguish a true record from a carefully forged one. This
is a structural limitation of self-contained evidence, not a defect unique to CAIN.

**Mitigation.** External anchoring before the run: publish the preregistration and raw-record hashes to a public
timestamp/transparency log, or place the record with an independent custodian. Then a later forgery is detectable
because the anchor no longer matches.

**Status.** OPEN — structural. Recorded as `R-01` in `ksr-deep-audit/security/FINDINGS_REGISTER.json`.

**What this does not mean.** It does not show that KSR-83 was forged. It shows that a verifier pass alone cannot
rule that out.
