"""KSR-92: thirteen executable arms. Each arm is its own policy function over the same task draws."""
from __future__ import annotations

import random

import numpy as np

from . import engine as E

INITIAL = {"profile": (1, 1), "probe": False, "v": 4}
N_TRAIN = 6


def train_tasks(salt, seed, gen):
    return [E.make_task(E.TRAIN_FAMILY, f"{salt}:train:{seed}:{gen}", i) for i in range(N_TRAIN)]


def heldout_tasks(salt, seed, gen):
    return [E.make_task(fam, f"{salt}:held:{seed}:{gen}", i) for i, fam in enumerate(E.HELDOUT_FAMILIES)]


def _task_rng(salt, seed, gen, k, tag):
    return E.rng_for("ksr92-query", salt, seed, gen, k, tag)


# ------------------------------------------------------------------ learning rules


def calib_halfwidth(state):
    n, h = state.get("q_n", 0), state.get("q_hit", 0)
    if n == 0:
        return 1.0
    q = (h + 1) / (n + 2)
    return 1.96 * (q * (1 - q) / (n + 2)) ** 0.5


def calibrate(state, tasks, salt, seed, gen, led):
    """Process decision: if the wrong-hypothesis survival estimate is still uncertain, spend train-only
    shadow runs under a deliberately weak prior to observe wrong hypotheses being validated."""
    if calib_halfwidth(state) <= 0.05:
        return []
    weak = dict(state, profile=(1, 1), probe=False, vc=None, v=4)
    return [E.identify(t, weak, _task_rng(salt, seed, gen, k, "calib"), led, audit=True) for k, t in enumerate(tasks)]


def learn_full(state, records, shadow, calib=()):
    """Recursive update of mechanism + discovery process from validated train fits (train truth is known)."""
    s = dict(state)
    fits = [r for r in records if not r["table"] and r["correct"]]
    if fits:
        dt = max(r["dtot"] for r in fits)
        dv = max((max(e) for r in fits for e in r["coef_support"]), default=1)
        s["profile"] = (dt, max(dv, 1))
    # second-order: learn how often a WRONG hypothesis survives one validation check (audited on train,
    # where full truth is known), model it as c/p, and set validation length per carrier from it.
    allr = list(records) + list(calib)
    n = s.get("q_n", 0) + sum((r.get("wrong") or [0, 0])[0] for r in allr)
    h = s.get("q_hit", 0) + sum((r.get("wrong") or [0, 0])[1] for r in allr)
    s["q_n"], s["q_hit"] = n, h
    if n > 0:
        s["vc"] = ((h + 1) / (n + 2)) * 5  # train carrier p = 5
    # second-order: latent-argument probing kept only if it measurably reduced train cost
    if shadow is not None:
        on, off = shadow
        s["probe"] = on < off
    return s


def learn_pervar(state, records, shadow, calib=()):
    s = learn_full(state, records, shadow, calib)
    pv = dict(state.get("pervar") or {})
    for r in records:
        if r["table"] or not r["correct"]:
            continue
        for e in r["coef_support"]:
            for pos, ex in zip(r["relevant"], e):
                pv[pos] = max(pv.get(pos, 0), ex)
    s["pervar"] = pv
    return s


def learn_support(state, records, shadow, tasks, calib=()):
    s = learn_full(state, records, shadow, calib)
    sup = {k: set(v) for k, v in (state.get("support") or {}).items()}
    for r, t in zip(records, tasks):
        if r["table"] or not r["correct"]:
            continue
        key = (t["p"], t["K"])
        S = sup.setdefault(key, set())
        for e in r["coef_support"]:
            full = [0] * t["K"]
            for pos, ex in zip(r["relevant"], e):
                full[pos] = ex
            S.add(tuple(full))
    s["support"] = {k: sorted(v) for k, v in sup.items()}
    s["profile"] = (99, 99)
    return s


def scramble_values(t, r):
    f = t["f"].copy()
    r.shuffle(f)
    return dict(t, f=f)


def scramble_arguments(t, r):
    p, K = t["p"], t["K"]
    X = E.points(p, K)
    g = np.empty_like(t["f"])
    for i, x in enumerate(X):
        perm = list(range(K))
        r.shuffle(perm)
        j = int(np.ravel_multi_index(tuple(x[perm]), (p,) * K))
        g[i] = t["f"][j]
    return dict(t, f=g)


# ------------------------------------------------------------------ lineage driver


def run_train(state, tasks, salt, seed, gen, tag, led):
    recs = []
    for k, t in enumerate(tasks):
        recs.append(E.identify(t, state, _task_rng(salt, seed, gen, k, "train" + tag), led, audit=True))
    return recs


def shadow_probe(state, tasks, salt, seed, gen, led):
    on = sum(E.identify(t, dict(state, probe=True), _task_rng(salt, seed, gen, k, "shadowon"), led)["cost"] / len(t["f"]) for k, t in enumerate(tasks))
    off = sum(E.identify(t, dict(state, probe=False), _task_rng(salt, seed, gen, k, "shadowoff"), led)["cost"] / len(t["f"]) for k, t in enumerate(tasks))
    return on, off


ARMS = ["NO_SHARING", "TASK_SPECIFIC_FIT", "HUMAN_SHARED_MODEL", "RANDOM_SHARED_MODEL", "SHUFFLED_TASKS",
        "SHUFFLED_ARGUMENTS", "NO_LATENT_MAPPING", "NO_SYMMETRY_SEARCH", "NO_INVARIANCE_LEARNING",
        "FROZEN_DISCOVERY", "RESET_DISCOVERY", "COMPUTE_MATCHED_NONRECURSIVE", "FULL_RECURSIVE_DISCOVERY"]


def run_lineage(arm, salt, seed, gens):
    led_train, led_eval = E.Ledger(), E.Ledger()
    state = dict(INITIAL)
    rand = random.Random(f"ksr92-random-arm:{salt}:{seed}")
    out = []
    pooled_state = None
    if arm == "COMPUTE_MATCHED_NONRECURSIVE":
        # one non-recursive learning step on the pooled train data of all generations (same train budget)
        pool = [t for g in range(gens) for t in train_tasks(salt, seed, g)]
        recs = run_train(dict(INITIAL), pool, salt, seed, -1, "pool", led_train)
        sh = shadow_probe(dict(INITIAL), pool, salt, seed, -1, led_train)
        pooled_state = learn_full(dict(INITIAL), recs, sh, calibrate(dict(INITIAL), pool, salt, seed, -1, led_train))
    for g in range(gens):
        tr = train_tasks(salt, seed, g)
        # ---- choose the state used for this generation's held-out evaluation
        if arm == "NO_SHARING":
            st = {"profile": None, "mode": "table"}
        elif arm == "TASK_SPECIFIC_FIT":
            st = dict(INITIAL)
        elif arm == "HUMAN_SHARED_MODEL":
            st = {"profile": (2, 2), "probe": True, "v": 4}
        elif arm == "RANDOM_SHARED_MODEL":
            d = rand.randint(1, 4)
            st = {"profile": (d, d), "probe": rand.random() < 0.5, "v": 4}
        elif arm == "COMPUTE_MATCHED_NONRECURSIVE":
            st = pooled_state
        elif arm == "RESET_DISCOVERY":
            base = dict(INITIAL)
            recs = run_train(base, tr, salt, seed, g, "", led_train)
            st = learn_full(base, recs, shadow_probe(base, tr, salt, seed, g, led_train),
                            calibrate(base, tr, salt, seed, g, led_train))
        elif arm == "FROZEN_DISCOVERY" and g > 0:
            st = state  # learned once at generation 0, then frozen
        else:
            # recursive learners: learn from this generation's train tasks, then evaluate
            if arm == "SHUFFLED_TASKS":
                lt = [scramble_values(t, random.Random(f"{salt}:{seed}:{g}:{k}")) for k, t in enumerate(tr)]
            elif arm == "SHUFFLED_ARGUMENTS":
                lt = [scramble_arguments(t, random.Random(f"{salt}:{seed}:{g}:{k}")) for k, t in enumerate(tr)]
            else:
                lt = tr
            recs = run_train(state, lt, salt, seed, g, "", led_train)
            sh = None if arm == "NO_LATENT_MAPPING" else shadow_probe(state, lt, salt, seed, g, led_train)
            cal = calibrate(state, lt, salt, seed, g, led_train)
            if arm == "NO_SYMMETRY_SEARCH":
                state = learn_pervar(state, recs, sh, cal)
            elif arm == "NO_INVARIANCE_LEARNING":
                state = learn_support(state, recs, sh, lt, cal)
            else:
                state = learn_full(state, recs, sh, cal)
            if arm == "NO_LATENT_MAPPING":
                state["probe"] = False
            st = state
        # ---- held-out evaluation with the state frozen for this generation
        ho = heldout_tasks(salt, seed, g)
        rows = []
        for k, t in enumerate(ho):
            r = E.identify(t, st, _task_rng(salt, seed, g, k, "held"), led_eval)
            rows.append({"family": t["family"], "N": int(len(t["f"])), "cost": int(r["cost"]),
                         "norm_cost": round(r["cost"] / len(t["f"]), 6), "correct": bool(r["correct"]),
                         "false_id": bool(r["false_id"]), "table": bool(r["table"]),
                         "v_used": r.get("v")})
        out.append({"gen": g, "state": {"profile": list(st["profile"]) if st.get("profile") else None,
                                        "probe": st.get("probe"), "v": st.get("v"),
                                        "vc": st.get("vc"), "q_n": st.get("q_n"), "q_hit": st.get("q_hit"),
                                        "pervar": st.get("pervar"),
                                        "support_keys": [list(k) for k in (st.get("support") or {})]},
                    "heldout": rows})
    return {"arm": arm, "seed": seed, "gens": out,
            "cost_ledger": {"train_obs": led_train.obs, "train_solves": led_train.solves,
                            "train_candidates": led_train.candidates, "eval_obs": led_eval.obs,
                            "eval_solves": led_eval.solves, "eval_candidates": led_eval.candidates}}
