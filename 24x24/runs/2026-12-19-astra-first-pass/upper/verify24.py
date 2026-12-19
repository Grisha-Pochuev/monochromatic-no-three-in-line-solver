#!/usr/bin/env python3
"""Independent integer-only replay. No scientific package or solver; no input beyond this directory."""
from pathlib import Path
from math import gcd
from itertools import combinations
from collections import Counter
import gzip,json,sys,ast,time
ROOT=Path(__file__).parent
P=tuple((x,y) for x in range(24) for y in range(x%2,24,2)); I={p:i for i,p in enumerate(P)}
R=set()
def inside(x,y):return 0<=x<24 and 0<=y<24
for dx0 in range(24):
 for dy0 in range(-23,24):
  if not (dx0 or dy0>0) or gcd(dx0,dy0)!=1:continue
  # Shortest displacement preserving the selected colour.
  f=2 if (dx0+dy0)%2 else 1;dx=f*dx0;dy=f*dy0
  for x,y in P:
   if inside(x-dx,y-dy) or not inside(x+2*dx,y+2*dy):continue
   row=[]
   while inside(x,y):row.append(I[x,y]);x+=dx;y+=dy
   R.add(tuple(sorted(row)))
R=sorted(R);assert len(P)==288 and len(R)==3519
M=[sum(1<<i for i in r) for r in R];allmask=(1<<288)-1
E=[R.index(tuple(i for i,(x,y) in enumerate(P) if x==0)),R.index(tuple(i for i,(x,y) in enumerate(P) if y==0)),R.index(tuple(i for i,(x,y) in enumerate(P) if x==23)),R.index(tuple(i for i,(x,y) in enumerate(P) if y==23))]
baseW=[]; inp=json.load(open(ROOT/'dual_certificates.json'))['certificates'][0]
def weight(row):
 a,b=P[row[0]],P[row[1]]
 for f,key in [(lambda p:p[0],'x_weights'),(lambda p:p[1],'y_weights'),(sum,'sum_weights'),(lambda p:p[0]-p[1],'difference_weights')]:
  if f(a)==f(b):
   table=inp[key];return table[f(a)] if isinstance(table,list) else table.get(str(f(a)),0)
 return 0
for k,row in enumerate(R):
 v=weight(row)
 if v:baseW.append((k,v))
assert sum(2*v for _,v in baseW)==8046
cover=[0]*288
for k,v in baseW:
 for i in R[k]:cover[i]+=v
assert min(cover)>=213 and 8046-213*37==165
def bits(m):
 while m:
  a=m&(-m);yield a.bit_length()-1;m^=a
def clone(b):return [b[0][:],b[1][:],b[2],b[3]]
def select(b,k,idx):
 m=sum(1<<i for i in idx);assert m&M[k]==m
 b[2]|=m;b[3]&=~(M[k]^m)
def prop(b):
 L,U,lo,hi=b
 if any(a>z for a,z in zip(L,U)):return False
 while True:
  if lo&~hi or lo.bit_count()>37 or hi.bit_count()<37:return False
  newlo=lo;newhi=hi
  for k,m in enumerate(M):
   if L[k]==0 and U[k]==2 and not m&lo:continue
   a=(m&lo).bit_count();z=(m&hi).bit_count()
   if a>U[k] or z<L[k]:return False
   if a==U[k]:newhi&=~(m&~lo)
   if z==L[k]:newlo|=m&hi
  if lo.bit_count()==37:newhi&=lo
  if hi.bit_count()==37:newlo|=hi
  if (newlo,newhi)==(lo,hi):b[2:]=[lo,hi];return True
  lo,hi=newlo,newhi
def dual(b,ws,scale=10**6):
 assert scale>0 and all(isinstance(v,int)and 0<=k<len(R) for k,v in ws) and len(ws)==len({k for k,v in ws})
 L,U,lo,hi=b;coef=[scale]*288;z=0
 for k,v in ws:
  z+=v*(U[k] if v>=0 else L[k])
  for i in R[k]:coef[i]-=v
 for i in bits(hi&~lo):z+=max(0,coef[i])
 for i in bits(lo):z+=coef[i]
 slack=z-37*scale
 if slack<0:return False
 for k,v in ws:
  if v>0:L[k]=max(L[k],U[k]-slack//v)
  elif v<0:U[k]=min(U[k],L[k]+slack//(-v))
 for i in bits(hi&~lo):
  c=coef[i]
  if c>slack:b[2]|=1<<i
  if -c>slack:b[3]&=~(1<<i)
 return True
def apply(b,steps):
 for w in steps:
  if not prop(b) or not dual(b,w):return False
 return prop(b)
def profile(y):
 b=[[0]*len(R),[2]*len(R),0,allmask];assert dual(b,baseW,213)
 for k in E:b[0][k]=2
 b[0][E[0]]=b[1][E[0]]=1;select(b,E[0],[I[0,y]])
 assert dual(b,baseW,213)
 return b
def choose(b,k):
 return list(combinations(bits((b[3]^b[2])&M[k]),b[0][k]-(b[2]&M[k]).bit_count()))
def load(p):return json.load(gzip.open(p,'rt'))
def treereplay(b,nodes):
 count=Counter();seen=set()
 def visit(q,path):
  if path not in nodes:count['pending']+=1;return False
  assert path not in seen;seen.add(path);d=nodes[path];count['nodes']+=1
  if 'cut'in d:
   assert not apply(q,d['cut']),('invalid leaf',path);count['cuts']+=1;return True
  assert apply(q,d['steps'])
  k=d['q'];kind=d['kind'];opts=[tuple(o) for o in d['opts']]
  if kind=='line':
   assert 0<=k<len(R) and q[0][k]==q[1][k];want=choose(q,k)
  else:
   assert kind=='cell' and 0<=k<288 and (1<<k)&(q[3]^q[2])
   want=[(0,),(1,)]
  assert set(opts)==set(want) and len(want)==len(opts),('incomplete partition',path)
  flags=[]
  for t,o in enumerate(opts):
   v=clone(q)
   if kind=='line':select(v,k,list(bits(q[2]&M[k]))+list(o))
   elif o==(1,):v[2]|=1<<k
   else:v[3]&=~(1<<k)
   flags.append(visit(v,path+'/'+str(t)))
  assert not d.get('closed') or all(flags);return all(flags)
 complete=visit(b,'r');assert set(nodes)==seen
 return complete,count
def verify(ys,trees=True):
 summ={}
 for y in ys:
  b=profile(y);z,w,ds=load(ROOT/f'profile{y}.json.gz')
  assert apply(b,w)==(z=='open')
  if z!='open':summ[y]='excluded';continue
  k=E[1] # certified partition; reported cases in all ten use y=0.
  expect={tuple(sorted(tuple(bits(b[2]&M[k]))+o)) for o in choose(b,k)}
  res=load(ROOT/f'branch{y}.json.gz')
  assert {tuple(map(int,v.split(','))) for v in res}==expect
  n0=55-len(expect);n1=0;n2=0;numer=Counter();left=[]
  for ids,(z,w,d) in res.items():
   sel=tuple(map(int,ids.split(',')));assert all(P[i][1]==0 for i in sel)
   bb=clone(b);select(bb,k,sel);ok=apply(bb,w);assert ok==(z=='open')
   if not ok:n1+=1;continue
   path=ROOT/(f'tree-{y}--'+ids.replace(',','-')+'.json.gz')
   if trees and path.exists():
    data=load(path);flag,c=treereplay(bb,data['nodes']);assert (data['closed']==flag)
    numer.update(c)
    if flag:n2+=1;continue
   left.append(tuple(P[i][0] for i in sel))
  assert len(left)+n0+n1+n2==55
  print(f'y={y}: pairs 55 = root-forced {n0} + first dual {n1} + full tree {n2} + TBD {len(left)}; trees {dict(numer)}',flush=True)
  summ[y]=dict(root=n0,dual=n1,tree=n2,pending=left,nodes=numer['nodes'],cuts=numer['cuts'])
 return summ
if __name__=='__main__':
 ys=[int(x) for x in sys.argv[1:] if x.isdigit()] or list(range(2,22,2))
 ans=verify(ys,'--no-trees' not in sys.argv)
 if '--json'in sys.argv:print(json.dumps(ans,indent=2))

