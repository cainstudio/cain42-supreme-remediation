"""Stdlib statistics for KSR-92 (copied verbatim into the offline verifier, which imports no CAIN code)."""
import math

ALPHA = 0.05
POWER_Z = 0.8416212335729143
Z975 = 1.959963984540054


def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e300
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-14:
            break
    return h


def betainc(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1 - x) / b


def t_sf2(t, df):
    """two-sided p-value of Student t."""
    return betainc(df / 2.0, 0.5, df / (df + t * t))


def t_quantile975(df):
    lo, hi = 0.0, 50.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_sf2(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def paired(diffs, sesoi):
    """diffs = control - treatment (positive favours treatment, lower cost is better)."""
    n = len(diffs)
    m = sum(diffs) / n
    sd = (sum((d - m) ** 2 for d in diffs) / (n - 1)) ** 0.5 if n > 1 else 0.0
    if sd == 0:
        p = 0.0 if m != 0 else 1.0
        lo = hi = m
        mde = 0.0
    else:
        se = sd / n ** 0.5
        t = m / se
        p = t_sf2(abs(t), n - 1)
        tq = t_quantile975(n - 1)
        lo, hi = m - tq * se, m + tq * se
        mde = (Z975 + POWER_Z) * se
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "ci95": [round(lo, 6), round(hi, 6)],
            "p": round(p, 8), "mde80": round(mde, 6), "sesoi": sesoi,
            "n_required_80": (math.ceil(((Z975 + POWER_Z) * sd / sesoi) ** 2) if sd > 0 else n)}


def classify(r, p_adj):
    """RSD-1 decision classes on a Holm-adjusted p."""
    if r["sd"] == 0 and r["mean"] == 0:
        return "IDENTICAL"
    sig = p_adj < ALPHA
    if sig and r["mean"] > 0 and r["mean"] >= r["sesoi"]:
        return "CONFIRMED"
    if sig and r["mean"] > 0:
        return "SIGNIFICANT_BELOW_SESOI"
    if sig and r["mean"] < 0:
        return "NEGATIVE"
    if r["mde80"] <= r["sesoi"]:
        return "INFORMATIVE_NULL"
    return "UNDERPOWERED"


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj = [0.0] * len(ps)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj
