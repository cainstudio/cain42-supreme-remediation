"""KSR-92 Phase 0 (forensic reconstruction of KSR-91's four operators) and Phase 1 (operator identity)."""
import json
from pathlib import Path

from cain.ksr82 import core as C
from cain.ksr92 import identity as I

ART = Path("/root/cain-studio-platform/artifacts/ksr92")


def main():
    js = json.loads(Path("/root/cain-studio-platform/artifacts/ksr91/KSR91_JOINT_SEARCH.json").read_text())
    found = [r for r in js["rows"] if r["found"]]
    labs = {g: I.orbit_labels(g) for g in I.GROUPS}
    recon = []
    for r in found:
        c = r["found"][0]
        tb = I.table(c)
        H = [tuple(int(v) for v in C.hidden_op("Z5", f"ksr88-poly:{r['seed']}", k).ravel()) for k in range(5)]
        recon.append({
            "tid": r["tid"], "seed": r["seed"], "gen": r["gen"], "recovered_coeffs": c,
            "equals_hidden_gen_exactly": [k for k in range(5) if H[k] == tb],
            "same_orbit_as_hidden_gen": {g: [k for k in range(5) if labs[g][H[k]] == labs[g][tb]] for g in labs},
            "hidden_prev_gen_coeffs": list(I.TABLES[H[r["gen"] - 1]]),
        })
    res = I.analyse([r["found"][0] for r in found])
    out = {"schema": "cain42.ksr92.identity.v1",
           "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
           "generator_fact": "cain/ksr82/core.py:hidden_op draws each generation's Z5 operator from an independent "
                             "RNG stream rng_for('hidden', salt, domain, gen): 6 uniform coefficients of "
                             "c0+c1a+c2b+c3ab+c4a^2+c5b^2 (mod 5), rejected if inside the frozen binary closure.",
           "ksr91_reconstruction": recon,
           "orbit_analysis": res,
           "raw": {"null_draws": ["".join(map(str, t)) for t in I.generator_draws(3000)],
                   "chains": [["".join(map(str, t)) for t in c] for c in I.chains(range(400))],
                   "ksr91_tables": ["".join(map(str, I.table(r["found"][0]))) for r in found]}}
    ART.mkdir(parents=True, exist_ok=True)
    (ART / "KSR92_IDENTITY.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(recon, indent=0)[:2500])
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
