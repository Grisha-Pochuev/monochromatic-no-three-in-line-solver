#!/usr/bin/env python3
"""Second-method confirmation of already exhausted native scouting profiles, without resampling."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from fibre_ledger import orbit
from scout_check import coords
from verify_candidate import audit

D=Path("progression/scout-fibres")
path=D/"ledger.jsonl"
save=D/"confirmation.jsonl"
ledger=[json.loads(l) for l in path.read_text().splitlines() if l.strip()]
confirmed={tuple(o["canonical_profile"]) for o in ledger if o["pb_agrees"]}
seen={}
if save.exists():
    for l in save.read_text().splitlines():
        if l.strip():
            r=json.loads(l)
            seen[tuple(r["canonical_profile"])]=r
            if r["pb_agrees"]:confirmed.add(tuple(r["canonical_profile"]))
for i,r in enumerate(ledger,1):
    sig=tuple(r["canonical_profile"])
    if sig in confirmed or sig in seen or not r["native_status"].startswith("EXHAUSTED"):
        continue
    f=Path(r["source"])
    assert hashlib.sha256(f.read_bytes()).hexdigest()==r["source_sha256"]
    assert tuple(orbit(coords(f)))==sig
    stem=D/(f.stem.replace(".pool.","-candidate-")+".crosscheck")
    out=subprocess.run(["nice","-n","19",sys.executable,"-B","lazy_pb.py","--seed",str(20261400+i),
                        "--seconds","45","--chunk","45","--start","2","--profile",str(f),
                        "--hint",str(f),"--run",str(stem)],capture_output=True,text=True,check=True)
    log=Path(str(stem)+".log")
    log.write_text(out.stdout)
    sat=stem/"solution37.txt"
    if sat.exists():
        P=coords(sat)
        assert tuple(orbit(P))==sig and audit(P,37)["valid"]
        print("SAT-VERIFIED",sat,flush=True)
        sys.exit(0)
    ok="\nUNSAT active" in out.stdout
    print(f,"PB-AGREES" if ok else "PB-UNKNOWN",out.stdout.replace("\n"," | "),flush=True)
    d=dict(r)
    d.update({"pb_agrees":ok,"original_pb_log_sha256":r.get("pb_log_sha256"),
              "confirmation_log":log.as_posix(),"pb_log_sha256":hashlib.sha256(log.read_bytes()).hexdigest()})
    with save.open("a",encoding="utf-8") as o:o.write(json.dumps(d)+"\n")
    seen[sig]=d
    if ok:confirmed.add(sig)
print("CONFIRM END",len(confirmed),"scout profiles closed by both recorded methods",flush=True)

