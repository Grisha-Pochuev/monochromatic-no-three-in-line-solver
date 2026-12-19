#!/usr/bin/env python3
"""Check only novel full four-direction signatures from this R03 run."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from broad_pb import HERE,R02,read_tables,xysd_key,xysd_turn,sd_key
from verify_candidate import audit
from scout_check import boundary

D=HERE/"final-exact"
D.mkdir(exist_ok=True)
files=[HERE/"restricted-lazy"/"best-trial.txt",HERE/"rectwalk.near.txt",HERE/"flow37.near.txt"]
table=read_tables()
closed={min(xysd_turn(q,t) for t in range(4)) for q in table["verified-xysd"]}
seen=set(closed)
for i,f in enumerate(files,1):
    if not f.exists():continue
    T=[tuple(map(int,l.split())) for l in f.read_text().splitlines() if l.strip()]
    q=audit(T,37)
    if q["valid"]:
        print("SAT-VERIFIED",f.relative_to(HERE),flush=True);break
    raw=xysd_key(T)
    sig=min(xysd_turn(raw,t) for t in range(4))
    if sig in seen:
        print("SKIP-R02-OR-SYMMETRY",f.relative_to(HERE),flush=True);continue
    seen.add(sig)
    assert all(max(v)<="2" and sum(map(int,v))==37 for v in sig)
    b=boundary(T)
    assert b["canonical_nocorner_key"] is not None
    d={"source":f.relative_to(HERE).as_posix(),"source_sha256":hashlib.sha256(f.read_bytes()).hexdigest(),
       "canonical_profile":sig,"input_conflicts":q["bad_triples"],**b}
    stem=D/f"r03-{i}"
    n=subprocess.run(["nice","-n","19",str(HERE/".r03-fibre"),str(f),"20",str(stem)+".37.txt"],
                     cwd=HERE,capture_output=True,text=True,check=True)
    pn=Path(str(stem)+".native.log")
    pn.write_text(n.stdout)
    d.update({"native_status":n.stdout.strip(),"native_log":pn.relative_to(HERE).as_posix(),
              "native_log_sha256":hashlib.sha256(pn.read_bytes()).hexdigest(),"pb_agrees":False})
    if n.stdout.startswith("SAT"):
        f37=Path(str(stem)+".37.txt")
        assert audit([tuple(map(int,l.split())) for l in f37.read_text().splitlines()],37)["valid"]
        print("SAT-VERIFIED",f37.relative_to(HERE),flush=True);break
    if n.stdout.startswith("EXHAUSTED"):
        out=subprocess.run(["nice","-n","19",sys.executable,"-B",str(R02/"lazy_pb.py"),
             "--seed",str(20261340+i),"--seconds","52","--chunk","52","--start","2",
             "--profile",str(f),"--hint",str(f),"--run",str(stem)+".pb"],cwd=HERE,text=True,capture_output=True,check=True)
        pp=Path(str(stem)+".pb.log");pp.write_text(out.stdout)
        d.update({"pb_agrees":"\nUNSAT active" in out.stdout,"pb_log":pp.relative_to(HERE).as_posix(),
                  "pb_log_sha256":hashlib.sha256(pp.read_bytes()).hexdigest()})
        pc=Path(str(stem)+".pb")/"solution37.txt"
        if pc.exists():
            assert audit([tuple(map(int,l.split())) for l in pc.read_text().splitlines()],37)["valid"]
            print("SAT-VERIFIED",pc.relative_to(HERE),flush=True);break
    print(json.dumps(d),flush=True)
    with (D/"ledger.jsonl").open("a") as out:out.write(json.dumps(d)+"\n")


print("END R03 FIXED FIBRES",flush=True)
