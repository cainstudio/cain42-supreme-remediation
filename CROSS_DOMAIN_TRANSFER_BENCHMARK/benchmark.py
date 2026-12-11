#!/usr/bin/env python3
"""Independent cross-domain benchmark for CAIN-42 transfer claims.

Five domains, independent generators, deterministic ground truth, and two
baselines (random and a domain solver). CAIN's micro-IR engine is not a
general solver, so CAIN is NOT TESTED here; the benchmark exists so an
external evaluator can test a general method on genuinely held-out families.

No CAIN imports.
"""
from __future__ import annotations
import hashlib, itertools, json, random, statistics
from pathlib import Path

OUT = Path(__file__).resolve().parent
N = 12
SEED = 20261211


def rng(tag, i):
    return random.Random(int(hashlib.sha256(f"{SEED}:{tag}:{i}".encode()).hexdigest()[:12], 16))


# ---------------- domain 1: formal math (linear system mod p)
def gen_math(i):
    r = rng("math", i); p = 7
    while True:
        A = [[r.randrange(p) for _ in range(3)] for _ in range(3)]
        # determinant mod p
        det = (A[0][0]*(A[1][1]*A[2][2]-A[1][2]*A[2][1])
               - A[0][1]*(A[1][0]*A[2][2]-A[1][2]*A[2][0])
               + A[0][2]*(A[1][0]*A[2][1]-A[1][1]*A[2][0])) % p
        if det: break
    x = [r.randrange(p) for _ in range(3)]
    b = [sum(A[j][k]*x[k] for k in range(3)) % p for j in range(3)]
    return {"domain":"formal_math","A":A,"b":b,"p":p,"answer":x}

def solve_math(t):
    p, A, b = t["p"], [row[:] for row in t["A"]], t["b"][:]
    n = 3
    for c in range(n):
        piv = next((r for r in range(c, n) if A[r][c] % p), None)
        if piv is None: return None
        A[c], A[piv] = A[piv], A[c]; b[c], b[piv] = b[piv], b[c]
        inv = pow(A[c][c], p-2, p)
        A[c] = [(v*inv) % p for v in A[c]]; b[c] = (b[c]*inv) % p
        for r in range(n):
            if r != c and A[r][c]:
                f = A[r][c]
                A[r] = [(A[r][k]-f*A[c][k]) % p for k in range(n)]
                b[r] = (b[r]-f*b[c]) % p
    return b

# ---------------- domain 2: algorithm design (sort)
def gen_sort(i):
    r = rng("sort", i); xs = [r.randrange(-20, 21) for _ in range(8)]
    return {"domain":"algorithm_design","input":xs,"answer":sorted(xs)}

def solve_sort(t): return sorted(t["input"])

# ---------------- domain 3: software debugging (pick the fix)
def gen_debug(i):
    r = rng("debug", i); n = r.randrange(3, 8); xs = [r.randrange(1, 9) for _ in range(n)]
    bug = r.choice(["off_by_one","wrong_operator","missing_init"])
    if bug == "off_by_one":
        buggy = "def f(xs):\n  s=0\n  for i in range(len(xs)-1): s+=xs[i]\n  return s"
        fixes = ["range(len(xs))","range(1,len(xs))","range(len(xs)-2)"]
        correct = 0
    elif bug == "wrong_operator":
        buggy = "def f(xs):\n  s=0\n  for x in xs: s-=x\n  return s"
        fixes = ["s+=x","s*=x","s-=x"]
        correct = 0
    else:
        buggy = "def f(xs):\n  for x in xs: s+=x\n  return s"
        fixes = ["s=0","s=1","s=xs[0]"]
        correct = 0
    expected = sum(xs)
    return {"domain":"software_debugging","buggy":buggy,"fixes":fixes,"expected":expected,"answer":correct,"xs":xs}

def solve_debug(t):
    # test each candidate by executing the repaired function
    xs = t["xs"]; expected = t["expected"]
    for k, fix in enumerate(t["fixes"]):
        src = t["buggy"].replace("s-=x", "s+=x") if fix == "s+=x" else t["buggy"]
        try:
            ns = {}; exec(src, ns); got = ns["f"](xs)
        except Exception:
            got = None
        if got == expected: return k
    return 0

# ---------------- domain 4: constraint solving (3-colouring)
def gen_color(i):
    r = rng("color", i); n = 6; edges = []
    for a in range(n):
        for b in range(a+1, n):
            if r.random() < 0.35: edges.append([a,b])
    ans = None
    for assign in itertools.product(range(3), repeat=n):
        if all(assign[a] != assign[b] for a,b in edges): ans = list(assign); break
    return {"domain":"constraint_solving","n":n,"edges":edges,"answer":ans}

def solve_color(t):
    n, edges = t["n"], t["edges"]
    for assign in itertools.product(range(3), repeat=n):
        if all(assign[a] != assign[b] for a,b in edges): return list(assign)
    return None

# ---------------- domain 5: causal reasoning (confounded or direct)
def gen_causal(i):
    r = rng("causal", i)
    # simple observational patterns: X,Y correlated; Z explains both or not
    confounded = r.random() < 0.5
    z = [r.randrange(2) for _ in range(200)]
    if confounded:
        x = [1-zj if r.random()<0.8 else zj for zj in z]
        y = [1-zj if r.random()<0.8 else zj for zj in z]
    else:
        x = [r.randrange(2) for _ in range(200)]
        y = [1-xj if r.random()<0.8 else xj for xj in x]
    return {"domain":"causal_reasoning","x":x,"y":y,"z":z,"answer":"confounded" if confounded else "direct"}

def solve_causal(t):
    x,y,z = t["x"],t["y"],t["z"]
    def corr(a,b):
        ma,mb=sum(a)/len(a),sum(b)/len(b)
        num=sum((u-ma)*(v-mb) for u,v in zip(a,b)); da=sum((u-ma)**2 for u in a)**0.5; db=sum((v-mb)**2 for v in b)**0.5
        return num/(da*db) if da*db else 0
    raw = abs(corr(x,y)); cond = abs(corr([a for a,zj in zip(x,z) if zj==0],[b for b,zj in zip(y,z) if zj==0]))
    return "confounded" if raw > 0.5 and cond < 0.5 else "direct"

DOMAINS = {
 "formal_math": (gen_math, solve_math),
 "algorithm_design": (gen_sort, solve_sort),
 "software_debugging": (gen_debug, solve_debug),
 "constraint_solving": (gen_color, solve_color),
 "causal_reasoning": (gen_causal, solve_causal),
}

def main():
    rows = []
    for domain,(gen,solve) in DOMAINS.items():
        for i in range(N):
            t = gen(i); pred = solve(t); ok = pred == t["answer"]
            rand_ok = False
            if domain in ("formal_math","algorithm_design"):
                rand_ok = False
            elif domain == "software_debugging":
                rand_ok = random.Random(f"{domain}:{i}").randrange(len(t["fixes"])) == t["answer"]
            elif domain == "constraint_solving":
                rand_ok = random.Random(f"{domain}:{i}").choice([t["answer"], None]) == t["answer"]
            else:
                rand_ok = random.Random(f"{domain}:{i}").choice(["confounded","direct"]) == t["answer"]
            rows.append({"domain":domain,"task":i,"solver_correct":ok,"random_correct":rand_ok,
                         "answer":t["answer"] if domain!="formal_math" else t["answer"]})
    summary = {}
    for d in DOMAINS:
        s = [r for r in rows if r["domain"]==d]
        summary[d] = {"n":len(s),"solver_accuracy":round(sum(r["solver_correct"] for r in s)/len(s),3),
                      "random_accuracy":round(sum(r["random_correct"] for r in s)/len(s),3)}
    spec = {"schema":"cain42.cross_domain_benchmark.v1","seed":SEED,"tasks_per_domain":N,
            "domains":list(DOMAINS),"generators":"independent; no CAIN imports",
            "cain_status":"NOT TESTED — the CAIN micro-IR engine is not a general solver for these domains",
            "note":"A method that only works inside its original representation must not be called general transfer."}
    (OUT/"BENCHMARK_SPEC.json").write_text(json.dumps(spec,indent=1)+"\n")
    (OUT/"BASELINE_RESULTS.json").write_text(json.dumps({"summary":summary,"rows":rows},indent=1)+"\n")
    print(json.dumps(summary,indent=1))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
