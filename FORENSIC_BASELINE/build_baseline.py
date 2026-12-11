#!/usr/bin/env python3
"""Build the 2026-12-11 forensic baseline. Read-only over historical evidence."""
import hashlib, json, pathlib, subprocess, urllib.request, datetime, os, base64
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization

REPO = pathlib.Path('/root/cain-studio-platform')
OUT = pathlib.Path(__file__).resolve().parent
PRIV = pathlib.Path('/root/cain42-private/supreme-2026-12-11')

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda:f.read(1<<16), b''): h.update(c)
    return h.hexdigest()

def sh(cmd, cwd=REPO):
    try: return subprocess.check_output(cmd, cwd=cwd, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as e: return f'ERROR: {e}'

def bundle(name, path):
    p=REPO/path
    e={'name':name,'path':str(path),'exists':p.exists()}
    if not p.exists(): return e
    files=[f for f in p.rglob('*') if f.is_file()]
    e['file_count']=len(files)
    e['total_bytes']=sum(f.stat().st_size for f in files)
    m=p/'MANIFEST.sha256'
    e['manifest_sha256']=sha(m) if m.exists() else None
    mr=p/'MERKLE_ROOT.txt'
    e['merkle_root']=mr.read_text().strip() if mr.exists() else None
    seals=sorted(p.glob('*OMEGA_SEAL*.json'))+sorted(p.glob('**/*OMEGA_SEAL*.json'))
    if seals:
        try:
            s=json.loads(seals[0].read_text())
            e['seal']={'file':str(seals[0].relative_to(p)),'label':s.get('seal_label'),'verdict':s.get('verdict'),'authorizes':s.get('authorizes'),'bundle_merkle_root':s.get('bundle_merkle_root')}
        except Exception as ex: e['seal']={'error':str(ex)}
    else: e['seal']=None
    e['verifiers']=[f.name for f in p.glob('verify*') if f.suffix=='.py']
    e['reports']=[f.name for f in p.glob('*REPORT*') if f.suffix in ('.md','.json')][:12]
    e['sha256_of_manifest_files']=sha(m) if m.exists() else None
    return e

def http(u):
    try:
        req=urllib.request.Request(u,headers={'User-Agent':'CAIN-forensic-baseline/1.0'})
        with urllib.request.urlopen(req,timeout=20) as r:
            b=r.read()
            return {'url':u,'status':r.status,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
    except Exception as ex: return {'url':u,'status':None,'error':str(ex)}

bundles=[
 ('KSR-81','clawx-site/evidence/ksr81-autonomous-invention-meta-improvement-2026-12-06'),
 ('KSR-81R','clawx-site/evidence/ksr81r-autonomous-invention-meta-improvement-2026-12-06'),
 ('KSR-83','clawx-site/evidence/ksr83-recursive-intelligence-breakthrough-2026-12-06'),
 ('KSR-84','clawx-site/evidence/ksr84-recursive-intelligence-frontier-2026-12-06'),
 ('KSR-84R','clawx-site/evidence/ksr84r-engine-replay-2026-12-06'),
 ('KSR-85','clawx-site/evidence/ksr85-synthesizing-missing-operator-2026-12-06'),
 ('KSR-86','clawx-site/evidence/ksr86-repair-ceiling-2026-12-06'),
 ('KSR-87','clawx-site/evidence/ksr87-latent-factor-action-synthesis-2026-12-06'),
 ('KSR-88','clawx-site/evidence/ksr88-compact-polynomial-recovery-2026-12-06'),
 ('KSR-89','artifacts/ksr89'),
 ('KSR-90','artifacts/ksr90'),
 ('KSR-91','artifacts/ksr91'),
 ('KSR-92','clawx-site/evidence/ksr92-shared-mechanism-discovery-2026-12-07'),
 ('KSR-113-116K','clawx-site/evidence/ksr113-116k-recursive-improvement-2026-12-08'),
]
surfaces=[
 ('cainstudio','https://cainstudio.online/'),
 ('mcpgate','https://mcpgate.online/'),
 ('clawx','https://clawx.click/'),
 ('cainstudio_disclosure','https://cainstudio.online/public-disclosure-2026-12-11.html'),
 ('mcpgate_disclosure','https://mcpgate.online/public-disclosure-2026-12-11.html'),
 ('clawx_disclosure','https://clawx.click/public-disclosure-2026-12-11.html'),
 ('clawx_observatory','https://clawx.click/rsi-observatory.html'),
 ('clawx_cockpit','https://clawx.click/rsi-cockpit.html'),
 ('huggingface_space','https://huggingface.co/spaces/vicentenoriega/CAIN-42'),
 ('github_public_disclosure','https://github.com/cainstudio/cain42-public-disclosure'),
 ('audit_cainstudio','https://audit.cainstudio.online/'),
]
keys={}
for f in ['cain-42-independent-review/verifier/pinned_keys.json','PINNED_SIGNER_KEYS.json','cain-42-independent-review/evidance/ksr92-attested/SIGNATURES.json']:
    p=REPO/f
    if p.exists():
        try: keys[f]={'sha256':sha(p),'doc':json.loads(p.read_text())}
        except Exception: keys[f]={'sha256':sha(p)}
squares=json.loads((REPO/'rsi-squares.json').read_text())
base={
 'schema':'cain42.forensic_baseline.v1','created_utc':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
 'status_line':'AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED',
 'scope':'read-only snapshot; no historical evidence modified',
 'git':{'head':sh(['git','rev-parse','HEAD']),'branch':sh(['git','rev-parse','--abbrev-ref','HEAD']),
        'remotes':sh(['git','remote','-v']).splitlines(),'status_short_count':len(sh(['git','status','--short']).splitlines())},
 'systems':{k:http(u) for k,u in surfaces},
 'bundles':[bundle(n,p) for n,p in bundles],
 'trust_roots':keys,
 'rsi_squares':{'source':'rsi-squares.json','count':len(squares.get('squares',[])),'squares':squares.get('squares',[])},
 'public_claims_sources':['CAIN42_PUBLICATION_STATE.json','EXTERNAL_REVIEW_STATUS.md','cain-42-independent-review/RSI_CLAIM_REGISTER.md'],
 'known_failures':['KSR-81R claimed commit a33ac0a... not found','KSR-81R report/bundle mismatch','T6 self-consistent forgery accepted','KSR-92 reliability 1.43% > 1%','independent replications 0'],
}
# sign canonical JSON
priv_path=PRIV/'baseline_ed25519.pem'
if priv_path.exists():
    priv=serialization.load_pem_private_key(priv_path.read_bytes(),password=None)
else:
    priv=ed25519.Ed25519PrivateKey.generate()
    priv_path.write_bytes(priv.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    os.chmod(priv_path,0o600)
pub=priv.public_key()
canon=json.dumps(base,sort_keys=True,separators=(',',':')).encode()
sig=priv.sign(canon)
(OUT/'FORENSIC_BASELINE.json').write_text(json.dumps(base,indent=1)+'\n')
(OUT/'FORENSIC_BASELINE.sig').write_text(base64.b64encode(sig).decode()+'\n')
(OUT/'FORENSIC_BASELINE.pub').write_text(base64.b64encode(pub.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)).decode()+'\n')
(OUT/'FORENSIC_BASELINE.canonical.sha256').write_text(hashlib.sha256(canon).hexdigest()+'\n')
print('baseline written', len(canon), 'bytes')
print('sha256', hashlib.sha256(canon).hexdigest())
