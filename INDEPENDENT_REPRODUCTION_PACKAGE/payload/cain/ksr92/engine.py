"""KSR-92 discovery engine: reusable mechanism = a learned structural prior over hidden operators.

A task is a hidden function f: F_p^K -> F_p; a discoverer queries points (each query = one observation)
until it declares the full function. Cost = observations used. A declaration is checked against the full
truth (false identification is recorded, never hidden).

The discoverer's *mechanism hypothesis* is a monomial class (degree profile): exponents per variable
<= dvar, total degree <= dtot, over the coordinates it believes are relevant. A wrong class is detected
by validation failure / inconsistency and expanded (dtot+1). The full-table class costs p^K.

What a lineage can learn and inherit (the "mechanism library" and the "discovery process"):
  - profile  : (dtot, dvar) learned from validated fits; symmetric across variables, arity- and
               carrier-independent (the invariance the controls ablate)
  - probe    : whether to spend queries on latent-argument (relevant-coordinate) discovery
  - v        : validation length (number of fresh confirming observations before declaring)
Training tasks carry full ground truth after the fact, so the process can calibrate v and probe on
its own train history. Held-out families are evaluated with a frozen state and never trained on.
"""
from __future__ import annotations

import hashlib
import itertools
import random

import numpy as np

# ------------------------------------------------------------------ field helpers


def rng_for(*parts):
    return random.Random(int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode()).digest()[:8], "big"))


def points(p, K):
    return np.array(list(itertools.product(range(p), repeat=K)), np.int64)


def monomials(n, dtot, dvar, p):
    dv = min(dvar, p - 1)
    out = []
    for e in itertools.product(range(dv + 1), repeat=n):
        if sum(e) <= dtot:
            out.append(e)
    return out


class IncSolver:
    """Incremental Gaussian elimination over GF(p)."""

    def __init__(self, ncols, p):
        self.n, self.p = ncols, p
        self.rows = {}  # pivot col -> (row list, rhs)
        self.inconsistent = False

    def add(self, row, rhs):
        p = self.p
        row = [int(x) % p for x in row]
        rhs = int(rhs) % p
        for c in sorted(self.rows):
            if row[c]:
                f = row[c]
                pr, pb = self.rows[c]
                row = [(a - f * b) % p for a, b in zip(row, pr)]
                rhs = (rhs - f * pb) % p
        piv = next((i for i, x in enumerate(row) if x), None)
        if piv is None:
            if rhs:
                self.inconsistent = True
            return
        inv = pow(row[piv], p - 2, p)
        row = [(x * inv) % p for x in row]
        rhs = (rhs * inv) % p
        self.rows[piv] = (row, rhs)

    def full_rank(self):
        return len(self.rows) == self.n

    def solve(self):
        p, n = self.p, self.n
        x = [0] * n
        for c in sorted(self.rows, reverse=True):
            row, rhs = self.rows[c]
            s = rhs
            for j in range(c + 1, n):
                if row[j]:
                    s = (s - row[j] * x[j]) % p
            x[c] = s
        return x


def mono_row(pt, mons, p):
    return [int(np.prod([pow(int(pt[i]), e[i], p) for i in range(len(e))])) % p for e in mons]


# ------------------------------------------------------------------ task families


def _rand_affine(r, p, K, n_args):
    """n_args affine forms over K coordinates, linearly independent linear parts."""
    while True:
        L = [[r.randrange(p) for _ in range(K)] for _ in range(n_args)]
        M = np.array(L) % p
        # check independence by elimination
        s = IncSolver(K, p)
        for row in L:
            s.add(row, 0)
        if len(s.rows) == n_args:
            return L, [r.randrange(p) for _ in range(n_args)]


def _rand_poly(r, n, dtot, p, require_top=True):
    mons = monomials(n, dtot, dtot, p)
    while True:
        c = {e: r.randrange(p) for e in mons}
        if not require_top or any(c[e] for e in mons if sum(e) == dtot):
            return c


def _eval_poly(c, args, p):
    out = np.zeros(args.shape[0], np.int64)
    for e, v in c.items():
        if v:
            t = np.full(args.shape[0], v, np.int64)
            for i, ex in enumerate(e):
                if ex:
                    t = (t * pow_vec(args[:, i], ex, p)) % p
            out = (out + t) % p
    return out


def pow_vec(x, e, p):
    y = np.ones_like(x)
    for _ in range(e):
        y = (y * x) % p
    return y


def make_task(family, salt, idx):
    r = rng_for("ksr92-task", family, salt, idx)
    if family == "Q5L":       # TRAIN: the real KSR-82 generator's operator on two latent affine arguments, K=3
        from cain.ksr82 import core as C
        p, K = 5, 3
        tab = C.hidden_op("Z5", f"ksr92:{salt}:{idx}", idx % 7).astype(np.int64)
        X = points(p, K)
        L, b = _rand_affine(r, p, K, 2)
        U = (X @ np.array(L[0]) + b[0]) % p
        V = (X @ np.array(L[1]) + b[1]) % p
        return dict(family=family, p=p, K=K, f=tab[U, V], true_dtot=2)
    if family == "Q7L":       # new carrier
        p, K = 7, 3
    elif family == "Q11P":    # new carrier, plain projections
        p, K = 11, 2
    elif family == "Q5ARG3":  # new argument structure: genuinely 3-argument quadratic
        p, K = 5, 3
    elif family == "Q5LAT4":  # latent arguments: 2 of 4 coordinates relevant
        p, K = 5, 4
    elif family == "BOOL2":   # cross-domain: Boolean functions, GF(2), 7 inputs, degree <= 2
        p, K = 2, 7
    elif family == "CUB5":    # counterexample family: cubic of two affine args (inherited prior is WRONG)
        p, K = 5, 3
    elif family == "LAT5":    # cross-domain counterexample: KSR-82 chain/lattice generator (not low degree)
        from cain.ksr82 import core as C
        p, K = 5, 3
        tab = C.hidden_op("LAT5", f"ksr92:{salt}:{idx}", idx % 7).astype(np.int64)
        X = points(p, K)
        i, j = r.sample(range(K), 2)
        return dict(family=family, p=p, K=K, f=tab[X[:, i], X[:, j]], true_dtot=None)
    else:
        raise ValueError(family)
    X = points(p, K)
    if family == "Q11P":
        c = _rand_poly(r, 2, 2, p)
        return dict(family=family, p=p, K=K, f=_eval_poly(c, X, p), true_dtot=2)
    if family == "Q5ARG3":
        c = _rand_poly(r, 3, 2, p)
        return dict(family=family, p=p, K=K, f=_eval_poly(c, X, p), true_dtot=2)
    if family == "BOOL2":
        c = _rand_poly(r, K, 2, p)
        return dict(family=family, p=p, K=K, f=_eval_poly(c, X, p), true_dtot=2)
    if family == "Q5LAT4":
        i, j = r.sample(range(K), 2)
        c = _rand_poly(r, 2, 2, p)
        return dict(family=family, p=p, K=K, f=_eval_poly(c, X[:, [i, j]], p), true_dtot=2)
    deg = 3 if family == "CUB5" else 2
    L, b = _rand_affine(r, p, K, 2)
    args = np.stack([(X @ np.array(L[0]) + b[0]) % p, (X @ np.array(L[1]) + b[1]) % p], 1)
    c = _rand_poly(r, 2, deg, p)
    return dict(family=family, p=p, K=K, f=_eval_poly(c, args, p), true_dtot=deg)


TRAIN_FAMILY = "Q5L"
HELDOUT_FAMILIES = ["Q7L", "Q11P", "Q5ARG3", "Q5LAT4", "BOOL2", "CUB5", "LAT5"]
CROSS_DOMAIN = ["BOOL2", "LAT5"]
COUNTEREXAMPLE = ["CUB5", "LAT5"]

# ------------------------------------------------------------------ identification


def v_for(c, p, target):
    """Validation length so that a wrong hypothesis survives all checks with prob <= target,
    under the learned model P(wrong candidate passes one check) = min(0.95, c / p)."""
    import math
    q = min(0.95, max(1e-6, c / p))
    return max(1, math.ceil(math.log(target) / math.log(q)))


class Ledger:
    def __init__(self):
        self.obs = 0
        self.solves = 0
        self.candidates = 0


def identify(task, state, rng, ledger=None, audit=False):
    """Discover f from queries under discovery state. Returns record."""
    p, K, f = task["p"], task["K"], task["f"]
    X = points(p, K)
    N = len(X)
    led = ledger or Ledger()
    seen = {}

    def q(i):
        if i not in seen:
            seen[i] = int(f[i])
            led.obs += 1
        return seen[i]

    order = list(range(N))
    rng.shuffle(order)
    ptr = [0]

    def fresh():
        while ptr[0] < N and order[ptr[0]] in seen:
            ptr[0] += 1
        if ptr[0] >= N:
            return None
        i = order[ptr[0]]
        ptr[0] += 1
        return i

    profile = state.get("profile")
    if profile is None or state.get("mode") == "table":
        for i in range(N):
            q(i)
        return dict(cost=len(seen), correct=True, false_id=False, dtot=None, table=True, relevant=list(range(K)))

    # latent-argument discovery: sensitivity probes; probe observations are reused as data
    relevant = list(range(K))
    if state.get("probe"):
        rel = set()
        for _ in range(3):
            base = fresh()
            if base is None:
                break
            b = X[base]
            yb = q(base)
            for i in range(K):
                if i in rel:
                    continue
                pt = b.copy()
                pt[i] = (pt[i] + 1 + rng.randrange(p - 1)) % p
                j = int(np.ravel_multi_index(tuple(pt), (p,) * K))
                if q(j) != yb:
                    rel.add(i)
        if rel:
            relevant = sorted(rel)

    dtot, dvar = profile
    v = state.get("v", 4)
    if state.get("vc") is not None:
        v = v_for(state["vc"], p, state.get("target", 0.02))
    wrong = [0, 0]  # audited validation checks of WRONG candidates: [checks, passed]
    pv = state.get("pervar")  # per-position var bounds (NO_SYMMETRY ablation)
    support = state.get("support")  # raw support set keyed by (p,K) (NO_INVARIANCE ablation)
    tried_all_coords = relevant == list(range(K))
    while True:
        n = len(relevant)
        if support is not None:
            mons_full = support.get((p, K))
            if mons_full is None:
                for i in range(N):
                    q(i)
                return dict(cost=len(seen), correct=True, false_id=False, dtot=None, table=True, relevant=relevant, wrong=wrong)
            mons = [e for e in mons_full if sum(e) <= dtot] if dtot < 99 else mons_full
            if not mons:
                mons = mons_full
            cols = list(range(K))
        else:
            if pv is not None:
                bounds = [pv.get(i, p - 1) for i in relevant]
                mons = [e for e in itertools.product(*[range(min(bd, p - 1) + 1) for bd in bounds]) if sum(e) <= dtot]
            else:
                mons = monomials(n, dtot, dvar, p)
            cols = relevant
        if len(mons) >= 0.6 * N:   # documented rule: a class this large is no cheaper than the table
            for i in range(N):
                q(i)
            return dict(cost=len(seen), correct=True, false_id=False, dtot=None, table=True, relevant=relevant, wrong=wrong)
        sol = IncSolver(len(mons), p)
        for i, y in seen.items():
            sol.add(mono_row(X[i][cols], mons, p), y)
        failed = sol.inconsistent
        while not failed:
            if not sol.full_rank():
                i = fresh()
                if i is None:
                    break
                sol.add(mono_row(X[i][cols], mons, p), q(i))
                led.solves += 1
                failed = sol.inconsistent
                continue
            coef = sol.solve()
            led.candidates += 1
            is_wrong = None
            if audit:
                pa = np.array([sum(c * m for c, m in zip(coef, mono_row(x[cols], mons, p))) % p for x in X])
                is_wrong = not bool((pa == f).all())
            ok = True
            for _ in range(v):
                i = fresh()
                if i is None:
                    break
                y = q(i)
                pred = sum(c * m for c, m in zip(coef, mono_row(X[i][cols], mons, p))) % p
                if is_wrong:
                    wrong[0] += 1
                    wrong[1] += int(pred == y)
                sol.add(mono_row(X[i][cols], mons, p), y)
                if pred != y:
                    ok = False
                    break
            if sol.inconsistent:
                failed = True
                break
            if ok:
                predall = np.array([sum(c * m for c, m in zip(coef, mono_row(x[cols], mons, p))) % p for x in X])
                correct = bool((predall == f).all())
                return dict(cost=len(seen), correct=correct, false_id=not correct, dtot=dtot, table=False,
                            relevant=relevant, coef_support=[list(e) for e, c in zip(mons, coef) if c], wrong=wrong, v=v)
        if len(seen) >= N:
            return dict(cost=len(seen), correct=True, false_id=False, dtot=None, table=True, relevant=relevant, wrong=wrong)
        # class rejected: first restore all coordinates (latent map may be wrong), then expand degree
        if not tried_all_coords and support is None:
            relevant = list(range(K))
            tried_all_coords = True
            continue
        dtot += 1
        dvar = max(dvar, min(dtot, p - 1))
        if pv is not None:
            pv = {k: max(b, min(dtot, p - 1)) for k, b in pv.items()}
        if dtot > K * (p - 1):
            for i in range(N):
                q(i)
            return dict(cost=len(seen), correct=True, false_id=False, dtot=None, table=True, relevant=relevant, wrong=wrong)
