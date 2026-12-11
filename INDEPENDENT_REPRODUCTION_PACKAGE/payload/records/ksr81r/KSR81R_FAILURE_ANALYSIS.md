# KSR-81R Failure-Directed Discovery & Negative Results Analysis (Phase 4 & 10)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Causal Tests of Failure Diagnosis
- `FULL_RECURSIVE_META` vs `NO_FAILURE_DIAGNOSIS` (`P9`): `0.726` vs `0.651` (`+0.075`, Holm `p = 6.07e-04`)
- `FULL_RECURSIVE_META` vs `RANDOM_DIAGNOSIS` (`P10`): `0.726` vs `0.653` (`+0.073`, Holm `p = 2.09e-04`)
- Pure Inventor-Only (`S8`, `S9`): vs `NO_FAILURE_DIAGNOSIS` `+0.131`; vs `RANDOM_DIAGNOSIS` `+0.144`.

## Honest Negative / Null Finding: Tabular Failure-Memory Ablations
- `FULL_RECURSIVE_META` vs `SHUFFLED_FAILURE_MEMORY` (`S3`): `-0.023` (`p = 1.29e-01`).
- `FULL_RECURSIVE_META` vs `NO_FAILURE_MEMORY` (`S4`): `-0.003` (`p = 8.91e-01`).
- **Scientific interpretation:** Once black-box observable structural probes (`observe_io_features`) and fail-fast screening are active, the online diagnostic probes themselves carry the primary causal signal; the secondary tabular `sig_key -> template` memory adds minimal or null incremental gain on top. This negative/null ablation is preserved openly rather than hidden.

## Rejected Candidate Primitives Preserved (FULL Arm Across 40 Seeds)
- Total rejected candidate inventions: `58`
- `failed_val_or_adv_counterexample`: `58`
