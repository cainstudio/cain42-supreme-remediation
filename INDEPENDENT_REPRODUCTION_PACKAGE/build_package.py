#!/usr/bin/env python3
import hashlib, json, pathlib, shutil
REPO=pathlib.Path('/root/cain-studio-platform'); ROOT=pathlib.Path(__file__).resolve().parent; PAY=ROOT/'payload'
if PAY.exists(): shutil.rmtree(PAY)
PAY.mkdir(parents=True)
def cp(src, dst):
    s=REPO/src; d=PAY/dst
    if s.is_dir(): shutil.copytree(s,d)
    else: d.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(s,d)
# frozen engines
for f in ['cain/ksr81r','cain/ksr92','cain/ksr82']:
    cp(f,f)
# records
cp('clawx-site/evidence/ksr81r-autonomous-invention-meta-improvement-2026-12-06','records/ksr81r')
cp('CAIN42_SUPREME_REMEDIATION_2026-12-11/KSR92_RELIABILITY_REMEDIATION/artifacts','records/ksr92r/artifacts')
cp('CAIN42_SUPREME_REMEDIATION_2026-12-11/SECOND_ORDER_RSI/artifacts','records/second_order/artifacts')
cp('CAIN42_SUPREME_REMEDIATION_2026-12-11/SECOND_ORDER_RSI/V2_BUNDLE','records/second_order_v2_bundle')
cp('CAIN42_SUPREME_REMEDIATION_2026-12-11/SECOND_ORDER_RSI/V2_TRUST_ROOT','trust_root')
# verifiers and tools
for f in ['CAIN42_SUPREME_REMEDIATION_2026-12-11/FAIL_CLOSED_VERIFIER_V2/verify_v2.py',
          'CAIN42_SUPREME_REMEDIATION_2026-12-11/COMPUTE_MATCHED_EXPERIMENT/run_pilot.py',
          'CAIN42_SUPREME_REMEDIATION_2026-12-11/FORENSIC_BASELINE/build_canonical_registry.py']:
    cp(f,'tools/'+pathlib.Path(f).name)
# portable copies of the experiment analyzers
for src,dst in [('CAIN42_SUPREME_REMEDIATION_2026-12-11/KSR92_RELIABILITY_REMEDIATION/run_reliability.py','records/ksr92r/run_reliability.py'),
                ('CAIN42_SUPREME_REMEDIATION_2026-12-11/SECOND_ORDER_RSI/run_second_order.py','records/second_order/run_second_order.py')]:
    s=(pathlib.Path('/root/cain-studio-platform')/src).read_text()
    s=s.replace('REPO = pathlib.Path("/root/cain-studio-platform")','REPO = pathlib.Path(__file__).resolve().parents[2]')
    d=PAY/dst; d.parent.mkdir(parents=True,exist_ok=True); d.write_text(s)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda:f.read(1<<16),b''): h.update(c)
    return h.hexdigest()
files=[]
for p in sorted(PAY.rglob('*')):
    if p.is_file():
        files.append({'path':str(p.relative_to(PAY)),'sha256':sha(p),'bytes':p.stat().st_size})
(ROOT/'PAYLOAD_MANIFEST.json').write_text(json.dumps({'schema':'cain42.reproduction_payload.v1','files':files},indent=1)+'\n')
print('files',len(files),'bytes',sum(f['bytes'] for f in files))
