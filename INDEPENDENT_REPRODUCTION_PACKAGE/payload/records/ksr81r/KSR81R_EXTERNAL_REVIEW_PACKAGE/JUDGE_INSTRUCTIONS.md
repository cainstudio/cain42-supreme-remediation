# KSR-81R Blinded External Novelty Judging Protocol

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Current External Review Status:** `PENDING` (0 external reviews completed).

## Purpose
This package contains **16 anonymized candidate operators** (`CAND-01` .. `CAND-16`), mixing claimed autonomous Micro-IR inventions with blinded decoys from the frozen local vocabulary `V0`. The judge is NOT told which candidates are expected to pass.

## Independent Assessment Rubric (Score Each Candidate)
For each `CAND-XX` in `BLINDED_CANDIDATES.json`, independently assess:
1. **Outside Frozen Vocabulary (`V0`):** Is the candidate behaviorally expressible as any finite-depth composition of the 27 frozen local operators listed in `frozen_v0_manifest` across variable input sizes? (`YES_NOVEL` / `NO_EQUIVALENT` / `UNCERTAIN`)
2. **Standalone Executability:** Does the AST execute cleanly on fresh larger-size inputs using `verify_ksr81r_offline.py`? (`PASS` / `FAIL`)
3. **Meaningful Capability Contribution:** Does it compute a non-trivial algorithmic/relational/adaptive transformation (e.g., unbounded scan, fixpoint propagation, variable window, multi-stage composition) rather than renaming/wrapping? (`MEANINGFUL` / `TRIVIAL` / `WRAPPER`)
4. **Independent Reproduction:** Did you run `python3 -I verify_ksr81r_offline.py` on a clean copy? (`PASS` / `FAIL`)

## Attestation Submission
Fill out `ATTESTATION_TEMPLATE.json` and sign with your external GPG/SSH/Ed25519 key. Until an independent party returns a signed attestation, CAIN-42 keeps `12_independent_scientific_validation: PENDING` and `13_external_reproduction: PENDING`.
