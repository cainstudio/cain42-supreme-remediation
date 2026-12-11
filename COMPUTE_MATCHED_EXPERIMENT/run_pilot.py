#!/usr/bin/env python3
"""Compute-matching pilot for the second-order RSI experiment. Not confirmatory."""
import json, sys, time
from pathlib import Path
REPO=Path('/root/cain-studio-platform'); sys.path.insert(0,str(REPO))
OUT=Path(__file__).resolve().parent; ART=OUT/'pilot'; ART.mkdir(exist_ok=True)
SEEDS=[7000,7001]
ARMS={
 'FULL_RECURSIVE_META':('FULL_RECURSIVE_META',1,10),
 'FROZEN_META':('FROZEN_META',1,10),
 'FROZEN_META_3X':('FROZEN_META',3,10),
 'HUMAN_DESIGNED_META':('HUMAN_DESIGNED_META',1,10),
 'HUMAN_DESIGNED_META_3X':('HUMAN_DESIGNED_META',3,10),
 'RESET_META_3X':('RESET_META',3,10),
 'RANDOM_META_CHANGE_3X':('RANDOM_META_CHANGE',3,10),
 'SINGLE_GENERATION_10X':('FULL_RECURSIVE_META',10,1),
 'NO_FAILURE_DIAGNOSIS_3X':('NO_FAILURE_DIAGNOSIS',3,10),
 'NO_FAILURE_MEMORY_3X':('NO_FAILURE_MEMORY',3,10),
}
rows=[]
from cain.ksr81r import engine as E
for seed in SEEDS:
    for name,(arm,mult,gens) in ARMS.items():
        t=time.time(); r=E.run_arm_for_seed(seed,arm,gens=gens,base_budget=E.BASE_EVAL_BUDGET*mult)
        s=r['summary']
        rows.append({'seed':seed,'arm_name':name,'engine_arm':arm,'multiplier':mult,'gens':gens,
                     'wall_s':round(time.time()-t,2),'summary':s})
        print(name,seed,'ops',s.get('eval_ops_total'),'solve',s.get('final_all_solve_rate'),flush=True)
(ART/'PILOT.json').write_text(json.dumps({'seeds':SEEDS,'rows':rows},indent=1)+'\n')
print('written',ART/'PILOT.json')
