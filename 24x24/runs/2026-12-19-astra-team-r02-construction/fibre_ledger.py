#!/usr/bin/env python3
"""Bind and validate the inputs and outcomes of the three exact fixed fibres."""
from collections import Counter
import hashlib
from pathlib import Path
import json,re

def word(P):
    return ["".join(str(c[i]) for i in idx) for c,idx in
            ((Counter(x for x,y in P),range(24)),(Counter(y for x,y in P),range(24)),
             (Counter(x+y for x,y in P),range(0,47,2)),(Counter(x-y for x,y in P),range(-22,23,2)))]

def orbit(P):
    return min(word([((23-y,23-x) if k&1 else (23-x,23-y)) if k&2
                       else (y,x) if k&1 else (x,y) for x,y in P]) for k in range(4))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

if __name__=="__main__":
    D=Path(__file__).resolve().parent
    files=[("progression/proj.profile.txt",5,4808640),
           ("progression/proj2.profile.txt",8,3598366),
           ("progression/lazy/best-trial.txt",19,1066681)]
    S=[]
    for j,(f,bad,frame) in enumerate(files,1):
        p=D/f
        P=[tuple(map(int,l.split())) for l in p.read_text().splitlines() if l.strip()]
        from verify_candidate import audit
        r=audit(P,37)
        assert r["bad_triples"]==bad and r["parity"]==0
        assert all(max(w)<="2" and sum(map(int,w))==37 for w in word(P))
        sig=(D/f"progression/fibre{j}/profile.json")
        expect={str((d,k)):v for d,w in enumerate((lambda x,y:x,lambda x,y:y,lambda x,y:x+y,lambda x,y:x-y))
                for k,v in sorted(Counter(w(x,y) for x,y in P).items())}
        have=json.loads(sig.read_text())
        assert all(have[k]==v for k,v in expect.items())
        assert all(k in expect or v==0 for k,v in have.items())
        lp=D/f"progression/fibre{j}.log"
        n=D/f"progression/fibre{j}.native.log"
        a=re.search(r"^UNSAT active 3519 after (\d+) models 0$",lp.read_text(),re.M)
        b=re.search(r"^EXHAUSTED nodes (\d+) leaves (\d+) forced (\d+) seconds ([0-9.]+)$",n.read_text(),re.M)
        assert a and b
        S.append({"input":f,"input_sha256":sha(p),"canonical_profile":orbit(P),"nocorner_frame_key":frame,
                  "profile_json_sha256":sha(sig),"input_bad_triples":bad,"cover":"all four projection words only",
                  "pb_seconds":int(a[1]),"pb_log_sha256":sha(lp),
                  "native_nodes":int(b[1]),"native_leaves":int(b[2]),"native_forced":int(b[3]),
                  "native_seconds":float(b[4]),"native_log_sha256":sha(n)})
    assert len({tuple(o["canonical_profile"]) for o in S})==3
    print(json.dumps(S,indent=2))

