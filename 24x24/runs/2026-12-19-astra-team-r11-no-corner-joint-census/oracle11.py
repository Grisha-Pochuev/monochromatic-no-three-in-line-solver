#!/usr/bin/env python3
"""Independent witness controls for every new joint integer row family."""
from pathlib import Path
import itertools as it,math,random,json,copy,sys
import hull11 as H
G=H.G
def det(p,q,r):return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
def main():
 rnd=random.Random(741551);n=0;rows=0;qual=0;maxq=0
 E=G.EDGE
 for a in Path('controls36.txt').read_text().split('---\n'):
  old=[tuple(map(int,l.split()))for l in a.splitlines()if l];assert len(old)==len(set(old))==36
  assert sum(1 for tri in it.combinations(old,3)if det(*tri)!=0)==7140
  for rot,swap in it.product(range(2),repeat=2):
   P=[(x,y)if not swap else(y,x)for x,y in old]
   if rot:P=[(23-x,23-y)for x,y in P]
   q=G.masks(G.IX[p]for p in P);assert all((x+y)%2==0 for x,y in P)
   G.N=q.bit_count();G.EDGE=tuple(g for g in E if(q&g).bit_count()==2)
   k=' '.join(''.join(str((q&g).bit_count())for g in ax.values())for ax in(G.S,G.D))
   A=G.Root(k);tag=sum(x%3==0 for x,y in P)%3
   # Direct residues computed from coordinates, not from projection formula.
   w=tuple([sum(x%3==a for x,y in P)for a in range(3)]+[sum(y%3==b for x,y in P)for b in range(3)]+[sum(x%3==a and y%3==b for x,y in P)for a,b in it.product(range(3),repeat=2)])
   for trial in range(5):
    f=G.masks(i for i in G.cells(q)if rnd.random()<.30);p=q|G.masks(i for i in range(288)if rnd.random()<.55)
    sets0=H.options(A,f,p,tag);assert w in sets0
    for v in (0,1):
     M,n0=H.model(A,f,p,tag,v);assert M is not None
     z,rr,ff,pp,num=M;assert ff&~q==q&~pp==0
     eligible=[u for u in sets0 if not v or A.propagate(f,p,(u,u)) is not None];assert num==len(eligible)
     wanted=[i for i in G.cells(pp&~ff)];candidate=[int(bool(q>>j&1))for j in wanted]+[int(u==w)for u in eligible]
     assert len(candidate)==z and sum(candidate[len(wanted):])==1
     assert all(sum(x*candidate[j]for j,x in col)<=b for col,b in rr)
     seed=sorted(rnd.sample(range(len(rr)),min(len(rr),30)))
     assert H.gap(M,[(x,rnd.randrange(1,20))for x in seed])<=0
     rows+=len(rr);n+=1
     if num>1:qual+=1
     maxq=max(maxq,num)
 G.N=37;G.EDGE=E
 if len(sys.argv)>1:
  w=json.loads(Path(sys.argv[1]).read_text());H.audit(w)
  for attempt in range(3):
   a=copy.deepcopy(w);cur=next(iter(a.values()))
   stack=list(cur)
   while stack:
    z=stack.pop()
    if z[0]=='dual':
     if attempt==0:z[2]+=1
     if attempt==1:z[3][0][1]*=-1
     if attempt==2:z[3][0][0]=10**8
     break
    if z[0]=='split':stack.extend(z[2:])
   else:raise AssertionError('no dual suitable for tamper checks')
   try:H.audit(a)
   except AssertionError:pass
   else:raise AssertionError('checker accepted a corrupt replay')
  print('Three hostile mutations rejected: claimed gap, multiplier sign, row index.')
 print('WITNESS ORACLE',n,'models;',rows,'exact row tests;',qual,'with multiple selectors; maximum census size',maxq)
if __name__=='__main__':main()
