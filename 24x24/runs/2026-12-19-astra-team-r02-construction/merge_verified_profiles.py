#!/usr/bin/env python3
"""Merge the two-method profile ledger without doubling symmetry-equivalent cases."""
import hashlib
import json
from pathlib import Path
import re
from fibre_ledger import orbit
from scout_check import boundary,coords
from verify_candidate import audit

D=Path(__file__).resolve().parent
S=D/"progression"/"scout-fibres"
def lines(p):
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def relative(p):
    return p.relative_to(D).as_posix()
def one(path, pn, pp, mode):
    P=coords(path); t=audit(P,37)
    assert t["parity"]==0 and not t["valid"]
    canonical=orbit(P)
    assert all(max(v)<="2" and sum(map(int,v))==37 for v in canonical)
    b=boundary(P)
    assert b["canonical_nocorner_key"] is not None
    n=re.search(r"^EXHAUSTED nodes (\d+) leaves (\d+) forced (\d+) seconds ([0-9.]+)$",pn.read_text(),re.M)
    q=re.search(r"^UNSAT active 3519 after (\d+) models 0$",pp.read_text(),re.M)
    assert n and q
    return {"input":relative(path),"input_sha256":sha(path),"canonical_profile":canonical,
            "status":"EXHAUSTED_AND_INDEPENDENT_PB_UNSAT","scope":"the full fixed four-direction profile only",
            "input_bad_triples":t["bad_triples"],**b,"method":mode,"native_nodes":int(n[1]),
            "native_leaves":int(n[2]),"native_seconds":float(n[4]),"native_log":relative(pn),"native_log_sha256":sha(pn),
            "pb_seconds":int(q[1]),"pb_log":relative(pp),"pb_log_sha256":sha(pp)}

def main():
    first=json.loads((D/"fibre-ledger.json").read_text())
    records=[]
    for j,item in enumerate(first,1):
        q=one(D/item["input"],D/f"progression/fibre{j}.native.log",D/f"progression/fibre{j}.log","initial exact fibres")
        for f in ("input_sha256","canonical_profile","native_log_sha256","pb_log_sha256"):
            assert item[f]==q[f]
        records.append(q)
    additional=lines(S/"ledger.jsonl")
    confirm={tuple(x["canonical_profile"]):x for x in lines(S/"confirmation.jsonl")}
    assert len(additional)==16 and len(confirm)==4
    for o in additional:
        f=D/o["source"]
        pref=f.stem.replace(".pool.","-candidate-")
        n=S/(pref+".native.log")
        if o["pb_agrees"]:
            winner=o;b=S/(pref+".pb.log")
        else:
            winner=confirm[tuple(o["canonical_profile"])]
            assert winner["source_sha256"]==o["source_sha256"] and winner["native_log_sha256"]==o["native_log_sha256"]
            b=D/winner["confirmation_log"]
        assert winner["pb_agrees"]
        w=one(f,n,b,"scout fixed fibre" if pref.startswith("scout-") else "explicitly diverse sampler fixed fibre")
        assert w["canonical_profile"]==o["canonical_profile"] and w["canonical_nocorner_key"]==o["canonical_nocorner_key"]
        assert w["input_sha256"]==o["source_sha256"] and w["native_log_sha256"]==o["native_log_sha256"]
        assert w["pb_log_sha256"]==winner["pb_log_sha256"]
        records.append(w)
    assert len(records)==len({tuple(o["canonical_profile"]) for o in records})==19
    print(json.dumps({"profile_count":19,"global_interval":[36,37],"confirmed_valid_37":False,
                      "total_native_nodes":sum(o["native_nodes"] for o in records),
                      "total_native_leaves":sum(o["native_leaves"] for o in records),
                      "total_pb_reported_seconds":sum(o["pb_seconds"] for o in records),
                      "records":records},indent=2))
if __name__=="__main__":main()

