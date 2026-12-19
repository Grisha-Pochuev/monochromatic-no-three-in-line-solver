#!/usr/bin/env python3
"""Alternative profile covering and exact LP certificates for 24x24, board only."""
import argparse,collections,hashlib,itertools as it,json,os,sys,time
from pathlib import Path
import lp_prefix24 as B
D=B.ROOT
P=B.P;I=B.IX;NEED=37
def demand(v,msg):B.demand(v,msg)
def words(key):
 a,b=key.split(" ");k=(tuple(map(int,a)),tuple(map(int,b)))
 demand(list(map(len,k))==[24,23] and all(min(x)>=0 and max(x)<=2 and sum(x)==37 for x in k),'bad profile')
 demand(k[1]>=tuple(reversed(k[1])),'uncanonical diagonal profile')
 F=(B.G[2],B.G[3]);C=[{n:t for n,t in zip(f,k[j])} for j,f in enumerate(F)]
 pinned=(I[0,0],I[23,23]);got=0
 for j,m in enumerate(F):
  for z,g in m.items():
   t=C[j][z];W=B.W[j+2].get(z,0);got+=W*(2-t)
   demand(int(pinned[0] in g)<=t<=min(2,len(g)-int(pinned[1] in g)),'bad corner/profile occupancy')
 demand(got<=101,'invalid diagonal deficit budget')
 return C,got
def matrix(key):
 C,known=words(key)
 rows={};w=B.W;g=B.G;p=B.P
 f=frozenset({I[0,0]});a=set(range(288))-f-{I[23,23]}
 for j in (2,3):
  for u,v in g[j].items():
   if C[j-2][u]==len(f.intersection(v)):a.difference_update(v)
 L,Q=B.lineprep();forced={}
 # Deterministic independent propagation (weighted dynamic branches in C++
 # are NOT assumed). Each condition is a plain integer cardinality interval.
 bounds={}
 for j in range(4):
  for c,v in g[j].items():
   if j>=2:lo=hi=C[j-2][c]
   else:lo,hi=(2 if c in (0,23) else 0),2
   bounds[j,c]=(lo,hi,v)
 while True:
  remove=set();take=set()
  for lo,hi,v in bounds.values():
   s=len(f.intersection(v));q=a.intersection(v)
   if s>hi or s+len(q)<lo:return 'propagated-line-infeasibility',None
   if s==hi:remove.update(q)
   if s+len(q)==lo:take.update(q)
  if remove&take:return 'conflicting-forcing',None
  if not take and not remove:break
  a-=remove
  F0=set(f)
  for i in sorted(take):
   if i not in a:return 'selected-third',None
   if any(Q.get(tuple(sorted((i,j))),frozenset())&F0 for j in F0):return 'selected-third',None
   a.remove(i)
   for j in F0:a-=Q.get(tuple(sorted((i,j))),frozenset())
   F0.add(i)
  f=frozenset(F0)
 fixed=sum(B.EX[i] for i in f)
 loss=sum(w[j].get(c,0)*max(0,2-len(f.intersection(v))-len(a.intersection(v))) for j in (0,1) for c,v in g[j].items())
 rem=165-fixed-known-loss
 if rem<0:return 'fixed-and-unavoidable-defects',None
 old_a=set(a);a={i for i in a if B.EX[i]<=rem};av=tuple(sorted(a))
 target=37-len(f)
 if target<0 or len(av)<target:return 'candidate-count',None
 for j,v in enumerate(L):
  cap=2-len(f.intersection(v));z=tuple(i for i in v if i in a)
  if len(z)>cap:rows[f'u{j}']=(z,[1]*len(z),cap,0)
 for (j,c),(lo,hi,v) in bounds.items():
  F0=len(f.intersection(v));lo-=F0;hi-=F0;z=tuple(i for i in v if i in a)
  if j in (0,1):
   w0=w[j].get(c,0)
   if w0:
    # 'loss' was computed before pruning excess-heavy points. For a
    # specific line use its original unavoidable vacancies only: collecting
    # stronger losses after the deletion would require a new overall check.
    old_vac=max(0,hi-len(set(v)&old_a))
    lo=max(lo,hi-old_vac-rem//w0)
  if hi<0 or lo>len(z):return 'derived-vacancy',None
  if len(z)>hi:rows[f'h{j},{c}']=(z,[1]*len(z),hi,0)
  if lo>0:rows[f'l{j},{c}']=(z,[-1]*len(z),-lo,1)
 z=tuple(i for i in av if B.EX[i]);
 if sum(B.EX[i] for i in z)>rem:rows['expense']=(z,[B.EX[i] for i in z],rem,0)
 return 'matrix',(av,rows,target)
def main():
 a=argparse.ArgumentParser();a.add_argument('action',choices=['solve','replay']);a.add_argument('keys');a.add_argument('--limit',type=int,default=10**9);a.add_argument('--seconds',type=int,default=180);a.add_argument('--per-case',type=float,default=1.0);a.add_argument('--prefix',default='');a.add_argument('--skip-failed',action='store_true');a.add_argument('--shard',default='0/1');t=a.parse_args()
 B.matrix=matrix
 q=Path(t.keys).read_text().splitlines();demand(len(q)==len(set(q)),'duplicate profiles')
 pr=D/'diag-lp-exact.jsonl';at=D/'diag-lp-attempts.jsonl';cert={};fail=set()
 if pr.is_file():
  for s in pr.read_text().splitlines():
   k,z=json.loads(s);demand(k not in cert,'duplicate cert');B.verify(k,z);cert[k]=z
 if t.action=='replay':
  missing=[k for k in q if k not in cert]
  print(json.dumps(dict(profile_coverage=len(q),verified_strict_proofs=len(q)-len(missing),open_profiles=len(missing),first_open=missing[:8])))
  return
 if t.skip_failed and at.is_file():fail={json.loads(s)[0] for s in at.read_text().splitlines()}
 s,n=map(int,t.shard.split('/'));demand(n>0 and 0<=s<n,'bad shard')
 keys=[k for i,k in enumerate(q) if i%n==s and k.startswith(t.prefix) and k not in cert and k not in fail]
 st=time.monotonic();passed=ok=0
 with pr.open('a') as f,at.open('a') as g:
  for k in keys:
   if passed>=t.limit or time.monotonic()-st>=t.seconds:break
   passed+=1
   res=B.optimize(k,t.per_case)
   if res is not None:
    B.verify(k,res);print(json.dumps([k,res],separators=(',',':')),file=f,flush=True);ok+=1
    if ok<=10 or ok%100==0:print('DIAG_LP_CERTIFIED',k,res.get('bound_scaled'),flush=True)
   print(json.dumps([k,res is not None]),file=g,flush=True)
   if passed%100==0:print('DIAG_LP_PROGRESS',passed,ok,len(keys),flush=True)
 print('DIAG_LP_STOP',passed,ok,len(keys),flush=True)
if __name__=='__main__':main()

