# CAIN-42 — Public Scientific Disclosure (Supreme Remediation Edition)

**Date:** 2026-12-11
**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

This is the public account of the 2026-12-11 forensic, security and scientific
remediation. It supersedes earlier public summaries where they overclaimed
independence or second-order RSI. It does not modify any historical record.

---

## 1. What CAIN-42 is

CAIN-42 is an experimental AGI–RSI research programme building and testing
mechanisms for agent governance, evidence preservation, recursive improvement,
invention, inheritance and transfer. Its progress is judged by reproducible
experiments, independent verification, falsifiable hypotheses, transparent
failures and external scrutiny.

It is **not** an established AGI. It is **not** established RSI. It is **not**
Level E.

---

## 2. What was actually demonstrated

On constructed substrates, with zero model calls:

- **Bounded invention and first-order inheritance are supported.** KSR-83
  admitted a certified out-of-closure primitive in 16/16 seeds; inheritance
  raises held-out success by +0.398.
- **KSR-92 reuse and invariance are supported** against weak controls; the
  mechanism does not beat strong task-specific search or a human shared model.
- **Second-order RSI is not supported.** A new preregistered, compute-matched
  20-seed test gives **+0.0467**, below the **0.05** SESOI. A human baseline
  beats the recursive arm by **−0.0867**; removing failure memory beats it by
  **−0.065**.
- **Reliability is sample-specific.** KSR-92's original 1.43% false-ID failure
  did not reproduce on 20 fresh seeds: baseline 0.93%, calibrated 0.64%. Both
  pass the ≤1% gate; the calibration increment is not statistically established.
- **Cross-domain transfer is not established.** A new independent benchmark's
  simple causal rule scores 0.583, worse than random 0.667. CAIN is not tested
  on these domains.

---

## 3. What was independently checked

There is **one paid, scoped, signed offline artifact review** (Amanda,
`1amanda-ctrl`, $500). Its signature is valid. Its **independence is not
established**. In the 2026-12-08 scope, 165 checks were logged; **91** were
file-presence checks with zero manifest hashes, and 3 private scripts were not
verified.

- Independent offline reanalysis: **0**
- Independent live-engine reproductions: **0**
- Independent scientific replications: **0**
- Institutional certifications: **0**

A paid signature is not independent replication.

---

## 4. The security finding and repair

The old record-level verifier accepted a fully self-consistent forgery: raw
rows, statistics, manifest and Merkle root rebuilt together. It returned
**22/22 PASS**. The claim gate still passed.

A new fail-closed verifier (V2) separates:

1. artifact integrity;
2. publisher authenticity;
3. experimental provenance;
4. statistical reproducibility;
5. independent replication.

It requires an external key registry, mandatory signatures, role/scope/revocation
checks, canonical manifests, domain-separated Merkle roots, and external RFC
3161 timestamps. Unknown, missing, malformed or downgraded evidence is **DENY**.

**Results:**

- 31/31 adversarial cases rejected/controlled correctly.
- 720 randomized mutations across two seeds: **0 unexpected ALLOWs**.
- The T6 forgery is **DENY**.
- A real new record passes **provenance** with verified Sectigo timestamps
  (pre-run `19:08:59Z`, post-run `19:13:37Z`) and is **DENY** in **scientific**
  mode because no independent replicator signed it.

**Limits:** this is a self-test, not an external security review. The production
trust root is not yet independently witnessed. V2 is not deployed on the
historical verifier path. An insider with the publisher key can still sign a
false record.

---

## 5. Reliability remediation

Frozen before evaluation: wrong-candidate survival target 0.02 → 0.005. Fresh
seeds 5000–5019, 10 generations.

| Arm | false-ID | Wilson 95% | cost |
|---|---:|---|---:|
| FULL_BASELINE | 0.9286% | 0.54–1.58% | 0.1537 |
| FULL_CALIBRATED | 0.6429% | 0.34–1.22% | 0.1584 |
| TASK_SPECIFIC_FIT | 1.2857% | 0.81–2.02% | 0.1543 |

Both pass the original ≤1% gate. The original failure did not reproduce.
McNemar 4 vs 0, p=0.125: the calibration increment is **not established**.
Cost is non-inferior (+0.0047, within 0.02 SESOI).

---

## 6. Second-order RSI

Frozen before execution, externally timestamped, 20 seeds derived from public
drand randomness, 10 generations, 10 arms.

**Primary:** FULL_RECURSIVE_META − FROZEN_META_3X (library kept, compute-matched
at 1.011×): **+0.046667**, 95% CI [−0.004801, +0.098134], one-sided p=0.0365,
SESOI 0.05. **Verdict: `NO_SECOND_ORDER_GAIN`.**

| Arm | solve rate | transfer | eval_ops |
|---|---:|---:|---:|
| FULL_RECURSIVE_META | 0.7433 | 0.5800 | 26,903 |
| FROZEN_META_3X | 0.6967 | 0.5300 | 27,204 |
| FROZEN_META_4X | 0.7250 | 0.5800 | 32,647 |
| HUMAN_DESIGNED_META_3X | **0.8300** | **0.7300** | **9,786** |
| SINGLE_GENERATION_10X | 0.7350 | 0.7150 | 15,234 |
| RESET_META_3X | 0.6933 | 0.5700 | 71,416 |
| RANDOM_META_CHANGE_3X | 0.7467 | 0.5600 | 23,356 |
| NO_FAILURE_DIAGNOSIS_3X | 0.7983 | 0.6700 | 58,560 |
| NO_FAILURE_MEMORY_3X | **0.8083** | 0.7050 | 49,249 |

The human baseline is stronger and cheaper. Removing failure memory improves
performance. The 4× control ties. The second-order claim fails its own fair test.

---

## 7. Evidence status by classification

| Class | Status |
|---|---|
| VERIFIED ARTIFACT INTEGRITY | KSR-81R 15/15; KSR-83 22/22; KSR-92 15/15; review chain 42/42; V2 provenance ALLOW |
| SUCCESSFUL FRESH REPRODUCTION | KSR-84 same-team replay 15/16 arms; new records reproducible by same team |
| INDEPENDENT OFFLINE REANALYSIS | **0** |
| INDEPENDENT LIVE-ENGINE REPRODUCTION | **0** |
| INDEPENDENT SCIENTIFIC REPLICATION | **0** |
| SUPPORTED PRELIMINARY FINDING | first-order inheritance/invention; KSR-92 reuse/invariance |
| NOT ESTABLISHED | AGI; Level E; general RSI; second-order RSI; compounding; transfer; universal security |
| FAILED | KSR-83 H5/H6/H7/H8; second-order fair test; human baseline; failure-memory ablation; causal baseline |
| BLOCKED | independent replication; external security review; official external benchmarks |
| UNVERIFIED | 40-seed Termux rerun; 3 private scripts; 783 uncovered repos; claimed commit `a33ac0a…` |

---

## 8. Public evidence

- Full package: `CAIN42_SUPREME_REMEDIATION_2026-12-11/`
- Public GitHub: https://github.com/cainstudio/cain42-public-disclosure
- Hugging Face: https://huggingface.co/spaces/vicentenoriega/CAIN-42
- CAIN Studio: https://cainstudio.online/public-disclosure-2026-12-11.html
- MCPGate: https://mcpgate.online/public-disclosure-2026-12-11.html
- ClawX: https://clawx.click/public-disclosure-2026-12-11.html

---

## 9. What is still missing

- Unaffiliated live-engine replication.
- External security review of V2 and an independently witnessed trust root.
- Pre-run timestamps for all historical preregistrations (the new experiment has
  one; the historical ones do not).
- Independent task generators and a blinded scorer for the headline claims.
- Resolution or withdrawal of KSR-89/90/91 discrepancies.
- Raw logs and a signed report for the 40-seed Termux rerun.
- The missing KSR-81R commit `a33ac0a…`.

---

## 10. Bottom line

> **CAIN-42 has limited, constructed-substrate evidence of first-order
> inheritance and bounded invention. It has not demonstrated second-order
> recursive self-improvement, AGI, Level E, broad transfer, or independent
> replication. Its records are internally consistent and partially reproducible,
> but not independently validated.**

Evidence before claims. Reproduction before recognition. Independent scrutiny
before scientific acceptance.

## 11. Package integrity

- 22/22 required deliverables present (`DELIVERABLES_INDEX.json`).
- Merkle root: recorded in `MERKLE_MANIFEST.json` (the manifest is the authority).
- `SHA256SUMS.txt` and the local remediation seal verify (`VERIFY_PACKAGE.py`).
- The local seal is **not** an official OMEGA seal and does not authorize a
  scientific claim.

## Publication status

- GitHub: https://github.com/cainstudio/cain42-supreme-remediation (initial commit `bf1e0d7d…`)
- Hugging Face: https://huggingface.co/spaces/vicentenoriega/CAIN-42/tree/main/supreme-remediation (initial commit `801071f2…`)
- Live: https://cainstudio.online/supreme-remediation-2026-12-11.html · https://mcpgate.online/supreme-remediation-2026-12-11.html · https://clawx.click/supreme-remediation-2026-12-11.html (HTTP 200)
- Observatory and Cockpit banners: HTTP 200, present.
