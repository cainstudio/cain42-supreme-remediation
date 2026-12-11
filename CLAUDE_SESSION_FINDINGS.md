# Claude Code session — findings for the SUPREME remediation package

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Written 2026-12-11 by the Claude Code session. A concurrent OpenCode session is executing the same
mission in this directory; see `COORDINATION_CLAUDE_AND_OPENCODE.md` (including two files the Claude
session overwrote by mistake). Everything below is from commands actually run; logs and JSON outputs are
cited by path. No model calls and no API spend were made by the experiments below.

## 1. Security: self-consistent forgery (Mission 2)

**What was done**

* `FAIL_CLOSED_VERIFIER_V2/verify_v2.py` (clean-room, imports no CAIN code) was extended:
  * **Real RFC 3161 timestamps.** Tokens are verified with `openssl ts -verify` against the operating
    system CA store. The TSA intermediate chain lives in the trust-root directory, is hash-pinned by the
    signed trust root, and may not sit inside the bundle. `genTime` is read from the token, not from the
    bundle. A trust root may set `require_external_tsa`, after which an operator-held Ed25519 "TSA"
    token is refused.
  * **Strict envelope.** Every present envelope file must parse and use only known fields;
    `MERKLE_ROOT.txt` must be byte-canonical; `SIGNATURES.json` schema and per-signature fields are exact;
    the replication `report_file` has no default.
  * **Verifier clock.** Key validity and revocation are judged at the verifier's own UTC clock, not at a
    time the trust root asserts (previously a hard-coded fallback date).
  * **Any evidence file present is checked.** Timestamps are evaluated even in artifact mode when present;
    replication is evaluated whenever `REPLICATION.json` is present.
* A **production trust root** was created (`TRUST_ROOT_AND_KEY_REGISTRY/`): Ed25519 root, publisher and
  seal-signer keys (private keys in `/root/.cain-trust-root-v2/`, mode 0600, never in the package). Root
  fingerprint `afbc3a5fe16fb65e1cfce58c669bb0efde65ad2a986b6b896ee005280e4127e2`. No independent
  replicator is registered because none exists.

**A defect in our own attack suite (found and fixed).** In `ADVERSARIAL_FORGERY_TEST_SUITE/attack_suite.py`,
21 of the 27 attacks called the verifier *before* building the mutated bundle, so they "passed" by denying
a directory that did not exist. The earlier `31/31` was therefore partly vacuous. The original result file is
preserved as `ATTACK_RESULTS.v1_VACUOUS_ORDERING_BUG.json`. After the fix one attack (A10, signature
substitution) returned ALLOW — not a verifier hole: the "other" bundle was byte-identical, so Ed25519 produced
the same signature. With a genuinely different bundle A10 is DENY. The suite now refuses to run a case whose
fixture directory is missing. Current result: **31/31** (27 attacks DENY, 4 controls as expected).

**A second, separately written harness** (`mutation_fuzz.py`, random mutations, real Sectigo tokens):

| run | mutations | unexpected ALLOW |
|---|---:|---:|
| first pass (before envelope hardening) | 240 | 18 |
| after hardening, seed 20261211 | 240 | 0 |
| after hardening, seed 777 | 480 | 0 |

The 18 first-pass ALLOWs were real weaknesses in unsigned envelope handling (whitespace in
`MERKLE_ROOT.txt`, edits to `TIMESTAMPS.json` in artifact mode, an unsigned `SIGNATURES.json` schema field,
a defaulted replication field). One remaining behaviour is **by design and recorded**: deleting
`TIMESTAMPS.json` from a bundle whose required mode is `artifact` is still ALLOW in artifact mode (that
bundle made no timing claim); stripping timestamps from provenance or scientific bundles is DENY in every
requested mode (6/6).

RFC 3161 cases against real Sectigo tokens: **9/9** as expected — valid tokens ALLOW; swapped tokens,
prereg edited after timestamping, declared time ≠ genTime, operator-held TSA token, corrupted token, path
traversal, swapped TSA chain, and a **backdated preregistration (the external clock shows it was stamped
after the run)** all DENY.

**Real-bundle demonstration.** The KSR92R reliability run was wrapped as a v2 bundle signed by the production
keys (`KSR92_RELIABILITY_REMEDIATION/V2_BUNDLE`, Merkle `bdf97b4d…`). Prereg genTime 19:02:13Z (Sectigo),
run record genTime 19:13:20Z.

| test | verdict |
|---|---|
| provenance mode | **ALLOW** |
| scientific mode | **DENY** (no recompute spec; no independent replicator) |
| artifact mode | DENY (mode downgrade refused) |
| T6 forgery: all false IDs set to 0, statistics, run record, manifest, Merkle, index and seal root recomputed | **DENY** (publisher payload, seal signature, RFC 3161 run token all fail) |
| historical KSR-81R and KSR-92 bundles | DENY (not in signed v2 form; they need re-attestation, not trust) |

**Residual risks (not resolved, stated plainly).**
* A compromised but unrevoked publisher key can forge a bundle that ALLOWs in artifact/provenance mode.
  Scientific mode still DENIES it (requires an independent replicator key). Mitigation needs revocation
  plus an external transparency log; neither exists yet.
* The root key is on the same host as the publisher key; it is not an offline root.
* The root fingerprint has not been published by any unaffiliated party (`external_pinning: false`).
* The registry author (CAIN) would also register any "independent" replicator key; independence of that
  key cannot be established by CAIN alone.
* **No external security reviewer has examined v2.** The vulnerability is not independently resolved.

**Earlier prototype (`cain42-fail-closed-remediation`, 7927665bb).** Weaker than v2: unsigned trust root;
its "RFC 3161-style" check only tests that two fields exist in the trust root (no token is verified); a single
key flagged independent can be both publisher and "independent" signer; no prereg-before-run ordering;
no revocation scope or expiry.

## 2. KSR-92 reliability (Mission 3)

Preregistered (Sectigo genTime 19:02:13Z), 20 fresh seeds (5000–5019), drand salt (round 6719490 —
public at freeze time, so the salt was not secret). One change: wrong-candidate survival target 0.02 → 0.005.

| arm | false IDs / 1400 | rate | Wilson 95% |
|---|---:|---:|---|
| FULL_BASELINE (unchanged) | 13 | 0.93% | 0.54–1.58% |
| FULL_CALIBRATED | 9 | 0.64% | 0.34–1.22% |
| TASK_SPECIFIC_FIT | 18 | 1.29% | 0.81–2.02% |

McNemar calibrated vs baseline: 4 vs 0, exact p = 0.125. Cost +0.0047 (non-inferior at SESOI 0.02).

**Root cause.** False identifications are concentrated in one family, **LAT5** (baseline 11/200, calibrated
9/200); every other family is at or near zero. The stricter target removed the CUB5 errors but not LAT5, so
this is a family-specific identifiability problem, not a global threshold problem. The ≤1% gate is a point
estimate at n=1400 with low power: P(pass | true 1.43%) = 0.10, P(pass | true 1.0%) = 0.57. The historical
1.43% (20/1400) and the fresh baseline 0.93% are not significantly different (z = 1.23, p = 0.22).

**Gate D: PARTIAL.** The criterion is met on fresh data, but the unchanged baseline also meets it, the
improvement is not significant, every Wilson upper bound exceeds 1%, and the human/statistical/frozen/
compute-matched/random controls the mission asked for were not run in this test.

## 3. Second-order RSI (Mission 4) — SOC-1

SOC_RESULT_PLACEHOLDER

## 4. Canonical evidence

* KSR-81R stale verification report: **resolved by a superseding report**
  (`KSR81R_SUPERSEDING_VERIFICATION_REPORT.json`): bundle's own verifier, clean copy, 66 entries, Merkle
  `b1b436f1…`, **15/15**. The old 65-entry report is preserved. This is artifact integrity and statistical
  recomputation by the same team — not replication.
* Commit `a33ac0a48b12…` remains **MISSING/WITHDRAWN** (local, remote fetch and GitHub API all fail).

## 5. Cross-surface consistency (Mission 8)

`CROSS_SURFACE/check_surfaces.py` (live HTTPS, no credentials): 70 PASS, 3 FAIL, 1 NOT VERIFIED.
During the run the 15 squares were relabelled from `VERIFIED` to `ARTIFACT_VERIFIED` by another session's
pinner — the correct label. Residual: SQ07 is unsealed (`VERIFIED_UNSEALED`), SQ15 shows a stale count
(index 707 studies / 139 negative vs homepage 482 / 102), and `audit.cainstudio.online` does not resolve
(NOT VERIFIED). The squares are written by about ten per-minute pinners from other sessions; this session
did not edit them. No unqualified overclaim phrases were found on the three homepages or the Hugging Face
page by the pattern scan (a pattern scan is not a full read).

## 6. Failure memory (Mission 5)

`INVENTION_AND_FAILURE_MEMORY_ENGINE/claude_session/failure_memory.py`: signed, hash-chained entries;
provisional until a *different* identity verifies them against on-disk evidence hashes; self-verification
refused; evidence drift demotes an entry; only verified, non-superseded entries are returned as lessons;
every read is `grants_authority: false`. 7/7 tests pass. **Invention (new primitives outside the
representation) was not tested in this session.**
