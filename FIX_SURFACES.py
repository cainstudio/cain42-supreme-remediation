#!/usr/bin/env python3
"""Idempotent correction of public RSI-square labels and disclosure links."""
import json, pathlib, re
REPO=pathlib.Path('/root/cain-studio-platform')
FILES=['rsi-squares.json','clawx-site/rsi-squares.json','platform-gateway/frontend/rsi-squares.json',
       'integrations/huggingface-space/rsi-squares.json','artifacts/dominion/RSI_SQUARES_REGISTRY.json']
BANNER='''<div id="c42-public-disclosure-banner" style="background:#111;color:#fff;padding:.7rem 1rem;text-align:center;font:600 14px/1.4 system-ui,sans-serif"><a href="/public-disclosure-2026-12-11.html" style="color:#fff">CAIN-42 public scientific disclosure (2026-12-11)</a> · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · independent replications: 0</div>'''
n=0
for f in FILES:
    p=REPO/f
    if not p.exists(): continue
    d=json.loads(p.read_text())
    sqs=d.get('squares',[])
    for s in sqs:
        inst=s.get('instrument',{})
        if inst.get('replication') in ('VERIFIED','VERIFIED_UNSEALED'):
            inst['original_replication_label']=inst['replication']
            inst['replication']='ARTIFACT_VERIFIED'
            inst['replication_note']='Artifact integrity only. Independent replications: 0.'
            n+=1
    d['replication_label_interpretation']='ARTIFACT_VERIFIED means artifact integrity only; independent replications: 0.'
    d['public_disclosure_2026_12_11']={'date':'2026-12-11','url':'https://github.com/cainstudio/cain42-public-disclosure','status_line':'AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED','independent_replications':0}
    d['canonical_evidence_registry']='CAIN42_SUPREME_REMEDIATION_2026-12-11/CANONICAL_EVIDENCE_RECONCILIATION.json'
    p.write_text(json.dumps(d,indent=1)+'\n')
print('corrected labels',n)
for f in ['cainstudio-homepage/index.html','clawx-site/index.html','platform-gateway/frontend/index.html',
          'clawx-site/rsi-observatory.html','clawx-site/rsi-cockpit.html',
          'platform-gateway/frontend/rsi-observatory.html','platform-gateway/frontend/rsi-cockpit.html',
          'cainstudio-homepage/rsi-cockpit.html']:
    p=REPO/f
    if not p.exists(): continue
    t=p.read_text()
    if 'c42-public-disclosure-banner' in t: continue
    new,k=re.subn(r'(<body[^>]*>)', r'\1\n'+BANNER, t, count=1)
    if k: p.write_text(new); print('banner',f)
