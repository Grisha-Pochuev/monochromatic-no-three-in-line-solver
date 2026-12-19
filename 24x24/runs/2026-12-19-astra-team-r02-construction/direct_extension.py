#!/usr/bin/env python3
"""Check all direct one-cell extensions of verified monochromatic examples."""
from itertools import combinations
from pathlib import Path
from collections import Counter
import json
import sys
from verify_candidate import audit

def classify37(P):
    h=audit(P,36)
    assert h["valid"]
    S=set(P)
    unused=[(x,y) for x in range(24) for y in range(24)
            if (x+y)%2==h["parity"] and (x,y) not in S]
    pairs=list(combinations(P,2))
    hits=[]
    for x,y in unused:
        t=[(a,b) for a,b in pairs if (a[0]-x)*(b[1]-y)==(b[0]-x)*(a[1]-y)]
        hits.append((len(t),(x,y)))
    m=min(n for n,_ in hits)
    return {"size_of_original":36,"unused_points_checked":len(unused),"minimum_conflicts":m,
            "histogram":dict(sorted(Counter(n for n,_ in hits).items())),
            "minimizers":[p for n,p in hits if n==m],"direct_37":m==0}

if __name__=="__main__":
    for name in sys.argv[1:]:
        P=[tuple(map(int,l.split())) for l in Path(name).read_text().splitlines() if l.strip()]
        print(json.dumps({"input":Path(name).name,**classify37(P)}))
