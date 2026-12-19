#!/usr/bin/env python3
"""Rank new four-direction profiles, skip all D4-equivalent repeats, solve exact fibres in series."""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
import hashlib,json,subprocess,sys
from fibre_ledger import orbit
from verify_candidate import audit

def coords(p):
    return [tuple(map(int,l.split())) for l in p.read_text().splitlines() if l.strip()]

def boundary(P):
    K=set(P)&{(0,0),(23,23)}
    def edges(q):
        return [sorted(p[1-i] for p in q if p[i]==r) for i,r in ((0,0),(0,23),(1,0),(1,23))]
    E=edges(P)
    ret={"literal_edges":E,"corners":sorted(K),"canonical_nocorner_key":None}
    if not K and all(len(e)==2 for e in E):
        A=list(combinations(range(2,23,2),2))
        def key(e):
            z=0
            for j,a in enumerate(e):
                z=z*55+A.index(tuple(sorted(23-i if j in (1,3) else i for i in a)))
            return z
        ret["canonical_nocorner_key"]=min(key(edges([((23-y,23-x) if k&1 else (23-x,23-y)) if k&2
                       else (y,x) if k&1 else (x,y) for x,y in P])) for k in range(4))
    return ret

def main():
    a=ArgumentParser(description=__doc__)
    a.add_argument("--native",type=Path,required=True)
    a.add_argument("--pool-prefix",choices=("scout","sampler"),default="scout")
    a.add_argument("--native-seconds",type=int,default=10)
    a.add_argument("--pb-seconds",type=int,default=45)
    a.add_argument("--limit",type=int,default=16)
    a.add_argument("--pb-limit",type=int,default=12)
    z=a.parse_args()
    base=Path(".")
    D=base/"progression"/"scout-fibres"
    D.mkdir(parents=True,exist_ok=True)
    prior=[base/f for f in ["progression/proj.profile.txt","progression/proj2.profile.txt","progression/lazy/best-trial.txt"]]
    done={tuple(orbit(coords(f))) for f in prior if f.exists()}
    out=D/"ledger.jsonl"
    if out.exists():
        for l in out.read_text().splitlines():
            if l.strip():done.add(tuple(json.loads(l)["canonical_profile"]))
    inputs=[]
    for f in sorted((base/"progression").glob(z.pool_prefix+".pool.*.txt")):
        P=coords(f);r=audit(P,37)
        assert r["parity"]==0
        sig=tuple(orbit(P))
        assert all(max(x)<="2" and sum(map(int,x))==37 for x in sig), f
        if r["valid"]:
            print("SAT-VERIFIED",f,flush=True)
            return
        inputs.append((r["bad_triples"],f,sig))
    inputs.sort()
    print("CANDIDATES",len(inputs),flush=True)
    runs=pbs=0
    for bad,f,sig in inputs:
        if runs>=z.limit:break
        if sig in done:continue
        done.add(sig);runs+=1
        stem=D/f"{z.pool_prefix}-candidate-{f.stem.split('.')[-1]}"
        n=subprocess.run(["nice","-n","19",str(z.native),str(f),str(z.native_seconds),str(stem)+".37.txt"],
                         text=True,capture_output=True,check=True)
        Path(str(stem)+".native.log").write_text(n.stdout)
        print(f,"bad",bad,n.stdout.strip(),flush=True)
        if n.stdout.startswith("SAT"):
            P=coords(Path(str(stem)+".37.txt"))
            assert audit(P,37)["valid"] and tuple(orbit(P))==sig
            print("SAT-VERIFIED",str(stem)+".37.txt",flush=True)
            return
        s={"source":f.as_posix(),"source_sha256":hashlib.sha256(f.read_bytes()).hexdigest(),"canonical_profile":sig,"input_conflicts":bad,
           **boundary(coords(f)), "native_status":n.stdout.strip(),"native_log_sha256":hashlib.sha256(n.stdout.encode()).hexdigest(),
           "pb_agrees":False}
        if n.stdout.startswith("EXHAUSTED") and pbs<z.pb_limit:
            pbs+=1
            q=subprocess.run(["nice","-n","19",sys.executable,"-B","lazy_pb.py","--seed",str(20261300+pbs),
                        "--seconds",str(z.pb_seconds),"--chunk",str(z.pb_seconds),"--start","2",
                        "--profile",str(f),"--hint",str(f),"--run",str(stem)+".pb"],text=True,capture_output=True,check=True)
            Path(str(stem)+".pb.log").write_text(q.stdout)
            s["pb_agrees"]="\nUNSAT active" in q.stdout
            s["pb_log_sha256"]=hashlib.sha256(q.stdout.encode()).hexdigest()
            print("PB",s["pb_agrees"],q.stdout.strip().replace("\n"," | "),flush=True)
            sat=Path(str(stem)+".pb")/"solution37.txt"
            if sat.exists():
                P=coords(sat)
                assert audit(P,37)["valid"] and tuple(orbit(P))==sig
                print("SAT-VERIFIED",sat,flush=True)
                return
        with out.open("a",encoding="utf-8")as f2:f2.write(json.dumps(s)+"\n")
    print("SCOUT END",runs,"unique profiles;",pbs,"cross-checks started",flush=True)

if __name__=="__main__":main()
