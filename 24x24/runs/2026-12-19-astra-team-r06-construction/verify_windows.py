#!/usr/bin/env python3
"""Verify completed shells, second-solver scope, and coordinate certificates."""
import argparse,hashlib,itertools,json,math,re
from pathlib import Path
from controls import H,R02,SEEDS,OLD,read,sha,overlap,canonical_sha
def audit37(p):
    rows=[tuple(map(int,l.split())) for l in p.read_text().splitlines() if l.strip()]
    assert len(rows)==len(set(rows))==37 and len({(x+y)%2 for x,y in rows})==1
    assert all(0<=x<24 and 0<=y<24 for x,y in rows)
    return sum((bx-ax)*(cy-ay)==(cx-ax)*(by-ay) for (ax,ay),(bx,by),(cx,cy) in itertools.combinations(rows,3))
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--prior",type=Path,help="optional original R01 sets for an independent overlap-table regeneration")
    opt=a.parse_args();aud=json.loads((H/"controls.audit.json").read_text())
    X={k:read(R02/k) for k in SEEDS};Y={f:read(opt.prior/f) for f in OLD} if opt.prior else {}
    known=aud["canonical_sha256"]
    assert set(known)==set(SEEDS)|set(OLD)
    for k,v in {**X,**Y}.items():assert canonical_sha(v)==known[k]
    assert len({known[k] for k in SEEDS})==3 and not ({known[k] for k in SEEDS}&{known[k] for k in OLD})
    if Y:
        assert aud["max_overlap_over_eight_isometries"]=={k:{j:overlap(v,q) for j,q in {**X,**Y}.items()} for k,v in X.items()}
    for k in X:assert aud["seeds"][k]==sha(R02/k)
    for k in Y:assert aud["controls"][k]==sha(opt.prior/k)
    W={}
    for i,k in enumerate(SEEDS,1):
        p=H/f"window-{i}-native.log";q=H/f"window-{i}-pb.json"
        if not p.is_file():continue
        L=p.read_text().splitlines();historical=[]
        for l in L:
            v=re.match(r"^d (\d+) subsets (\d+) capacity-pass (\d+) max-candidates (\d+) search-nodes (\d+) hist (.*?) seconds (.*?) status NO-WITNESS-WITH-EXACTLY-d-DELETIONS$",l)
            if not v:continue
            d,n,k1,m,z=map(int,v.groups()[:5]);assert d==len(historical) and n==math.comb(36,d)
            hist={int(k):int(c) for k,c in re.findall(r"(\d+):(\d+),",v.groups()[5])}
            assert sum(hist.values())==n and max(hist)==m and sum(c for k,c in hist.items() if k>=d+1)==k1
            historical.append({"radius":d,"subsets":n,"capacity_pass":k1,"max_candidates":m,"internal_nodes":z})
        D={"input":k,"exact_completed_shells":historical,"native_sha256":sha(p)}
        if q.is_file():
            Z=json.loads(q.read_text());assert Z["native_sha256"]==sha(p)
            if Z["status"] in ("UNSAT","UNKNOWN:timeout"):
                assert Z["source_sha256"]==aud["seeds"][k] and Z["full_lines"]==3519
                rows=[h["radius"] for h in historical]
                assert Z["native_shells"]==rows and Z["overlap_at_least"]==36-max(rows)
            D["independent"]=Z
        rev=H/f"window-{i}-reverse.log"
        if rev.is_file():
            scope=[]
            for l in rev.read_text().splitlines():
                v=re.match(r"^d (\d+) universe (\d+) pairs (\d+) nodes (\d+) cover calls (\d+) seconds .* status EXHAUSTED$",l)
                if v:
                    d,n,pairs,visits,calls=map(int,v.groups())
                    assert d==len(scope) and n<=252 and pairs<=n*(n-1)//2
                    scope.append({"radius":d,"candidates":n,"pairs":pairs,"nodes":visits,"cover_calls":calls})
            D["reverse"]={"exhausted_shells":scope,"sha256":sha(rev)}
        W[str(i)]=D
    r={}
    for f in sorted(H.glob("rank.joined36.*.txt")):
        v=read(f);m={k:overlap(v,z) for k,z in {**X,**Y}.items()}
        r[f.name]={"sha256":sha(f),"overlap":m,"not_equivalent_to_any_R01_R02_control":canonical_sha(v) not in set(known.values())}
    top={}
    for f in sorted(set(H.glob("*.37.txt"))|set(H.glob("rank.near.txt"))):
        c=audit37(f);top[f.name]={"sha256":sha(f),"bad_triples":c,"valid":c==0}
        if f.name.endswith(".37.txt"):assert not c
    print(json.dumps({"windows":W,"rank_36s":r,"rank_or_sat_37":top},indent=2))
if __name__=="__main__":main()
