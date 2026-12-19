#!/usr/bin/env python3
"""All-two/no-corner R11. Explicit finite convex hull of coupled nonnegative
mod-3 census values, with selector-conditional physical cell bounds.
The verifier never imports an LP solver and never reads the old whitelist."""
import root_quota_plus as B
from pathlib import Path
import collections,hashlib,itertools as it,math,sys,time,json,os
G=B.G
def options(R,f,p,t):
 scope=[R.local(f,p,g)for g in R.mod];N=G.N
 # 3*m_ij = Ax_i+Ay_j+S_(i+j)+D_(i-j)-N. The t tag is Ax_0 mod 3.
 ru=[(t+R.k[0]-R.k[3*j])%3 for j in range(3)]
 rv=[(-t-R.k[j])%3 for j in range(3)]
 def along(B,c):
  return [u for u in it.product(*(range(lo+(q-lo)%3,hi+1,3)for (lo,hi),q in zip(B,c)))if sum(u)==N]
 all_counts=[]
 for x,y in it.product(along(scope[:3],ru),along(scope[3:6],rv)):
  z=[x[i]+y[j]+R.k[3*i+j]for i in range(3)for j in range(3)]
  assert all(q%3==0 for q in z)
  z=[q//3 for q in z]
  if all(l<=v<=h for (l,h),v in zip(scope[6:],z)):
   u=tuple((*x,*y,*z))
   assert sum(z)==N
   all_counts.append(u)
 assert len(set(all_counts))==len(all_counts)
 return all_counts
def model(R,f,p,t,leaf_type):
 # All verified child models retain the caller's literal box.
 raw=options(R,f,p,t)
 O=[]
 for w in raw:
  if leaf_type==1:
   u=R.propagate(f,p,(w,w))
  else:u=(f,p)
  if u is not None:O.append((w,*u))
 if not O:return None,len(raw)
 f0=G.ALL;p0=0
 for _,fu,pu in O:f0&=fu;p0|=pu
 assert f&~f0==f0&~p0==p0&~p==0
 av=list(G.cells(p0&~f0));ix={p:i for i,p in enumerate(av)};m=len(av)
 row=set()
 def put(v,b):
  v=tuple(sorted((i,x)for i,x in v if x))
  assert len(v)==len(set(i for i,_ in v))and type(b)==int
  row.add((v,b))
 def eq(v,b):
  put(v,b);put([(i,-u)for i,u in v],-b)
 def group(g,s):return [(ix[j],s)for j in G.cells(g&(p0&~f0))]
 for g,l,h in R.base:
  z=(g&f0).bit_count();C=group(g,1);u=len(C)
  if z+u>h:put(C,h-z)
  if z<l:put([(i,-s)for i,s in C],z-l)
 eq([(m+i,1)for i,_ in enumerate(O)],1)
 for j,g in enumerate(R.mod):
  z=(g&f0).bit_count();C=group(g,1)
  eq(C+[(m+i,-w[j])for i,(w,_,_)in enumerate(O)],-z)
 if leaf_type==1:
  for j in av:
   g=1<<j
   present=[m+i for i,(_,f,p)in enumerate(O)if f&g]
   missing=[m+i for i,(_,f,p)in enumerate(O)if not p&g]
   if present:put([(ix[j],-1),*((s,1)for s in present)],0)
   if missing:put([(ix[j],1),*((s,1)for s in missing)],1)
 return (m+len(O),sorted(row),f0,p0,len(O)),len(raw)
def gap(D,cert):
 n,rows,*_=D;t=[0]*n;b=0;seen=set()
 for j,v in cert:
  assert type(j)==type(v)==int and 0<=j<len(rows) and j not in seen and v>0
  seen.add(j);P,r=rows[j];b+=v*r
  for i,q in P:t[i]+=v*q
 return sum(min(0,k)for k in t)-b
def discover(M,seconds):
 import numpy as np
 from scipy.sparse import coo_matrix
 from scipy.optimize import linprog
 n,rows,*_=M
 col=[(j,i,s)for j,(v,_)in enumerate(rows)for i,s in v]+[(j,n,-1)for j in range(len(rows))]
 j,i,s=zip(*col);A=coo_matrix((s,(j,i)),shape=(len(rows),n+1)).tocsr()
 z=linprog([0]*n+[1],A_ub=A,b_ub=[r for _,r in rows],bounds=[(0,1)]*n+[(0,None)],method='highs-ds',options={'time_limit':seconds,'threads':1,'presolve':True})
 if not z.success or z.fun<1e-8:return
 for q in (100,10000,10000000):
  c=[(j,round(q*v))for j,v in enumerate(-z.ineqlin.marginals)if q*v>=.51]
  g=gap(M,c)
  if g>0:return g,c
def bounds(R,f,p,t,style):return model(R,f,p,t,style)
def walk(R,f,p,t,node):
 assert isinstance(node,list)and len(node)>=2
 kind,v,*parts=node;assert type(v)==int and v in(0,1)
 M,n=bounds(R,f,p,t,v)
 if M is None:assert kind=='empty'and parts==[n];return
 if kind=='dual':
  assert len(parts)==2 and type(parts[0])==int and gap(M,parts[1])==parts[0]>0
 else:
  assert kind=='split'
  opts=R.branch(M[2],M[3]);assert opts and len(opts)==len(parts)
  for (ff,pp),q in zip(opts,parts):walk(R,ff,pp,t,q)
def generate(R,f,p,t,v,seconds,d,until,N):
 if time.monotonic()>=until:return
 M,num=bounds(R,f,p,t,v)
 N['models']+=1;N['arith']+=num;N['maximum-arith']=max(N['maximum-arith'],num)
 if M is None:N['empty']+=1;return ['empty',v,num]
 N['propagated-vectors']+=M[4];N['max-vectors']=max(N['max-vectors'],M[4])
 u=discover(M,seconds)
 if u is not None:N['farkas']+=1;return ['dual',v,*u]
 if not d:return
 opts=R.branch(M[2],M[3])
 if not opts or len(opts)>8:return
 result=[]
 for a,b in opts:
  y=generate(R,a,b,t,v,seconds,d-1,until,N)
  if y is None:return
  result.append(y)
 return ['split',v,*result]
def audit(data):
 for k,tree in sorted(data.items()):
  R,fixed=G.start(k)
  if fixed is None:assert tree==['initial'];continue
  assert len(tree)==3
  for t,c in enumerate(tree):walk(R,*fixed,t,c)
def write_atomic(p,v):
 x=p.with_suffix('.partial');x.write_text(json.dumps(v,sort_keys=True,separators=(',',':'))+'\n');os.replace(x,p)
def main():
 method,out=sys.argv[1:3];z=Path(out);assert sys.flags.optimize==0
 C=json.loads(z.read_bytes())if z.exists()else {}
 audit(C)
 if method=='verify':print('R11 JOINT CENSUS REPLAY',len(C),hashlib.sha256(z.read_bytes()).hexdigest());return
 if method=='inspect':
  A=collections.Counter()
  for k,tr in C.items():
   W=list(tr);M=collections.Counter()
   while W:
    u=W.pop();M[u[0]]+=1
    if u[0]=='split':W.extend(u[2:])
   A.update(M);print(k,dict(M))
  print('TOTAL',len(C),dict(A));return
 q,style,num,secs,duration,depth=sys.argv[3:9];v=int(style);d=int(depth);ms=int(num);seconds=float(secs);duration=float(duration)
 L=list(Path(q).read_text().splitlines());assert len(set(L))==len(L)
 start=time.monotonic();tests=0;A=collections.Counter();scope=set()
 for k in L:
  if tests>=ms or time.monotonic()>=start+duration:break
  if k in C:continue
  R,z0=G.start(k);t0=time.monotonic();w=[];N=collections.Counter();tests+=1;scope.add(k)
  if z0 is not None:
   for t in range(3):
    ret=generate(R,*z0,t,v,seconds,d,min(t0+max(2,seconds*32),start+duration),N)
    if ret is None:break
    w.append(ret)
  else:w=['initial']
  solved=z0 is None or len(w)==3
  if solved:audit({k:w});C[k]=w;write_atomic(z,C)
  A.update(N);print(k,'CLOSED'if solved else'OPEN',len(w),'tags',dict(N),'elapsed',round(time.monotonic()-t0,3),flush=True)
 if not z.exists():write_atomic(z,C)
 print('R11 DISCOVERY',tests,'verified total',len(C),'stats',dict(A),flush=True)
 print('R11 attempted SHA256',hashlib.sha256(''.join(i+'\n'for i in sorted(scope)).encode()).hexdigest(),flush=True)
if __name__=='__main__':main()
