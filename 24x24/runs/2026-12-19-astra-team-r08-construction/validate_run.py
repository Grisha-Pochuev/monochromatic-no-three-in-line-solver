#!/usr/bin/env python3
"""Check exact least-exterior shards and any complementary bounded run."""
import hashlib,itertools,json,math,re
from pathlib import Path
H=Path(__file__).resolve().parent
R07=H.parent/"2026-12-19-astra-team-r07-construction"
SEED="b9a60c270076d68aa49e5b8e96db5a0b45fc8e6f32354784a1c9af61a6f33619"
DEPENDENCY="3bf73e68d1bffb7c28ef31a7244825e3f220441fbacdba423ce172459bc8a645"
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pts(p):return {tuple(map(int,l.split())) for l in p.read_text().splitlines() if l.strip()}
def col(T):
 (x,y),(a,b),(c,d)=T;return (a-x)*(d-y)==(c-x)*(b-y)
def main():
 seed=R07/"away-37.txt";assert digest(seed)==SEED and digest(R07/"reverse_repair.cpp")==DEPENDENCY
 P=pts(seed);assert len(P)==37
 triples=[list(g) for g in itertools.combinations(sorted(P),3) if col(g)]
 assert triples==[[(0,16),(1,15),(7,9)],[(20,10),(21,7),(22,4)]]
 E=[(x,y) for x in range(24) for y in range(24) if (x+y)%2==0 and (x,y) not in P]
 assert len(E)==251
 fixture=(H/"fixtures.log").read_text().strip()
 m=re.fullmatch(r"FIXTURES cases (\d+) positive (\d+) partition_subsets (\d+) forced (\d+) packing_rejected (\d+) cache_hits (\d+)",fixture)
 assert m is not None
 v=list(map(int,m.groups()));assert v[0]>=7000 and 0<v[1]<v[0] and v[2]==56 and all(v[3:])
 p=H/"shell10.log";L=p.read_text().splitlines()
 header=re.fullmatch(r"START d 10 indices (\d+) (\d+) eligible (\d+) pairs (\d+)",L[0]);assert header
 start,end,q,edges=map(int,header.groups())
 assert (start,end)==(0,250) and q<=251 and edges<=math.comb(q,2)
 rows=[];seen=set()
 for line in L[1:]:
   if line.startswith("NOT_RUN") or line.startswith("END"):break
   m=re.fullmatch(r"first (\d+) coordinate (\d+) (\d+) status (PRUNED|EXHAUSTED|UNKNOWN|SAT) nodes (\d+) vc (\d+) memo (\d+) packing (\d+) forced (\d+) seconds (\S+)",line)
   if not m:raise AssertionError(line)
   i,x,y=int(m[1]),int(m[2]),int(m[3]);status=m[4]
   assert i==len(rows) and i not in seen and (x,y)==E[i]
   seen.add(i);nodes,vc,cache,packed,forced=map(int,m.groups()[4:9])
   if status=="PRUNED":assert nodes==vc==cache==packed==forced==0
   rows.append({"i":i,"xy":[x,y],"status":status,"nodes":nodes,"vc":vc,"cache_hits":cache,"packing_prunes":packed,"forced_added":forced})
   if status in ("UNKNOWN","SAT"):break
 tail=next((x for x in L if x.startswith("END ")),None)
 closed=[r["i"] for r in rows if r["status"] in ("PRUNED","EXHAUSTED")]
 open_=sorted(set(range(251))-set(closed));assert closed==list(range(len(closed)))
 winners={}
 for f in H.glob("*.37.txt"):
   A=pts(f);assert len(A)==37 and all(0<=x<24 and 0<=y<24 and (x+y)%2==0 for x,y in A)
   assert not any(col(z) for z in itertools.combinations(A,3)) and len(P&A)==27
   winners[f.name]={"sha256":digest(f),"exact_overlap":27,"triple_determinants":7770}
 p2=H/"forward.log";second={}
 if p2.is_file():
   lines=p2.read_text().splitlines();i=int((H/"forward.floor.txt").read_text())
   assert i==len(closed)
   second={"sha256":digest(p2),"first_unresolved_index":i}
   for l in lines:
     m=re.fullmatch(r"d 10 deletion_masks (\d+) expected (\d+) capacity_pass (\d+) completion_nodes (\d+) max_candidates (\d+) seconds (\S+) status (EXHAUSTED|UNKNOWN|SAT)",l)
     if not m:continue
     n,w=int(m[1]),int(m[2]);assert w==math.comb(37,10)-2*math.comb(34,10)+math.comb(31,10) and n<=w
     if m[7]=="EXHAUSTED":assert n==w
     second.update({"actual":n,"expected":w,"status":m[7]})
 full=(len(closed)==251 or second.get("status")=="EXHAUSTED") and not winners
 print(json.dumps({"radius_only":10,"seed_hash":SEED,"upstream_reverse_source_hash":DEPENDENCY,
   "fixture_cases":v[0],"fixture_partitions":v[2],"eligible_exteriors":q,"compatible_pairs":edges,"first_shards_closed_by_packed":len(closed),
   "unknown_or_unrun_by_packed":open_,"unresolved_first_indices_after_both":[] if full else open_,
   "summed_prefix_nodes":sum(r["nodes"] for r in rows),"memo_hits_excluding_presolve":sum(r["cache_hits"] for r in rows),
   "packing_drops_excluding_presolve":sum(r["packing_prunes"] for r in rows),
   "first_complete_log":tail,"forward_verify":second,"fully_exhausted_d10":full,
   "actual_37":winners,"source_log_sha256":digest(p),"shards":rows},indent=2))
if __name__=="__main__":main()
