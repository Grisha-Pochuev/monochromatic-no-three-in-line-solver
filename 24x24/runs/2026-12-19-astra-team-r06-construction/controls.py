#!/usr/bin/env python3
"""Check all known comparison boards and deduplicate all 8 board isometries."""
import argparse,hashlib
import json
from itertools import combinations
from pathlib import Path
H=Path(__file__).resolve().parent
R02=H.parent/"2026-12-19-astra-team-r02-construction"
SEEDS=("new-36-witness.txt","second-new-36-witness.txt","third-new-36-witness.txt")
OLD=("published36.txt","flammen36.txt","flammen18-36.txt","multi-series.36.12.txt","experiment.36.2.txt","experiment.36.3.txt")
def normalized(path):
    if path.suffix==".json":
      rows=json.loads(path.read_text())
      return [tuple(map(int,c)) for c in rows["points"]]
    return [tuple(map(int,l.split())) for l in path.read_text().splitlines() if l.strip()]
def read(path):
    p=normalized(path);assert len(p)==len(set(p))==36 and len({(x+y)%2 for x,y in p})==1
    assert all(0<=x<24 and 0<=y<24 for x,y in p)
    assert all((bx-ax)*(cy-ay)!=(cx-ax)*(by-ay) for (ax,ay),(bx,by),(cx,cy) in combinations(p,3))
    return frozenset(p)
def turn(p,t):
    x,y=p
    if t&1:x,y=y,x
    if t&2:x=23-x
    if t&4:y=23-y
    return x,y
def orbit(q):
    return [frozenset(turn(p,t) for p in q) for t in range(8)]
def overlap(a,b):
    return max(len(a&t) for t in orbit(b))
def canonical_sha(q):
    c=min(tuple(sorted(t)) for t in orbit(q))
    return hashlib.sha256("".join(f"{x} {y}\n" for x,y in c).encode("ascii")).hexdigest()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--prior",type=Path,required=True)
    opt=a.parse_args()
    x={k:read(R02/k) for k in SEEDS}
    y={k:read(opt.prior/k) for k in OLD}
    M={k:{p:overlap(v,z) for p,z in {**x,**y}.items()} for k,v in x.items()}
    for k,m in M.items():assert all(n==36 if p==k else n<36 for p,n in m.items())
    print(json.dumps({"seeds":{k:sha(R02/k) for k in x},"controls":{k:sha(opt.prior/k) for k in y},
        "max_overlap_over_eight_isometries":M,"canonical_sha256":{k:canonical_sha(v) for k,v in {**x,**y}.items()},"integer_triples_checked_per_file":7140},indent=2))
if __name__=="__main__":main()
