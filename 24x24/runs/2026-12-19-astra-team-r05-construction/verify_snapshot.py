#!/usr/bin/env python3
"""Verify frozen inputs and completed coordinate/fibre evidence."""
import json,re
from search_r05 import H,sha,load,audit_encoding,xysd_key,xysd_turn,audit,ID
def main():
  T,m,G,k,Q,U=load()
  guard=audit_encoding(m,G,k,Q)
  pre=(H/"guard.audit.log").read_text().splitlines();assert len(pre)==1 and pre[0].startswith("AUDIT ")
  assert guard==json.loads(pre[0][len("AUDIT "):])
  phases={}
  for n in ("global","lazy"):
    child=H/n;f=H/(n+".log")
    if not f.is_file():continue
    line=f.read_text().splitlines()
    init=[json.loads(a[6:]) for a in line if a.startswith("START ")]
    assert len(init)==1;d={"init":init[0]}
    history=[int(a.split()[4]) for a in line if a.startswith("MODEL ")]
    if (child/"best-trial.txt").is_file():
      p=[tuple(map(int,l.split())) for l in (child/"best-trial.txt").read_text().splitlines() if l.strip()]
      assert len(set(p))==37 and all(c in ID for c in p)
      z=audit(p,37);assert z["bad_triples"]==min(history);d["best"]=z
    elif history:raise AssertionError(n)
    if (child/"solution37.txt").is_file():
      p=[tuple(map(int,l.split())) for l in (child/"solution37.txt").read_text().splitlines() if l.strip()]
      q=audit(p,37);assert q["valid"];d["valid"]=q
    if line[-1].startswith("END "):
      d["end"]=json.loads(line[-1][4:])
      assert len(history)==d["end"]["models"]
    elif line[-1].startswith("UNSAT-SOLVER-ONLY"):
      d["solver_only_no_proof"]=True
    elif line[-1].startswith("SAT-REAL-37"):
      assert "valid" in d
    else:raise AssertionError(line[-1])
    phases[n]=d
  q=H/"post-probe"/"ledger.json";p={}
  if q.is_file():
    p=json.loads(q.read_text());f=H/p["source"];assert sha(f.read_bytes())==p["source_sha256"]
    S=[tuple(map(int,l.split())) for l in f.read_text().splitlines() if l.strip()]
    profile=min(xysd_turn(xysd_key(S),t) for t in range(4))
    assert tuple(p["profile"])==profile and p["diagnostic_triples"]==audit(S,37)["bad_triples"]
    assert profile not in {min(xysd_turn(w,t) for t in range(4)) for w in T["verified-xysd"]}
    l=(q.parent/"native.log").read_bytes()
    assert p["native_log_sha256"]==sha(l) and p["native_ledger"]==l.decode().strip()
    if p["independent"]:
      assert l.startswith(b"EXHAUSTED ")
      l=(q.parent/"pb.log").read_bytes();assert p["pb_log_sha256"]==sha(l) and b"\nUNSAT active " in l
  print(json.dumps({"guards":guard,"phases":phases,"novel_fixed_fibre":p},indent=2))
if __name__=="__main__":main()
