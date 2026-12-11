# KSR-81R Preregistration (Frozen Prior to Confirmatory Execution)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

- **Frozen UTC:** `2026-12-06T11:52:43Z`
- **Preregistration SHA-256:** `55475a35a52827d309a64272b4419c26573bb3ee3d4d28068a5ee24b7e1e345f`
- **Frozen V0 SHA-256:** `6627ea6d1ee2e41f390d1625650758d2854c5bbdf3adf0cc2046f79ae6779247` (`27` ops; `0/40` tasks solvable by V0 or Cl_2(V0))
- **Design:** `40` fresh confirmatory seeds (`1000..1039`, disjoint from exploratory pilot seeds `0..5`) × `10` generations × `16` executable arms.
- **Domains:** Evolution on `algebraic, graph, sequential`; zero-prior cross-domain transfer on held-out `dynamic`.
- **Compute Budgets:** Base `260` eval_ops/task; `COMPUTE_MATCHED_NONRECURSIVE` = `520` (2×); `LARGER_BUDGET_NONRECURSIVE` = `780` (3×); meta-probes scheduled at gens `[2, 4, 6, 8]` and charged to total compute.
- **Statistics:** Two-sided paired Student-t across 40 seeds (df=39), Holm-Bonferroni correction across 14 primary contrasts, `alpha = 0.05`, `SESOI = 0.05` (rate) / `100` eval_ops (efficiency).

## Primary Contrasts (14 Holm-Corrected Gates)

| ID | Treatment | Control | Metric | SESOI |
|---|---|---|---|---|
| `P1_meta_vs_frozen_all` | `FULL_RECURSIVE_META` | `FROZEN_META` | `final_all_solve_rate` | `0.05` |
| `P2_meta_vs_frozen_inventor` | `FULL_RECURSIVE_META` | `FROZEN_META` | `inventor_only_solve_rate` | `0.05` |
| `P3_meta_vs_frozen_transfer` | `FULL_RECURSIVE_META` | `FROZEN_META` | `transfer_dynamic_rate` | `0.05` |
| `P4_meta_vs_first_order_all` | `FULL_RECURSIVE_META` | `FIRST_ORDER_ONLY` | `final_all_solve_rate` | `0.05` |
| `P5_meta_vs_reset_meta_all` | `FULL_RECURSIVE_META` | `RESET_META` | `final_all_solve_rate` | `0.05` |
| `P6_meta_vs_random_meta_all` | `FULL_RECURSIVE_META` | `RANDOM_META_CHANGE` | `final_all_solve_rate` | `0.05` |
| `P7_full_vs_compute_matched_all` | `FULL_RECURSIVE_META` | `COMPUTE_MATCHED_NONRECURSIVE` | `final_all_solve_rate` | `0.05` |
| `P8_full_vs_larger_budget_all` | `FULL_RECURSIVE_META` | `LARGER_BUDGET_NONRECURSIVE` | `final_all_solve_rate` | `0.05` |
| `P9_diag_vs_no_diag_all` | `FULL_RECURSIVE_META` | `NO_FAILURE_DIAGNOSIS` | `final_all_solve_rate` | `0.05` |
| `P10_diag_vs_rand_diag_all` | `FULL_RECURSIVE_META` | `RANDOM_DIAGNOSIS` | `final_all_solve_rate` | `0.05` |
| `P11_transfer_full_vs_obj_only` | `FULL_RECURSIVE_META` | `OBJECT_KNOWLEDGE_ONLY` | `transfer_dynamic_rate` | `0.05` |
| `P12_transfer_strat_only_vs_frozen` | `STRATEGY_KNOWLEDGE_ONLY` | `FROZEN_META` | `transfer_dynamic_rate` | `0.05` |
| `P13_compounding_vs_nonrec` | `FULL_RECURSIVE_META` | `COMPUTE_MATCHED_NONRECURSIVE` | `compounding_delta` | `0.05` |
| `P14_efficiency_ops_per_inv_vs_frozen` | `FROZEN_META` | `FULL_RECURSIVE_META` | `ops_per_invention` | `100.0` |

## Secondary / Diagnostic Contrasts (12 — Always Reported, Never Suppressed)

| ID | Arm A | Arm B | Metric |
|---|---|---|---|
| `S1_full_vs_human_meta_all` | `FULL_RECURSIVE_META` | `HUMAN_DESIGNED_META` | `final_all_solve_rate` |
| `S2_full_vs_human_meta_transfer` | `FULL_RECURSIVE_META` | `HUMAN_DESIGNED_META` | `transfer_dynamic_rate` |
| `S3_full_vs_shuffled_mem_all` | `FULL_RECURSIVE_META` | `SHUFFLED_FAILURE_MEMORY` | `final_all_solve_rate` |
| `S4_full_vs_no_mem_all` | `FULL_RECURSIVE_META` | `NO_FAILURE_MEMORY` | `final_all_solve_rate` |
| `S5_full_vs_strat_only_tier34` | `FULL_RECURSIVE_META` | `STRATEGY_KNOWLEDGE_ONLY` | `final_tier34_solve_rate` |
| `S6_full_vs_no_meta_all` | `FULL_RECURSIVE_META` | `NO_META` | `final_all_solve_rate` |
| `S7_full_vs_v0_all` | `FULL_RECURSIVE_META` | `FROZEN_V0_BASELINE` | `final_all_solve_rate` |
| `S8_full_vs_no_diag_inventor` | `FULL_RECURSIVE_META` | `NO_FAILURE_DIAGNOSIS` | `inventor_only_solve_rate` |
| `S9_full_vs_rand_diag_inventor` | `FULL_RECURSIVE_META` | `RANDOM_DIAGNOSIS` | `inventor_only_solve_rate` |
| `S10_full_late_vs_early_fresh` | `FULL_RECURSIVE_META` | `FULL_RECURSIVE_META` | `late_vs_early_fresh` |
| `S11_full_vs_frozen_tier34` | `FULL_RECURSIVE_META` | `FROZEN_META` | `final_tier34_solve_rate` |
| `S12_full_vs_first_order_transfer` | `FULL_RECURSIVE_META` | `FIRST_ORDER_ONLY` | `transfer_dynamic_rate` |

## External Validation Gates
- External blinded novelty assessment: **PENDING** (cannot be upgraded internally).
- Independent external reproduction: **PENDING** (cannot be upgraded internally).

## Frozen Source SHA-256

- `cain/ksr81r/__init__.py`: `d0ee5c4bcdcb3aea4166bb9ad51b6f70e45801e2e38ae35030a9c2820708c858`
- `cain/ksr81r/diagnosis.py`: `5062323edd20850a1ce50f4162ac4b8e0a77da5d4416f6fc65ecbb8686477179`
- `cain/ksr81r/domains.py`: `043b0ac2ff78c022bb8c986414aa1d4ec28503b56e84a4f5d4cb88abe8f71d35`
- `cain/ksr81r/engine.py`: `662e47251bbc8988cb04d7056ba22ec414633a2c00fac4874d532efd5a6c3113`
- `cain/ksr81r/meta.py`: `a4c2b4ef3b64c07977ed68863ad66526555f256a3c66c4839eeb5499af644522`
- `cain/ksr81r/micro_ir.py`: `f370e65275bd5c8516fc0c433ef584a4ed846ed2954c132857c8fecdc2e3efa0`
- `cain/ksr81r/run_confirm.py`: `6368d1b91bb44ac35725af9873020874fd0b0c5fa66bd4c692c26c122778f31c`
