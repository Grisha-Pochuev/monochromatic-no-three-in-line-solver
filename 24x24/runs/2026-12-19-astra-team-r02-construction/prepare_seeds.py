#!/usr/bin/env python3
"""Materialize attributed input points; no network and no redistributed external dataset."""
import argparse
import hashlib
import json
from pathlib import Path
from verify_candidate import audit

def points(path):
    if path.suffix==".json":
        return [tuple(x) for x in json.loads(path.read_text())["points"]]
    return [tuple(map(int,l.split())) for l in path.read_text().splitlines() if l.strip()]

def normalized(coords):
    return [(23-x,y) for x,y in coords] if sum(coords[0])%2 else coords

def dump(out,coords):
    out.parent.mkdir(parents=True,exist_ok=True)
    b="".join(f"{x} {y}\n" for x,y in coords).encode("ascii")
    out.write_bytes(b)
    print(hashlib.sha256(b).hexdigest(),out.name)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--prior",type=Path,required=True,help="first-pass construction directory")
    a.add_argument("--cohen24",type=Path,required=True)
    a.add_argument("--cohen23",type=Path,required=True)
    a.add_argument("--pochuev23",type=Path,required=True)
    a.add_argument("--flammen19",type=Path,required=True,help="external n19_iden")
    a.add_argument("--out",type=Path,required=True)
    o=a.parse_args()
    W=o.prior/"witnesses"
    for src,name in [(o.cohen24,"published36.txt"),(W/"flammen19-crop-36.txt","flammen36.txt"),
                     (W/"flammen18-rotated-36.txt","flammen18-36.txt"),(W/"stochastic-36.txt","multi-series.36.12.txt")]:
        p=points(src);assert audit(p,36)["valid"];dump(o.out/name,p)
    for src,name in [(o.cohen23,"Cohen"),(o.pochuev23,"Pochuev")]:
        p=points(src)
        for dx in (0,1):
            for dy in (0,1):
                q=normalized([(x+dx,y+dy) for x,y in p])
                assert len(q)==len(set(q))==35 and {(x+y)%2 for x,y in q}=={0}
                dump(o.out/"seeds"/f"{name}-n23-{dx}{dy}.txt",q)
    row=o.flammen19.read_text().splitlines()[1876]
    assert len(row)==39 and row[0]=="."
    xy=[(j//2+int(v,36),j//2-int(v,36)) for j,v in enumerate(row[1:])]
    p=normalized([(x-6,y+11) for x,y in xy if 6<=x<30 and -11<=y<13])
    assert len(p)==len(set(p))==35 and {(x+y)%2 for x,y in p}=={0}
    dump(o.out/"seeds"/"flammen19-id-1876.txt",p)

if __name__=="__main__":main()
