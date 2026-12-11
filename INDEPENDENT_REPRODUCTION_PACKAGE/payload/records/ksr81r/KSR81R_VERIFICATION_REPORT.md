# KSR-81R Offline Verification & Tamper Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Clean-Room Verifier (`python3 -I verify_ksr81r_offline.py`)
```
[PASS] required_files_present: missing=[]
[PASS] manifest_sha256_all_match: entries=65, bad=[]
[PASS] merkle_root_exact_match: got=dce72f5cd62f04e9 exp=dce72f5cd62f04e9
[PASS] prereg_sha256_lock: sha=55475a35a52827d3
[PASS] disjoint_confirmatory_seeds: n_conf=40, overlap=0
[PASS] raw_seeds_40_of_40: loaded=40/40
[PASS] primary_14_recomputed_exact: prim_bad=[], holm_bad=[], pass_bad=[]
[PASS] secondary_12_recomputed_exact: sec_bad=[]
[PASS] all_16_arms_recomputed_exact: arm_bad=[]
[PASS] v0_baseline_strictly_zero: v0_rate=0.0
[PASS] unique_primitives_standalone_exec: executed=27, failures=0
[PASS] final_report_matches_statistics: mismatches=[]
[PASS] honesty_and_external_gates_pending: ext_val=PENDING, ext_rep=PENDING, api=$0.0
[PASS] compute_accounting_present: full=26715, 2x=27444, 3x=37062
[PASS] final_report_prereg_hash_match: match=True

SUMMARY: 15/15 checks passed -> VERIFIED
```

## Adversarial Tamper Suite (`tamper_ksr81r.py`)
```
TAMPER SUITE: 10/10 rejected
  [REJECTED] 1_markdown_append_no_rehash (rehash=False) -> ["[FAIL] manifest_sha256_all_match: entries=65, bad=['mismatch:KSR81R_FINAL_REPORT.md']"]
  [REJECTED] 2_merkle_root_forged (rehash=False) -> ['[FAIL] merkle_root_exact_match: got=dce72f5cd62f04e9 exp=0000000000000000']
  [REJECTED] 3_inflate_primary_diff_rehashed (rehash=True) -> ["[FAIL] primary_14_recomputed_exact: prim_bad=['P1_meta_vs_frozen_all'], holm_bad=[], pass_bad=[]", "[FAIL] final_report_matches_statistics: mismatches=['P1_meta_vs_frozen_all']"]
  [REJECTED] 4_mutate_raw_seed_1000_rehashed (rehash=True) -> ["[FAIL] primary_14_recomputed_exact: prim_bad=['P1_meta_vs_frozen_all', 'P4_meta_vs_first_order_all', 'P5_meta_vs_reset_meta_all', 'P6_meta_vs_random_meta_all', 'P7_full_vs_compute_matched_all', 'P8_full_vs_larger_budget_all', 'P9_diag_vs_no_diag_all', 'P10_diag_vs_rand_diag_all'], holm_bad=['P6_meta_vs_random_meta_all', 'P9_diag_vs_no_diag_all', 'P10_diag_vs_rand_diag_all'], pass_bad=[]", "[FAIL] secondary_12_recomputed_exact: sec_bad=['S1_full_vs_human_meta_all', 'S3_full_vs_shuffled_mem_all', 'S4_full_vs_no_mem_all', 'S6_full_vs_no_meta_all', 'S7_full_vs_v0_all']"]
  [REJECTED] 5_forge_external_reproduction_rehashed (rehash=True) -> ['[FAIL] honesty_and_external_gates_pending: ext_val=PENDING, ext_rep=PASS, api=$0.0']
  [REJECTED] 6_strip_status_line_rehashed (rehash=True) -> ['[FAIL] honesty_and_external_gates_pending: ext_val=PENDING, ext_rep=PENDING, api=$0.0']
  [REJECTED] 7_corrupt_micro_ir_primitive_ast_rehashed (rehash=True) -> ['[FAIL] unique_primitives_standalone_exec: executed=27, failures=1']
  [REJECTED] 8_pilot_seed_leakage_rehashed (rehash=True) -> ['[FAIL] disjoint_confirmatory_seeds: n_conf=40, overlap=1', '[FAIL] raw_seeds_40_of_40: loaded=39/40']
  [REJECTED] 9_drop_unfavorable_seed_rehashed (rehash=True) -> ['[FAIL] raw_seeds_40_of_40: loaded=39/40']
  [REJECTED] 10_exceed_api_ceiling_rehashed (rehash=True) -> ['[FAIL] honesty_and_external_gates_pending: ext_val=PENDING, ext_rep=PENDING, api=$12.5']
```

*Note: Offline verification and tamper resistance establish artifact integrity and exact statistical recomputation from raw seeds. External blinded novelty judging and independent external reproduction remain `PENDING`.*
