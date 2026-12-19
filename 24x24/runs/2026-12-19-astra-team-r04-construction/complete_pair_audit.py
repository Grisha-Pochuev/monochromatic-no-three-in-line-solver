#!/usr/bin/env python3
"""Check all not-yet independently replayed two-residue cases with full geometry."""
import hashlib
import json
from pathlib import Path
import time
from verify_cases import rows,plain_geometry,solve
HERE=Path(__file__).resolve().parent
raw=plain_geometry()
done=set(); checks={}
for stem in ("residue","residue-v2","residue-v3","residue-v4"):
    f=HERE/(stem+".cases.log");a=HERE/(stem+"-audit.log")
    if not f.exists() or not a.exists():continue
    for m,p,s,n in rows(f):
        if m.bit_count()==2 and s=="EXHAUSTED":
            k=(m,tuple(p));assert k not in checks
            checks[k]=(stem,n)
    for line in a.open():
        d=json.loads(line)
        if "independent_status" not in d or d["independent_status"]!="UNSAT":continue
        k=d["fixed_mask"],tuple(map(tuple,d["fixed_cells"]))
        if k[0].bit_count()==2:
            assert k in checks
            done.add(k)
t0=time.monotonic();prior=len(done)
print(json.dumps({"two_class_cases":len(checks),"already_independent":prior}),flush=True)
for i,(m,p) in enumerate(sorted(set(checks)-done)):
    left=100-(time.monotonic()-t0)
    if left<=0:break
    z,q=solve(20261400+i,min(4,left),raw,m,p)
    stem,n=checks[m,p]
    d={"source":stem,"fixed_mask":m,"fixed_cells":p,"native_nodes":n,"independent_status":z}
    if q is not None:
        d["points37"]=q
        (HERE/"pair-audit.37.txt").write_text("".join(f"{x} {y}\n" for x,y in sorted(q)))
    print(json.dumps(d),flush=True)
    if z=="UNSAT":done.add((m,p))
    if q is not None:break
print(json.dumps({"two_class_native":len(checks),"two_class_independent":len(done),"new_independent":len(done)-prior}),flush=True)
