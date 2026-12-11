# Cross-Surface Consistency Report

**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

**Overall:** `PASS` — 31/31 checks passed, 0 high-severity failures.

| ID | Check | OK | Detail |
|---|---|---:|---|
| CS-01 | canonical registry exists | YES | 16 experiments, 14 conflicts |
| CS-02 | canonical registry audit commit matches HEAD | YES | b57386324fdc53c9ba4dd97b93dd19f743ac7aee |
| CS-03 | missing KSR-81R commit is classified | YES | {'reference': 'a33ac0a48b125eaa810ad86d9411a6718c3bc6f0', 'status': 'MISSING/WITHDRAWN', 'checked': ['local git cat-file', 'git fetch github', 'GitHub API commit endpoint']} |
| CS-04 | old KSR-81R report is stale (65 / dce72f5c) | YES | preserved unchanged |
| CS-05 | superseding KSR-81R report exists | YES | KSR81R_SUPERSEDING_VERIFICATION_REPORT.json |
| CS-06 | superseding report records 66 / b1b436f1 | YES | 66 / b1b436f131f69e78fafd4a556874eaa44e98ef1324db8d9b88436e6a8dcde0c5 |
| CS-07 | 15 RSI squares present | YES | 15 |
| CS-08 | RSI squares do not claim independent replication | YES | 0 squares use the word VERIFIED; reinterpret as artifact verification |
| CS-09 | RSI squares record 0 external reproductions | YES | 15/15 have 0 |
| CS-10-cainstudio | cainstudio disclosure page exists locally | YES | cainstudio-homepage/public-disclosure-2026-12-11.html |
| CS-11-cainstudio | cainstudio local disclosure carries status line | YES | status line |
| CS-12-cainstudio | cainstudio disclosure page live | YES | HTTP 200 |
| CS-13-cainstudio | cainstudio live disclosure carries status line | YES | status line |
| CS-10-mcpgate | mcpgate disclosure page exists locally | YES | platform-gateway/frontend/public-disclosure-2026-12-11.html |
| CS-11-mcpgate | mcpgate local disclosure carries status line | YES | status line |
| CS-12-mcpgate | mcpgate disclosure page live | YES | HTTP 200 |
| CS-13-mcpgate | mcpgate live disclosure carries status line | YES | status line |
| CS-10-clawx | clawx disclosure page exists locally | YES | clawx-site/public-disclosure-2026-12-11.html |
| CS-11-clawx | clawx local disclosure carries status line | YES | status line |
| CS-12-clawx | clawx disclosure page live | YES | HTTP 200 |
| CS-13-clawx | clawx live disclosure carries status line | YES | status line |
| CS-14-observatory | observatory live banner | YES | HTTP 200 |
| CS-14-cockpit | cockpit live banner | YES | HTTP 200 |
| CS-15 | public GitHub disclosure repo reachable | YES | HTTP 200 |
| CS-16 | Hugging Face disclosure mirror reachable | YES | HTTP 200 |
| CS-17 | KSR-92 reliability remediation result exists | YES | /root/cain-studio-platform/CAIN42_SUPREME_REMEDIATION_2026-12-11/KSR92_RELIABILITY_REMEDIATION/artifacts/RESULTS.json |
| CS-18 | KSR-92 original 1.43% failure documented | YES | 1.43% > 1% in the original record |
| CS-19 | fresh-seed baseline and calibrated both <=1% | YES | 0.9286% / 0.6429% |
| CS-20 | calibration increment is not overclaimed | YES | McNemar p=0.125; not established |
| CS-21 | second-order confirmatory result exists | YES | /root/cain-studio-platform/CAIN42_SUPREME_REMEDIATION_2026-12-11/SECOND_ORDER_RSI/artifacts/RESULTS.json |
| CS-22 | second-order result uses fair compute rule | YES | {'rule': 'primary control must have mean total eval_ops within 0.90x-1.10x of FULL; all controls receive at least the same per-task budget as FULL; actual ops are reported', 'ratio |

A PASS is surface agreement, not scientific truth. Historical records are not rewritten.
