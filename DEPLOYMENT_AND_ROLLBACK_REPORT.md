# Deployment and Rollback Report

**Date:** 2026-12-11
**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

## 1. What was deployed

| Surface | Change | Verification |
|---|---|---|
| Repository | New isolated directory `CAIN42_SUPREME_REMEDIATION_2026-12-11/` | files present; hashes in `SHA256SUMS.txt` |
| CAIN Studio | Disclosure page + status JSON + banner links | `https://cainstudio.online/public-disclosure-2026-12-11.html` HTTP 200 |
| MCPGate | Disclosure page + status JSON + banner links | `https://mcpgate.online/public-disclosure-2026-12-11.html` HTTP 200 |
| ClawX | Disclosure page + status JSON + banner links | `https://clawx.click/public-disclosure-2026-12-11.html` HTTP 200 |
| Observatory | Disclosure banner | `https://clawx.click/rsi-observatory.html` HTTP 200, banner present |
| Cockpit | Disclosure banner | `https://clawx.click/rsi-cockpit.html` HTTP 200, banner present |
| RSI squares | 13 `VERIFIED` labels corrected to `ARTIFACT_VERIFIED`; note added | `CROSS_SURFACE_CONSISTENCY_REPORT.json` 31/31 |
| Square generator | `scripts/dominion/publish_squares.py` maps `VERIFIED` → `ARTIFACT_VERIFIED` and adds the disclosure pointer | source patched; next regeneration preserves it |
| Public GitHub | Disclosure package | `https://github.com/cainstudio/cain42-public-disclosure` |
| Hugging Face | Disclosure mirror | `https://huggingface.co/spaces/vicentenoriega/CAIN-42` |

## 2. What was not deployed

- **V2 verifier is not on the historical evidence path.** The old verifier is
  unchanged. No historical bundle was re-sealed or relabeled.
- **No new scientific record was promoted as a production claim.** The new
  experiments are published as experimental records with explicit limitations.
- **No OMEGA official seal was allocated.** The package has a local remediation
  seal record, labeled as such.
- **No production key was rotated or revoked.**
- **No agent was granted new production authority.**
- **No external review or independent replication is claimed.**

## 3. Why V2 was not deployed

Deploying V2 on the historical path would cause every legacy bundle to fail
because it lacks V2 structures (canonical JSON manifest, external key registry,
RFC 3161 tokens, mandatory signatures). A migration requires:

1. an external, independently witnessed production trust root;
2. an external security review of V2;
3. a re-issuance plan for historical bundles that preserves the old records;
4. a dual-run period where old and new verdicts are displayed side by side;
5. a rollback plan and an authorization boundary.

Until those exist, V2 remains a prototype.

## 4. Rollback

All changes are isolated and reversible:

1. Remove `CAIN42_SUPREME_REMEDIATION_2026-12-11/`.
2. Restore `scripts/dominion/publish_squares.py` from
   `/tmp/opencode/publish_squares.py.bak` or from git.
3. Restore `rsi-squares.json` and the three site copies from git, or re-run the
   original generator.
4. Remove `public-disclosure-2026-12-11.{html,json}` from the three site trees.
5. Remove the `c42-public-disclosure-banner` blocks from the index,
   Observatory and Cockpit pages.
6. Do **not** touch any historical evidence directory. No historical file was
   modified by this work.

Rollback does not require touching KSR-81/81R/83/84/85–92/113–116K, any OMEGA
seal, or any signed attestation.

## 5. Verification after rollback

- `git status` should show the disclosure directory and site pages removed.
- `CROSS_SURFACE_CONSISTENCY_REPORT.py` will report the old surfaces as
  inconsistent; that is the pre-remediation state, not a new failure.
- The historical verifiers continue to pass/fail exactly as before.

## 6. Authorization record

- All new code and records were written to new paths.
- No sealed evidence was overwritten, deleted or silently superseded.
- No production mutation was authorized by an agent.
- The only shared-file edit is the square generator, made to correct a public
  label; its rollback is documented above.

**No authorization → no execution. No evidence → no claim.**
