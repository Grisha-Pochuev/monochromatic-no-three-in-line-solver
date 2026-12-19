#!/usr/bin/env python3
"""Verify the frozen R01 heuristic trial, hit cores, and non-overlap with prior exact windows."""
from pathlib import Path
import argparse,hashlib,itertools,json,math
H=Path(__file__).resolve().parent
R02=H.parent/"2026-12-19-astra-team-r02-construction"
R06=H.parent/"2026-12-19-astra-team-r06-construction"
OLD=("published36.txt","flammen36.txt","flammen18-36.txt","multi-series.36.12.txt")
NEW=("new-36-witness.txt","second-new-36-witness.txt","third-new-36-witness.txt")
LIMIT=(24,25,25,25,27,26,27)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def pts(f):return sorted(tuple(map(int,l.split())) for l in f.read_text().splitlines() if l.strip())
def col(c): (x,y),(u,v),(z,w)=c;return (u-x)*(w-y)==(z-x)*(v-y)
def orbit(A):
 for t in range(8):
  q=set()
  for x,y in A:
   if t&1:x,y=y,x
   if t&2:x=23-x
   if t&4:y=23-y
   q.add((x,y))
  yield q
def comb(n,k):return math.comb(n,k) if 0<=k<=n else 0
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("--prior",type=Path);z=a.parse_args()
 f=H/"away-37.txt";p=pts(f)
 assert len(p)==len(set(p))==37 and all(0<=x<24 and 0<=y<24 and (x+y)%2==0 for x,y in p)
 t=[list(q) for q in itertools.combinations(p,3) if col(q)]
 assert t==[[(0,16),(1,15),(7,9)],[(20,10),(21,7),(22,4)]]
 C=[list(pair) for pair in itertools.product(*t)]
 expected=[comb(37,d)-2*comb(34,d)+comb(31,d) for d in range(10)]
 o={"sha256":sha(f),"triple_determinants":math.comb(37,3),"forbidden_triples":t,
    "minimal_hit_sets":C,"expected_delete_masks_through_9":expected,"prior_independent_caps":dict(zip(OLD+NEW,LIMIT))}
 if z.prior:
    d={}
    for i,name in enumerate(OLD+NEW):
      k=pts((z.prior if i<4 else R02)/name)
      assert len(k)==len(set(k))==36 and not any(col(q) for q in itertools.combinations(k,3))
      u=max(len(set(p)&q) for q in orbit(k))
      assert u+9<=LIMIT[i]
      d[name]={"overlap_max":u,"upper_within_nine":u+9,"sha256":sha((z.prior if i<4 else R02)/name)}
    o["previous_base_intersections"]=d
 else:
    # Original control datasets are optional; the frozen measured intersections are pinned.
    Q=json.loads((H/"anchor.audit.json").read_text())["previous_base_intersections"]
    assert [Q[k]["overlap_max"] for k in OLD+NEW]==[7,8,11,10,8,10,10]
    for i,n in enumerate(OLD+NEW):
      assert Q[n]["upper_within_nine"]==Q[n]["overlap_max"]+9<=LIMIT[i]
    for n in NEW:
      b=R02/n;assert sha(b)==Q[n]["sha256"]
      assert max(len(set(p)&q) for q in orbit(pts(b)))==Q[n]["overlap_max"]
    o["previous_base_intersections"]=Q
 print(json.dumps(o,indent=2))
if __name__=="__main__":main()
