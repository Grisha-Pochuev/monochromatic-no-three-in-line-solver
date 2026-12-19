#!/usr/bin/env python3
"""Check all coordinates and all triple determinants, without a solver."""
from argparse import ArgumentParser
from itertools import combinations
from math import comb
from pathlib import Path
import json

def audit(points,size):
    if len(points)!=size or len(set(points))!=size:
        raise ValueError(f"expected {size} distinct cells")
    if any(not (0<=x<24 and 0<=y<24) for x,y in points):
        raise ValueError("coordinate outside the 24 x 24 board")
    colours={(x+y)&1 for x,y in points}
    if len(colours)!=1:
        raise ValueError("mixed colours")
    T=[(a,b,c) for a,b,c in combinations(points,3)
       if (b[0]-a[0])*(c[1]-a[1])==(b[1]-a[1])*(c[0]-a[0])]
    return {"size":size,"parity":colours.pop(),"triple_determinants":comb(size,3),
            "bad_triples":len(T),"first_bad":T[:3],"valid":not T}

def main():
    a=ArgumentParser(description=__doc__)
    a.add_argument("input",type=Path)
    a.add_argument("--size",type=int,choices=(36,37),default=37)
    a.add_argument("--describe-rejection",action="store_true")
    x=a.parse_args()
    points=[tuple(map(int,l.split())) for l in x.input.read_text().splitlines() if l.strip()]
    r=audit(points,x.size)
    print(json.dumps(r))
    raise SystemExit(0 if r["valid"] or x.describe_rejection else 1)

if __name__=="__main__":main()
