"""KSR-92 Phase 0-1: operator identity under explicit symmetry groups.

The KSR-82/88-91 generator draws each generation's hidden Z5 operator as
    h(a,b) = c0 + c1 a + c2 b + c3 ab + c4 a^2 + c5 b^2   (mod 5)
from an independent RNG stream per (salt, domain, generation) (cain/ksr82/core.py:hidden_op).

Question: are the four KSR-91 operators one mechanism seen through different coordinates?
We test identity under four explicitly defined groups acting on 5x5 tables, and compare the
observed same-orbit rate with the rate expected if operators were independent draws from the
generator (chance). A group so large that independent draws usually coincide makes "identity"
uninformative; identity is evidence only when it exceeds chance.
"""
from __future__ import annotations

import itertools
import random
from collections import Counter

import numpy as np

P = 5
A = np.arange(P)[:, None] * np.ones((1, P), np.int64)
B = np.ones((P, 1), np.int64) * np.arange(P)[None, :]


def table(c):
    return tuple(int(v) for v in ((c[0] + c[1] * A + c[2] * B + c[3] * A * B + c[4] * A * A + c[5] * B * B) % P).ravel())


ALL_COEFFS = list(itertools.product(range(P), repeat=6))
TABLES = {}
for _c in ALL_COEFFS:
    TABLES.setdefault(table(_c), _c)   # table -> canonical coefficient vector (bijective for deg<=2 over F5)


def _in_map(f):
    """f: (a,b)->(a',b'); returns permutation of 25 cells: new[a,b] = old[f(a,b)]."""
    return [f(a, b)[0] * P + f(a, b)[1] for a in range(P) for b in range(P)]


IN_GENS = {
    "scale_a": _in_map(lambda a, b: ((2 * a) % P, b)),
    "shift_a": _in_map(lambda a, b: ((a + 1) % P, b)),
    "scale_b": _in_map(lambda a, b: (a, (2 * b) % P)),
    "shift_b": _in_map(lambda a, b: (a, (b + 1) % P)),
    "swap": _in_map(lambda a, b: (b, a)),
    "shear": _in_map(lambda a, b: ((a + b) % P, b)),
}
OUT_GENS = {"out_scale": lambda y: (2 * y) % P, "out_shift": lambda y: (y + 1) % P}

GROUPS = {
    "G0_identity": ([], []),
    "G1_output_affine": ([], ["out_scale", "out_shift"]),
    "G2_separate_affine_swap_output": (["scale_a", "shift_a", "scale_b", "shift_b", "swap"], ["out_scale", "out_shift"]),
    "G3_AGL2_output": (["scale_a", "shift_a", "scale_b", "shift_b", "swap", "shear"], ["out_scale", "out_shift"]),
}


def orbit_labels(group):
    ins, outs = GROUPS[group]
    keys = list(TABLES)
    idx = {t: i for i, t in enumerate(keys)}
    parent = list(range(len(keys)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for t in keys:
        for g in ins:
            perm = IN_GENS[g]
            u = tuple(t[j] for j in perm)
            a, b = find(idx[t]), find(idx[u])
            if a != b:
                parent[a] = b
        for g in outs:
            u = tuple(OUT_GENS[g](v) for v in t)
            a, b = find(idx[t]), find(idx[u])
            if a != b:
                parent[a] = b
    lab = {t: find(idx[t]) for t in keys}
    return lab


def generator_draws(n, salt="ksr92-identity-null"):
    from cain.ksr82 import core as C
    out = []
    for i in range(n):
        out.append(tuple(int(v) for v in C.hidden_op("Z5", f"{salt}:{i}", i % 5).ravel()))
    return out


def chains(seeds, gens=5, salt_prefix="ksr92-chain"):
    from cain.ksr82 import core as C
    return [[tuple(int(v) for v in C.hidden_op("Z5", f"{salt_prefix}:{s}", g).ravel()) for g in range(gens)] for s in seeds]


def analyse(ksr91_ops, ksr91_true=None, n_null=3000, n_chains=400):
    null = generator_draws(n_null)
    ch = chains(range(n_chains))
    out = {"groups": {}}
    for gname in GROUPS:
        lab = orbit_labels(gname)
        sizes = Counter(lab.values())
        n_orbits = len(sizes)
        # chance distribution of orbits under the generator (empirical, n_null independent draws)
        cnt = Counter(lab[t] for t in null)
        pk = {k: v / n_null for k, v in cnt.items()}
        p_pair = sum(v * v for v in pk.values())
        p_all4 = sum(v ** 4 for v in pk.values())
        ops = [table(c) for c in ksr91_ops]
        ol = [lab[t] for t in ops]
        pairs = list(itertools.combinations(range(len(ops)), 2))
        same_pairs = sum(ol[i] == ol[j] for i, j in pairs)
        # chains: pairwise same-orbit rate between generations of one seed (shared-identity hypothesis)
        cp = [lab[c[i]] == lab[c[j]] for c in ch for i, j in itertools.combinations(range(len(c)), 2)]
        obs_rate = sum(cp) / len(cp)
        se = (p_pair * (1 - p_pair) / len(cp)) ** 0.5
        out["groups"][gname] = {
            "n_orbits_in_class": n_orbits,
            "largest_orbit_fraction_of_class": max(sizes.values()) / len(lab),
            "chance_pair_same_orbit": round(p_pair, 6),
            "chance_all4_same_orbit": round(p_all4, 6),
            "ksr91_orbit_ids": ol,
            "ksr91_same_orbit_pairs": f"{same_pairs}/{len(pairs)}",
            "ksr91_all_same_orbit": len(set(ol)) == 1,
            "chain_pairs": len(cp),
            "chain_same_orbit_rate": round(obs_rate, 6),
            "chain_z_vs_chance": round((obs_rate - p_pair) / se, 3) if se > 0 else None,
        }
    if ksr91_true is not None:
        out["ksr91_recovered_equals_true_prev"] = ksr91_true
    return out
