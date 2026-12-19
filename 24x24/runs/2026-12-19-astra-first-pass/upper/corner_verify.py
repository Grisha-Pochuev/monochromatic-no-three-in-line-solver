#!/usr/bin/env python3
"""Independent all-two/two-corner finite audit. Enumerates raw coordinate frames,
derives forbidden thirds from the primitive-step geometry, and uses an integer
cardinality dynamic program (not the generating program's marginal-slot sorter).
"""
from pathlib import Path
import itertools,json,gzip,sys
from collections import Counter
import verify24 as V
D=V.ROOT;P=V.P;axis=[lambda x,y:x,lambda x,y:y,lambda x,y:x+y,lambda x,y:x-y]
full=[]
for idx,fn in enumerate(axis):
 classes={}
 for i,(x,y) in enumerate(P):classes.setdefault(fn(x,y),[]).append(i)
 data=(V.inp['x_weights'],V.inp['y_weights'],V.inp['sum_weights'],V.inp['difference_weights'])[idx]
 full.append([(sum(1<<j for j in rr),data[v] if idx<2 else data.get(str(v),0)) for v,rr in classes.items()])
edge=0
for k in V.E:edge|=V.M[k]
extra=[v-213 for v in V.cover];pairs={}
for i,j in itertools.combinations(V.bits(edge),2):pairs[(i,j)]=(1<<i)|(1<<j)
for line in V.M:
 for i,j in itertools.combinations(V.bits(line&edge),2):pairs[(i,j)]=line
def mincost(obj,accepted=31):
 # One family of disjoint lines; exactly accepted extra distinct points.
 inf=10**9;dp=[0]+[inf]*accepted
 for ds,w,ss in obj:
  jmax=min(ds,len(ss));co=[ds*w];t=0
  for j in range(1,jmax+1):t+=ss[j-1];co.append(t+(ds-j)*w)
  n=[inf]*(accepted+1)
  for j,v in enumerate(co):
   for k in range(j,accepted+1):
    val=dp[k-j]+v
    if val<n[k]:n[k]=val
  dp=n
 return dp[accepted]
def possible(f):
 sm=sum(extra[i] for i in f)
 if sm>165:return False
 fixed=sum(1<<i for i in f);av=V.allmask^edge
 for p in itertools.combinations(f,2):
  line=pairs[p]
  if (line&fixed).bit_count()>2:return False
  av&=~line
 av=sum(1<<i for i in V.bits(av)if sm+extra[i]<=165)
 rows=[];lost=[]
 for fam in full:
  table=[];low=0
  for mask,w in fam:
   r=2-(mask&fixed).bit_count();assert r>=0
   ss=sorted(extra[i]for i in V.bits(mask&av));low+=max(0,r-len(ss))*w;table.append((r,w,ss))
  rows.append(table);lost.append(low)
 for t in (2,3,0,1):
  if mincost(rows[t])+sm+sum(lost)-lost[t]>165:return False
 return True
def box(f):
 q=[[0]*len(V.R),[2]*len(V.R),0,V.allmask];assert V.dual(q,V.baseW,213)
 for k in V.E:q[0][k]=2;V.select(q,k,[i for i in f if (V.M[k]>>i)&1])
 if not V.prop(q) or not V.dual(q,V.baseW,213):return None
 return q
def verify():
 assert extra[V.I[0,0]]==extra[V.I[23,23]]==64 and 64+64+80>165
 assert all(dict(V.baseW)[k]==80 for k in V.E)
 # Both corners therefore force two selected cells on every edge, independently
 # of any earlier exhaustive search / DRAT record.
 distinct=Counter();raw=0;canon=[]
 for L in range(2,23,2):
  for R in range(1,23,2):
   for B in range(2,23,2):
    for T in range(1,23,2):
     p=sorted([(0,0),(23,23),(0,L),(23,R),(B,0),(T,23)])
     # Geometric reflection along x=y and half-turn preserve this colour.
     forms=[p,[(v,x) for x,v in p],[(23-x,23-v) for x,v in p],[(23-v,23-x) for x,v in p]]
     key=min(tuple(sorted(V.I[z]for z in one)) for one in forms);distinct[key]+=1;raw+=1
 assert raw==14641 and sum(distinct.values())==14641 and len(distinct)==3751
 passing={}
 for f,m in distinct.items():
  if possible(f):passing[','.join(map(str,f))]=m
 assert len(passing)==423 and sum(passing.values())==1599
 data=V.load(D/'two-corners.json.gz');assert set(data['root'])==set(passing)
 stats=Counter();left=[]
 for key,m in passing.items():
  f=tuple(map(int,key.split(',')));q=box(f);status,ds,_=data['root'][key]
  ok=q is not None and V.apply(q,ds)
  assert ok==(status=='open')
  if not ok:stats['root_orbits']+=1;stats['root_frames']+=m;continue
  if key not in data['trees']:left.append(key);continue
  complete,counts=V.treereplay(q,data['trees'][key])
  stats['tree_nodes']+=counts['nodes'];stats['tree_cuts']+=counts['cuts']
  if complete:stats['tree_orbits']+=1;stats['tree_frames']+=m
  else:left.append(key)
 print('Both-corner independent DP: 14641 frames, 1599 passed = 423 orbits;',dict(stats),'unresolved',left,flush=True)
 assert not left and stats['root_orbits']==421 and stats['tree_orbits']==2
 return dict(stats)
if __name__=='__main__':verify()

