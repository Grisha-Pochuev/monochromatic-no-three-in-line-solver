#!/usr/bin/env python3
"""Exhaust one component under every possible minimal four-cell projection exchange."""
import argparse
from itertools import combinations
import json
from pathlib import Path
from trade_classify import all_placements,projection
from verify_candidate import audit

def transfer_component(points,limit=10000):
    B=[(x,y) for x in range(24) for y in range(24) if (x+y)%2==0]
    I={p:i for i,p in enumerate(B)}
    def encode(P):return sum(1<<I[p] for p in P)
    assert len(set(points))==len(points)==37 and all(c in I for c in points)
    start=encode(points)
    exchange=[(encode(A),encode(C)) for A,C in all_placements()]
    queue=[start];seen={start};n=0;directed_edges=0;hist={}
    best=None
    while n<len(queue) and n<limit:
        s=queue[n];n+=1
        P=[p for i,p in enumerate(B) if s>>i&1]
        assert projection(P)==projection(points)
        evidence=audit(P,37)
        q=evidence["bad_triples"]
        hist[q]=hist.get(q,0)+1
        if best is None or q<best[0]:best=(q,P)
        for A,C in exchange:
            if s&A==A and s&C==0:
                u=s^A^C
            elif s&C==C and s&A==0:
                u=s^A^C
            else:
                continue
            directed_edges+=1
            if u not in seen:
                seen.add(u);queue.append(u)
    status="EXHAUSTED" if n==len(queue) else "UNKNOWN-NODE-CAP"
    edges=directed_edges//2 if status=="EXHAUSTED" else None
    return {"status":status,"checked":n,"reached":len(queue),"minimum_bad_triples":best[0],
            "histogram":hist,"undirected_edges_if_complete":edges,
            "valid_37":best[1] if best[0]==0 else None}

if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("files",type=Path,nargs="+");a.add_argument("--limit",type=int,default=10000)
    p=a.parse_args()
    for f in p.files:
        P=[tuple(map(int,l.split())) for l in f.read_text().splitlines() if l.strip()]
        print(json.dumps({"input":f.name,**transfer_component(P,p.limit)}))

