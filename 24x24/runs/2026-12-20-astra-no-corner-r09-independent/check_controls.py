#!/usr/bin/env python3
"""Independent affirmative and intentionally false controls for the checker."""
import itertools as it,random,math
from pathlib import Path
import root_proof as Q
def det(p,q,r):return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
def main():
 rnd=random.Random(241357);n=0;t=0;ed=Q.EDGE
 for row in Path('controls36.txt').read_text().split('---\n'):
  source=[tuple(map(int,l.split()))for l in row.splitlines()if l];assert len(source)==len(set(source))==36
  assert sum(1 for tri in it.combinations(source,3)if det(*tri)!=0)==7140
  for h,swap in it.product(range(2),repeat=2):
   pts=[(x,y)if not swap else(y,x)for x,y in source]
   if h:pts=[(23-x,23-y)for x,y in pts]
   q=Q.masks(Q.IX[p]for p in pts);assert all((x+y)%2==0 for x,y in pts);Q.N=q.bit_count()
   Q.EDGE=tuple(g for g in ed if (g&q).bit_count()==2)
   k=' '.join(''.join(str((g&q).bit_count())for g in ax.values())for ax in(Q.S,Q.D))
   A=Q.Root(k);tag=(q&Q.AX[0][0]).bit_count()%3
   for i in range(24):
    f=Q.masks(x for x in Q.cells(q)if rnd.random()<.30);p=q|Q.masks(x for x in range(288)if rnd.random()<.50)
    b=A.tags(f,p,tag);assert b is not None
    assert all(l<=(q&g).bit_count()<=h for g,l,h in zip(A.mod,*b))
    z=A.propagate(f,p,b);assert z is not None and not(z[0]&~q)and not(q&~z[1])
    rows=A.rows(*z,b);remaining=q&~z[0]
    assert all(s*(g&remaining).bit_count()<=rhs for g,s,rhs in rows)
    c=[(j,rnd.randrange(1,21))for j in rnd.sample(range(len(rows)),min(len(rows),35))]
    assert Q.gap(rows,c)<=0
    opts=A.branch(*z)
    if opts:
     assert sum((ff&~q)==0 and (q&~pp)==0 for ff,pp in opts)==1
     t+=1
    n+=1
 # Strict integer gap on a synthetic contradiction: x<=0 and x>=1.
 assert Q.gap([(1,1,0),(1,-1,-1)],[[0,1],[1,1]])==1
 print('3 genuine boards, 7140 exact determinants each,',n,'positive conditioned masks,',t,'independent branch covers; a synthetic contradiction checked.')
if __name__=='__main__':main()
