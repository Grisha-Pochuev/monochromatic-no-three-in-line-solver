#!/usr/bin/env python3
"""Use native + PB independent checking for a novel best diagnostic's entire XYSD fibre."""
from pathlib import Path
import hashlib,json,subprocess,sys
from search_r05 import H,R03,ID,load,xysd_key,xysd_turn,audit
sys.path.insert(0,str(R03.parent/"2026-12-19-astra-team-r02-construction"))
from scout_check import boundary
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
  R02=R03.parent/"2026-12-19-astra-team-r02-construction"
  winner=[f for f in (H/"global"/"solution37.txt",H/"lazy"/"solution37.txt") if f.is_file()]
  if winner:
    for f in winner:
      p=[tuple(map(int,l.split())) for l in f.read_text().splitlines() if l.strip()]
      q=audit(p,37);assert q["valid"]
      print("SAT-REAL-37",f.relative_to(H),sha(f),json.dumps(q),flush=True)
    return
  if list(H.glob("*/UNSAT-await-independent-replay.smt2")):
    print("SOLVER-ONLY UNSAT PRESENT; requires new independent guarded proof, do not claim closure",flush=True);return
  F=H/"lazy"/"best-trial.txt"
  if not F.is_file():print("No novel diagnostic available for independently checked fixed fibre",flush=True);return
  p=[tuple(map(int,l.split())) for l in F.read_text().splitlines() if l.strip()]
  q=audit(p,37);assert q["parity"]==0 and 0<q["bad_triples"] and len(set(p))==37
  T,*_=load()
  sig=min(xysd_turn(xysd_key(p),k) for k in range(4))
  prev={min(xysd_turn(w,k) for k in range(4)) for w in T["verified-xysd"]}
  if sig in prev:print("SKIP verified prior symmetry",flush=True);return
  assert p and all(set(w)<={"0","1","2"} for w in sig) and all(t in ID for t in p)
  D=H/"post-probe";D.mkdir(exist_ok=True)
  W=D/"native.37.txt"
  subprocess.run(["nice","-n","19","g++","-O3","-std=c++17",str(R02/"fibre.cpp"),"-o",str(H/".r05-fibre")],cwd=H,check=True)
  n=subprocess.run(["nice","-n","19",str(H/".r05-fibre"),str(F),"20",str(W)],cwd=H,check=True,capture_output=True,text=True)
  N=D/"native.log";N.write_text(n.stdout)
  d={"source":F.relative_to(H).as_posix(),"source_sha256":sha(F),"profile":sig,"diagnostic_triples":q["bad_triples"],
     "native_ledger":n.stdout.strip(),"native_log_sha256":sha(N),**boundary(p),"independent":False}
  if n.stdout.startswith("EXHAUSTED "):
    b=subprocess.run(["nice","-n","19",sys.executable,"-B",str(R02/"lazy_pb.py"),"--seconds","52","--chunk","52",
        "--seed","20261348","--start","2","--profile",str(F),"--hint",str(F),"--run",str(D/"pb")],
         cwd=H,check=True,capture_output=True,text=True)
    Z=D/"pb.log";Z.write_text(b.stdout)
    d.update({"independent":"\nUNSAT active " in b.stdout,"pb_log_sha256":sha(Z)})
  for f in (W,D/"pb"/"solution37.txt"):
    if f.is_file():
      a=[tuple(map(int,l.split())) for l in f.read_text().splitlines() if l.strip()]
      valid=audit(a,37);assert valid["valid"]
      print("SAT-REAL-37",f.relative_to(H),sha(f),json.dumps(valid),flush=True)
  (D/"ledger.json").write_text(json.dumps(d,indent=2)+"\n")
  print(json.dumps(d),flush=True)
if __name__=="__main__":main()
