#!/usr/bin/env python3
"""Independent no-corner fixed S/D branch proof. No historical cut is used.
The candidate list is scheduling data. Each verified root stands alone."""
from pathlib import Path
from collections import defaultdict,Counter
import functools,hashlib,itertools as it,math,sys,json,time,os
N=37;ALL=(1<<288)-1
P=tuple((x,y)for x in range(24)for y in range(x%2,24,2))
IX={a:i for i,a in enumerate(P)}
def cells(m):
 while m:
  b=m&-m;yield b.bit_length()-1;m^=b
def masks(I):return sum(1<<i for i in I)
def G(fun,v):return masks(i for i,p in enumerate(P)if fun(*p)==v)
X=tuple(G(lambda x,y:x,j)for j in range(24))
Y=tuple(G(lambda x,y:y,j)for j in range(24))
S={x:G(lambda x,y:x+y,x)for x in range(0,47,2)}
D={x:G(lambda x,y:x-y,x)for x in range(-22,23,2)}
CORNERS=(1<<IX[0,0])|(1<<IX[23,23])
EDGE=(X[0],Y[0],X[-1],Y[-1])
AX=[tuple(G(lambda x,y:(x,y)[a]%3,j)for j in range(3))for a in range(2)]
BX=tuple(AX[0][i]&AX[1][j]for i in range(3)for j in range(3))
def line_points():
 all_lines=defaultdict(set)
 for i,((x,y))in enumerate(P):
  for j,(u,v)in enumerate(P[i+1:],i+1):
   a=u-x;b=v-y;g=math.gcd(a,b);a//=g;b//=g;assert a>0 or(a==0 and b>0)
   all_lines[a,b,a*y-b*x].update((i,j))
 t=tuple(sorted({masks(v)for v in all_lines.values()if len(v)>2}))
 assert len(t)==3519 and sum(math.comb(g.bit_count(),3)for g in t)==50120
 return t
LINE=line_points()
def norm(z):s,d=z.split();assert len(s)==24 and len(d)==23 and all(sum(map(int,x))==N and set(x)<={'0','1','2'}for x in(s,d));return s,d
class Root:
 def __init__(self,key):
  self.key=key;ss,dd=norm(key);self.target=tuple(tuple(zip(ax.values(),map(int,w)))for ax,w in((S,ss),(D,dd)))
  self.base=tuple((g,0,2)for g in LINE)+tuple((g,n,n)for a in self.target for g,n in a)+tuple((g,2,2)for g in EDGE)
  Ct=tuple(sum(int(q) for j,q in zip(axis,w)if j%3==v)for axis,w in((S,ss),(D,dd))for v in range(3))
  self.mod=AX[0]+AX[1]+BX
  self.k=[Ct[(i+j)%3]+Ct[3+(i-j)%3]-N for i in range(3)for j in range(3)]
 def propagate(self,f,p,bounds=None):
  ff=f;pp=p;assert not ff&~pp
  b=self.base if bounds is None else self.base+tuple(zip(self.mod,*bounds))
  while True:
   t=u=0
   for g,l,h in b:
    free=g&(pp&~ff);a=(g&ff).bit_count();z=free.bit_count()
    if a>h or a+z<l:return
    if a==h:u|=free
    if a+z==l:t|=free
   if t&u:return
   if not(t or u):return ff,pp
   ff|=t;pp&=~u
 def local(self,f,p,g):
  lo=max((f&g).bit_count(),N-(p&~g).bit_count());hi=min((p&g).bit_count(),N-(f&~g).bit_count())
  for exact in self.target:
   a=b=0
   for h,n in exact:
    i,j=h&g,h&~g
    a+=max((i&f).bit_count(),n-(j&p).bit_count())
    b+=min((i&p).bit_count(),n-(j&f).bit_count())
   lo=max(lo,a);hi=min(hi,b)
  return lo,hi
 def tags(self,f,p,t):
  L=[self.local(f,p,g)for g in self.mod]
  a=[(t+self.k[0]-self.k[3*j])%3 for j in range(3)]
  b=[(-t-self.k[j])%3 for j in range(3)]
  def enum(l,r):
   return [z for z in it.product(*(range(v+(s-v)%3,h+1,3)for (v,h),s in zip(l,r)))if sum(z)==N]
  x=enum(L[:3],a);y=enum(L[3:6],b)
  mn=[N+1]*15;mx=[-1]*15
  for u,v in it.product(x,y):
   w=[u[i]+v[j]+self.k[3*i+j]for i in range(3)for j in range(3)]
   assert all(q%3==0 for q in w)
   w=[q//3 for q in w]
   if any(not l<=k<=h for (l,h),k in zip(L[6:],w)):continue
   for i,q in enumerate((*u,*v,*w)):mn[i]=min(mn[i],q);mx[i]=max(mx[i],q)
  if mx[0]>=0:return tuple(mn),tuple(mx)
 def branch(self,f,p):
  moves=[]
  for a in self.target:
   for g,k in a:
    av=g&(p&~f);r=k-(g&f).bit_count();assert 0<=r<=av.bit_count()
    s=math.comb(av.bit_count(),r)
    if s>1:moves.append((s,av,r))
  if moves:
   s,av,r=min(moves);return [(f|masks(q),(p&~av)|masks(q))for q in it.combinations(cells(av),r)]
 def rows(self,f,p,quotas):
  b=self.base+tuple(zip(self.mod,*quotas));a=p&~f;rows=set()
  for g,l,h in b:
   z=(g&f).bit_count();av=g&a;r=av.bit_count()
   if z+r>h:rows.add((av,1,h-z))
   if z<l:rows.add((av,-1,z-l))
  rows.add((a,1,N-f.bit_count()));rows.add((a,-1,f.bit_count()-N))
  return sorted(rows)
def gap(rows,cert):
 t=[0]*288;rhs=0;seen=set()
 for j,v in cert:
  assert type(j)==type(v)==int and 0<=j<len(rows) and j not in seen and v>0
  seen.add(j);m,s,r=rows[j];rhs+=v*r
  for l in cells(m):t[l]+=v*s
 return sum(min(0,k)for k in t)-rhs
def linear(rows,timeout):
 import numpy as np
 from scipy.sparse import coo_matrix
 from scipy.optimize import linprog
 a=[(j,k,s)for j,(m,s,r)in enumerate(rows)for k in cells(m)]+[(j,288,-1)for j in range(len(rows))]
 j,k,s=zip(*a);A=coo_matrix((s,(j,k)),shape=(len(rows),289)).tocsr()
 z=linprog([0]*288+[1],A_ub=A,b_ub=[p[2]for p in rows],bounds=[(0,1)]*288+[(0,None)],method='highs-ds',options={'time_limit':timeout,'threads':1,'presolve':True})
 if not z.success or z.fun<1e-8:return
 for q in(100,10000,10000000):
  c=[(j,round(q*v))for j,v in enumerate(-z.ineqlin.marginals)if q*v>=.51]
  g=gap(rows,c)
  if g>0:return ['dual',g,c]
def verify_node(R,f,p,t,node):
 maybe=R.tags(f,p,t)
 if maybe is None:assert node==['mod'];return
 z=R.propagate(f,p,maybe)
 if z is None:assert node==['quota'];return
 assert node
 if node[0]=='dual':
  rows=R.rows(*z,maybe);assert len(node)==3 and type(node[1])==int and gap(rows,node[2])==node[1]>0
 else:
  assert node[0]=='split'
  children=R.branch(*z);assert children and len(children)==len(node)-1
  for (ff,pp),c in zip(children,node[1:]):verify_node(R,ff,pp,t,c)
def prove(R,f,p,t,pace,depth,deadline):
 if time.monotonic()>=deadline:return
 maybe=R.tags(f,p,t)
 if maybe is None:return ['mod']
 z=R.propagate(f,p,maybe)
 if z is None:return ['quota']
 cert=linear(R.rows(*z,maybe),pace)
 if cert:return cert
 if depth:
  options=R.branch(*z)
  if options and len(options)<=8:
   results=[]
   for ff,pp in options:
    this=prove(R,ff,pp,t,pace,depth-1,deadline)
    if this is None:return
    results.append(this)
   return ['split',*results]
def start(k):R=Root(k);return R,R.propagate(0,ALL^CORNERS)
def audit(data):
 for k,tree in sorted(data.items()):
  R,z=start(k)
  if z is None:assert tree==['initial'];continue
  assert len(tree)==3
  for t,n in enumerate(tree):verify_node(R,*z,t,n)
def ordered(keys,budget):
 def try_cost(k):
  R,z=start(k)
  if z is None:return (-1,0,k)
  b=R.branch(*z);return ((z[1]&~z[0]).bit_count(),len(b)if b else 1,k)
 return [k for _,_,k in sorted(try_cost(k)for k in keys)[:budget]]
def main():
 method,ledger=sys.argv[1:3];p=Path(ledger)
 a=json.loads(p.read_bytes())if p.exists()else {}
 assert sys.flags.optimize==0
 audit(a)
 if method=='verify':print('INDEPENDENT GEOMETRIC REPLAY',len(a),hashlib.sha256(p.read_bytes()).hexdigest());return
 q=Path(sys.argv[3]).read_text().splitlines();who=sys.argv[4];num=int(sys.argv[5]);per=float(sys.argv[6]);dur=float(sys.argv[7]);dep=int(sys.argv[8]);t0=time.monotonic()
 keys=ordered(set(q)-set(a),num)if who=='narrow'else [k for k in q if k not in a][:num]
 for k in keys:
  if time.monotonic()-t0>=dur:break
  A,z=start(k);t=time.monotonic()
  if z is None:tcs=['initial']
  else:
   tcs=[]
   for tag in range(3):
    v=prove(A,*z,tag,per,dep,min(t0+dur,t+max(2,per*24)))
    if v is None:break
    tcs.append(v)
   if len(tcs)<3:
    print(k,'OPEN','verified partial tags this attempt',len(tcs),flush=True);continue
  audit({k:tcs});a[k]=tcs
  tmp=p.with_suffix('.partial');tmp.write_text(json.dumps(a,sort_keys=True,separators=(',',':'))+'\n');os.replace(tmp,p)
  print(k,'CLOSED','elapsed',round(time.monotonic()-t,3),flush=True)
 print('INDEPENDENT SO FAR',len(a),flush=True)
if __name__=='__main__':main()
