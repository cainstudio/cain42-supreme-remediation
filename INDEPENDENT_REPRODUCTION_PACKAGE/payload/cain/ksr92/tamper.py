"""KSR-92 tamper suite: each mutation must be rejected by the offline verifier (most with the manifest re-hashed)."""
import hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path
B = Path("/root/cain-studio-platform/clawx-site/evidence/ksr92-shared-mechanism-discovery-2026-12-07")

def rehash(d):
    names = sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and p.name not in {"MANIFEST.sha256","MERKLE_ROOT.txt","VERIFICATION_RESULTS.json"})
    lines = [f"{hashlib.sha256((d/n).read_bytes()).hexdigest()}  {n}" for n in names]
    (d/"MANIFEST.sha256").write_text("\n".join(lines)+"\n")
    lv=[l.split("  ")[0] for l in lines]
    while len(lv)>1:
        if len(lv)%2: lv.append(lv[-1])
        lv=[hashlib.sha256((lv[i]+lv[i+1]).encode()).hexdigest() for i in range(0,len(lv),2)]
    (d/"MERKLE_ROOT.txt").write_text(lv[0]+"\n")

def J(d,f): return json.loads((d/f).read_text())
def W(d,f,o): (d/f).write_text(json.dumps(o))

def m_raw_cost(d):
    r=J(d,"KSR92_RAW_RESULTS.json")
    for lin in r["lineages"]:
        if lin["arm"]=="TASK_SPECIFIC_FIT":
            for g in lin["gens"]:
                for x in g["heldout"]: x["norm_cost"]+=0.2
    W(d,"KSR92_RAW_RESULTS.json",r)
def m_decision(d):
    s=J(d,"KSR92_STATISTICS.json"); s["tests"][9]["decision"]="CONFIRMED"; W(d,"KSR92_STATISTICS.json",s)
def m_verdict(d):
    s=J(d,"KSR92_FINAL_REPORT.json"); s["verdicts"]["11_second_order_recursive_improvement"]["verdict"]="PASS"; W(d,"KSR92_FINAL_REPORT.json",s)
def m_identity(d):
    s=J(d,"KSR92_IDENTITY.json"); s["orbit_analysis"]["groups"]["G2_separate_affine_swap_output"]["chain_same_orbit_rate"]=0.9; W(d,"KSR92_IDENTITY.json",s)
def m_identity_verdict(d):
    s=J(d,"KSR92_FINAL_REPORT.json"); s["verdicts"]["03_shared_operator_identity"]["verdict"]="PASS"; W(d,"KSR92_FINAL_REPORT.json",s)
def m_salt(d):
    r=J(d,"KSR92_RAW_RESULTS.json"); r["salt_revealed"]="00"*16; W(d,"KSR92_RAW_RESULTS.json",r)
def m_false_id(d):
    r=J(d,"KSR92_RAW_RESULTS.json")
    for lin in r["lineages"]:
        if lin["arm"]=="FULL_RECURSIVE_DISCOVERY":
            for g in lin["gens"]:
                for x in g["heldout"]: x["false_id"]=False
    W(d,"KSR92_RAW_RESULTS.json",r)
def m_drop_seed(d):
    r=J(d,"KSR92_RAW_RESULTS.json"); r["lineages"]=[l for l in r["lineages"] if not (l["arm"]=="FROZEN_DISCOVERY" and l["seed"]==3)]; W(d,"KSR92_RAW_RESULTS.json",r)
def m_external(d):
    s=J(d,"KSR92_FINAL_REPORT.json"); s["verdicts"]["14_independent_reproduction"]["verdict"]="PASS"; W(d,"KSR92_FINAL_REPORT.json",s)
def m_unrehashed(d):
    (d/"KSR92_FINAL_REPORT.md").write_text("tampered")
CASES=[(m_raw_cost,1),(m_decision,1),(m_verdict,1),(m_identity,1),(m_identity_verdict,1),(m_salt,1),(m_false_id,1),(m_drop_seed,1),(m_external,1),(m_unrehashed,0)]
res=[]
for fn,re in CASES:
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)/"b"; shutil.copytree(B,d); fn(d)
        if re: rehash(d)
        p=subprocess.run([sys.executable,"-I",str(d/"verify_ksr92_offline.py"),str(d)],capture_output=True,text=True)
        res.append({"mutation":fn.__name__,"manifest_rehashed":bool(re),"rejected":p.returncode!=0,
                    "failed_checks":[l[5:] for l in p.stdout.splitlines() if l.startswith("FAIL")][:4]})
out={"schema":"cain42.ksr92.tamper.v1","n":len(res),"rejected":sum(r["rejected"] for r in res),"cases":res}
Path("/root/cain-studio-platform/artifacts/ksr92/KSR92_TAMPER_RESULTS.json").write_text(json.dumps(out,indent=1))
print(out["rejected"],"/",out["n"]); [print(r) for r in res]
