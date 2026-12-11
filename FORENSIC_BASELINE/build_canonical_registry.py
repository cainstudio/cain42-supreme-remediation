#!/usr/bin/env python3
"""Reconcile named experiments against local evidence. Read-only."""
import hashlib, json, pathlib, subprocess, datetime, re
REPO=pathlib.Path('/root/cain-studio-platform'); OUT=pathlib.Path(__file__).resolve().parent.parent

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda:f.read(1<<16), b''): h.update(c)
    return h.hexdigest()
def readj(p):
    try: return json.loads(pathlib.Path(p).read_text())
    except Exception: return None
def first(bundle, patterns):
    for pat in patterns:
        hits=sorted(pathlib.Path(bundle).glob(pat))
        if hits: return hits[0]
    return None

experiments = {
 'KSR-81': dict(path='clawx-site/evidence/ksr81-autonomous-invention-meta-improvement-2026-12-06',
   hypothesis='Autonomous primitive invention and recursive meta-improvement (predecessor).',
   verdict='SUPERSEDED_BY_KSR81R', classification='VERIFIED ARTIFACT INTEGRITY',
   limitations=['predecessor record; KSR-81R is the confirmatory rerun'], supersedes=[]),
 'KSR-81R': dict(path='clawx-site/evidence/ksr81r-autonomous-invention-meta-improvement-2026-12-06',
   hypothesis='Autonomous micro-IR primitive invention and second-order meta-improvement beyond frozen V0.',
   verdict='FIRST_ORDER_SUPPORTED_SECOND_ORDER_NOT_ESTABLISHED_AT_EQUAL_COMPUTE',
   classification='VERIFIED ARTIFACT INTEGRITY',
   limitations=['stale verification report: 65 entries/dce72f5c vs bundle 66/b1b436f1','claimed commit a33ac0a... missing','40-seed rerun unverified','P7/P8/P13 controls reset library','SINGLE-GENERATION cell missing'],
   supersedes=['KSR-81']),
 'KSR-83': dict(path='clawx-site/evidence/ksr83-recursive-intelligence-breakthrough-2026-12-06',
   hypothesis='Certified out-of-closure invention and measured limits of recursive meta-improvement.',
   verdict='INVENTION_AND_INHERITANCE_PASS_SECOND_ORDER_BLOCKED_TRANSFER_COMPOUNDING_FAIL',
   classification='VERIFIED ARTIFACT INTEGRITY',
   limitations=['review seal 2051 DENIED; canonical 2072 ALLOWED after packaging fix','engine withheld','no blinded novelty judge','second-order preregistered blocked (headroom 0.0069<0.10)'],
   supersedes=[]),
 'KSR-84': dict(path='clawx-site/evidence/ksr84-recursive-intelligence-frontier-2026-12-06',
   hypothesis='Recursive intelligence frontier extension.', verdict='SEE_BUNDLE', classification='VERIFIED ARTIFACT INTEGRITY',
   limitations=['see bundle final report'], supersedes=[]),
 'KSR-84R': dict(path='clawx-site/evidence/ksr84r-engine-replay-2026-12-06',
   hypothesis='Engine replay of KSR-81R on seeds 1000-1007.', verdict='15_OF_16_ARMS_BIT_IDENTICAL_HASH_SEED_NULL_CONTROL_DEVIATES',
   classification='SUCCESSFUL FRESH REPRODUCTION',
   limitations=['same team/same source; not independent','SHUFFLED_FAILURE_MEMORY hash-seed dependent'], supersedes=[]),
 'KSR-85': dict(path='clawx-site/evidence/ksr85-synthesizing-missing-operator-2026-12-06',
   hypothesis='Synthesize a missing operator.', verdict='SEE_BUNDLE', classification='VERIFIED ARTIFACT INTEGRITY',
   limitations=['see bundle final report'], supersedes=[]),
 'KSR-86': dict(path='clawx-site/evidence/ksr86-repair-ceiling-2026-12-06',
   hypothesis='Repair ceiling.', verdict='SEE_BUNDLE', classification='VERIFIED ARTIFACT INTEGRITY',
   limitations=['see bundle final report'], supersedes=[]),
 'KSR-87': dict(path='clawx-site/evidence/ksr87-latent-factor-action-synthesis-2026-12-06',
   hypothesis='Latent-factor action synthesis.', verdict='SEE_BUNDLE', classification='VERIFIED ARTIFACT INTEGRITY',
   limitations=['see bundle final report'], supersedes=[]),
 'KSR-88': dict(path='clawx-site/evidence/ksr88-compact-polynomial-recovery-2026-12-06',
   hypothesis='Compact polynomial recovery.', verdict='13_OF_13_EXACT_REPAIR', classification='VERIFIED ARTIFACT INTEGRITY',
   limitations=['record-level; engine context limited'], supersedes=[]),
 'KSR-89': dict(path='artifacts/ksr89',
   hypothesis='Internal breakthrough claim.', verdict='DISCREPANT_OWN_VERIFIER_15_OF_17', classification='FAILED',
   limitations=['manifest omits raw results and preregistration','report claims 10/10 Holm but identity record shows 0/3 shared and held-late < held-early'], supersedes=[]),
 'KSR-90': dict(path='artifacts/ksr90',
   hypothesis='Joint factorisation.', verdict='PARTIAL_1_OF_8_TASKS_EXPLAINED', classification='FAILED',
   limitations=['oracle-projection/affine results not produced by re-executed script'], supersedes=[]),
 'KSR-91': dict(path='artifacts/ksr91',
   hypothesis='Structural decomposition of four operators.', verdict='PARTIAL_4_OF_8_DECOMPOSE_TWO_ARE_SAME_OPERATOR', classification='SUPPORTED PRELIMINARY FINDING',
   limitations=['Part B output lacks generating code','not on public front'], supersedes=[]),
 'KSR-92': dict(path='clawx-site/evidence/ksr92-shared-mechanism-discovery-2026-12-07',
   hypothesis='Shared mechanism discovery, reuse, transfer and second-order improvement.',
   verdict='REUSE_AND_INVARIANCE_CONFIRMED_SECOND_ORDER_COMPOUNDING_TRANSFER_FAIL_RELIABILITY_FAIL',
   classification='VERIFIED ARTIFACT INTEGRITY',
   limitations=['false-ID 1.43% > 1% gate','second-order H8 informative null','compounding/cross-domain null/underpowered','engine withheld','zero-model-call scoped to run'],
   supersedes=[]),
 'KSR-113-116K': dict(path='clawx-site/evidence/ksr113-116k-recursive-improvement-2026-12-08',
   hypothesis='Recursive improvement and knowledge correction.', verdict='FIRST_ORDER_SUPPORTED_SECOND_ORDER_NEGATIVE',
   classification='VERIFIED ARTIFACT INTEGRITY',
   limitations=['IP source withdrawn','pyc packaging defect (384/385 on clone)','every improve-the-improver contrast negative'],
   supersedes=[]),
}

entries=[]
for eid,meta in experiments.items():
    p=REPO/meta['path']; e={'id':eid,'path':meta['path'],'exists':p.exists(),
      'hypothesis':meta['hypothesis'],'scientific_verdict':meta['verdict'],'classification':meta['classification'],
      'limitations':meta['limitations'],'supersedes':meta['supersedes']}
    if p.exists():
        files=[f for f in p.rglob('*') if f.is_file()]
        e['file_count']=len(files); e['total_bytes']=sum(f.stat().st_size for f in files)
        pre=first(p,['*PREREGISTRATION*.json','*PREREG*.json','prereg*.json'])
        raw=first(p,['*RAW_RESULTS*.json','*RAW*.json'])
        stats=first(p,['*STATISTICS*.json'])
        final=first(p,['*FINAL_REPORT*.json','*REPORT*.json'])
        seal=first(p,['*OMEGA_SEAL*.json'])
        ver=first(p,['verify*.py','*verify*.py'])
        e['artifacts']={k:({'path':str(v.relative_to(REPO)),'sha256':sha(v)} if v else None) for k,v in
                        {'prereg':pre,'raw':raw,'statistics':stats,'final_report':final,'seal':seal,'verifier':ver}.items()}
        if pre:
            pd=readj(pre); e['preregistration']={'frozen_at':(pd or {}).get('frozen_at') or (pd or {}).get('created_at') or (pd or {}).get('created_utc'),'sha256':sha(pre)}
        if seal:
            sd=readj(seal) or {}; e['omega_seal']={'label':sd.get('seal_label'),'verdict':sd.get('verdict'),'authorizes':sd.get('authorizes'),'bundle_merkle_root':sd.get('bundle_merkle_root')}
        else: e['omega_seal']=None
        # commit history for path
        try:
            e['last_commit']=subprocess.check_output(['git','log','-1','--format=%H %ci %s','--',meta['path']],cwd=REPO,text=True,stderr=subprocess.DEVNULL).strip()
        except Exception: e['last_commit']=None
    e['independent_verification']={'status':'NOT ESTABLISHED','independent_replications':0,'note':'No unaffiliated execution of this experiment is on record.'}
    entries.append(e)

conflicts=[
 {'id':'CONF-01','what':'KSR-81R claimed commit a33ac0a...','status':'MISSING','resolution':'Permanently classify as MISSING/WITHDRAWN; cannot be verified locally, on remote, or via GitHub API (HTTP 422).','severity':'HIGH'},
 {'id':'CONF-02','what':'KSR-81R verification report vs current bundle','status':'OPEN','resolution':'Report records 65 manifest entries and Merkle dce72f5c...; current bundle has 66 and b1b436f1.... New verification report must be regenerated and published as a superseding record; do not overwrite the old report.','severity':'MEDIUM'},
 {'id':'CONF-03','what':'KSR-81R 40-seed Termux rerun','status':'UNVERIFIED','resolution':'Raw logs, signed reviewer report and runner identity not held. Keep UNVERIFIED; vendor-supplied terminal log is not independent.','severity':'HIGH'},
 {'id':'CONF-04','what':'KSR-81R P7/P8/P13 compute controls','status':'RESOLVED','resolution':'Controls reset their library; KSR-143R equal-compute control gives +0.0433 (<0.05 SESOI) and 4x tie. Reclassify as no second-order gain at equal compute.','severity':'HIGH'},
 {'id':'CONF-05','what':'KSR-83 seal 2051 DENIED vs 2072 ALLOWED','status':'RESOLVED','resolution':'Both preserved. 2051 is review-time packaging denial; 2072 is post-fix ALLOWED. Scientific record files unchanged.','severity':'LOW'},
 {'id':'CONF-06','what':'KSR-89 report claims internal breakthrough','status':'OPEN','resolution':'Own verifier 15/17; identity record shows 0/3 shared and held-late < held-early. Preserve as FAILED/DISCREPANT; do not promote.','severity':'HIGH'},
 {'id':'CONF-07','what':'KSR-91 Part B output lacks generating source','status':'OPEN','resolution':'Classify Part B as UNVERIFIED; only Part A re-execution is supported.','severity':'MEDIUM'},
 {'id':'CONF-08','what':'KSR-90 oracle-projection/affine results not from re-executed script','status':'OPEN','resolution':'Classify those results as UNVERIFIED; only the 1/8 joint result is re-executed.','severity':'MEDIUM'},
 {'id':'CONF-09','what':'KSR-92 false-ID 1.43% vs <=1% gate','status':'OPEN','resolution':'Reliability FAIL. Remediation experiment required on fresh seeds; do not lower the threshold.','severity':'HIGH'},
 {'id':'CONF-10','what':'KSR-92 second-order H8 +0.0091 p=0.071 Holm 0.710','status':'RESOLVED','resolution':'Classify INFORMATIVE_NULL; do not call it success. Bootstrap interval caveat disclosed but preregistered method is t test.','severity':'MEDIUM'},
 {'id':'CONF-11','what':'KSR-113-116K pyc packaging defect','status':'RESOLVED','resolution':'Disclosed; kit force-adds pyc so bundle verifies 385/385. Not an evidence-bearing file.','severity':'LOW'},
 {'id':'CONF-12','what':'RSI squares say replication VERIFIED','status':'OPEN','resolution':'Reinterpret as package/artifact verification only. Independent replications remain 0; add canonical claim IDs and corrected wording on all surfaces.','severity':'HIGH'},
 {'id':'CONF-13','what':'SINGLE-GENERATION factorial cell missing','status':'OPEN','resolution':'Requirement for a new preregistered experiment; do not invent a result.','severity':'MEDIUM'},
 {'id':'CONF-14','what':'KSR-83 review bundle (DENIED) vs canonical bundle (ALLOWED) Merkle roots differ','status':'RESOLVED','resolution':'Packaging-only change; both bundles preserved with distinct Merkle roots. Review package intentionally shows review-time state.','severity':'LOW'},
]

# claims from the 15 squares
sq=readj(REPO/'rsi-squares.json') or {}
claims=[]
for s in sq.get('squares',[]):
    inst=s.get('instrument',{})
    claims.append({'claim_id':s.get('id'),'experiment_id':inst.get('experiment_id'),'title':inst.get('capability'),
      'public_metric':inst.get('latest'),'public_replication_word':inst.get('replication'),
      'corrected_interpretation':'ARTIFACT_VERIFICATION_ONLY' if inst.get('replication')=='VERIFIED' else 'SEE_RECORD',
      'evidence_url':inst.get('evidence'),'external_reproductions':int(s.get('ksr13_evolution',{}).get('external_reproductions',0) or 0),
      'canonical_verdict':'NOT INDEPENDENTLY REPLICATED','limitations':'Square replication label is not independent replication.'})

reg={'schema':'cain42.canonical_evidence_registry.v1','generated_at':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
 'status_line':'AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED',
 'audit_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
 'method':'Local bundles read-only; hashes recomputed; verdicts curated only where the bundle itself states them. No record modified.',
 'experiments':entries,'conflicts':conflicts,'claims_from_rsi_squares':claims,
 'missing_commit':{'reference':'a33ac0a48b125eaa810ad86d9411a6718c3bc6f0','status':'MISSING/WITHDRAWN','checked':['local git cat-file','git fetch github','GitHub API commit endpoint']},
 'independent_replication_count':0,'independent_live_engine_count':0}
(OUT/'CANONICAL_EVIDENCE_RECONCILIATION.json').write_text(json.dumps(reg,indent=1)+'\n')
print('registry written; experiments',len(entries),'conflicts',len(conflicts),'claims',len(claims))
