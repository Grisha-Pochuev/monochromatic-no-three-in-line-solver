#!/usr/bin/env python3
"""Bind and deduplicate native and independent modular skeleton records."""
from pathlib import Path
import hashlib,json
from collections import Counter
from verify_cases import rows,res,isok,BOARD
HERE=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
summary={}
keys={}
both={}
for stem in ("residue","residue-v2","residue-v3","residue-v4"):
    f=HERE/(stem+".cases.log");a=HERE/(stem+"-audit.log")
    if not f.exists() or not a.exists():continue
    native={(m,tuple(P)):(s,n) for m,P,s,n in rows(f)}
    assert len(native)==sum(1 for _ in f.open())
    prop=Counter()
    for k,(s,n) in native.items():
        seen=keys.setdefault(k,[])
        if seen:assert all(w[1]=="UNKNOWN" for w in seen)
        seen.append((stem,s,n))
    for line in a.open():
        d=json.loads(line)
        if "independent_status" not in d:continue
        k=(d["fixed_mask"],tuple(map(tuple,d["fixed_cells"])))
        assert native[k]==("EXHAUSTED",d["native_nodes"])
        prop[d["independent_status"]]+=1
        if d["independent_status"]=="UNSAT":
            assert k not in both
            both[k]=(stem,d["native_nodes"])
        if d["independent_status"]=="SAT":
            p=list(map(tuple,d["points37"]))
            assert len(p)==len(set(p))==37 and set(p)<=BOARD and isok(p)
            assert tuple(sorted(q for q in p if k[0]>>res(q)&1))==k[1]
    summary[stem]={"native":Counter(s for s,n in native.values()),"independent":prop,"case_sha256":sha(f),"audit_sha256":sha(a)}
pair=HERE/"complete-pair-audit.log"
if pair.exists():
    new=0
    for line in pair.open():
        d=json.loads(line)
        if "independent_status" not in d:continue
        k=d["fixed_mask"],tuple(map(tuple,d["fixed_cells"]))
        assert k[0].bit_count()==2 and (d["source"],"EXHAUSTED",d["native_nodes"]) in keys[k]
        if d["independent_status"]=="UNSAT":
            assert k not in both
            both[k]=(d["source"],d["native_nodes"]);new+=1
    summary["complete-pair-audit"]={"new_independent":new,"sha256":sha(pair)}
assert all(k in keys for k in both)
print(json.dumps({"rounds":summary,"unique_skeletons":len(keys),
    "native_exhausted":sum(any(s=="EXHAUSTED" for _,s,_ in v) for v in keys.values()),
    "concurrent_independent_unsat":len(both),
    "scope":"frozen whole selections and non-selections in one or two mod2 diagonal-coordinate classes only"},
    indent=2))
