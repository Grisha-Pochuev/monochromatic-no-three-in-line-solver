#!/usr/bin/env python3
"""Independent-process rebuild + exact geometric audit + one DRAT validation.
Called under the one-lane lock already held by the discovery driver.
"""
from pathlib import Path
import argparse,json,tempfile
import native_diag_solver as C
import sat_diag_tail24 as F
import drat_replay24 as R

def main():
 a=argparse.ArgumentParser()
 a.add_argument('--shared',type=Path,required=True)
 a.add_argument('--verifier',type=Path,required=True)
 a.add_argument('--trace',type=Path,required=True)
 a.add_argument('--key',required=True)
 a.add_argument('--model',required=True)
 a.add_argument('--cnf-sha256',required=True)
 a.add_argument('--seconds',type=int,required=True)
 z=a.parse_args()
 assert len(z.cnf_sha256)==64 and all(t in '0123456789abcdef' for t in z.cnf_sha256)
 C.setup(z.shared.resolve())
 q=F.build(z.key,z.model)
 g=R.audit_geometry(q,z.key);assert g==50120
 f=z.trace.resolve();assert f.is_file() and 0<f.stat().st_size<=640000000
 with tempfile.TemporaryDirectory(prefix='board24-drat-fresh-check-',dir=C.D) as d:
  p=Path(d)/'regenerated.cnf';p.write_bytes(q.dimacs())
  v=R.h(p); assert v==z.cnf_sha256
  source=R.h(f)
  R.verf(z.verifier.resolve(),p,f,z.seconds)
  assert R.h(f)==source
  r=dict(key=z.key,model=z.model,cnf_sha256=v,raw_drat_sha256=source,
         raw_bytes=f.stat().st_size,clauses=len(q.c),variables=q.n,
         geometry_triples=g,cold_DRAT='VERIFIED')
  print(json.dumps(r,sort_keys=True))
if __name__=='__main__':main()
