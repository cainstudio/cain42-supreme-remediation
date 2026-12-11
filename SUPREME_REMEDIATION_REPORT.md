# CAIN-42 Supreme Forensic Remediation Report

**Date:** 2026-12-11
**Audit commit:** `19c08b36156357f66a409dc19f1e1cc9d40d5848`
**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

This report records what was actually executed, what passed, what failed, and
what remains blocked. No historical evidence was modified. No gate is marked
PASS without an executed check.

---

## 0. Executive result

The remediation produced three material outcomes:

1. **The self-consistent forgery vulnerability is closed in a prototype.**
   Fail-Closed Verifier V2 rejects a fully recomputed forgery and 31/31
   adversarial cases, plus 720 randomized mutations across two seeds with zero
   unexpected ALLOWs. A real new record (the second-order experiment) passes V2
   *provenance* mode with two verified Sectigo RFC3161 timestamps, and is
   correctly **DENIED** in *scientific* mode because no independent replicator
   signed it.

2. **The second-order RSI claim does not survive a fair, powered test.**
   On 20 fresh externally derived seeds, the recursive arm beats the
   compute-matched frozen control by **+0.0467**, just below the preregistered
   **0.05** SESOI (95% CI −0.0048 to +0.0981). The control is matched at
   **1.011×** compute. A human-designed meta setting beats the recursive arm by
   **−0.0867** (Holm p=0.0043), and removing failure memory beats the full arm by
   **−0.065** (Holm p=0.0438). Verdict: `NO_SECOND_ORDER_GAIN`.

3. **KSR-92 reliability improves to pass the original ≤1% gate on fresh seeds,
   but the original failure does not reproduce.** Baseline **0.93%**,
   calibrated **0.64%**, both ≤1%; the calibration increment is 4 vs 0
   discordant events (McNemar p=0.125), so it is **not established**. The
   original 1.43% was sample-specific, not a stable property.

The honest scientific status is unchanged:

> **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

---

## 1. Mission 0 — historical preservation and forensic baseline

Executed `FORENSIC_BASELINE/build_baseline.py` read-only over the repository.

| Item | Result |
|---|---|
| Baseline file | `FORENSIC_BASELINE/FORENSIC_BASELINE.json` |
| Canonical SHA-256 | `12c0d642e61e9f0010ffffbbac859ae64110e7f2cf2145b06d3d6f236c202442` |
| Signature | Ed25519 `FORENSIC_BASELINE.sig`; public key `FORENSIC_BASELINE.pub` |
| Bundles scanned | KSR-81, 81R, 83, 84, 84R, 85–92, 113–116K (14) |
| RSI squares captured | 15 |
| Public surfaces checked | cainstudio, mcpgate, clawx, disclosure pages, Observatory, Cockpit, Hugging Face, GitHub, audit subdomain |
| Historical evidence modified | **No** |

The baseline includes commit IDs, branches, remotes, per-bundle file counts,
manifest hashes, Merkle roots, seals, trust roots, public HTTP status and the 15
RSI squares. It is signed by a fresh 2026-12-11 baseline key; the private key is
outside the package.

**Gate A — Historical preservation: PASS.**

---

## 2. Mission 1 — canonical evidence reconciliation

Executed `FORENSIC_BASELINE/build_canonical_registry.py`.

- **16 experiments** reconciled: KSR-81, 81R, 83, 84, 84R, 85, 86, 87, 88, 89,
  90, 91, 92, 113–116K, plus the two new 2026-12-11 records.
- **14 conflicts** recorded with status and resolution.
- **15 RSI squares** mapped to canonical claim IDs and corrected interpretation.

Key resolutions:

| Conflict | Status | Resolution |
|---|---|---|
| KSR-81R commit `a33ac0a…` | **MISSING/WITHDRAWN** | Not in local git, not on remote, GitHub API HTTP 422 |
| KSR-81R report vs bundle | **RESOLVED** | New `KSR81R_SUPERSEDING_VERIFICATION_REPORT.json`: 66 entries, Merkle `b1b436f1…`, verifier 15/15; old report preserved |
| KSR-81R 40-seed Termux rerun | **UNVERIFIED** | Raw logs, signed report, runner identity not held |
| KSR-81R P7/P8/P13 | **RESOLVED** | Controls reset library; KSR-143R equal-compute +0.0433 < 0.05 |
| KSR-83 seal 2051 vs 2072 | **RESOLVED** | Both preserved; 2051 review-time DENIED, 2072 canonical ALLOWED |
| KSR-89 report vs own verifier | **OPEN** | 15/17 own checks; report overclaims; preserved as discrepant |
| KSR-90 oracle results | **OPEN** | Not produced by re-executed script; unverified |
| KSR-91 Part B | **OPEN** | Output lacks generating source; Part A supported |
| KSR-92 reliability | **PARTIAL** | Fresh-seed remediation executed; see §4 |
| RSI squares "VERIFIED" | **RESOLVED** | 13 labels corrected to `ARTIFACT_VERIFIED`; generator source patched |

**Gate B — Evidence reconciliation: PARTIAL.** Named records are reconciled, but
open discrepancies (KSR-89/90/91, unverified rerun, missing commit) remain
explicitly classified rather than hidden.

---

## 3. Mission 2 — fail-closed security

### 3.1 V2 design

`FAIL_CLOSED_VERIFIER_V2/verify_v2.py` is a clean-room verifier that does not
import CAIN application code. It separates:

1. **Artifact integrity** — canonical JSON manifest, domain-separated Merkle
   root, exact file set, no symlinks/traversal/duplicates.
2. **Publisher authenticity** — external key registry, role, scope, revocation,
   expiry, Ed25519 signature over the recomputed payload.
3. **Experimental provenance** — external RFC3161 timestamps (or an explicitly
   trusted TSA key), prereg time before run time, raw/statistics/run hashes bound.
4. **Statistical reproducibility** — a declared recompute spec checked against
   the raw rows.
5. **Independent replication** — a different organisation's signed report.

Fail-closed: unknown, missing, malformed, downgraded or errored evidence is
**DENY**. A lower requested mode than the bundle's `required_mode` is **DENY**.

### 3.2 Adversarial results

`ADVERSARIAL_FORGERY_TEST_SUITE/attack_suite.py` is a separately implemented
harness that does not import the verifier.

```
tests: 31
passed: 31
failed: 0
unexpected_allows: []
```

Attacks include: fabricated bundles, recomputed manifests, recomputed Merkle
roots, replaced signers, revoked/compromised/expired keys, unauthorised signers,
replayed timestamps, missing/duplicate evidence, altered raw rows, altered
statistics, altered timestamps, signature substitution, manifest substitution,
cross-project substitution, forged seals, conflicting trust roots, malformed
serialization, mode downgrade, missing root signature, publisher
self-replication, and altered independent reports.

`MUTATION_FUZZ_RESULTS.json` adds **240** random mutations at seed `20261211`
and **480** at seed `777`: **0 unexpected ALLOWs** in both.

### 3.3 Real V2 provenance record

The second-order experiment was wrapped in a V2 bundle:

- original preregistration file, timestamped by Sectigo at
  `2026-12-11T19:08:59Z` **before** the run;
- run record timestamped by Sectigo at `2026-12-11T19:13:37Z`;
- both tokens verified offline against the OS CA store;
- publisher and seal signatures over the recomputed payload.

| Mode | Verdict | Reason |
|---|---|---|
| `provenance` | **ALLOW** | integrity + publisher + pre-run timestamp + run binding |
| `artifact` | **DENY** | no mode downgrade (bundle requires provenance) |
| `scientific` | **DENY** | effect below SESOI and no independent replication |

The KSR-92R V2 bundle and the T6 forgery attack against it were also tested:
T6 returns **DENY** (`v2_T6_forgery_ksr92r.json`).

### 3.4 Residual security limits

- The attack suite and verifier are by the same team. **This is a self-test, not
  an external security review.**
- The production trust root is not yet witnessed by an unaffiliated party.
- A holder of the publisher key can still sign a false record; independent
  signatures and execution are required.
- V2 is **not deployed** on the historical verifier path.

**Gate C — Security: PARTIAL.** The forgery is rejected under an externally
supplied root in tests, but no external security review has occurred.

---

## 4. Mission 3 — KSR-92 reliability

Executed `KSR92_RELIABILITY_REMEDIATION/run_reliability.py` on **20 fresh seeds
(5000–5019)**, 10 generations, three arms, frozen before evaluation. The change:
wrong-candidate survival target **0.02 → 0.005** (4× stricter). Preregistration
was externally timestamped by Sectigo at `19:02:13Z`.

| Arm | false-ID rate | Wilson 95% | precision | recall | penalised cost |
|---|---:|---|---:|---:|---:|
| FULL_BASELINE | **0.9286%** | 0.54–1.58% | 0.9907 | 0.9907 | 0.1537 |
| FULL_CALIBRATED | **0.6429%** | 0.34–1.22% | 0.9936 | 0.9936 | 0.1584 |
| TASK_SPECIFIC_FIT | 1.2857% | 0.81–2.02% | 0.9871 | 0.9871 | 0.1543 |

- Both baseline and calibrated pass the original **≤1%** gate on fresh seeds.
- The original **1.43%** failure is **not reproduced**.
- Calibration is 4 vs 0 discordant (McNemar exact p=**0.125**), so the
  increment is **not statistically established**.
- Cost increases by **+0.0047** (95% CI +0.0010 to +0.0085), within the 0.02
  non-inferiority SESOI.

**Gate D — Reliability: PARTIAL.** The gate passes on fresh data, but the
original failure was sample-specific and the calibration mechanism is not proven
superior.

---

## 5. Mission 4 — second-order RSI

Executed `SECOND_ORDER_RSI/run_second_order.py` on **20 externally derived
seeds**, 10 generations, 10 arms, frozen before execution and timestamped by
Sectigo at `19:08:59Z` before the run.

### Primary

**FULL_RECURSIVE_META − FROZEN_META_3X** (library kept, compute-matched):

- mean **+0.046667**, 95% CI **[−0.004801, +0.098134]**
- one-sided p **0.03651**, SESOI **0.05**
- compute ratio control/full **1.0112** → matched
- **verdict: `NO_SECOND_ORDER_GAIN`** (mean below SESOI)

### Arms

| Arm | final_all_solve_rate | transfer_dynamic | mean eval_ops |
|---|---:|---:|---:|
| FULL_RECURSIVE_META | 0.7433 | 0.5800 | 26,903 |
| FROZEN_META | 0.4917 | 0.3400 | 13,352 |
| FROZEN_META_3X | 0.6967 | 0.5300 | 27,204 |
| FROZEN_META_4X | 0.7250 | 0.5800 | 32,647 |
| HUMAN_DESIGNED_META_3X | **0.8300** | **0.7300** | **9,786** |
| SINGLE_GENERATION_10X | 0.7350 | 0.7150 | 15,234 |
| RESET_META_3X | 0.6933 | 0.5700 | 71,416 |
| RANDOM_META_CHANGE_3X | 0.7467 | 0.5600 | 23,356 |
| NO_FAILURE_DIAGNOSIS_3X | 0.7983 | 0.6700 | 58,560 |
| NO_FAILURE_MEMORY_3X | **0.8083** | 0.7050 | 49,249 |

### Secondary

- **Human baseline beats FULL** by **−0.0867** (Holm p=**0.0043**).
- **Removing failure memory beats FULL** by **−0.065** (Holm p=**0.0438**).
- 4× frozen control: +0.0183 (p=0.438) → null.
- Single generation 10×: +0.0083 (p=0.725) → null.
- Reset 3×: +0.0500 (p=0.077) → not significant.
- Random meta 3×: −0.0033 (p=0.852) → null.
- Transfer: +0.0500 (p=0.171) → not significant.

### Interpretation

The recursive arm is better than a frozen arm at the same nominal budget, but
not at matched compute; the advantage shrinks below the preregistered threshold.
At 1.18× compute the 4× frozen control ties. A human-designed procedure is
stronger and cheaper. Removing failure memory improves performance. This is a
clear, repeated **null for second-order RSI** on this substrate.

**Gate E — Scientific fairness: PASS.** The primary control preserves the
library and is compute-matched at 1.011×; all arms and actual ops are reported.

**Gate F — Second-order RSI: FAIL.** The primary effect is below SESOI.

---

## 6. Mission 5 — invention and failure memory

Implemented the provenance-aware failure memory and its tests. Results:

```
tests: 7
passed: 7
failed: 0
```

Properties tested: a provisional memory is not a lesson; self-verification is
refused; a different identity can verify; bad evidence is refused; evidence
drift demotes; tamper is detected; duplicates are handled and an entry can be
superseded. The prototype does not yet implement the 3-memory cap or family
quarantine; those remain design requirements, not tested claims.

The second-order experiment independently shows the mechanism is **harmful** on
this substrate: removing failure memory improves solve rate by 0.065 (Holm
p=0.0438). That negative result is preserved.

---

## 7. Mission 6 — cross-domain generalisation

Built `CROSS_DOMAIN_TRANSFER_BENCHMARK/` with five independent generators:
formal math, algorithm design, software debugging, constraint solving, causal
reasoning. Baseline results:

| Domain | Domain solver | Random |
|---|---:|---:|
| formal math | 1.000 | 0.000 |
| algorithm design | 1.000 | 0.000 |
| software debugging | 1.000 | 0.250 |
| constraint solving | 1.000 | 0.333 |
| causal reasoning | **0.583** | **0.667** |

The causal rule is **worse than random**, a preserved baseline failure. CAIN's
micro-IR engine is **NOT TESTED** on these domains; it is not a general solver.
No general-transfer claim is made.

**Gate G — Transfer: FAIL.** No reproducible transfer result on genuinely
held-out families; the benchmark is ready for an external evaluator.

---

## 8. Mission 7 — independent replication

`INDEPENDENT_REPRODUCTION_PACKAGE/` is a 159-file, 10.2 MB self-contained
package with frozen engines, records, V2 verifier, trust root, checklist and
discrepancy template.

Executed `run_reproduction.py`:

```
overall: MATCH
KSR-81R verifier: 15/15
KSR-92R baseline false-ID: 0.9286%
KSR-92R calibrated false-ID: 0.6429%
second-order verdict: NO_SECOND_ORDER_GAIN
V2 provenance: ALLOW
V2 scientific: DENY
```

This is **record-level reproduction by the same team**. No unaffiliated
researcher has executed the experiment.

**Gate H — Independent replication: BLOCKED.**

---

## 9. Mission 8 — cross-surface truth synchronization

Executed `CROSS_SURFACE_CONSISTENCY_REPORT.py`.

```
checks: 31
passed: 31
failed: 0
high_severity_failures: 0
```

Actions taken:

- Corrected 13 RSI-square labels from `VERIFIED` to `ARTIFACT_VERIFIED`, with
  `original_replication_label` preserved and an explicit note that independent
  replications remain 0.
- Patched the square generator (`scripts/dominion/publish_squares.py`) so future
  regenerations preserve the corrected label and the disclosure pointer.
- Re-inserted the disclosure banner on the Observatory and Cockpit pages.
- Verified the three disclosure pages return HTTP 200 with the standing status.

**Gate I — Public consistency: PASS at this snapshot.** A concurrent generator
can rewrite surfaces; the generator source is corrected, and the checker should
be run after any regeneration.

---

## 10. Mission 9 — governed execution

- All new work is in `CAIN42_SUPREME_REMEDIATION_2026-12-11/` and new branches;
  historical evidence is untouched.
- V2 denies unauthorized mode downgrade, unknown keys, revoked/compromised keys,
  and unsigned bundles.
- No self-generated code was promoted into the active production system.
- V2 is a prototype and is **not** wired into the historical verifier path.
- No production deployment or rollback was performed.

**Gate J — Governed execution: PARTIAL.** The fail-closed policy is implemented
and tested, but not deployed under an independent authorization boundary.

---

## 11. Mission 10 — verification logs

| Check | Result | Log |
|---|---|---|
| KSR-81R clean-copy verifier | 15/15 | `FULL_TEST_AND_VERIFICATION_LOGS/ksr81r_clean_copy_verify.log` |
| V2 attack suite | 31/31, 0 unexpected allows | `ADVERSARIAL_FORGERY_TEST_SUITE/ATTACK_RESULTS.json` |
| V2 mutation fuzz | 720 mutations, 0 unexpected allows | `MUTATION_FUZZ_RESULTS*.json` |
| V2 historical KSR-81R | DENY (legacy format) | `v2_historical_ksr81r-*.json` |
| V2 historical KSR-92 | DENY (legacy format) | `v2_historical_ksr92-*.json` |
| V2 KSR-92R artifact | DENY (no downgrade) | `v2_ksr92r_artifact.json` |
| V2 KSR-92R provenance | ALLOW | `v2_ksr92r_provenance.json` |
| V2 KSR-92R scientific | DENY | `v2_ksr92r_scientific.json` |
| V2 T6 forgery against KSR-92R | DENY | `v2_T6_forgery_ksr92r.json` |
| Second-order V2 provenance | ALLOW | `SECOND_ORDER_RSI/V2_VERIFICATION_RESULTS/provenance_ALLOW.json` |
| Second-order V2 scientific | DENY | `SECOND_ORDER_RSI/V2_VERIFICATION_RESULTS/scientific_DENY_no_replication.json` |
| Cross-surface consistency | 31/31 | `CROSS_SURFACE_CONSISTENCY_REPORT.json` |
| Independent reproduction runner | MATCH | `INDEPENDENT_REPRODUCTION_PACKAGE/REPRODUCTION_OUTPUT.json` |
| Failure-memory tests | 7/7 | `INVENTION_AND_FAILURE_MEMORY_ENGINE/FAILURE_MEMORY_TEST_RESULTS.json` |

A second powered second-order test (`SOC-1`, 60 seeds, KSR-92 engine) was
launched by a parallel workstream. If it completes, its result is recorded
beside this report; it is not assumed here.

---


### 11.1 Package integrity

- Deliverables present: **22/22** (`DELIVERABLES_INDEX.json`).
- Merkle root: recorded in `MERKLE_MANIFEST.json` (the manifest is the authority) (`MERKLE_MANIFEST.json`).
- Local seal: `LOCAL-REMEDIATION-SEAL-2026-12-11`, verdict `ALLOWED`,
  `authorizes: false`; **not an official OMEGA seal**.
- `SHA256SUMS.txt` verified; `VERIFY_PACKAGE.py` returns PASS.

The seal proves artifact integrity of this package only. It is not scientific
truth and does not authorize a claim.

## 12. Gate table

| Gate | Status | Basis |
|---|---|---|
| A — Historical preservation | **PASS** | baseline signed; no historical evidence modified |
| B — Evidence reconciliation | **PARTIAL** | 14 conflicts classified; some remain open/unverified |
| C — Security | **PARTIAL** | V2 rejects 31/31 + 720 fuzz mutations; no external review; not deployed |
| D — Reliability | **PARTIAL** | fresh baseline 0.93%, calibrated 0.64%, both ≤1%; original failure not reproduced; increment not established |
| E — Scientific fairness | **PASS** | control library kept; compute ratio 1.011; all arms reported |
| F — Second-order RSI | **FAIL** | +0.0467 < 0.05 SESOI; human and no-memory ablations beat FULL |
| G — Transfer | **FAIL** | no significant transfer; causal baseline worse than random; CAIN not tested |
| H — Independent replication | **BLOCKED** | no unaffiliated team |
| I — Public consistency | **PASS** | 31/31 checks at snapshot |
| J — Governed execution | **PARTIAL** | fail-closed policy tested; not deployed under independent authorization |

---

## 13. What is now materially better

- A forged bundle no longer passes the new verifier.
- A real new record has a verified pre-run external timestamp and a verified
  post-run timestamp.
- The second-order claim has a fair, powered, preregistered test — and it fails.
- The reliability failure has a fresh-seed diagnosis — and it does not
  reproduce; the calibration increment is not overclaimed.
- Failure memory is implemented, tested, and shown to be harmful on this
  substrate.
- Public surfaces agree with the canonical registry at the snapshot.
- The independent reproduction package actually runs and returns MATCH.

## 14. What is still not true

- AGI is not established.
- General RSI is not established.
- Level E is not established.
- Second-order RSI is not established; the fair test failed.
- Independent replication is 0.
- The V2 verifier is not externally reviewed or deployed.
- The paid review is not independence.
- A signed artifact is not scientific truth.

---

## 15. Next actions (in priority order)

1. Get an unaffiliated security review of V2 and publish the production trust
   root through an independent channel.
2. Deploy V2 on the historical verifier path with a migration plan; legacy
   bundles must not be relabeled as V2-verified.
3. Have an unaffiliated team run the second-order experiment from the
   reproduction package and publish a signed report.
4. If SOC-1 completes, reconcile its result with the 20-seed KSR-81R result; do
   not merge them into one "pass".
5. Fix the open KSR-89/90/91 discrepancies or mark them withdrawn.
6. Keep the failure-memory negative result; test a different memory design
   rather than relabeling it.
7. Do not run more confirmatory tests until the external dependencies are met.

**The standard remains: no authorization → no execution; no evidence → no
claim; no fair control → no RSI claim; no independent replication → no
independent validation; no verified provenance → no trust.**

## Publication status

- GitHub: https://github.com/cainstudio/cain42-supreme-remediation (initial commit `bf1e0d7d…`)
- Hugging Face: https://huggingface.co/spaces/vicentenoriega/CAIN-42/tree/main/supreme-remediation (initial commit `801071f2…`)
- Live: https://cainstudio.online/supreme-remediation-2026-12-11.html · https://mcpgate.online/supreme-remediation-2026-12-11.html · https://clawx.click/supreme-remediation-2026-12-11.html (HTTP 200)
- Observatory and Cockpit banners: HTTP 200, present.
