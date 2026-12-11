# KSR-81R Independent Reproduction Guide

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Zero-Dependency Offline Verification (Record & Exact Re-Computation)
From a clean copy of the evidence bundle (requires Python 3.10+ stdlib only, zero CAIN imports):
```bash
python3 -I verify_ksr81r_offline.py
```
This verifies: SHA-256 manifest, RFC-style binary Merkle root, preregistration lock, V0 expressivity boundary (0/40), standalone execution & behavioral non-equivalence of every unique discovered primitive against `V0` and `Cl_2(V0)`, and exact recomputation of all 14 Holm-corrected primary contrasts and 12 secondary contrasts from raw per-seed JSON files.

## 2. Full End-to-End Re-Execution from Source (Seeds 1000..1039)
```bash
python3 cain/ksr81r/domains.py                   # verify 0/40 V0 boundary
python3 cain/ksr81r/run_confirm.py --workers 6   # re-run 40 seeds x 10 gens x 16 arms
```
Zero external API keys or network calls are required (`$0.00`, `0` model calls).

## 3. External Reproduction Status
- External blinded novelty assessment: **PENDING** (see `KSR81R_EXTERNAL_REVIEW_PACKAGE/`).
- Independent external reproduction: **PENDING**.
