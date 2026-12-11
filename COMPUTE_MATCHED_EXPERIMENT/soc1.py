#!/usr/bin/env python3
"""SOC-1: powered confirmatory second-order test on the KSR-92 engine.

  python3 soc1.py freeze    # prereg JSON, engine hashes, RFC 3161 token, future drand round
  python3 soc1.py run       # waits for the committed drand round, then runs once
  python3 soc1.py analyse   # statistics, gates, report

The KSR-92 engine is imported read-only and hash-pinned. Nothing historical is
modified. The salt is the randomness of a drand round that is in the future when
the preregistration is timestamped by an external TSA, so the operator cannot
choose seeds after seeing the design is frozen.
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

REPO = Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
HERE = Path(__file__).resolve().parent
ART = HERE / "artifacts"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
EXP = "SOC1-SECOND-ORDER-2026-12-11"
N_SEEDS = 60
SEED_OFFSET = 9000  # disjoint from KSR-92 (0-19) and KSR92R (5000-5019)
GENS = 10
LAST, EARLY = [7, 8, 9], [0, 1, 2]
SESOI = 0.02
ARMS = ["FULL_RECURSIVE_DISCOVERY", "COMPUTE_MATCHED_NONRECURSIVE", "FROZEN_DISCOVERY", "RESET_DISCOVERY",
        "HUMAN_SHARED_MODEL", "RANDOM_SHARED_MODEL", "TASK_SPECIFIC_FIT", "NO_INVARIANCE_LEARNING",
        "NO_LATENT_MAPPING"]
PRIMARY = [("P1_vs_compute_matched", "COMPUTE_MATCHED_NONRECURSIVE"),
           ("P2_vs_frozen", "FROZEN_DISCOVERY"),
           ("P3_vs_reset_single_generation", "RESET_DISCOVERY")]
SECONDARY = [("S1_vs_human", "HUMAN_SHARED_MODEL"), ("S2_vs_random_shared", "RANDOM_SHARED_MODEL"),
             ("S3_vs_task_specific", "TASK_SPECIFIC_FIT"), ("S4_ablation_invariance", "NO_INVARIANCE_LEARNING"),
             ("S5_ablation_latent", "NO_LATENT_MAPPING")]
ENGINE = ["cain/ksr92/engine.py", "cain/ksr92/arms.py", "cain/ksr92/stats.py", "cain/ksr92/run.py",
          "cain/ksr82/core.py"]
DRAND_GENESIS, DRAND_PERIOD = 1595431050, 30  # League of Entropy default chain


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def tsa(data: Path, out: Path) -> str:
    q = out.with_suffix(".tsq")
    subprocess.run(["openssl", "ts", "-query", "-data", str(data), "-sha256", "-cert", "-out", str(q)],
                   check=True, capture_output=True)
    req = urllib.request.Request("https://timestamp.sectigo.com", data=q.read_bytes(),
                                 headers={"Content-Type": "application/timestamp-query"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out.write_bytes(r.read())
    txt = subprocess.run(["openssl", "ts", "-reply", "-in", str(out), "-text"], capture_output=True,
                         text=True).stdout
    line = [l for l in txt.splitlines() if l.startswith("Time stamp:")][0]
    t = datetime.strptime(line.split(": ", 1)[1].replace(" GMT", "").strip(), "%b %d %H:%M:%S %Y")
    return t.replace(tzinfo=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def freeze():
    ART.mkdir(parents=True, exist_ok=True)
    if (ART / "PREREGISTRATION.json").exists():
        raise SystemExit("already frozen")
    pre = {
        "schema": "cain42.soc1.preregistration.v1", "status_line": STATUS, "experiment_id": EXP,
        "frozen_at": now(),
        "question": ("Does the recursive discovery process (FULL_RECURSIVE_DISCOVERY) outperform the strongest "
                     "fair controls by at least the SESOI on held-out penalised cost?"),
        "prior_evidence": ("KSR-92 (20 seeds): vs compute-matched -0.0004, vs frozen +0.0091 (Holm p 0.71), vs "
                           "reset +0.0157. Expected outcome under the prior evidence: null."),
        "engine_sha256": {f: sha(REPO / f) for f in ENGINE},
        "runner_sha256": sha(Path(__file__)),
        "arms": ARMS, "seeds": f"{SEED_OFFSET}..{SEED_OFFSET + N_SEEDS - 1} ({N_SEEDS})", "generations": GENS,
        "metric": ("penalised held-out cost averaged over generations 7-9: norm_cost + 1.0 per false "
                   "identification; lower is better; paired by seed; diff = control - FULL"),
        "sesoi": SESOI, "alpha": 0.05, "multiplicity": "Holm over the 3 primary tests; Holm separately over secondary",
        "power": ("KSR-92 sd of paired diffs 0.016-0.021; at n=60 the MDE80 is about 0.007-0.008, below the "
                  "SESOI 0.02, so a null can be called INFORMATIVE_NULL rather than UNDERPOWERED"),
        "primary": [{"id": i, "control": c} for i, c in PRIMARY],
        "gate_F_rule": ("SECOND-ORDER CONFIRMED only if all three primary tests are CONFIRMED (Holm p<0.05 and "
                        "mean >= SESOI). Any other outcome is not a second-order claim."),
        "level_4": ("L4 = [FULL(early 0-2) - FULL(late 7-9)] - [COMPUTE_MATCHED(early) - COMPUTE_MATCHED(late)]; "
                    "reported with paired t; confirmatory only if >= SESOI and p<0.05"),
        "secondary": [{"id": i, "control": c} for i, c in SECONDARY],
        "single_generation_note": ("RESET_DISCOVERY learns from one generation's data only and does not inherit: "
                                   "it is this engine's SINGLE_GENERATION cell. It is not identical to the "
                                   "missing KSR-81R cell, which remains missing."),
        "compute_accounting": ("Each lineage's train/eval ledgers are recorded. COMPUTE_MATCHED uses the same "
                               "training tasks as FULL in one pooled step. FROZEN and RESET do not use equal "
                               "training compute; this is reported, not hidden."),
        "seed_commitment": None, "stopping_rule": "exactly one run; no optional stopping; no arm added after results",
        "exclusions": "none", "api_budget_usd": 0, "model_calls": 0,
    }
    p = ART / "PREREGISTRATION.json"
    p.write_text(json.dumps(pre, indent=1) + "\n")
    gt = tsa(p, ART / "PREREGISTRATION.tsr")
    t = datetime.strptime(gt, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
    rnd = math.ceil((t + 120 - DRAND_GENESIS) / DRAND_PERIOD) + 1
    (ART / "SEED_COMMITMENT.json").write_text(json.dumps({
        "rule": ("salt = 'drand:' + randomness of drand default-chain round R, where R is the first round whose "
                 "time is at least 120 s after the RFC 3161 genTime of PREREGISTRATION.json"),
        "prereg_genTime": gt, "drand_round": rnd,
        "drand_round_time": datetime.fromtimestamp(DRAND_GENESIS + (rnd - 1) * DRAND_PERIOD,
                                                   timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "note": "This file is written after the token; the rule itself is in this runner, whose hash is in the prereg."},
        indent=1) + "\n")
    print("frozen", gt, "round", rnd)


def _job(a):
    from cain.ksr92 import arms as A
    arm, salt, seed = a
    t = time.time()
    r = A.run_lineage(arm, salt, seed, GENS)
    r["cpu_seconds"] = round(time.time() - t, 3)
    return r


def run():
    pre = json.loads((ART / "PREREGISTRATION.json").read_text())
    for f, h in pre["engine_sha256"].items():
        if sha(REPO / f) != h:
            raise SystemExit(f"engine changed after freeze: {f}")
    sc = json.loads((ART / "SEED_COMMITMENT.json").read_text())
    rnd = sc["drand_round"]
    while True:
        try:
            with urllib.request.urlopen(f"https://api.drand.sh/public/{rnd}", timeout=20) as r:
                d = json.loads(r.read())
            break
        except Exception:
            time.sleep(15)
    (ART / "DRAND_ROUND.json").write_text(json.dumps(d, indent=1) + "\n")
    salt = "drand:" + d["randomness"]
    seeds = list(range(SEED_OFFSET, SEED_OFFSET + N_SEEDS))
    jobs = [(arm, salt, s) for s in seeds for arm in ARMS]
    started = now()
    t = time.time()
    with Pool(6) as pool:
        res = pool.map(_job, jobs, chunksize=1)
    (ART / "RAW_RESULTS.json").write_text(json.dumps(
        {"schema": "cain42.soc1.raw.v1", "salt": salt, "drand_round": rnd, "started_at": started,
         "finished_at": now(), "wall_seconds": round(time.time() - t, 1), "lineages": res}) + "\n")
    print("done", round(time.time() - t, 1))


def analyse():
    from cain.ksr92 import stats as S
    from cain.ksr92.run import seed_metric
    raw = json.loads((ART / "RAW_RESULTS.json").read_text())
    L = {}
    for lin in raw["lineages"]:
        L.setdefault(lin["arm"], {})[lin["seed"]] = lin
    seeds = sorted(L["FULL_RECURSIVE_DISCOVERY"])
    full = L["FULL_RECURSIVE_DISCOVERY"]

    def block(tests):
        out = []
        for tid, ctrl in tests:
            d = [seed_metric(L[ctrl][s], LAST) - seed_metric(full[s], LAST) for s in seeds]
            r = S.paired(d, SESOI); r.update(id=tid, control=ctrl,
                                             control_mean=round(sum(seed_metric(L[ctrl][s], LAST) for s in seeds) / len(seeds), 6),
                                             full_mean=round(sum(seed_metric(full[s], LAST) for s in seeds) / len(seeds), 6))
            out.append(r)
        adj = S.holm([r["p"] for r in out])
        for r, a in zip(out, adj):
            r["p_holm"] = round(a, 8); r["decision"] = S.classify(r, a)
        return out
    prim, sec = block(PRIMARY), block(SECONDARY)
    cm = L["COMPUTE_MATCHED_NONRECURSIVE"]
    l4d = [(seed_metric(full[s], EARLY) - seed_metric(full[s], LAST)) -
           (seed_metric(cm[s], EARLY) - seed_metric(cm[s], LAST)) for s in seeds]
    l4 = S.paired(l4d, SESOI); l4["decision"] = S.classify(l4, l4["p"])
    fid = {a: round(sum(r["false_id"] for s in L[a] for g in L[a][s]["gens"] if g["gen"] in LAST
                        for r in g["heldout"]) / sum(len(g["heldout"]) for s in L[a] for g in L[a][s]["gens"]
                                                     if g["gen"] in LAST), 6) for a in ARMS}
    led = {a: {k: sum(L[a][s]["cost_ledger"].get(k, 0) for s in seeds)
               for k in ("train_obs", "train_solves", "eval_obs", "eval_solves")} for a in ARMS}
    gate = "PASS" if all(r["decision"] == "CONFIRMED" for r in prim) else "FAIL"
    res = {"schema": "cain42.soc1.results.v1", "status_line": STATUS, "experiment_id": EXP,
           "n_seeds": len(seeds), "drand_round": raw["drand_round"], "wall_seconds": raw["wall_seconds"],
           "primary": prim, "secondary": sec, "level_4": l4, "false_id_rate_last3": fid,
           "compute_ledger_totals": led, "gate_F": gate,
           "verdict": ("SECOND_ORDER_CONFIRMED" if gate == "PASS" else "SECOND_ORDER_NOT_ESTABLISHED"),
           "interpretation_rule": "From the preregistration: only all-three-primary CONFIRMED is a second-order claim."}
    (ART / "RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    for r in prim + sec:
        print(r["id"], r["mean"], r["ci95"], r["p_holm"], r["decision"])
    print("L4", l4["mean"], l4["ci95"], l4["decision"], "gate_F", gate)


if __name__ == "__main__":
    {"freeze": freeze, "run": run, "analyse": analyse}[sys.argv[1]]()
