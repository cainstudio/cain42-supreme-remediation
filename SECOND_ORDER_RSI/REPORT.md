# KSR-81R Second-Order RSI — confirmatory experiment

**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

**Experiment:** `KSR81R-SO-2026-12-11`
**Seeds:** 20 fresh externally derived seeds; 10 generations.
**Preregistration:** `artifacts/PREREGISTRATION.json` (sha256 `a55e5a77aadba89d…`).
**Pre-run RFC3161 timestamp verified:** `yes`.

## Primary result

**SO-1:** FULL_RECURSIVE_META − FROZEN_META_3X (library kept, compute-matched)

- mean difference: **0.046667** (95% CI [-0.004801, 0.098134])
- one-sided p: **0.03651337**, SESOI **0.05**
- compute ratio control/full: **1.0112** (matched: True)
- **verdict: `NO_SECOND_ORDER_GAIN`**

## Arms

| Arm | final_all_solve_rate | transfer_dynamic_rate | mean eval_ops |
|---|---:|---:|---:|
| FULL_RECURSIVE_META | 0.7433 | 0.5800 | 26903 |
| FROZEN_META | 0.4917 | 0.3400 | 13352 |
| FROZEN_META_3X | 0.6967 | 0.5300 | 27204 |
| FROZEN_META_4X | 0.7250 | 0.5800 | 32647 |
| HUMAN_DESIGNED_META_3X | 0.8300 | 0.7300 | 9786 |
| SINGLE_GENERATION_10X | 0.7350 | 0.7150 | 15234 |
| RESET_META_3X | 0.6933 | 0.5700 | 71416 |
| RANDOM_META_CHANGE_3X | 0.7467 | 0.5600 | 23356 |
| NO_FAILURE_DIAGNOSIS_3X | 0.7983 | 0.6700 | 58560 |
| NO_FAILURE_MEMORY_3X | 0.8083 | 0.7050 | 49249 |

## Secondary contrasts (exploratory; Holm within this family)

| ID | Contrast | mean | 95% CI | p | p_Holm |
|---|---|---:|---|---:|---:|
| SO-2 | FULL_RECURSIVE_META - FROZEN_META_4X | 0.018333 | [-0.030075, 0.066742] | 0.43776086 | 1 |
| SO-3 | FULL_RECURSIVE_META - HUMAN_DESIGNED_META_3X | -0.086667 | [-0.130324, -0.043009] | 0.00053789 | 0.00430312 |
| SO-4 | FULL_RECURSIVE_META - SINGLE_GENERATION_10X | 0.008333 | [-0.040444, 0.057111] | 0.72460255 | 1 |
| SO-5 | FULL_RECURSIVE_META - RESET_META_3X | 0.05 | [-0.006019, 0.106019] | 0.07724951 | 0.38624755 |
| SO-6 | FULL_RECURSIVE_META - RANDOM_META_CHANGE_3X | -0.003333 | [-0.040146, 0.033479] | 0.85169728 | 1 |
| SO-7 | FULL_RECURSIVE_META - NO_FAILURE_DIAGNOSIS_3X | -0.055 | [-0.107423, -0.002577] | 0.04071661 | 0.24429966 |
| SO-8 | FULL_RECURSIVE_META - NO_FAILURE_MEMORY_3X | -0.065 | [-0.109262, -0.020738] | 0.00625169 | 0.04376183 |
| SO-9 | FULL - FROZEN_META_3X | 0.05 | [-0.023608, 0.123608] | 0.17131651 | 0.68526604 |

## Interpretation rules

- A positive primary requires mean ≥ 0.05 **and** one-sided p < 0.05 **and** compute match 0.90–1.10.
- A failure is preserved as `NO_SECOND_ORDER_GAIN`; it is not reinterpreted.
- Secondary contrasts cannot rescue a failed primary.
- This is a same-team experiment. It is not independent replication.
