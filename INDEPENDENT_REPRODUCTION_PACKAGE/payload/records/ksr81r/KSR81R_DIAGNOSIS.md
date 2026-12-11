# KSR-81R Phase 1 — Forensic Reconstruction of KSR-80 (and Prior KSR-81 OMEGA-000002015)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

All historical KSR-80 and prior KSR-81 (`OMEGA-000002015`) files were inspected read-only and preserved untouched.

## 1. Recomputed KSR-80 Portfolio Track (from raw `final_rows.json` & `generation_rows.json`)

- **Rows recomputed:** 260 final rows, 3200 generation rows across 20 seeds.
- **FULL_PORTFOLIO u1_fit:** `0.739720` vs **META_FROZEN u1_fit:** `0.756058`
  - Paired diff (`FULL - META_FROZEN`): `-0.016337` (95% CI `[-0.066357, +0.033682]`, `t = -0.684`, `n = 20`).
  - Seed outcomes: FULL wins 5, META_FROZEN wins 10, ties 5.
- **FULL_PORTFOLIO vs FROZEN_PORTFOLIO:** `0.739720` vs `0.686989` (`+0.052731`).

### Why meta-adoption was 8.125% and why META_FROZEN beat FULL_PORTFOLIO
- **Exact meta adoption count:** `26 / 320 = 8.125%` across 17/20 seeds (3 seeds never adopted).
- **Mean in-sample `meta_gain` when adopted:** `+0.1624` — yet on held-out `u1_fit`, seeds that adopted a meta-change scored `-0.020776` relative to `META_FROZEN` (helped: 4, hurt: 9, tied: 4), while seeds with 0 adoptions averaged `+0.008816`.
- **Root cause (Answer E, F, G):**
  1. KSR-80's meta-improver mutated low-leverage scalar hyperparameters (`pop`, `iters`, `alpha`, `gamma`, `margin`, `admit`, `lib_cap`) and evaluated them on noisy in-sample validation splits.
  2. When a mutation looked positive in-sample (`+0.1624`), it frequently overfit the current generation's task distribution (e.g., tightening `margin` or shifting `alpha`/`gamma`), hurting unseen `u1` routing accuracy (`0.878` vs `0.919` for `META_FROZEN`).
  3. Because the incumbent `theta` was already near-optimal for the portfolio task, almost all mutations were neutral or harmful — creating a double trap: low adoption (8.125%) AND negative conditional value when adopted.

## 2. Recomputed Profile of KSR-80 Open-Invention Engine (`cain/ksr80_confirm`)

- **Measured on 1 seed × 2 early generations (1–2 targets/domain):**
  - Wall time: `16.529 s` (`16.529 s/gen` early; gen 2 took `16.529 s`).
  - `find_match` fraction of wall time: **`99.96%`** (`2,506,562` `ev()` calls, `4` `matches()` calls, `13` `find_match()` calls).
  - Peak traced Python memory: `5.91 MB`.
  - **Additional bug discovered in `cain/ksr80_confirm/run.py` line 138:** inside the `for gen in range(1, gens + 1):` loop, `COMPUTE_MATCHED_NONRECURSIVE` executes `kn["strategy"]["invent_budget"] *= 10` every generation (growing to `400 * 10^20`), compounding with combinatorial bottom-up depth-3 enumeration (`D.find_match`) as the library grows!
- **Projected cost of KSR-80's 30 × 20 × 15 confirmatory:**
  - Lower bound (without library/target growth): `41.3` CPU-hours.
  - Scaled for `max_targets=5` and library growth: `148.8` CPU-hours (`18.6` wall hours on 8 workers), explaining why the 20-minute window produced **0/30 seeds**.
- **Root cause (Answer A, B, C, D):** Combinatorial expression enumeration inside `D.find_match` (`100.0%` of runtime) without semantics-preserving deduplication, counterexample-first pruning, or bounded incremental synthesis — plus no per-seed checkpointing before completion.

## 3. Forensic Lessons from Prior KSR-81 (`OMEGA-000002015`, preserved untouched)

The earlier KSR-81 run solved the KSR-80 compute stall via finite carriers, but hit five structural failures relative to the 12 demands:
1. **No meta headroom (`INVALID_NO_HEADROOM`):** 10 of 11 static procedures tied at `0.750` (including the default) → 0/360 adoptions, `FULL vs FROZEN = +0.000`.
2. **Weak novelty scope:** Depth-1 inverse peeling of compositions already expressible inside the closure of base ops, with the failed composition directly exposed by the failure record.
3. **Ceiling on cross-domain transfer (`PARTIAL_CEILING`):** All arms hit ceiling, preventing causal discrimination.
4. **Missing control:** `RANDOM_DIAGNOSIS` was `NOT RUN`.
5. **Partial efficiency & compounding:** No higher-order parameterization or adaptive screening cascade to compound across generations.

## 4. Architectural Requirements Derived for KSR-81R

1. **Strict expressivity separation (Demand 1 & 2):** Frozen base vocabulary $V_0$ is strictly **stateless / 1-step local** (bounded receptive field $\le 1$). Target tasks across 4 distinct domains require **stateful scans, fixpoint/multi-hop relaxation, algebraic recurrences, and online regime-adaptive filters** — mathematically **outside** the finite-depth closure of $V_0$ on variable-size inputs!
2. **Real micro-IR AST synthesis (Demand 1 & 2):** Primitives are synthesized as standalone executable micro-IR programs (state initialization, bounded iteration/fixpoint loops, conditional/accumulator updates, relational aggregation) and tested for **size-extrapolation generalization** (train on small inputs, validate on larger unseen sizes) so lookup tables or fixed-depth wrappers fail automatically.
3. **Black-box observable failure diagnosis (Demand 3):** Zero ground-truth leakage — diagnosis runs purely observable behavioral probes on training I/O pairs (non-locality perturbation probe, history/order-dependence probe, regime-drift probe, residual monotonicity/symmetry probe) to hypothesize the missing computational mechanism.
4. **Genuine second-order meta-improver with calibrated headroom (Demand 4, 5, 8, 9):** Starts every arm from the same realistic, uninformed baseline invention strategy $M_0$ (plus an expert `HUMAN_DESIGNED_META` control) and evolves a **6-lever executable invention procedure** (failure-signature→grammar prior, counterexample-first screening cascade, search budget allocator, higher-order abstraction lifter, adversarial boundary counterexample generator, and progressive validation gate) validated out-of-sample on fresh probe tasks with paired LCB + automatic rollback + full compute accounting.
5. **Non-ceiling multi-tier 4-domain transfer & compounding (Demand 6, 7, 8):** Four structurally distinct domains (`algebraic`, `graph`, `sequential`, `dynamic`) with 4 progressive difficulty tiers (including multi-mechanism composite tasks in later generations) so object primitives + lifted higher-order schemas + evolved invention strategies compound without hitting an artificial ceiling!
