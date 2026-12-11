# CAIN-42 Independent Reproduction Package — 2026-12-11

**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

This package lets an **unaffiliated** researcher check, re-analyse and re-run the
strongest current CAIN-42 records without trusting CAIN's evaluator.

**It does not make you independent by downloading it.** Independence requires
your own machine, your own key, your own report, a conflict-of-interest
declaration, and publication under your control.

## What is inside

| Path | What it is |
|---|---|
| `payload/cain/` | Frozen KSR-81R, KSR-92 and KSR-82 engine source |
| `payload/records/ksr81r/` | KSR-81R bundle with raw seeds, manifest, Merkle root, verifier |
| `payload/records/ksr92r/` | KSR-92 reliability remediation: prereg, RFC3161 token, raw, results, analyzer |
| `payload/records/second_order/` | Second-order confirmatory experiment: prereg, RFC3161 token, raw, results, analyzer |
| `payload/records/second_order_v2_bundle/` | Fail-closed V2 provenance bundle |
| `payload/trust_root/` | Public trust root and key registry for the V2 bundle |
| `payload/tools/verify_v2.py` | Clean-room fail-closed verifier V2 |
| `PAYLOAD_MANIFEST.json` | Every payload file with SHA-256 |

## Quick check (record-level, offline)

```bash
python3 run_reproduction.py
```

Expected:

- KSR-81R: `15/15 checks passed -> VERIFIED` (artifact integrity + statistical recomputation).
- KSR-92R: baseline and calibrated false-ID rates both `<= 1%`; calibration increment **not** established.
- Second-order: `NO_SECOND_ORDER_GAIN` (mean +0.0467 < SESOI 0.05).
- V2 provenance: `ALLOW` (artifact + publisher + pre-run and post-run RFC3161 timestamps).
- V2 scientific: `DENY` (no independent replicator; effect below SESOI).

## Live re-execution (stronger, still same-team unless you are independent)

Copy a record to a temporary directory first; do not overwrite the published raw:

```bash
cp -r payload/records/second_order /tmp/so-repro
cd /tmp/so-repro
rm -rf artifacts/RAW_RESULTS.json artifacts/RESULTS.json
python3 run_second_order.py run
python3 run_second_order.py analyse
```

The engine is deterministic and uses zero model calls. It needs Python 3.10+,
`numpy`, and the `cryptography` package only for the V2 verifier.

For KSR-92R:

```bash
cp -r payload/records/ksr92r /tmp/k92-repro
cd /tmp/k92-repro
rm -rf artifacts/RAW_RESULTS.json artifacts/RESULTS.json
python3 run_reliability.py run
python3 run_reliability.py analyse
```

## What this proves

- The published bytes match the manifests and Merkle roots.
- The statistics recompute from the raw rows with independent code.
- The V2 bundle has a valid publisher signature, a pre-run RFC3161 timestamp,
  a post-run timestamp, and a valid seal.
- The scientific-claim mode correctly refuses to call the record scientific
  without an independent replicator.

## What this does **not** prove

- That the experiments were run correctly.
- That the task families are free of contamination.
- That the effect generalises beyond the constructed substrates.
- That the result is independently replicated.
- That AGI, general RSI, or Level E has been achieved.

## Known results you should try to falsify

| Record | Result | Status |
|---|---|---|
| KSR-81R second-order | **+0.0467** at 1.011× compute, below 0.05 SESOI | `NO_SECOND_ORDER_GAIN` |
| KSR-81R vs human baseline | **−0.0867** (human better, Holm p=0.0043) | recursive arm loses |
| Failure-memory ablation | **−0.065** (removing memory is better, Holm p=0.0438) | memory is harmful |
| KSR-92 reliability (fresh) | baseline 0.93%, calibrated 0.64%, both ≤1% | original 1.43% failure not reproduced |
| Calibration increment | 4 vs 0 discordant, McNemar p=0.125 | not established |
| Cross-domain baseline | causal rule 0.583 vs random 0.667 | simple rule fails |

## How to report

Use `DISCREPANCY_TEMPLATE.md`. Publish PASS, FAIL, PARTIAL or BLOCKED. A FAIL is
as publishable as a PASS. Do not contact authors privately to resolve a
scientific discrepancy; open a public issue.

## Independence requirements

You must have no employment, equity, contract, advisory, co-authorship, payment
or close personal relationship with CAIN-42 or FIRME AI CORPORATION. Publish:

1. a signed COI declaration;
2. your public key through a channel you control;
3. exact commit pins and environment;
4. raw logs with SHA-256;
5. a signed report under your own key;
6. a statement of what you did **not** verify.

Until then the register stays:

> `Independent replications: 0 · Live engine reproductions by unaffiliated parties: 0`
