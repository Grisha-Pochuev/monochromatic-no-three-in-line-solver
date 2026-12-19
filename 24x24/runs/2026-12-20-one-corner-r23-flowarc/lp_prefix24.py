#!/usr/bin/env python3
"""One-corner pinned-prefix LP: optional floating discovery, pure integer replay.

Valid inequality system: physical primitive-line caps, exact two on four
edges (lower/upper), weighted vacancies implied by Cohen's cover, excess
budget and pairwise exclusions when excess or known vacancies require.
Only signed scales and checked integer bounds are accepted.
"""
from pathlib import Path
from collections import Counter, defaultdict
from functools import lru_cache
import argparse, itertools as it, json, math, sys, os, time
ROOT=Path(__file__).resolve().parent
P=tuple((x,y) for x in range(24) for y in range(x%2,24,2))
IX={p:i for i,p in enumerate(P)}
ALL=set(range(288))
ECO=[IX[0,0],IX[23,23]]
F=(lambda x,y:x,lambda x,y:y,lambda x,y:x+y,lambda x,y:x-y)
E=[frozenset(i for i,(x,y) in enumerate(P) if f(x,y)) for f in (lambda x,y:x==0,lambda x,y:y==0,lambda x,y:x==23,lambda x,y:y==23)]
need=37
def demand(ok,msg):
 if not ok: raise ValueError(msg)
W0=json.loads((ROOT/'pinned_upper/dual_certificates.json').read_bytes())['certificates'][0]
W=[dict(enumerate(W0[k])) if isinstance(W0[k],list) else {int(q):w for q,w in W0[k].items()} for k in ('x_weights','y_weights','sum_weights','difference_weights')]
EX=[sum(w.get(f(*p),0) for w,f in zip(W,F))-213 for p in P]
G=[{k:tuple(i for i,p in enumerate(P) if f(*p)==k) for k in sorted({f(*p) for p in P})} for f in F]
demand(len(P)==288 and min(EX)>=0 and sum(w for T in W for w in T.values())*2==8046 and EX[ECO[0]]==64,'bad weights')
@lru_cache(maxsize=1)
def lineprep():
 L=set()
 # Pair directions, unlike the C++ projection engine's explicit normal loops.
 def primitive(ax,ay,bx,by):
  dx,dy=bx-ax,by-ay;g=math.gcd(dx,dy);a,b=dy//g,-dx//g
  if (a,b)<(0,0):a,b=-a,-b
  return a,b,a*ax+b*ay
 primary=defaultdict(set)
 for i,j in it.combinations(range(288),2):primary[primitive(*P[i],*P[j])].update((i,j))
 for v in primary.values():
  if len(v)>2:L.add(tuple(sorted(v)))
 L=tuple(sorted(L));demand(len(L)==3519,'line geometry')
 pairs={}
 for L0 in L:
  for i,j in it.combinations(L0,2):
   demand((i,j) not in pairs,'duplicate pair');pairs[i,j]=frozenset(L0)-{i,j}
 return L,pairs
def scopes(key):
 z=key.split(':');demand(z[0] in ('A','R','F'),'bad scope')
 p=tuple(map(int,z[1].split(',')))
 demand(len(p)=={'A':2,'R':4,'F':6}[z[0]],'bad scope length')
 a,b=p[:2];demand(a in range(2,23,2) and b in range(2,a+1,2),'nonnormal adjacent edges')
 fixed={IX[0,0],IX[0,a],IX[b,0]}
 known={0,1}
 if len(p)>=4:
  rn,rs=p[2:4];demand(rn in range(1,22,2) and rs in range(rn+2,22,2),'bad right pair')
  fixed.update((IX[23,rn],IX[23,rs]));known.add(2)
 if len(p)==6:
  tn,ts=p[4:];demand(tn in range(1,22,2) and ts in range(tn+2,22,2),'bad top pair')
  demand(a>b or (rn,rs)>=(tn,ts),'noncanonical transpose representative')
  fixed.update((IX[tn,23],IX[ts,23]));known.add(3)
 return tuple(sorted(fixed)),known
def decode(f):
 cells=[P[i] for i in f]
 a=next(y for x,y in cells if x==0 and y);b=next(x for x,y in cells if y==0 and x)
 r=sorted(y for x,y in cells if x==23);t=sorted(x for x,y in cells if y==23)
 p=[a,b,*r,*t]
 return tuple(f'{ty}:'+','.join(map(str,p[:c])) for ty,c in zip('ARF',(2,4,6)))
def matrix(key):
 colls,pairs=lineprep()
 fixed,known=scopes(key);f=frozenset(fixed)
 a=set(ALL)-f-{ECO[1]}
 for j in known:a-=E[j]
 for i,j in it.combinations(fixed,2):
  third=pairs.get((i,j),frozenset())
  if third&f:return 'collinear-frame',None
  a-=third
 loss=165-sum(EX[i] for i in f)
 if loss<0:return 'fixed-excess',None
 a={i for i in a if EX[i]<=loss}
 # At most two on EACH weighted line. Derived mandatory vacancies found
 # even with one- and two-site diagonal lines, never treating them as empty.
 unavoidable=[];lower=[]
 for d in range(4):
  for k,g in G[d].items():
   w=W[d].get(k,0)
   if not w:continue
   n=len(a.intersection(g));r=2-len(f.intersection(g))
   u=max(0,r-n);unavoidable.append(u*w);lower.append((d,k,g,w,r,u))
 lost=sum(unavoidable)
 if loss<lost:return 'unavoidable-defect',None
 left=loss-lost;target=need-len(f)
 if len(a)<target:return 'candidate-count',None
 av=tuple(sorted(a));rows={}
 for k,g in enumerate(colls):
  r=2-len(f.intersection(g));z=tuple(i for i in g if i in a)
  if len(z)>r:rows[f'u{k}']=(z,[1]*len(z),r,0)
 # Essential edge lower bounds; saturated boundary lines stay exact two.
 for k,g in enumerate(E):
  t=2-len(g&f);z=tuple(sorted(g&a))
  if len(z)<t:return 'edge-underflow',None
  if t:rows[f'e{k}']=(z,[-1]*len(z),-t,1)
 for d,k,g,w,r,u in lower:
  m=r-u-left//w
  if m<=0:continue
  z=tuple(i for i in g if i in a)
  if len(z)<m:return 'line-underflow',None
  rows[f'l{d}_{k}']=(z,[-1]*len(z),-m,1)
 z=tuple(i for i in av if EX[i])
 # This is actually stronger than simply bounding total excess: the
 # unavoidable geometric vacancies have already consumed 'lost'.
 if sum(EX[i] for i in z)>left:rows['expense']=(z,[EX[i] for i in z],left,0)
 # Perspective lower bounds: one extra point can force one or two places
 # in a priced line to be occupied. The default off leaves these optional.
 return 'matrix',(av,rows,target)
def verify(key,out):
 typ,m=matrix(key)
 if typ!='matrix':
  demand(out==dict(kind='replay_impossibility',reason=typ),'changed immediate cutoff')
  return True
 a,r,goal=m;S=out.get('scale')
 demand(out.get('kind')=='integer_maximum_cardinality' and type(S) is int and S>0,'bad certificate type')
 V={i:S for i in a};bound=0;seen=set()
 for k,u in out['multipliers']:
  demand(k in r and k not in seen and type(u) is int and u>=0,'bad certificate row '+str(k));seen.add(k)
  ii,v,b,_=r[k];bound+=b*u
  for i,t in zip(ii,v):V[i]-=t*u
 # Input is the true unsoftened geometric model. Soft variables are an
 # optimization device only, and are omitted from this exact replay.
 bound+=sum(max(0,x) for x in V.values())
 demand(bound==out['bound_scaled'] and bound<goal*S,'non-strict dual')
 return True
def optimize(key,lim=3.0):
 typ,m=matrix(key)
 if typ!='matrix':return dict(kind='replay_impossibility',reason=typ)
 a,r,goal=m
 import numpy as np
 from scipy.sparse import csr_matrix
 from scipy.optimize import linprog
 ix={v:i for i,v in enumerate(a)};rr=[];cc=[];dd=[];bb=[];soft=0
 labels=list(r)
 for j,(k,(ii,v,z,t)) in enumerate(r.items()):
  rr.extend([j]*len(v));cc.extend(ix[i] for i in ii);dd.extend(v);bb.append(z)
  if t:
   rr.append(j);cc.append(len(a)+soft);dd.append(-1);soft+=1
 if not r:return None
 A=csr_matrix((dd,(rr,cc)),shape=(len(r),len(a)+soft),dtype=float)
 # With these explicit soft variables, all-zero plus soft slack is feasible.
 res=linprog([-1.0]*len(a)+[64.0]*soft,A_ub=A,b_ub=bb,bounds=[(0,1)]*len(a)+[(0,None)]*soft,method='highs-ds',options={'time_limit':lim})
 if res.status!=0:return None
 for S in (10000,10000000):
  raw=[(k,max(0,int(round(-float(v)*S)))) for k,v in zip(labels,res.ineqlin.marginals)]
  cv={i:S for i in a};B=0;y=[]
  for k,v in raw:
   if not v:continue
   y.append((k,v));ii,t,z,_=r[k];B+=z*v
   for i,w in zip(ii,t):cv[i]-=w*v
  B+=sum(max(0,w) for w in cv.values())
  if B<goal*S:return dict(kind='integer_maximum_cardinality',scale=S,bound_scaled=B,multipliers=y)
 return None
def parse_rows(file):
 pp=Path(file);q=[list(map(int,l.split(','))) for l in pp.read_text().splitlines() if l.strip()]
 demand(all(len(z)==7 and z==sorted(set(z)) and z[0]==0 for z in q),'bad key table')
 out=[decode(x) for x in q];demand(len({x[-1] for x in out})==len(out),'duplicate frame')
 return out
def main(argv=None):
 p=argparse.ArgumentParser();p.add_argument('action',choices=['solve','replay']);p.add_argument('scope',choices=['adjacent','right','full']);p.add_argument('keys');p.add_argument('--prefix',default='');p.add_argument('--limit',type=int,default=10**9);p.add_argument('--seconds',type=int,default=180);p.add_argument('--per-case',type=float,default=2.0);p.add_argument('--proof-log',default='lp-proofs.jsonl');p.add_argument('--attempt-log',default='lp-attempts.jsonl');p.add_argument('--skip-failed',action='store_true');p.add_argument('--shard',default='0/1');a=p.parse_args(argv)
 pts=parse_rows(a.keys);l=ROOT/a.proof_log;j=ROOT/a.attempt_log
 old={};done=set()
 if l.exists():
  for s in l.read_text().splitlines():
   k,q=json.loads(s);demand(k not in old,'duplicate proof '+k)
   verify(k,q);old[k]=q
 if a.action=='replay':
  remain=[row[-1] for row in pts if not any(k in old for k in row)]
  counted=Counter(next((z[0] for z in row if z in old),'open') for row in pts)
  print(json.dumps(dict(input_frames=len(pts),valid_proofs=len(old),unique_coverage=dict(counted),remaining_frames=len(remain),sample=remain[:8])))
  return
 if a.skip_failed and j.exists():done={json.loads(s)[0] for s in j.read_text().splitlines()}
 ix={'adjacent':0,'right':1,'full':2}[a.scope]
 fd=Counter(row[ix] for row in pts if row[ix].startswith(a.prefix) and not any(k in old for k in row))
 ra,n=map(int,a.shard.split('/'));demand(n>0 and 0<=ra<n,'bad shard')
 keys=[k for i,k in enumerate(sorted(fd,key=lambda k:(-fd[k] if ix<2 else fd[k],k))) if i%n==ra and k not in done]
 cl=0;passed=0;st=time.monotonic()
 with l.open('a') as f,j.open('a') as g:
  for k in keys:
   if (time.monotonic()-st)>a.seconds or passed>=a.limit:break
   passed+=1;res=optimize(k,a.per_case)
   if res is not None:
    verify(k,res);print(json.dumps([k,res],separators=(',',':')),file=f,flush=True)
    cl+=1;print('LP_EXACT',k,fd[k],res['kind'],res.get('bound_scaled'),flush=True)
   print(json.dumps([k,res is not None,fd[k]]),file=g,flush=True)
   if passed%40==0:print('LP_PROGRESS',passed,cl,len(keys),flush=True)
 print('LP_BUDGET_COMPLETE',passed,cl,len(keys),flush=True)
if __name__=='__main__':main()

