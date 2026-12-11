# KSR-92 Reliability Remediation — fresh-seed evaluation

**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

**Experiment:** `KSR92R-REL-2026-12-11`
**Seeds:** 20 fresh seeds (5000–5019), 10 generations.
**Change frozen before evaluation:** wrong-candidate survival target `0.02 → 0.005`.

| Arm | false-ID rate | Wilson 95% | table fallback | precision | recall | penalised cost |
|---|---:|---|---:|---:|---:|---:|
| FULL_BASELINE | 0.9286% | [0.005435, 0.015822] | 0.0000% | 0.990714 | 0.990714 | 0.153681 |
| FULL_CALIBRATED | 0.6429% | [0.003386, 0.012173] | 0.0000% | 0.993571 | 0.993571 | 0.158418 |
| TASK_SPECIFIC_FIT | 1.2857% | [0.008148, 0.020232] | 0.0000% | 0.987143 | 0.987143 | 0.154325 |

**Paired cost (calibrated − baseline):** mean `0.004737`, 95% CI `[0.001006, 0.008468]`, p `0.01555387`, SESOI `0.02`.

**Decision:** `CALIBRATED_PASSES_GATE_AND_BASELINE_ALSO_PASSES` — calibrated gate `PASS`, baseline gate on fresh seeds `PASS`, original failure reproduced `False`, calibration increment established `False`, cost non-inferiority `PASS`.

**Paired false-ID McNemar:** baseline-false/calibrated-correct `4`, baseline-correct/calibrated-false `0`, exact two-sided p `0.125`.

## Honest scope

- This is a **same-team** evaluation on fresh seeds, not independent replication.
- The task families and engine are the published KSR-92 ones; only the survival target changed.
- The reliability gate is the original `≤1%` criterion, not a relaxed threshold.
- A failure is preserved as a failure. A cost regression is reported even if reliability passes.
