#!/usr/bin/env python3
"""Independent all-line pseudo-Boolean replay of the exact 36-base overlap threshold."""
import argparse,hashlib,itertools,json,math,re,sys,time
from pathlib import Path
from controls import read,R02,sha
sys.path.insert(0,str(R02))
from lazy_pb import Engine,P,ID,geometry
from verify_candidate import audit
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("seed",type=Path)
    a.add_argument("native",type=Path)
    a.add_argument("--seconds",type=int,default=40)
    a.add_argument("--random-seed",type=int,required=True)
    a.add_argument("--out",type=Path,required=True)
    k=a.parse_args()
    L=k.native.read_text().splitlines()
    for l in L:
        if l.startswith("SAT "):
            pts=[tuple(map(int,p.split(","))) for p in l.split()[1:]]
            assert audit(pts,37)["valid"]
            k.out.with_suffix(".37.txt").write_text("".join(f"{x} {y}\n" for x,y in sorted(pts)))
            print(json.dumps({"status":"SAT-REAL-37","native_sha256":sha(k.native)}),flush=True);return
    complete=[]
    for l in L:
        v=re.match(r"^d (\d+) subsets (\d+) .* status NO-WITNESS-WITH-EXACTLY-d-DELETIONS$",l)
        if v:
            d,n=map(int,v.groups());assert d==len(complete) and n==math.comb(36,d);complete.append(d)
    if not complete:
        print(json.dumps({"status":"NO_COMPLETED_NATIVE_SHELL","native_sha256":sha(k.native)}),flush=True);return
    base=read(k.seed);assert base<=set(P)
    dmax=max(complete);target=36-dmax
    start=time.monotonic();L=geometry();C=Engine(k.random_seed);x=C.x
    C.add(C.at("mk_atleast",x,37),C.at("mk_atmost",x,37))
    C.add(C.at("mk_atleast",[x[ID[p]] for p in sorted(base)],target))
    for _,v in L:C.add(C.at("mk_atmost",[x[j] for j in v],2))
    t=math.floor(time.monotonic()-start)
    ans,z=C.solve(k.seconds)
    out={"status":ans,"overlap_at_least":target,"native_complete_radius":dmax,"native_shells":complete,
         "full_lines":len(L),"safety_scope":"this single baseline up to eight board isometries",
         "source_sha256":sha(k.seed),"native_sha256":sha(k.native),"elapsed":round(time.monotonic()-start,3)}
    if z is not None:
        p=[P[v] for v in z];assert audit(p,37)["valid"] and len(set(p)&base)>=target
        k.out.with_suffix(".37.txt").write_text("".join(f"{x} {y}\n" for x,y in sorted(p)))
        out["status"]="SAT-REAL-37"
    if ans=="UNSAT":
        k.out.with_suffix(".smt2").write_text(C.z["solver_to_string"](C.ctx,C.s).decode()+"\n(check-sat)\n")
    print(json.dumps(out),flush=True)
if __name__=="__main__":main()
