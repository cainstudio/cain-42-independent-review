# Reviewer handbook

You do not need CAIN's engine, dashboard, or staff. You need Python, network access, and a willingness to
disagree with the authors.

## 1. Decide what you are testing

Three different questions are routinely confused. Keep them separate in your report.

| Question | What can answer it | What cannot |
|---|---|---|
| Are the evidence bytes authentic and unaltered? | hashes, Merkle roots, Ed25519 seals, pinned keys | a vendor summary |
| Can the verification be reproduced? | clean clone + isolated verifier + pinned deps | a screenshot |
| Is the scientific claim true? | independent design, held-out tasks, independent scoring | a valid signature |

A signature is not a result. A reproduced hash is not a reproduced experiment.

## 2. Pin the keys before you trust anything

1. Read `keys/key-trust.json`.
2. Recompute each `fingerprint_sha256` from `public_key_b64` (SHA-256 of the raw 32 bytes).
3. Compare the OMEGA decision key with `https://cainstudio.online/fabric/omega-seal`.
4. If possible, obtain the fingerprint through a second channel you control (out-of-band), not from
   `cainstudio.online`.
5. Record the fingerprint in your review. If you cannot pin it independently, say so; that is a `BLOCKED` trust
   step, not a pass.

The keystone record key (`/keystone/public-key`) and the OMEGA decision key are different roles. Do not substitute
one for the other. PBFT cluster node keys are membership keys, not publication keys.

## 3. Run the cryptographic checks

```bash
python3 tools/key_trust.py --trust keys/key-trust.json \
  --issuer-url https://cainstudio.online/fabric/omega-seal --json

python3 tools/verify_evidence.py --quick --profile full --seed your-seed
```

Read the status taxonomy literally:

- `PASS` — the check ran and passed.
- `PARTIAL` — a required check was not run (for example a slow verifier outside the seed sample).
- `FAIL` — a required integrity/authenticity check failed.
- `BLOCKED` — verification could not complete (missing dependency, timeout, unreachable issuer).
- `UNSUPPORTED` — no verifier exists for that format.

`PARTIAL` and `BLOCKED` are not `PASS`. Do not round them up.

## 4. Attack the evidence

```bash
python3 tools/tamper_suite.py \
  --bundle <path-to-bundle> \
  --seal <path-to-seal.json> \
  --trust keys/key-trust.json \
  --json tamper.json
```

The suite mutates a temporary copy only. It covers payload bytes, manifest fields, signatures, Merkle leaves and
roots, substitution, deletion, duplication, untrusted keys, revocation, missing artifacts, path traversal,
malformed serialization, and cross-bundle manifest substitution. An attack passes only when the verifier rejects
the altered copy. Confirm the original tree is unchanged (`git status`).

## 5. Challenge the science

Use `RSI_CLAIM_REGISTER.md` as the map. For each claim you care about:

1. Find the raw per-seed records, not the summary.
2. Recompute the reported contrast with `tools/stat_tools.py`.
3. Check the arms are compute-matched and the task set is genuinely held out.
4. Check whether the scorer is the same component that generated or selected the result
   (`CIRCULAR_VALIDATION_REGISTER.md`).
5. Check whether a negative control could have produced the same result.
6. Record what evidence would falsify the claim. If none exists, the claim is not scientific yet.

The preregistered design in `RSI_EXPERIMENT_SPEC.md` is the standard the authors should be held to. It has **not**
been executed by this kit.

## 6. Write a report that can be checked

Use `THIRD_PARTY_REVIEW_TEMPLATE.md`. Include:

- commit SHAs and timestamps;
- key fingerprints and how you obtained them;
- every command and its exit code;
- raw output paths;
- which checks were not run and why;
- a separate verdict for cryptographic integrity, experimental reproducibility, and scientific validity.

Do not issue one overall "PASS" badge. The three verdicts are independent.

## 7. What counts as independent

Running a vendor-written verifier on your own machine is useful, but it is **not** an independent replication of a
scientific result. Independence requires, at minimum:

- a task set you did not receive from the authors, or a hidden split the authors could not tune on;
- a scorer you implemented or inspected independently;
- a preregistered analysis you did not change after seeing the result;
- a result that survives a domain shift and a negative control.

If you only ran the verifier, say "cryptographic integrity verified; scientific claim not tested".
