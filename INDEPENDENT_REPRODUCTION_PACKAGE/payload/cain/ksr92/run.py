"""KSR-92 runner: freeze -> confirmatory run -> analysis.

  python3 -m cain.ksr92.run freeze      # writes preregistration, engine hashes, salt commitment
  python3 -m cain.ksr92.run confirm     # 20 seeds x 10 generations x 13 arms (multiprocessing)
  python3 -m cain.ksr92.run analyse     # identity study + statistics + verdicts + report
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path("/root/cain-studio-platform")
ART = ROOT / "artifacts/ksr92"
PKG = ROOT / "cain/ksr92"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
SEEDS = 20
GENS = 10
LAST = [7, 8, 9]
EARLY = [0, 1, 2]
SESOI = 0.02
ENGINE_FILES = ["engine.py", "arms.py", "identity.py", "stats.py", "run.py"]

COMPARISONS = [  # (id, control arm, families or None=all, meaning)
    ("H1_reuse_vs_no_sharing", "NO_SHARING", None, "inherited mechanism beats memorising each task"),
    ("H2_reuse_vs_task_specific", "TASK_SPECIFIC_FIT", None, "inherited mechanism beats strong per-task search"),
    ("H3_vs_human_shared_model", "HUMAN_SHARED_MODEL", None, "beats a human-designed shared mechanism"),
    ("H4_invariance", "NO_INVARIANCE_LEARNING", None, "carrier/arity-invariant profile is causal"),
    ("H5_latent_mapping", "NO_LATENT_MAPPING", None, "latent-argument probing decision is causal"),
    ("H6_symmetry", "NO_SYMMETRY_SEARCH", None, "variable-symmetric mechanism is causal"),
    ("H7a_shuffled_tasks", "SHUFFLED_TASKS", None, "real task structure is causal"),
    ("H7b_shuffled_arguments", "SHUFFLED_ARGUMENTS", None, "argument identity is causal"),
    ("H7c_random_shared", "RANDOM_SHARED_MODEL", None, "learned (not random) shared model is causal"),
    ("H8_second_order_vs_frozen", "FROZEN_DISCOVERY", None, "evolving process beats its frozen predecessor"),
    ("H9_vs_reset", "RESET_DISCOVERY", None, "inheritance across generations beats per-generation reset"),
    ("H10_compounding_vs_compute_matched", "COMPUTE_MATCHED_NONRECURSIVE", None,
     "recursion beats the same training data used once, non-recursively"),
    ("H12_cross_domain_vs_task_specific", "TASK_SPECIFIC_FIT", ["BOOL2", "LAT5"],
     "mechanism learned on Z5 transfers to Boolean GF(2) and the lattice generator"),
]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def freeze():
    ART.mkdir(parents=True, exist_ok=True)
    salt = os.urandom(16).hex()
    (ART / "private").mkdir(exist_ok=True)
    (ART / "private/SALT.txt").write_text(salt)
    prereg = {
        "schema": "cain42.ksr92.preregistration.v1", "status_line": STATUS,
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "question": "Can the discovery process find a reusable mechanism behind different operators, inherit it, "
                    "transfer it to excluded families and domains, and improve itself across generations?",
        "salt_commitment_sha256": hashlib.sha256(salt.encode()).hexdigest(),
        "seeds": SEEDS, "generations": GENS, "arms": __import__("cain.ksr92.arms", fromlist=["ARMS"]).ARMS,
        "train_family": "Q5L", "heldout_families": ["Q7L", "Q11P", "Q5ARG3", "Q5LAT4", "BOOL2", "CUB5", "LAT5"],
        "primary_metric": "per seed: mean over held-out tasks in generations 7-9 of (observations/table size) "
                          "+ 1.0 per false identification; lower is better",
        "sesoi": SESOI, "alpha": 0.05, "correction": "Holm over all paired comparisons below",
        "comparisons": [{"id": c[0], "control": c[1], "families": c[2], "meaning": c[3]} for c in COMPARISONS],
        "within_lineage": {"id": "H11_within_lineage_improvement", "test": "FULL gens 7-9 vs FULL gens 0-2, paired"},
        "reliability": {"id": "H13_reliability", "test": "FULL held-out false-identification rate <= 1% and <= TASK_SPECIFIC"},
        "identity": {"id": "H14_shared_operator_identity",
                     "test": "same-seed generation pairs share an orbit under G2 more often than independent "
                             "generator draws (z > 2.326); otherwise shared identity is not supported"},
        "decision_classes": ["CONFIRMED", "SIGNIFICANT_BELOW_SESOI", "INFORMATIVE_NULL", "UNDERPOWERED", "NEGATIVE", "IDENTICAL"],
        "exclusions": "none: every lineage of every arm and seed is analysed; no task is dropped",
        "pilot_disclosure": "Two unsealed pilots on salt 'pilot-alpha' (seed 0, 3-4 generations) were a design screen. "
                            "They led to (1) penalising false identifications in the primary metric, (2) replacing a "
                            "validation-length ratchet with an audited wrong-hypothesis survival model c/p, and (3) an "
                            "explicit calibration decision after the pilot showed the improver starves its own evidence. "
                            "In the pilot FULL did not beat HUMAN_SHARED_MODEL or TASK_SPECIFIC_FIT; no threshold was "
                            "set to make it do so.",
        "model_calls": 0, "api_budget_usd": 0,
        "engine_sha256": {f: sha(PKG / f) for f in ENGINE_FILES},
    }
    (ART / "KSR92_PREREGISTRATION.json").write_text(json.dumps(prereg, indent=1))
    (ART / "prereg_sha256.txt").write_text(sha(ART / "KSR92_PREREGISTRATION.json") + "\n")
    print("frozen", sha(ART / "KSR92_PREREGISTRATION.json"))


def _job(a):
    from cain.ksr92 import arms as A
    arm, salt, seed = a
    t = time.time()
    r = A.run_lineage(arm, salt, seed, GENS)
    r["cpu_seconds"] = round(time.time() - t, 3)
    return r


def confirm():
    from cain.ksr92 import arms as A
    pre = json.loads((ART / "KSR92_PREREGISTRATION.json").read_text())
    for f, h in pre["engine_sha256"].items():
        if sha(PKG / f) != h:
            raise SystemExit(f"engine changed after freeze: {f}")
    salt = (ART / "private/SALT.txt").read_text().strip()
    jobs = [(arm, salt, s) for s in range(SEEDS) for arm in A.ARMS]
    t = time.time()
    with Pool(7) as pool:
        res = pool.map(_job, jobs, chunksize=1)
    (ART / "KSR92_RAW_RESULTS.json").write_text(json.dumps(
        {"schema": "cain42.ksr92.raw.v1", "salt_revealed": salt, "wall_seconds": round(time.time() - t, 1),
         "lineages": res}))
    print("done", round(time.time() - t, 1))


def penalised(rows, fams=None):
    rs = [r for r in rows if fams is None or r["family"] in fams]
    return sum(r["norm_cost"] + (1.0 if r["false_id"] else 0.0) for r in rs) / len(rs)


def seed_metric(lin, gens, fams=None):
    rows = [r for g in lin["gens"] if g["gen"] in gens for r in g["heldout"]]
    return penalised(rows, fams)


def analyse():
    from cain.ksr92 import stats as S
    raw = json.loads((ART / "KSR92_RAW_RESULTS.json").read_text())
    L = {}
    for lin in raw["lineages"]:
        L.setdefault(lin["arm"], {})[lin["seed"]] = lin
    seeds = sorted(L["FULL_RECURSIVE_DISCOVERY"])
    full = L["FULL_RECURSIVE_DISCOVERY"]
    tests = []
    for cid, ctrl, fams, meaning in COMPARISONS:
        d = [seed_metric(L[ctrl][s], LAST, fams) - seed_metric(full[s], LAST, fams) for s in seeds]
        r = S.paired(d, SESOI)
        r.update(id=cid, control=ctrl, families=fams, meaning=meaning,
                 control_mean=round(sum(seed_metric(L[ctrl][s], LAST, fams) for s in seeds) / len(seeds), 6),
                 full_mean=round(sum(seed_metric(full[s], LAST, fams) for s in seeds) / len(seeds), 6))
        tests.append(r)
    d = [seed_metric(full[s], EARLY) - seed_metric(full[s], LAST) for s in seeds]
    r = S.paired(d, SESOI)
    r.update(id="H11_within_lineage_improvement", control="FULL gens 0-2", families=None,
             meaning="later generations of the same lineage discover more efficiently")
    tests.append(r)
    adj = S.holm([t["p"] for t in tests])
    for t, a in zip(tests, adj):
        t["p_holm"] = round(a, 8)
        t["decision"] = S.classify(t, a)
    # reliability
    def fid_rate(arm):
        rows = [r for s in seeds for g in L[arm][s]["gens"] for r in g["heldout"]]
        return sum(r["false_id"] for r in rows) / len(rows), len(rows)
    fr, nrows = fid_rate("FULL_RECURSIVE_DISCOVERY")
    tr, _ = fid_rate("TASK_SPECIFIC_FIT")
    rel = {"id": "H13_reliability", "full_false_id_rate": round(fr, 6), "task_specific_false_id_rate": round(tr, 6),
           "n_heldout_tasks_per_arm": nrows, "pass": fr <= 0.01 and fr <= tr}
    # per-arm, per-generation, per-family tables
    arms = list(L)
    curve = {a: [round(sum(penalised(L[a][s]["gens"][g]["heldout"]) for s in seeds) / len(seeds), 6) for g in range(GENS)] for a in arms}
    fam_tab = {}
    for a in arms:
        fam_tab[a] = {}
        for fam in ["Q7L", "Q11P", "Q5ARG3", "Q5LAT4", "BOOL2", "CUB5", "LAT5"]:
            rows = [r for s in seeds for g in L[a][s]["gens"] if g["gen"] in LAST for r in g["heldout"] if r["family"] == fam]
            fam_tab[a][fam] = {"penalised_cost": round(penalised(rows), 6),
                               "false_ids": sum(r["false_id"] for r in rows), "n": len(rows),
                               "table_fallbacks": sum(r["table"] for r in rows)}
    fid_by_arm = {a: fid_rate(a)[0] for a in arms}
    vc_traj = [[full[s]["gens"][g]["state"]["vc"] for g in range(GENS)] for s in seeds]
    cost = {a: {k: sum(L[a][s]["cost_ledger"][k] for s in seeds) for k in L[a][seeds[0]]["cost_ledger"]} for a in arms}
    for a in arms:
        cost[a]["cpu_seconds"] = round(sum(L[a][s]["cpu_seconds"] for s in seeds), 2)
        cost[a]["model_calls"] = 0
    stats = {"schema": "cain42.ksr92.statistics.v1", "status_line": STATUS, "sesoi": SESOI, "seeds": len(seeds),
             "tests": tests, "reliability": rel, "generation_curve_penalised_cost": curve,
             "family_table_last3": fam_tab, "false_id_rate_by_arm": fid_by_arm,
             "second_order_state_vc_by_seed": vc_traj, "cost_ledger": cost}
    (ART / "KSR92_STATISTICS.json").write_text(json.dumps(stats, indent=1))
    print(json.dumps([{k: t[k] for k in ("id", "mean", "ci95", "p_holm", "decision", "control_mean", "full_mean") if k in t} for t in tests], indent=0))
    print(json.dumps(rel))
    print(json.dumps(curve, indent=0))


if __name__ == "__main__":
    {"freeze": freeze, "confirm": confirm, "analyse": analyse}[sys.argv[1]]()
