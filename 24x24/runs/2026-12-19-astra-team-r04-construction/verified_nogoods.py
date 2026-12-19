#!/usr/bin/env python3
"""Emit only independently agreed modular exclusions in a size-37 even model."""
from pathlib import Path
import json
from verify_cases import BOARD,ID,rows,res,turn
HERE=Path(__file__).resolve().parent
def sources():
    native={}
    audits=[]
    for stem in ("residue","residue-v2","residue-v3","residue-v4"):
        path=HERE/(stem+".cases.log");a=HERE/(stem+"-audit.log")
        if not path.is_file() or not a.is_file():continue
        for m,p,s,n in rows(path):
            if s=="EXHAUSTED":
                key=m,tuple(p)
                assert key not in native
                native[key]=(stem,n)
        audits.append(a)
    if (HERE/"complete-pair-audit.log").is_file():audits.append(HERE/"complete-pair-audit.log")
    strict=set()
    for a in audits:
        for line in a.open():
            d=json.loads(line)
            if d.get("independent_status")!="UNSAT":continue
            k=d["fixed_mask"],tuple(map(tuple,d["fixed_cells"]))
            assert native[k][1]==d["native_nodes"] and k not in strict;k1=native[k][0]
            assert d.get("source",a.name.removesuffix("-audit.log"))==k1
            strict.add(k)
    return strict
def cases_as_clauses():
    q=sources()
    clauses=set()
    for m,p in q:
        domain=[a for a in BOARD if m>>res(a)&1]
        assert len(domain)==72*m.bit_count()
        for t in range(4):
            real={turn(a,t) for a in p}
            d={turn(a,t) for a in domain}
            assert real<=d and len(d)==len(domain)
            # One selected cell missing, or one formerly absent cell present.
            clause=tuple(sorted((ID[z],z not in real) for z in d))
            clauses.add(clause)
    return q,clauses
def emit(engine,cardinality_37_guard):
    """Call only for the zero-based even-colour board, and pass the actual guard."""
    _,C=cases_as_clauses()
    for c in sorted(C):
        a=[engine.x[i] if positive else engine.Not(engine.x[i]) for i,positive in c]
        engine.add(engine.Or([engine.Not(cardinality_37_guard),*a]))
    return len(C)
if __name__=="__main__":
    q,C=cases_as_clauses()
    print(json.dumps({"canonical_exact_patterns":len(q),"literal_even_clause_count":len(C),
        "domain":"only the 24x24 even-colour board controlled by a size-37 cardinality predicate"}))
