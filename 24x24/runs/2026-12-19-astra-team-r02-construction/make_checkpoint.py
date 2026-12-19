#!/usr/bin/env python3
"""Check all archived coordinate outputs and summarize evidence without running a solver."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import re
from verify_candidate import audit
from relaxation37_audit import check_file
from trade_classify import verify_matching, all_placements

def main():
    a=ArgumentParser(description=__doc__)
    a.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    args=a.parse_args()
    root=args.root
    setup=check_file(root/"relaxation37-four-directions.txt")
    assert json.loads(json.dumps(setup))==json.loads((root/"relaxation37-audit.json").read_text())
    assert verify_matching()=={0:18,2:6}
    n=len(all_placements())
    assert n==2420
    candidates=[]
    data=[]
    for f in sorted(root.glob("*.txt"))+sorted((root/"progression").glob("**/*.txt")):
        name=f.name
        if name.startswith("preflight"):continue
        if not (".near." in name or ".profile." in name or ".36." in name or name=="best-trial.txt" or name.endswith("36-witness.txt")
                or ".37." in name or name.endswith("native37.txt") or name=="solution37.txt"):continue
        txt=f.read_text()
        P=[tuple(map(int,l.split())) for l in txt.splitlines() if l.strip()]
        r=audit(P,len(P))
        assert len(P) in (36,37)
        if ".36." in name or ".37." in name or name.endswith("native37.txt") or name=="solution37.txt":
            assert r["valid"], f"inadmissible supposed witness: {name}"
        if len(P)==37 and r["valid"]:
            candidates.append(f.relative_to(root).as_posix())
        data.append({"path":f.relative_to(root).as_posix(),
                     "sha256":hashlib.sha256(txt.encode()).hexdigest(),**r})
    logs=[]
    for f in sorted(root.glob("*.log"))+sorted((root/"progression").glob("*.log")):
        if f.name.startswith("preflight"):continue
        ls=f.read_text().splitlines()
        keep=[l for l in ls if l.startswith(("END ","SAT","UNSAT","UNKNOWN","EXHAUSTED",
            "INVALID-PROFILE","new best","NEW minimum","NEW four-direction","compound four-direction","all four-direction"))]
        logs.append({"path":f.relative_to(root).as_posix(),"recorded_status":keep[-18:]})
    p=root/"progression"/"portfolio.log"
    return {
      "global_bound": [37,37] if candidates else [36,37],
      "valid_37_files":candidates,
      "only_four_directions":{k:setup[k] for k in ("four_direction_max","checked_triples","max_per_direction","canonical_nocorner_key")},
      "minimal_exchange_count":n,
      "coordinate_checks":data,"logs":logs,
      "portfolio_events":p.read_text().splitlines() if p.exists() else [],
      "warning":"Timeouts, near misses, solver UNSAT without independent proof, and restricted searches are not a completed global exclusion."
    }

if __name__=="__main__":
    print(json.dumps(main(),indent=2,ensure_ascii=False))

