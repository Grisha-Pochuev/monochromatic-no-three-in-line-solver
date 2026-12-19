#!/usr/bin/env python3
"""Independent audit of the explicitly restricted four-direction 37-point example."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
from verify_candidate import audit
from lazy_pb import ROW, SUM, DIFF

def check_file(path):
    P=sorted(tuple(map(int,l.split())) for l in path.read_text().splitlines() if l.strip())
    k=audit(P,37)
    assert k["parity"]==0 and k["bad_triples"]==24 and not k["valid"]
    groups=(lambda x,y:x,lambda x,y:y,lambda x,y:x+y,lambda x,y:x-y)
    profiles=[Counter(f(x,y) for x,y in P) for f in groups]
    assert all(max(v.values())==2 and sum(v.values())==37 for v in profiles)
    # Recheck the integer upper cover, not an external floating-point solver.
    w=2*sum(ROW)+sum(SUM)+DIFF[0]+2*sum(DIFF[1:])
    assert w==4023 and 2*w<38*213
    assert min(ROW[x]+ROW[y]+SUM[(x+y)//2]+DIFF[abs(x-y)//2]
               for x in range(24) for y in range(24) if (x+y)%2==0)>=213
    corners=[q for q in P if q in {(0,0),(0,23),(23,0),(23,23)}]
    assert not corners
    def edges(Q):
        return [sorted(p[1-i] for p in Q if p[i]==r) for i,r in ((0,0),(0,23),(1,0),(1,23))]
    def indices(e):
        L=list(combinations(range(2,23,2),2))
        return [L.index(tuple(sorted(23-i if j in (1,3) else i for i in v))) for j,v in enumerate(e)]
    def key(u):
        a,b,c,d=u
        return ((a*55+b)*55+c)*55+d
    def orientation(j):
        return {(23-y if j&1 else 23-x,23-x if j&1 else 23-y) if j&2
                else (y,x) if j&1 else (x,y) for x,y in P}
    orbit=[(key(indices(edges(orientation(j)))),j) for j in range(4)]
    best,j=min(orbit)
    assert (best,j)==(2224985,2)
    assert edges(P)==[[6,10],[11,19],[4,16],[9,15]]
    assert edges(orientation(j))==[[4,12],[13,17],[8,14],[7,19]]
    bad=[]
    for a,b,c in combinations(P,3):
        if (b[0]-a[0])*(c[1]-a[1])==(c[0]-a[0])*(b[1]-a[1]):
            assert not any(f(*a)==f(*b)==f(*c) for f in groups)
            bad.append([a,b,c])
    return {"size":37,"colour":"even","all_line_valid":False,"four_direction_valid":True,
            "four_direction_max":37,"cover_numerator":8046,"cover_denominator":213,
            "max_per_direction":[max(v.values()) for v in profiles],
            "checked_triples":7770,"bad_triples":bad,"boundary_order":["x=0","x=23","y=0","y=23"],
            "literal_edges":edges(P),"corners":corners,"canonical_edges":edges(orientation(j)),
            "canonical_transform":"(x,y) -> (23-x,23-y)",
            "canonical_nocorner_key":best,"raw_frame_key":key(indices(edges(P)))}

if __name__=="__main__":
    folder=Path(__file__).resolve().parent
    q=check_file(folder/'relaxation37-four-directions.txt')
    frozen=json.loads((folder/'relaxation37-audit.json').read_text())
    assert json.loads(json.dumps(q))==frozen
    print(json.dumps(q,indent=2))
