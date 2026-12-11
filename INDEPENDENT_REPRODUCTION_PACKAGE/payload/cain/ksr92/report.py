"""Build KSR-92 report, verdicts, registries and the evidence bundle (after confirm + analyse)."""
import hashlib
import json
import shutil
import time
from pathlib import Path

ROOT = Path("/root/cain-studio-platform")
ART = ROOT / "artifacts/ksr92"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
SLUG = "ksr92-shared-mechanism-discovery-2026-12-07"
BUNDLE = ROOT / "clawx-site/evidence" / SLUG


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def merkle(hs):
    lv = list(hs)
    while len(lv) > 1:
        if len(lv) % 2:
            lv.append(lv[-1])
        lv = [hashlib.sha256((lv[i] + lv[i + 1]).encode()).hexdigest() for i in range(0, len(lv), 2)]
    return lv[0]


def V(verdict, basis):
    return {"verdict": verdict, "basis": basis}


def main():
    st = json.loads((ART / "KSR92_STATISTICS.json").read_text())
    ident = json.loads((ART / "KSR92_IDENTITY.json").read_text())
    p0 = json.loads((ART / "KSR92_PHASE0.json").read_text())
    T = {t["id"]: t for t in st["tests"]}
    dec = lambda i: T[i]["decision"]
    pos = lambda i: dec(i) == "CONFIRMED"
    g2 = ident["orbit_analysis"]["groups"]["G2_separate_affine_swap_output"]
    g3 = ident["orbit_analysis"]["groups"]["G3_AGL2_output"]

    def pf(ok, partial=False):
        return "PASS" if ok else ("PARTIAL" if partial else "FAIL")

    verdicts = {
        "01_two_argument_structural_recovery": V("PARTIAL", "KSR-91 Part A re-run: 4/8 tasks decompose as h(U,V), byte-identical to the published record."),
        "02_latent_argument_map_discovery": V(pf(pos("H5_latent_mapping")), f"H5 (FULL vs NO_LATENT_MAPPING): {dec('H5_latent_mapping')}."),
        "03_shared_operator_identity": V("FAIL" if g2["chain_z_vs_chance"] <= 2.326 else "PASS",
            f"Same-lineage generation pairs share a G2 orbit at {g2['chain_same_orbit_rate']} vs chance {g2['chance_pair_same_orbit']} (z={g2['chain_z_vs_chance']}); "
            f"under AGL(2,5)+output {g3['chain_same_orbit_rate']} vs {g3['chance_pair_same_orbit']}. The generator draws each generation independently."),
        "04_transformation_invariant_equivalence": V("PARTIAL",
            "Orbits computed exactly under 4 explicit groups (15625 / 782 / 14 / 6 orbits). The relation is exhibited and resolves KSR-91: "
            "two of its four 'distinct' operators are one hidden operator in two coordinate systems. It does not create identity between different draws."),
        "05_identifiability_from_bounded_evidence": V(pf(pos("H1_reuse_vs_no_sharing")),
            f"FULL needs {T['H1_reuse_vs_no_sharing']['full_mean']} of a table (penalised) vs 1.0 for memorisation; H1 {dec('H1_reuse_vs_no_sharing')}."),
        "06_reusable_mechanism_discovery": V(pf(pos("H1_reuse_vs_no_sharing") and pos("H2_reuse_vs_task_specific"), pos("H1_reuse_vs_no_sharing")),
            f"H1 {dec('H1_reuse_vs_no_sharing')}; H2 (vs strong per-task search) {dec('H2_reuse_vs_task_specific')}."),
        "07_cross_task_transfer": V(pf(pos("H2_reuse_vs_task_specific"), pos("H4_invariance")),
            f"held-out families never trained on; H2 {dec('H2_reuse_vs_task_specific')}; invariance ablation H4 {dec('H4_invariance')}."),
        "08_cross_domain_transfer": V(pf(pos("H12_cross_domain_vs_task_specific")), f"H12 (Boolean GF(2) + lattice generator) {dec('H12_cross_domain_vs_task_specific')}."),
        "09_causal_mechanism_inheritance": V(pf(all(pos(i) for i in ["H7a_shuffled_tasks", "H7b_shuffled_arguments", "H7c_random_shared", "H9_vs_reset"])),
            "; ".join(f"{i} {dec(i)}" for i in ["H7a_shuffled_tasks", "H7b_shuffled_arguments", "H7c_random_shared", "H9_vs_reset"])),
        "10_discovery_efficiency_improvement": V(pf(pos("H3_vs_human_shared_model")), f"H3 (vs human-designed shared model) {dec('H3_vs_human_shared_model')}."),
        "11_second_order_recursive_improvement": V(pf(pos("H8_second_order_vs_frozen")), f"H8 (vs frozen predecessor) {dec('H8_second_order_vs_frozen')}."),
        "12_multigenerational_compounding": V(pf(pos("H10_compounding_vs_compute_matched") and pos("H11_within_lineage_improvement")),
            f"H10 (vs compute-matched non-recursive) {dec('H10_compounding_vs_compute_matched')}; H11 (within lineage) {dec('H11_within_lineage_improvement')}."),
        "13_independent_novelty_validation": V("NOT_OBTAINED", "No blinded external novelty review has been performed."),
        "14_independent_reproduction": V("NOT_OBTAINED", "No independent party has reproduced this result."),
    }
    hyp = {
        "schema": "cain42.ksr92.hypothesis_registry.v1",
        "competing_explanations_of_ksr91_four_operators": [
            {"id": "HA_one_shared_operator_up_to_gauge", "claim": "the four operators are one operator seen through coordinate changes",
             "prediction": "same-lineage operators share an orbit far above chance under some justified group",
             "falsifier": "same-orbit rate at or below chance under every group", "outcome": "FALSIFIED"},
            {"id": "HB_few_mechanism_families", "claim": "operators fall into a few reusable families (orbits)",
             "prediction": "orbit frequencies concentrate beyond the generator's own distribution",
             "falsifier": "orbit frequencies match independent draws", "outcome": "FALSIFIED as a lineage property; the orbits exist but are populated at chance"},
            {"id": "HC_independent_draws_from_shared_class", "claim": "operators are independent draws; what is shared is the CLASS (low-degree polynomial structure)",
             "prediction": "no operator identity; but a learned class prior reduces discovery cost on unseen families",
             "falsifier": "class prior gives no advantage over per-task search", "outcome": "IDENTITY PART SUPPORTED (generator code + orbit test); REUSE PART see H1-H3"},
            {"id": "HD_task_specific_encodings", "claim": "differences are artefacts of task-specific argument encodings",
             "prediction": "recovered operators equal hidden operators up to argument maps",
             "falsifier": "recovered operators match no hidden operator", "outcome": "PARTLY SUPPORTED: 2 of 4 are the same hidden operator in different coordinates"},
        ],
        "preregistered_tests": st["tests"], "reliability": st["reliability"],
    }
    lib = {"schema": "cain42.ksr92.mechanism_library.v1",
           "entries": [{
               "id": "MECH-KSR92-01-low-degree-class", "version": 1,
               "specification": "hidden operator f: F_p^K -> F_p is a polynomial with total degree <= 2 and per-variable degree <= 2 in the coordinates",
               "contract": "input: query oracle over F_p^K; output: full function or declared table fallback",
               "invariances": "carrier p and arity K (profile is stated in degrees, not in a fixed exponent support); variable symmetric",
               "counterexamples": ["CUB5 (cubic): rejected by validation, class expanded", "LAT5 (lattice generator): low-degree assumption produces false identifications when validation is short"],
               "safe_to_reuse_when": "the target family is low-degree over a prime field; validation length set from the learned survival model",
               "provenance": "learned from Q5L train tasks only; admitted after every train fit was checked against full train truth"},
               {"id": "MECH-KSR92-02-validation-survival-model", "version": 1,
                "specification": "P(wrong hypothesis passes one check) = min(0.95, c/p); v = ceil(ln(0.02)/ln(c/p))",
                "contract": "learned c from audited wrong-hypothesis checks on train; the c/p FORM is operator-declared, c is learned",
                "counterexamples": ["early generations: few audited checks, conservative c"],
                "provenance": "second-order component; trajectory of c per seed in KSR92_STATISTICS.json"}]}
    fails = {"schema": "cain42.ksr92.failure_registry.v1", "items": [
        {"id": "F1", "what": "No shared operator identity across generations (generator draws independently).", "where": "KSR92_IDENTITY.json"},
        {"id": "F2", "what": "Pilot: validation-length ratchet bought cost with false identifications; replaced before freeze.", "where": "KSR92_PREREGISTRATION.json pilot_disclosure"},
        {"id": "F3", "what": "Pilot: the improver starved its own calibration once its prior was right (no wrong hypotheses left to observe).", "where": "pilot_disclosure"},
        {"id": "F4", "what": "NO_SYMMETRY_SEARCH is vacuous in this design: total-degree bound dominates per-variable bounds.", "where": "H6 decision"},
        {"id": "F5", "what": "KSR-91 Part B (joint search) source is not in scripts/evolution_ksr91_structure.py; only its JSON output exists.", "where": "KSR92_PHASE0.json"},
        {"id": "F6", "what": "KSR-89 publishes two incompatible headlines: INTERNAL_BREAKTHROUGH (10/10 Holm) and a gauge identity of 0/3; FULL held_late (0.434) < held_early (0.657).", "where": "KSR92_PHASE0.json"},
    ] + [{"id": f"T-{t['id']}", "what": f"{t['id']}: {t['decision']}", "where": "KSR92_STATISTICS.json"} for t in st["tests"] if t["decision"] != "CONFIRMED"]}
    rep = {"schema": "cain42.ksr92.final_report.v1", "experiment_id": "KSR-92", "status_line": STATUS,
           "organization": "FIRME AI CORPORATION", "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "prereg_sha256": sha(ART / "KSR92_PREREGISTRATION.json"), "model_calls": 0, "api_spend_usd": 0,
           "verdicts": verdicts, "tests": {t["id"]: {k: t[k] for k in ("mean", "ci95", "p_holm", "decision", "full_mean", "control_mean") if k in t} for t in st["tests"]},
           "reliability": st["reliability"], "generation_curve": st["generation_curve_penalised_cost"], "phase0": p0["summary"],
           "external_review": "NOT_OBTAINED", "independent_reproduction": "NOT_OBTAINED"}
    for name, obj in [("KSR92_FINAL_REPORT.json", rep), ("KSR92_HYPOTHESIS_REGISTRY.json", hyp),
                      ("KSR92_MECHANISM_LIBRARY.json", lib), ("KSR92_FAILURE_REGISTRY.json", fails),
                      ("KSR92_COST_LEDGER.json", {"schema": "cain42.ksr92.cost_ledger.v1", "model_calls": 0, "api_spend_usd": 0,
                                                  "human_interventions": "design + two pilot revisions (disclosed)", "by_arm": st["cost_ledger"]})]:
        (ART / name).write_text(json.dumps(obj, indent=1))
    md = [f"# KSR-92 — Shared mechanism discovery\n\n**{STATUS}**\n",
          "Zero model calls · $0 API · preregistered (`" + rep["prereg_sha256"][:16] + "…`) · 20 seeds × 10 generations × 13 arms.\n",
          "## Phase 0–1: the four-operator problem\n",
          "The KSR-82 generator draws each generation's Z5 operator from an independent random stream. KSR-91's four "
          "\"distinct\" operators are recoveries of those hidden operators: two of the four are **the same hidden operator in "
          "two coordinate systems**; the other two are different draws.\n",
          "| symmetry group | orbits in class | same-lineage pair rate | chance | z |\n|---|---:|---:|---:|---:|"]
    for g, r in ident["orbit_analysis"]["groups"].items():
        md.append(f"| {g} | {r['n_orbits_in_class']} | {r['chain_same_orbit_rate']} | {r['chance_pair_same_orbit']} | {r['chain_z_vs_chance']} |")
    md += ["\nNo shared operator exists across tasks. What is shared is the **class**: low-degree polynomial structure. "
           "Under the largest group, 'identity' is common between unrelated random draws, so it is not evidence.\n",
           "## Phase 2–9: does a learned class mechanism make discovery better?\n",
           "Primary metric: held-out cost as a fraction of the full table (+1 per false identification), generations 7–9. Lower is better. "
           "Positive mean = FULL better.\n",
           "| test | control | FULL | control mean | diff | 95% CI | Holm p | decision |\n|---|---|---:|---:|---:|---|---:|---|"]
    for t in st["tests"]:
        md.append(f"| {t['id']} | {t['control']} | {t.get('full_mean', '')} | {t.get('control_mean', '')} | {t['mean']} | {t['ci95']} | {t['p_holm']} | **{t['decision']}** |")
    md += [f"\nReliability: FULL false-identification rate {st['reliability']['full_false_id_rate']} vs task-specific {st['reliability']['task_specific_false_id_rate']} → {'PASS' if st['reliability']['pass'] else 'FAIL'}.\n",
           "## Fourteen verdicts\n", "| # | verdict | basis |\n|---|---|---|"]
    for k, v in verdicts.items():
        md.append(f"| {k} | **{v['verdict']}** | {v['basis']} |")
    md += ["\n## Limits\n",
           "Constructed finite-field task families; the c/p form of the validation model and the degree-profile representation are operator-declared, "
           "the system learns their parameters. Two families (BOOL2, LAT5) are the cross-domain test. One host. No external reviewer, no independent "
           "reproduction. Self-generated evidence key (integrity, not identity). Not general RSI, not AGI.\n"]
    (ART / "KSR92_FINAL_REPORT.md").write_text("\n".join(md))
    # bundle
    if BUNDLE.exists():
        shutil.rmtree(BUNDLE)
    BUNDLE.mkdir(parents=True)
    files = ["KSR92_PREREGISTRATION.json", "prereg_sha256.txt", "KSR92_RAW_RESULTS.json", "KSR92_STATISTICS.json",
             "KSR92_IDENTITY.json", "KSR92_PHASE0.json", "KSR92_FINAL_REPORT.json", "KSR92_FINAL_REPORT.md",
             "KSR92_HYPOTHESIS_REGISTRY.json", "KSR92_MECHANISM_LIBRARY.json", "KSR92_FAILURE_REGISTRY.json", "KSR92_COST_LEDGER.json"]
    if (ART / "KSR92_TAMPER_RESULTS.json").exists():
        files.append("KSR92_TAMPER_RESULTS.json")
    for f in files:
        shutil.copy(ART / f, BUNDLE / f)
    shutil.copy(ROOT / "cain/ksr92/verify_ksr92_offline.py", BUNDLE / "verify_ksr92_offline.py")
    (BUNDLE / "REPRODUCE.md").write_text(
        "# Reproduce KSR-92 offline\n\n```\npython3 -I verify_ksr92_offline.py .\n```\n\nStdlib only; imports no CAIN code. It recomputes the salt "
        "commitment, every per-seed metric, every paired t-test with Holm correction and decision class, the reliability check, the operator "
        "orbits under all four symmetry groups from scratch, and the verdicts, then checks the manifest and Merkle root.\n\n"
        "Engine source is withheld (CAIN-42 IP rule); its SHA-256 hashes are in KSR92_PREREGISTRATION.json.\n")
    names = sorted(str(p.relative_to(BUNDLE)) for p in BUNDLE.rglob("*") if p.is_file())
    lines = [f"{sha(BUNDLE / n)}  {n}" for n in names]
    (BUNDLE / "MANIFEST.sha256").write_text("\n".join(lines) + "\n")
    (BUNDLE / "MERKLE_ROOT.txt").write_text(merkle([l.split("  ")[0] for l in lines]) + "\n")
    print(json.dumps({k: v["verdict"] for k, v in verdicts.items()}, indent=1))


if __name__ == "__main__":
    main()
