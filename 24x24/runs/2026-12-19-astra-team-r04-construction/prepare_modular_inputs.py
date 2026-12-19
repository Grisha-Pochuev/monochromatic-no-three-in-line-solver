#!/usr/bin/env python3
"""Materialize four attributed older 36 inputs, never embedding Cohen's input."""
import argparse,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
R02=HERE.parent/"2026-12-19-astra-team-r02-construction"
sys.path.insert(0,str(R02))
from verify_candidate import audit
catalog=[
 ("published36.txt","504581bbd87fb2026349d6fc18aa34c8b5eeeed65a0bd6adb4efced96f1bfc6d",None),
 ("flammen36.txt","558538c7b1ed4598c2d9cf37f4068e62340e37451be6ce509e21a3b228889d1e","flammen19-crop-36.txt"),
 ("flammen18-36.txt","1ec6b6dfc2dac62c7b9fdfb06e94719a5a5823e2184bf8291f5f1f83f75825f8","flammen18-rotated-36.txt"),
 ("multi-series.36.12.txt","4328c8d52f0f86f42bab8b496dfd34ef37e733e06d2655773eeea427259345a1","stochastic-36.txt"),
]
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument("--cohen",type=Path,required=True)
 a.add_argument("--prior",type=Path,default=HERE.parent/"2026-12-19-astra-first-pass"/"construction"/"witnesses")
 a.add_argument("--out",type=Path,required=True)
 z=a.parse_args();z.out.mkdir(exist_ok=True,parents=True)
 for name,digest,source in catalog:
  if source is None:p=[tuple(map(int,x)) for x in json.loads(z.cohen.read_text())["points"]]
  else:p=[tuple(map(int,l.split())) for l in (z.prior/source).read_text().splitlines() if l.strip()]
  assert audit(p,36)["valid"]
  s="".join(f"{i} {j}\n" for i,j in p).encode("ascii")
  assert hashlib.sha256(s).hexdigest()==digest, name
  (z.out/name).write_bytes(s)
  print(digest,name)
if __name__=="__main__":main()
