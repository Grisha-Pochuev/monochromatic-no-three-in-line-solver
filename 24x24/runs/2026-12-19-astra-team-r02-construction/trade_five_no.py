#!/usr/bin/env python3
"""Exhaustively rule out a 5-for-5 exchange preserving the same four projections."""
from collections import Counter
from fractions import Fraction
from itertools import permutations,combinations
from math import gcd
from functools import reduce
from trade_classify import projection,none_collinear

def basis(rows,n):
    M=[[Fraction(v) for v in x] for x in rows]
    p=[]
    for j in range(n):
        k=len(p)
        i=next((i for i in range(k,len(M)) if M[i][j]!=0),None)
        if i is None:continue
        M[k],M[i]=M[i],M[k]
        v=M[k][j];M[k]=[x/v for x in M[k]]
        for i in range(len(M)):
            z=M[i][j]
            if i!=k and z:M[i]=[a-z*b for a,b in zip(M[i],M[k])]
        p.append(j)
    free=[j for j in range(n) if j not in p]
    B=[[int(i==j) for j in free] for i in range(n)]
    for k,i in enumerate(p):B[i]=[-M[k][j] for j in free]
    assert all(sum(x*y for x,y in zip(row,col))==0 for row in rows for col in zip(*B))
    return free,B

def primitive(v):
    g=reduce(gcd,v,0)
    return [x//g for x in v] if g else v

def clear(v,table):
    for j,row in sorted(table.items()):
        if v[j]:
            v=primitive([a*row[j]-b*v[j] for a,b in zip(v,row)])
    return v

def integer_row_space(M):
    table={}
    for row in M:
        v=clear(row,table)
        j=next((k for k,x in enumerate(v) if x),None)
        if j is not None:table[j]=primitive(v)
    return table

def forbid_coincidence(i,j,n):
    v=[0]*n
    v[i]+=1;v[j]-=1
    return v

def exact_five():
    ids=tuple(range(5))
    P=[p for p in permutations(ids) if all(i!=p[i] for i in ids)]
    counts=Counter()
    for col in P:
        for plus in P:
            if any(col[i]==plus[i] for i in ids):continue
            for minus in P:
                if any(minus[i] in (col[i],plus[i]) for i in ids):continue
                eq=[[0]*10 for _ in range(12)]
                eq[0][0]=eq[1][5]=1
                r=2
                for i in ids:
                    for m,sign in ((plus,1),(minus,-1)):
                        j=m[i]
                        eq[r][i]+=1;eq[r][j]-=1
                        eq[r][5+col[i]]+=sign;eq[r][5+j]-=sign
                        r+=1
                free,B=basis(eq,10)
                claimed=[(tuple(B[i]),tuple(B[5+i])) for i in ids]
                claimed.extend((tuple(B[i]),tuple(B[5+col[i]])) for i in ids)
                # If two expression pairs coincide, every real solution has a collision.
                twins=next(((i,j) for i,j in combinations(range(10),2) if claimed[i]==claimed[j]),None)
                assert twins is not None, (col,plus,minus)
                i,j=twins
                inds=[(k,5+k) for k in ids]+[(k,5+col[k]) for k in ids]
                rows=integer_row_space(eq)
                assert len(rows)==10-len(free)
                for x,y in zip(inds[i],inds[j]):
                    assert not any(clear(forbid_coincidence(x,y,10),rows))
                counts[len(free)]+=1
    assert counts=={0:384,1:960}
    return counts

if __name__=="__main__":
    c=exact_five()
    print("All 1344 matching systems force a collision.",dict(c))
    U=[(0,2),(1,5),(2,4),(3,1),(4,0),(5,3)]
    V=[(0,4),(1,3),(2,0),(3,5),(4,2),(5,1)]
    assert len(set(U)|set(V))==12 and all((x+y)%2==0 for x,y in U+V)
    assert projection(U)==projection(V) and none_collinear(U) and none_collinear(V)
    print("Verified the explicit 6-for-6 example on one colour of a 6 x 6 board.")

