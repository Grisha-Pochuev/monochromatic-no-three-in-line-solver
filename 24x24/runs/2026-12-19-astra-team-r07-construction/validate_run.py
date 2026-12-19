#!/usr/bin/env python3
"""Check all completed countable shells and any exact geometric witness."""
import hashlib,itertools,json,math,re
from pathlib import Path
from seed_audit import H,pts,col,sha
def main():
 a=json.loads((H/"anchor.audit.json").read_text());p=pts(H/"away-37.txt")
 assert len(p)==len(set(p))==37 and a["sha256"]==sha(H/"away-37.txt")
 hist=[]
 for l in (H/"native.log").read_text().splitlines():
   m=re.match(r"^d (\d+) deletion_masks (\d+) expected (\d+) capacity_pass (\d+) completion_nodes (\d+) max_candidates (\d+) seconds ([^ ]+) status (EXHAUSTED|UNKNOWN|SAT)$",l)
   if not m:continue
   d,n,e,c,k,f=map(int,m.groups()[:6]);st=m.group(8)
   assert d==len(hist) and e==a["expected_delete_masks_through_9"][d]
   assert n<=e and c<=n
   if st=="EXHAUSTED":assert n==e
   hist.append({"d":d,"counted":n,"expected":e,"capacity_pass":c,"completion_nodes":k,"max_candidates":f,"status":st,"seconds":float(m.group(7))})
 native_radius=max((z["d"] for z in hist if z["status"]=="EXHAUSTED"),default=-1)
 reverse=[]
 F=H/"reverse.log"
 if F.is_file():
  for l in F.read_text().splitlines():
    m=re.match(r"^d (\d+) universe (\d+) pairs (\d+) nodes (\d+) cover calls (\d+) seconds ([^ ]+) status (EXHAUSTED|UNKNOWN|SAT)$",l)
    if not m:continue
    d,n,pa,no,vc=map(int,m.groups()[:5]);st=m.group(7)
    assert d==len(reverse)+2 and n<=251 and pa<=n*(n-1)//2
    reverse.append({"d":d,"universe":n,"pairs":pa,"nodes":no,"cover_calls":vc,"status":st,"seconds":float(m.group(6))})
 rr=max((z["d"] for z in reverse if z["status"]=="EXHAUSTED"),default=1 if F.is_file() else -1)
 hits={}
 for f in H.glob("*.37.txt"):
   q=pts(f)
   assert len(q)==len(set(q))==37 and all(0<=x<24 and 0<=y<24 for x,y in q)
   assert len({(x+y)%2 for x,y in q})==1 and not any(col(c) for c in itertools.combinations(q,3))
   d=37-len(set(p)&set(q));assert d>native_radius and d>rr
   hits[f.name]={"sha256":sha(f),"distance":d,"exact_triple_checks":7770}
 common=min(native_radius,rr)
 print(json.dumps({"native_radius":native_radius,"independent_radius":rr,"both_radius":common,
  "max_overlap_if_actual_37":36-common if common>=0 else None,"native_delete_masks_completed":sum(z["counted"] for z in hist if z["status"]=="EXHAUSTED"),
  "native_sha256":sha(H/"native.log"),"native":hist,
  "independent_sha256":sha(F) if F.is_file() else None,"independent":reverse,"actual_37":hits,
  "scope":"only this fixed 37-cell geometric anchor, or its board isometries"},indent=2))
if __name__=="__main__":main()
