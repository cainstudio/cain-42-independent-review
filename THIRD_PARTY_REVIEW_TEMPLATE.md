# Third-party review template

Copy to `reviews/YYYY-MM-DD-<reviewer>.md`. Do not edit an existing review; supersede it with a new dated file.
Report failures as readily as passes.

```markdown
# CAIN-42 independent review — <reviewer / organisation>

- Date (UTC):
- Reviewer:
- Affiliation:
- Contact:
- Commit SHAs under review:
  - cain-42-verifier-kits:
  - cain-42-governed-shared-memory:
  - cain-42-early-rsi-e129-e300:
  - cain-42-sia-discovery-science:
  - cain-42-superorganism-quorum-laws:
  - cain-42-omega-seal-and-pbft-anchoring:
  - cain-42-inheritance-organisms:
- Environment: OS, Python, cryptography, numpy, sympy
- Key fingerprints obtained:
  - OMEGA decision key:
  - How obtained (endpoint / out-of-band / both):
- Independence: [ ] I was paid only for the review, not for a passing result
               [ ] I controlled my own test environment
               [ ] I was free to publish a negative finding

## 1. Cryptographic integrity verdict

- [ ] PASS  - [ ] PARTIAL  - [ ] FAIL  - [ ] BLOCKED

Commands and exit codes:

| # | Command | Exit | Notes |
|---|---|---|---|
| 1 | | | |

Manifest hashes: ___ checked, ___ mismatched, ___ missing.
Merkle roots: ___ checked, ___ matched, ___ mismatched.
Signatures: ___ checked, ___ valid, ___ invalid/unknown-key.
OMEGA seals: ___ checked, ___ valid, ___ rejected.
Reference-results disagreements: ___.

## 2. Adversarial tamper verdict

- [ ] PASS (all attacks rejected)  - [ ] FAIL

Attacks run: A B C D E F G H I J K L M N O
Rejected: ___ / 15
Original repository unchanged: [ ] yes  [ ] no

## 3. Experimental reproducibility verdict

- [ ] PASS  - [ ] PARTIAL  - [ ] FAIL  - [ ] BLOCKED

Results I recomputed from raw records:
| Claim | Reported | Recomputable? | My value | Agreement |
|---|---|---|---|---|
| | | | | |

## 4. Scientific validity verdict

- [ ] DEMONSTRATED  - [ ] SUPPORTED-PRELIM  - [ ] PARTIAL
- [ ] NOT-DEMONSTRATED  - [ ] CONTRADICTED  - [ ] NOT-REPRODUCED

Claims I examined: ___
Claims I could falsify: ___
Claims that survived my attempt to falsify them: ___
Circular dependencies I could not break: ___

## 5. Strongest counterargument to the authors' headline

<write it here, not a compliment>

## 6. What I could not test, and why

- Engine source withheld:
- Compute / API credits unavailable:
- Hidden split unavailable:
- Other:

## 7. Findings

| ID | Severity | Finding | Reproduction | Retest |
|---|---|---|---|---|
| | | | | |

## 8. Declaration

I performed the checks recorded above. A passing cryptographic verdict does not mean I reproduced a scientific
result, and I do not endorse any claim I did not independently test.

Signature (optional):
```

## What a review does NOT mean

- It does not certify AGI, RSI, or Level E.
- It does not certify the engine.
- It does not transfer the reviewer's independence to the vendor.
- It does not become a vendor badge. The vendor may link to it, not paraphrase it into a stronger claim.
```
