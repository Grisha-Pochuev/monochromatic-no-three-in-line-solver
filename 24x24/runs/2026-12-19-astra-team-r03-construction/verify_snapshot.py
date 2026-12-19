#!/usr/bin/env python3
"""Replay pinned tables, coordinate evidence, and exact ledger binding only."""
from pathlib import Path
import hashlib,json,re
from collections import Counter
from broad_pb import HERE,R02,read_tables,audit_tables,sd_key,xysd_key,xysd_turn,sd_turn
from verify_candidate import audit
from scout_check import boundary

def contents(r):
    p=HERE/r
    assert p.resolve().is_relative_to(HERE),r
    return p.read_bytes()
def sha(b):
    return hashlib.sha256(b).hexdigest()
def coords(p):
    return [tuple(map(int,l.split())) for l in contents(p).decode("ascii").splitlines() if l.strip()]
def main():
    T=read_tables()
    audit_tables(T)
    m=json.loads(contents("inputs/flow-scout-manifest.json"))
    A=contents("inputs/no-corner-1365-next.keys")
    assert sha(A)=="f10794c9fc22e7197ba2254554f69cea998f82d2756f2bd45661bae52957df91"
    newer=[tuple(l.split()) for l in A.decode("ascii").splitlines()]
    older={tuple(l.split()) for l in contents("inputs/no-corner-1374.keys").decode("ascii").splitlines()}
    assert len(newer)==len(set(newer))==1365 and set(newer)<older
    assert all(re.fullmatch(r"[012]{24}",S) and re.fullmatch(r"[012]{23}",D) for S,D in newer)
    checked={}
    for file in ("restricted-lazy/best-trial.txt","rectwalk.near.txt","flow37.near.txt"):
        if not (HERE/file).is_file():
            continue
        p=coords(file); a=audit(p,37); b=boundary(p); S,D=sd_key(p)
        w=tuple(max(x,x[::-1]) for x in (S,D))
        assert w in (newer if file.startswith("flow") else older),w
        assert b["canonical_nocorner_key"] is not None
        assert len(set(p))==37 and a["parity"]==0 and a["triple_determinants"]==7770
        assert all(max(v)<="2" and sum(map(int,v))==37 for v in xysd_key(p))
        checked[file]={"bad_triples":a["bad_triples"],"valid_37":a["valid"],**b}
    prior={min(xysd_turn(q,t) for t in range(4)) for q in T["verified-xysd"]}
    seen=set(prior); ledger=HERE/"final-exact"/"ledger.jsonl"; totals=Counter()
    for line in ledger.read_text().splitlines() if ledger.is_file() else []:
        d=json.loads(line);file=d["source"];p=coords(file)
        actual=min(xysd_turn(xysd_key(p),t) for t in range(4))
        assert actual==tuple(d["canonical_profile"]) and actual not in seen;seen.add(actual)
        assert d["source_sha256"]==sha(contents(file))
        assert audit(p,37)["bad_triples"]==d["input_conflicts"]
        assert d["canonical_nocorner_key"]==boundary(p)["canonical_nocorner_key"]
        n=contents(d["native_log"])
        assert sha(n)==d["native_log_sha256"] and n.decode().strip()==d["native_status"]
        if d["pb_agrees"]:
            assert n.startswith(b"EXHAUSTED ")
            b=contents(d["pb_log"])
            assert sha(b)==d["pb_log_sha256"] and b"\nUNSAT active" in b
            totals["EXHAUSTED_AND_INDEPENDENT_PB_UNSAT"]+=1
        else:
            totals["NOT_INDEPENDENTLY_EXCLUDED"]+=1
    winners={}
    for path in (HERE/"global"/"solution37.txt",HERE/"restricted-lazy"/"solution37.txt",HERE/"rectwalk.37.txt",HERE/"flow37.37.txt",
                 *(HERE/"final-exact").glob("r03-*.37.txt"),*(HERE/"final-exact").glob("r03-*.pb/solution37.txt")):
        if path.is_file():
            relative=path.relative_to(HERE).as_posix()
            a=audit(coords(relative),37);assert a["valid"],relative
            winners[relative]=a
    print(json.dumps({"coordinate_controls":checked,"ledger":dict(totals),"all_line_witnesses":winners},indent=2))
if __name__=="__main__":main()
