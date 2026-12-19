#!/usr/bin/env python3
"""Construct and hash-check the three exact R23 CNFs. This does not solve them."""
import argparse,hashlib,json
from pathlib import Path
import native_diag_solver as C
import sat_diag_tail24 as F
import drat_replay24 as R
def run():
 p=argparse.ArgumentParser()
 p.add_argument('--emit-cnf',type=Path,help='optional directory for the three exact CNF files')
 z=p.parse_args()
 D=Path(__file__).resolve().parent
 C.setup(D)
 L=[json.loads(l) for l in (D/'PROOF-PLAN.jsonl').read_text().splitlines()]
 assert len(L)==3 and [q['key'] for q in L]==(D/'r23-actual-profile.keys').read_text().splitlines()
 if z.emit_cnf:z.emit_cnf.mkdir(parents=True,exist_ok=True)
 for q in L:
  assert q['model']=='pairbudget-flowarc-v2'
  X=F.build(q['key'],q['model']);b=X.dimacs();h=hashlib.sha256(b).hexdigest()
  assert (X.n,len(X.c),h)==(q['variables'],q['clauses'],q['cnf_sha256'])
  assert R.audit_geometry(X,q['key'])==50120
  if z.emit_cnf:(z.emit_cnf/f"R23-anchor-{q['key'].rsplit('@',1)[1]}.cnf").write_bytes(b)
  print(json.dumps(dict(key=q['key'],status='FORMULA_MATCH',cnf_sha256=h,variables=X.n,clauses=len(X.c)),sort_keys=True))
if __name__=='__main__':run()
