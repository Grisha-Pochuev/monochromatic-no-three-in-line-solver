#!/usr/bin/env python3
"""Independent R10 scope, feasibility screens and witness check."""
from pathlib import Path
from itertools import combinations
from functools import lru_cache
import hashlib,json,math,re
H=Path(__file__).resolve().parent
R07=H.parent/'2026-12-19-astra-team-r07-construction'
R09=H.parent/'2026-12-19-astra-team-r09-construction'
PINS={
 R07/'away-37.txt':'b9a60c270076d68aa49e5b8e96db5a0b45fc8e6f32354784a1c9af61a6f33619',
 R07/'reverse_repair.cpp':'3bf73e68d1bffb7c28ef31a7244825e3f220441fbacdba423ce172459bc8a645',
 R09/'shell11_kernel.cpp':'1e013c0590d820df0d937629ca43dab6d4985987125c4b3470f64160da047a95',
 R09/'production.audit.json':'89286b2b058315ba2bbdb7bdbb74b1bde1016bd0c50fb417eff20cc79ec0b754',
}
FULL=(1<<37)-1; FIRST=19; DIST=11; N=251
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def points(f):
 p=[tuple(map(int,l.split())) for l in f.read_text().splitlines() if l.strip()]
 assert len(p)==len(set(p))==37 and all(0<=x<24 and 0<=y<24 and not ((x+y)&1) for x,y in p)
 return sorted(p)
def col(g):
 (x,y),(a,b),(c,d)=g
 return x*(b-d)+a*(d-y)+c*(y-b)==0
def bits(m):
 while m:
  b=m&-m;yield b.bit_length()-1;m^=b
def conv(x):
 assert math.isfinite(float(x)) and float(x)>=0
 return float(x)
def main():
 for f,s in PINS.items():assert sha(f)==s
 old=json.loads((R09/'production.audit.json').read_text())
 assert old['shell_only']==DIST and FIRST in old['unresolved_indices'] and FIRST not in old['closed_indices']
 assert sum(r['i']==FIRST and r['status']=='UNKNOWN' for v in old['runs'].values() for r in v.get('rows',()))==1
 a=points(R07/'away-37.txt');S=set(a)
 orig=[t for t in combinations(a,3) if col(t)]
 assert orig==[((0,16),(1,15),(7,9)),((20,10),(21,7),(22,4))]
 old_masks=[sum(1<<a.index(v) for v in t) for t in orig]
 e=[(x,y) for x in range(24) for y in range(24) if not ((x+y)&1) and (x,y) not in S]
 assert len(e)==N and e[FIRST]==(1,23)
 expected=math.comb(N-FIRST-1,DIST-1)
 assert sum(math.comb(N-j-1,DIST-2) for j in range(FIRST+1,N))==expected
 p=(H/'partition-fixture.log').read_text().strip()
 m=re.fullmatch(r'FIXTURE toy_second_slots (\d+) toy_subsets (\d+) first (\d+) raw_second_slots (\d+) jointly_viable_pairs (\d+) possible_raw_additions (\d+)',p)
 assert m
 fs,fl,j,blocks,viable,raw=map(int,m.groups())
 assert fs==sum(math.comb(j,2) for j in range(6,14))
 assert fl==sum(math.comb(j,4) for j in range(6,14)) and j==FIRST and blocks==231 and raw==expected
 assert (H/'kernel-fixture.log').read_text().strip()=='FIXTURES cases 9598 positive 4629 partition_subsets 56 forced 42510 packing_rejected 660 cache_hits 397 triangle_bound_cases 2000 triangle_rejected 82 kernel_high 3930 kernel_leaf 21300'
 assert (H/'scope.txt').read_text().split()==['19','20','250','155','18','mode2']
 # This logic independently derives the negative pair gate from geometric
 # determinants and a branch on a maximum-degree vertex. It does not import
 # the C++ fixture, C++ candidate compatibility, packing or leaf reduction.
 @lru_cache(None)
 def incident(j):
  g=[0]*37
  for x,y in combinations(range(37),2):
   if col((a[x],a[y],e[j])):g[x]|=1<<y;g[y]|=1<<x
  return tuple(g)
 @lru_cache(None)
 def pair(i,j):
  if i>j:return pair(j,i)
  g=tuple(x|y for x,y in zip(incident(i),incident(j)))
  forced=sum(1<<k for k,p in enumerate(a) if col((p,e[i],e[j])))
  cap=DIST-forced.bit_count()
  if cap<0:return False
  @lru_cache(None)
  def cover(live,r):
   if r<0:return False
   best=-1;k=0;neighbors=0
   for v in bits(live):
    nv=g[v]&live;z=nv.bit_count()
    if z>k: k=z;best=v;neighbors=nv
   if not k:return True
   if not r:return False
   v=1<<best
   if cover(live^v,r-1):return True
   return k<=r and cover(live&~(v|neighbors),r-k)
  options=tuple([0] if forced&t else [1<<v for v in bits(t)] for t in old_masks)
  return any(cover(FULL&~(forced|u|v),cap-(u|v).bit_count()) for u in options[0] for v in options[1])
 # Independent check of every fixed first + second pair's gate, and exact
 # tail-capacity conclusion for every branch excluded by candidate count.
 gates={j:pair(FIRST,j) for j in range(FIRST+1,N)}
 assert sum(gates.values())==viable
 log=H/'pair19.log';lines=log.read_text().splitlines()
 assert lines[0]=='START d 11 first 19 1 23 second 20 250 eligible 251 pairs 29321 total_cap 155 subcap 18'
 assert re.fullmatch(r'Ended R10 \S+', (H/'events.log').read_text().splitlines()[-1])
 row_rx=re.compile(r'^second (\d+) (\d+) (\d+) status (EXHAUSTED|UNKNOWN|SAT|TAIL_CAPACITY|PAIR_INFEASIBLE) domain (\d+) nodes (\d+) vc (\d+) pack (\d+) tri (\d+) high (\d+) leaf (\d+) seconds (\S+)$')
 sum_rx=re.compile(r'^END nodes (\d+) vc (\d+) triangles (\d+) elapsed (\S+)$')
 rows=[];total=None;not_run=None;winner=None;checked_capacity=0
 for line in lines[1:]:
  assert total is None
  q=sum_rx.fullmatch(line)
  if q:
   total={'nodes':int(q[1]),'vc':int(q[2]),'tri':int(q[3]),'elapsed':conv(q[4])};continue
  q=re.fullmatch(r'NOT_RUN from (\d+)',line)
  if q:
   assert not_run is None;not_run=int(q[1]);continue
  q=row_rx.fullmatch(line);assert q and not_run is None
  j,x,y=map(int,q.groups()[:3]);s=q[4];dom,n,vc,pack,tri,high,leaf=map(int,q.groups()[4:11])
  assert j==FIRST+1+len(rows) and j<N and (x,y)==e[j] and 0<=dom<=N-1-j
  assert (s=='PAIR_INFEASIBLE')== (not gates[j])
  if s in ('PAIR_INFEASIBLE','TAIL_CAPACITY'):
   assert not any([n,vc,pack,tri,high,leaf])
  if s=='TAIL_CAPACITY':
   c=sum(gates[k] and pair(j,k) and not col((e[FIRST],e[j],e[k])) for k in range(j+1,N))
   assert c==dom and c<DIST-2;checked_capacity+=1
  if s in ('EXHAUSTED','UNKNOWN','SAT'):
   assert dom>=DIST-2 and n>0
  rows.append(dict(j=j,point=[x,y],status=s,domain=dom,nodes=n,vc=vc,pack=pack,tri=tri,high=high,leaf=leaf,seconds=conv(q[12])))
  if s=='SAT':
   assert line==lines[-2]
   W=points(H/'found37.txt')
   assert len(S&set(W))==26 and all(not col(t) for t in combinations(W,3))
   assert sorted(set(W)-S)[:2]==[e[FIRST],e[j]]
   winner={'sha256':sha(H/'found37.txt'),'determinants':math.comb(37,3),'overlap':26}
 assert total is not None and total['elapsed']<=161
 if winner is None:assert not (H/'found37.txt').exists()
 if not_run is not None:assert not_run==FIRST+1+len(rows)
 if not_run is None and not winner:assert len(rows)==231
 for k in 'nodes vc tri'.split():assert sum(r[k] for r in rows)<=total[k]
 excluded={'PAIR_INFEASIBLE','TAIL_CAPACITY','EXHAUSTED'}
 closed=sorted(r['j'] for r in rows if r['status'] in excluded)
 unknown=sorted(r['j'] for r in rows if r['status']=='UNKNOWN')
 remaining=sorted(set(range(FIRST+1,N))-set(closed))
 assert not (set(unknown)&set(closed))
 out=dict(distance=DIST,first=FIRST,first_point=e[FIRST],number_second_slots=231,raw_additions=expected,
          independent_pair_gates_checked=len(gates),ventured_second_slots=len(rows),independently_checked_capacity=checked_capacity,
          counts={s:sum(r['status']==s for r in rows) for s in sorted({r['status'] for r in rows})},
          closed_second_indices=closed,unknown_second_indices=unknown,not_run_from=not_run,
          unresolved_second_indices=remaining,first_19_exhausted=not remaining and winner is None,total=total,
          r09_closed_first_count=len(old['closed_indices']),r10_combined_closed_first_count=len(old['closed_indices'])+(not remaining and winner is None),
          witness=winner,log_sha256=sha(log),rows=rows)
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
