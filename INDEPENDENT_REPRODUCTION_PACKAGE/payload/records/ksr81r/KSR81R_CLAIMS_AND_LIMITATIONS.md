# KSR-81R Claims, Scope & Honest Limitations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## What Is Supported by This Confirmatory Evidence (Internal)
1. **Autonomous micro-IR primitive invention beyond frozen V0:** Frozen 1-step local `V0` solves `0.000` (0/40 tasks). `FULL_RECURSIVE_META` synthesizes `27` unique executable micro-IR AST primitives (`700` total admissions across 40/40 seeds, `0` false positives on unseen larger-size tests), reaching `0.726`.
2. **Second-order meta-improver beats `FROZEN_META`:** `FULL_RECURSIVE_META` outperforms `FROZEN_META` on all held-out tasks (`+0.196`), on an **empty-library inventor-only test** (`+0.475`), and on an **unseen 4th domain (`dynamic`)** (`+0.295`), as well as vs `FIRST_ORDER_ONLY`, `RESET_META`, and `RANDOM_META_CHANGE`.
3. **Beats 2× and 3× brute-force compute at strictly lower total compute:** `FULL_RECURSIVE_META` (`26715` total `eval_ops` including meta-probes) beats both `COMPUTE_MATCHED_NONRECURSIVE` (`27444` ops) and `LARGER_BUDGET_NONRECURSIVE` (`37062` ops) by `+0.338` and `+0.252`.
4. **Non-ceiling cross-domain transfer:** On the completely unseen `dynamic` domain, `STRATEGY_KNOWLEDGE_ONLY` (`0.585`) and `FULL_RECURSIVE_META` (`0.593`) beat both `FROZEN_META` (`0.297`) and `OBJECT_KNOWLEDGE_ONLY` (`0.307`).
5. **Failure-directed diagnosis causality:** Outperforms both `NO_FAILURE_DIAGNOSIS` (`+0.075`) and `RANDOM_DIAGNOSIS` (`+0.073`).

## Honest Scope & Limitations (Mandatory Disclosures)
1. **Bounded micro-IR substrate:** Primitives are genuinely outside frozen `V0` and `Cl_2(V0)` (requiring stateful scans, fixpoint loops, variable windows, and 2-stage composition on variable-size inputs), **but** they are synthesized within a finite structured micro-IR AST space (`SEQ_SCAN`, `FIXPOINT_ITER`, `WINDOW_REDUCE`, `TWO_STAGE_COMP` + 37 low-level ALU/branch step templates), NOT unrestricted open-ended arbitrary Python synthesis.
2. **Structured 7-lever meta-procedure space:** The meta-improver evolves executable algorithmic procedures across 7 real search/screening/lifting/allocation levers starting from uninformed `M0`; it does NOT rewrite arbitrary Python interpreter source code.
3. **Static expert parity, not superiority:** `FULL_RECURSIVE_META` autonomously converges to roughly match a strong hand-engineered static `HUMAN_DESIGNED_META` baseline, rather than vastly exceeding an expert human programmer's best fixed configuration.
4. **Tabular failure-memory null:** While online black-box failure diagnosis has a large causal effect (`P9`, `P10`), the secondary tabular failure-memory lookup (`SHUFFLED_FAILURE_MEMORY`, `NO_FAILURE_MEMORY`) shows near-null incremental benefit once probes + fail-fast screening are active.
5. **External gates remain PENDING:** No independent external blinded judge has assessed novelty yet (`12_independent_scientific_validation: PENDING`), and no independent external party has reproduced the run yet (`13_external_reproduction: PENDING`).
6. **Cryptographic integrity != scientific truth:** SHA-256 manifests, Merkle roots, and OMEGA seals verify artifact integrity only; scientific claims rest strictly on the controlled statistical contrasts and their disclosed boundaries.
7. **Status unchanged:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`.
