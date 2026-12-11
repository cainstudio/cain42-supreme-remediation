#!/usr/bin/env python3
"""KSR-81R second-order RSI confirmatory experiment (fair compute, fresh seeds).

Primary question: does FULL_RECURSIVE_META beat the strongest fair control
(FROZEN_META with its library kept, compute-matched) by at least 0.05 on
final_all_solve_rate, on fresh externally derived seeds?

This is a NEW experiment. It does not reinterpret KSR-81R, KSR-83, KSR-92 or
KSR-143R. It reuses the frozen KSR-81R engine read-only.

Commands: freeze | run | analyse
"""
from __future__ import annotations

import hashlib, json, math, os, pathlib, random, statistics, subprocess, sys, time, urllib.request
from multiprocessing import Pool

REPO = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO))
OUT = pathlib.Path(__file__).resolve().parent; ART = OUT / "artifacts"; ART.mkdir(exist_ok=True)
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
N_SEEDS = 20
GENS = 10
SESOI = 0.05
ALPHA = 0.05
ARM_SPEC = {
    "FULL_RECURSIVE_META": ("FULL_RECURSIVE_META", 1, 10),
    "FROZEN_META": ("FROZEN_META", 1, 10),
    "FROZEN_META_3X": ("FROZEN_META", 3, 10),
    "FROZEN_META_4X": ("FROZEN_META", 4, 10),
    "HUMAN_DESIGNED_META_3X": ("HUMAN_DESIGNED_META", 3, 10),
    "SINGLE_GENERATION_10X": ("FULL_RECURSIVE_META", 10, 1),
    "RESET_META_3X": ("RESET_META", 3, 10),
    "RANDOM_META_CHANGE_3X": ("RANDOM_META_CHANGE", 3, 10),
    "NO_FAILURE_DIAGNOSIS_3X": ("NO_FAILURE_DIAGNOSIS", 3, 10),
    "NO_FAILURE_MEMORY_3X": ("NO_FAILURE_MEMORY", 3, 10),
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 16), b""): h.update(c)
    return h.hexdigest()


def engine_hashes():
    files = ["cain/ksr81r/engine.py", "cain/ksr81r/meta.py", "cain/ksr81r/diagnosis.py",
             "cain/ksr81r/micro_ir.py", "cain/ksr81r/domains.py"]
    return {f: sha(REPO / f) for f in files}


def drand():
    with urllib.request.urlopen("https://api.drand.sh/public/latest", timeout=20) as r:
        return json.loads(r.read())


def derive_seeds(randomness_hex, n):
    rnd = bytes.fromhex(randomness_hex)
    seeds = []
    i = 0
    while len(seeds) < n:
        d = hashlib.sha256(rnd + i.to_bytes(4, "big")).digest()
        s = int.from_bytes(d[:4], "big") % 90000 + 100000
        if s not in seeds:
            seeds.append(s)
        i += 1
    return seeds


def freeze():
    d = drand()
    seeds = derive_seeds(d["randomness"], N_SEEDS)
    prereg = {
        "schema": "cain42.ksr81r.second_order.preregistration.v1",
        "status_line": STATUS,
        "experiment_id": "KSR81R-SO-2026-12-11",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "question": ("Does the recursive meta-improver beat the strongest fair control, a frozen "
                     "improver that keeps its library and receives matched compute, by the "
                     "preregistered SESOI on fresh seeds?"),
        "prior_evidence": ["KSR-81R (P7/P8/P13 controls reset library)", "KSR-143R phase 2b (40 fresh seeds, +0.0433 at 1.001x compute, below SESOI)"],
        "primary": {"id": "SO-1", "contrast": "FULL_RECURSIVE_META - FROZEN_META_3X",
                    "metric": "final_all_solve_rate", "test": "paired t, one-sided",
                    "sesoi": SESOI, "alpha": ALPHA, "direction": "FULL > control"},
        "secondary": [
            {"id": "SO-2", "contrast": "FULL_RECURSIVE_META - FROZEN_META_4X", "test": "paired t, two-sided"},
            {"id": "SO-3", "contrast": "FULL_RECURSIVE_META - HUMAN_DESIGNED_META_3X", "test": "paired t, two-sided"},
            {"id": "SO-4", "contrast": "FULL_RECURSIVE_META - SINGLE_GENERATION_10X", "test": "paired t, two-sided"},
            {"id": "SO-5", "contrast": "FULL_RECURSIVE_META - RESET_META_3X", "test": "paired t, two-sided"},
            {"id": "SO-6", "contrast": "FULL_RECURSIVE_META - RANDOM_META_CHANGE_3X", "test": "paired t, two-sided"},
            {"id": "SO-7", "contrast": "FULL_RECURSIVE_META - NO_FAILURE_DIAGNOSIS_3X", "test": "paired t, two-sided"},
            {"id": "SO-8", "contrast": "FULL_RECURSIVE_META - NO_FAILURE_MEMORY_3X", "test": "paired t, two-sided"},
            {"id": "SO-9", "metric": "transfer_dynamic_rate", "contrast": "FULL - FROZEN_META_3X", "test": "paired t, two-sided"},
        ],
        "arms": {k: {"engine_arm": v[0], "budget_multiplier": v[1], "generations": v[2]} for k, v in ARM_SPEC.items()},
        "seeds": seeds,
        "seed_derivation": "SHA256(drand_randomness || counter)[:4] mod 90000 + 100000; first 20 unique",
        "drand": d,
        "n_seeds": N_SEEDS, "generations": GENS,
        "power": {"assumed_sd_diff": 0.07, "n": N_SEEDS, "mde80_approx": round((1.96 + 0.8416) * 0.07 / math.sqrt(N_SEEDS), 4)},
        "compute_rule": ("primary control must have mean total eval_ops within 0.90x-1.10x of FULL; "
                         "all controls receive at least the same per-task budget as FULL; actual ops are reported"),
        "stopping_rule": "exactly one run; no optional stopping; no arm added after results",
        "exclusion_rule": "none; every seed and arm is analysed",
        "null_rule": "if mean diff < SESOI or one-sided p >= alpha -> NO_SECOND_ORDER_GAIN",
        "multiplicity": "one primary; secondaries are exploratory and Holm-corrected as a separate family",
        "transfer_rule": "dynamic-domain rate reported as secondary, not a substitute for the primary",
        "engine_sha256": engine_hashes(),
        "salt": "drand:" + d["randomness"],
        "model_calls": 0, "api_budget_usd": 0,
    }
    (ART / "PREREGISTRATION.json").write_text(json.dumps(prereg, indent=1) + "\n")
    (ART / "prereg_sha256.txt").write_text(sha(ART / "PREREGISTRATION.json") + "\n")
    # verified RFC3161 timestamp BEFORE the run
    tsq = ART / "PREREGISTRATION.tsq"; tsr = ART / "PREREGISTRATION.tsr"
    os.system(f"openssl ts -query -data {ART/'PREREGISTRATION.json'} -sha256 -cert -out {tsq} >/dev/null 2>&1")
    ok = False
    for tsa in ("https://timestamp.sectigo.com", "https://timestamp.digicert.com"):
        if os.system(f"curl -sS --max-time 30 -H 'Content-Type: application/timestamp-query' --data-binary @{tsq} {tsa} -o {tsr} >/dev/null 2>&1") == 0 and tsr.exists() and tsr.stat().st_size > 100:
            if os.system(f"openssl ts -verify -data {ART/'PREREGISTRATION.json'} -in {tsr} -CAfile /etc/ssl/certs/ca-certificates.crt >/dev/null 2>&1") == 0:
                (ART / "TSA_URL.txt").write_text(tsa + "\n"); ok = True; break
    (ART / "TSA_VERIFIED.txt").write_text("yes\n" if ok else "no\n")
    print("frozen", sha(ART / "PREREGISTRATION.json"), "tsa_verified", ok)
    print("seeds", seeds)
    print("drand round", d["round"])


def _job(args):
    name, seed = args
    from cain.ksr81r import engine as E
    arm, mult, gens = ARM_SPEC[name]
    r = E.run_arm_for_seed(seed, arm, gens=gens, base_budget=E.BASE_EVAL_BUDGET * mult)
    return {"seed": seed, "arm_name": name, "engine_arm": arm, "multiplier": mult,
            "generations": gens, "summary": r["summary"], "wall_s": r["wall_s"]}


def run():
    pre = json.loads((ART / "PREREGISTRATION.json").read_text())
    if (ART / "TSA_VERIFIED.txt").read_text().strip() != "yes":
        raise SystemExit("pre-run timestamp not verified; refusing to run")
    for f, h in pre["engine_sha256"].items():
        if sha(REPO / f) != h:
            raise SystemExit(f"engine changed after freeze: {f}")
    jobs = [(name, s) for s in pre["seeds"] for name in ARM_SPEC]
    t = time.time()
    with Pool(6) as pool:
        rows = pool.map(_job, jobs, chunksize=1)
    (ART / "RAW_RESULTS.json").write_text(json.dumps(
        {"schema": "cain42.ksr81r.second_order.raw.v1", "wall_seconds": round(time.time() - t, 1),
         "seeds": pre["seeds"], "rows": rows}, indent=1) + "\n")
    print("done", round(time.time() - t, 1))


def paired(diffs):
    n = len(diffs); m = sum(diffs) / n
    sd = (sum((d - m) ** 2 for d in diffs) / (n - 1)) ** 0.5
    se = sd / math.sqrt(n)
    t = m / se if se else 0.0
    # two-sided p via incomplete beta
    def betacf(a, b, x):
        qab, qap, qam = a + b, a + 1.0, a - 1.0
        c, d = 1.0, 1.0 - qab * x / qap; d = 1 / (d if abs(d) > 1e-300 else 1e-300); h = d
        for mm in range(1, 300):
            m2 = 2 * mm
            aa = mm * (b - mm) * x / ((qam + m2) * (a + m2)); d = 1 + aa * d; d = 1 / (d if abs(d) > 1e-300 else 1e-300)
            c = 1 + aa / c if abs(c) > 1e-300 else 1e300; h *= d * c
            aa = -(a + mm) * (qab + mm) * x / ((a + m2) * (qap + m2)); d = 1 + aa * d; d = 1 / (d if abs(d) > 1e-300 else 1e-300)
            c = 1 + aa / c if abs(c) > 1e-300 else 1e300; de = d * c; h *= de
            if abs(de - 1) < 1e-14: break
        return h
    def betainc(a, b, x):
        if x <= 0: return 0.0
        if x >= 1: return 1.0
        bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
        return bt * betacf(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - bt * betacf(b, a, 1 - x) / b
    p2 = betainc((n - 1) / 2, 0.5, (n - 1) / (n - 1 + t * t)) if se else (0.0 if m else 1.0)
    tq = 2.093  # t_{0.975,19}
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "se": round(se, 6),
            "t": round(t, 4), "p_two_sided": round(p2, 8), "p_one_sided": round(p2 / 2 if m > 0 else 1 - p2 / 2, 8),
            "ci95": [round(m - tq * se, 6), round(m + tq * se, 6)]}


def analyse():
    pre = json.loads((ART / "PREREGISTRATION.json").read_text())
    raw = json.loads((ART / "RAW_RESULTS.json").read_text())
    L = {}
    for r in raw["rows"]:
        L.setdefault(r["arm_name"], {})[r["seed"]] = r
    seeds = pre["seeds"]
    def vec(arm, key="final_all_solve_rate"):
        return [L[arm][s]["summary"][key] for s in seeds]
    full = vec("FULL_RECURSIVE_META")
    out = {"schema": "cain42.ksr81r.second_order.results.v1", "status_line": STATUS,
           "experiment_id": pre["experiment_id"], "n_seeds": len(seeds), "primary": {},
           "secondary": [], "arms": {}, "compute": {}}
    for arm in ARM_SPEC:
        out["arms"][arm] = {"final_all_solve_rate": round(statistics.mean(vec(arm)), 6),
                            "transfer_dynamic_rate": round(statistics.mean(vec(arm, "transfer_dynamic_rate")), 6),
                            "eval_ops_total": round(statistics.mean([L[arm][s]["summary"]["eval_ops_total"] for s in seeds]), 1)}
    ctrl = "FROZEN_META_3X"
    d = [f - c for f, c in zip(full, vec(ctrl))]
    st = paired(d)
    ratio = out["arms"][ctrl]["eval_ops_total"] / out["arms"]["FULL_RECURSIVE_META"]["eval_ops_total"]
    compute_ok = 0.90 <= ratio <= 1.10
    passes = compute_ok and st["mean"] >= SESOI and st["p_one_sided"] < ALPHA
    out["primary"] = {"contrast": f"FULL_RECURSIVE_META - {ctrl}", **st, "sesoi": SESOI,
                      "compute_ratio_control_over_full": round(ratio, 4), "compute_matched": compute_ok,
                      "verdict": "SECOND_ORDER_GAIN" if passes else ("COMPUTE_MISMATCH" if not compute_ok else "NO_SECOND_ORDER_GAIN")}
    # secondary
    for sec in pre["secondary"]:
        arm = sec["contrast"].split(" - ")[1]
        key = sec.get("metric", "final_all_solve_rate")
        dd = [f - c for f, c in zip(vec("FULL_RECURSIVE_META", key), vec(arm, key))]
        st2 = paired(dd)
        st2.update(id=sec["id"], contrast=sec["contrast"], metric=key)
        out["secondary"].append(st2)
    # Holm over secondary p-values
    ps = [s["p_two_sided"] for s in out["secondary"]]
    order = sorted(range(len(ps)), key=lambda i: ps[i]); runp = 0
    for rank, i in enumerate(order):
        runp = max(runp, min(1, (len(ps) - rank) * ps[i])); out["secondary"][i]["p_holm"] = round(runp, 8)
    out["compute"] = {"rule": pre["compute_rule"], "ratio": round(ratio, 4), "matched": compute_ok}
    (ART / "RESULTS.json").write_text(json.dumps(out, indent=1) + "\n")
    (OUT / "REPORT.md").write_text(render(out, pre))
    print(json.dumps(out["primary"], indent=1))
    print("secondary:")
    for s in out["secondary"]:
        print(s["id"], s["contrast"], s["mean"], s["p_two_sided"], s.get("p_holm"))


def render(out, pre):
    p = out["primary"]
    rows = "\n".join(f"| {k} | {v['final_all_solve_rate']:.4f} | {v['transfer_dynamic_rate']:.4f} | {v['eval_ops_total']:.0f} |" for k, v in out["arms"].items())
    sec = "\n".join(f"| {s['id']} | {s['contrast']} | {s['mean']} | {s['ci95']} | {s['p_two_sided']} | {s.get('p_holm')} |" for s in out["secondary"])
    return f"""# KSR-81R Second-Order RSI — confirmatory experiment

**Status line:** `{STATUS}`

**Experiment:** `{pre['experiment_id']}`
**Seeds:** {pre['n_seeds']} fresh externally derived seeds; 10 generations.
**Preregistration:** `artifacts/PREREGISTRATION.json` (sha256 `{sha(ART/'PREREGISTRATION.json')[:16]}…`).
**Pre-run RFC3161 timestamp verified:** `{ (ART/'TSA_VERIFIED.txt').read_text().strip() }`.

## Primary result

**SO-1:** FULL_RECURSIVE_META − FROZEN_META_3X (library kept, compute-matched)

- mean difference: **{p['mean']}** (95% CI {p['ci95']})
- one-sided p: **{p['p_one_sided']}**, SESOI **{p['sesoi']}**
- compute ratio control/full: **{p['compute_ratio_control_over_full']}** (matched: {p['compute_matched']})
- **verdict: `{p['verdict']}`**

## Arms

| Arm | final_all_solve_rate | transfer_dynamic_rate | mean eval_ops |
|---|---:|---:|---:|
{rows}

## Secondary contrasts (exploratory; Holm within this family)

| ID | Contrast | mean | 95% CI | p | p_Holm |
|---|---|---:|---|---:|---:|
{sec}

## Interpretation rules

- A positive primary requires mean ≥ 0.05 **and** one-sided p < 0.05 **and** compute match 0.90–1.10.
- A failure is preserved as `NO_SECOND_ORDER_GAIN`; it is not reinterpreted.
- Secondary contrasts cannot rescue a failed primary.
- This is a same-team experiment. It is not independent replication.
"""


if __name__ == "__main__":
    {"freeze": freeze, "run": run, "analyse": analyse}[sys.argv[1]]()
