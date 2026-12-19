#!/usr/bin/env python3
"""Replay the classification and count of every smallest four-direction trade."""
from collections import Counter
from fractions import Fraction
from itertools import permutations, combinations

A=range(4)
PERM=list(permutations(A))
BASE=((1,0,3,2),(2,3,1,0),(3,2,0,1))
CANON=[[0,0],[-1,1],[0,1],[-1,0],[0,0],[1,1],[1,0],[0,1]]

def rref_kernel(rows):
    R=[[Fraction(v) for v in x] for x in rows]
    pivot=[]
    for j in range(8):
        k=len(pivot)
        i=next((i for i in range(k,len(R)) if R[i][j]),None)
        if i is None:continue
        R[k],R[i]=R[i],R[k]
        g=R[k][j]
        R[k]=[v/g for v in R[k]]
        for i,row in enumerate(R):
            if i==k:continue
            g=row[j]
            if g:R[i]=[x-g*y for x,y in zip(row,R[k])]
        pivot.append(j)
    free=[j for j in range(8) if j not in pivot]
    D=[[int(j==h) for h in free] for j in range(8)]
    for i,j in enumerate(pivot):D[j]=[-R[i][h] for h in free]
    return free,D

def verify_matching():
    counts=Counter()
    for col in PERM:
        if any(col[i]==i for i in A):continue
        for plus in PERM:
            if any(plus[i] in (i,col[i]) for i in A):continue
            minus=tuple(next(v for v in A if v not in (i,col[i],plus[i])) for i in A)
            if set(minus)!=set(A):continue
            eq=[[0]*8 for _ in range(10)]
            eq[0][0]=eq[1][4]=1
            r=2
            for i in A:
                for matching,sign in ((plus,1),(minus,-1)):
                    j=matching[i]
                    eq[r][i]+=1;eq[r][j]-=1
                    eq[r][4+col[i]]+=sign;eq[r][4+j]-=sign
                    r+=1
            free,D=rref_kernel(eq)
            counts[len(free)]+=1
            if len(free)==2:
                assert any(all(r[m[i]]==n[r[i]] for m,n in zip(BASE,(col,plus,minus)) for i in A) for r in PERM)
                if (col,plus,minus)==BASE:
                    assert free==[6,7] and D==CANON
            else:
                assert not free
    assert counts=={0:18,2:6}
    return counts

def projection(S):
    return [Counter(v for x,y in S for v in [f(x,y)]) for f in
            (lambda x,y:x,lambda x,y:y,lambda x,y:x+y,lambda x,y:x-y)]

def none_collinear(S):
    return all(
               (b[0]-a[0])*(c[1]-a[1])!=(c[0]-a[0])*(b[1]-a[1])
               for a,b,c in combinations(S,3))

def all_placements():
    seen=set()
    for a in range(-22,23):
        for b in range(-22,23):
            if not a or not b or a in (b,-b) or (a+b)%2 or abs(a)+abs(b)>23:continue
            x=(0,b-a,b,-a);y=(0,a+b,a,b);p=(1,0,3,2)
            for u in range(-min(x),24-max(x)):
                for v in range(-min(y),24-max(y)):
                    if (u+v)%2:continue
                    P=tuple(sorted((u+x[i],v+y[i]) for i in A))
                    Q=tuple(sorted((u+x[i],v+y[p[i]]) for i in A))
                    assert len(set(P)|set(Q))==8 and projection(P)==projection(Q)
                    assert all(0<=x<24 and 0<=y<24 and (x+y)%2==0 for x,y in P+Q)
                    assert none_collinear(P) and none_collinear(Q)
                    seen.add(tuple(sorted((P,Q))))
    assert len(seen)==2420
    return seen

if __name__=="__main__":
    print("Matching systems: 18 trivial, 6 conjugate 2-parameter systems.",dict(verify_matching()))
    swaps=all_placements()
    print(f"{len(swaps)} distinct undirected minimum exchanges, with board positions retained.")
