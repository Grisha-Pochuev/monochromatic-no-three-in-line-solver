#!/usr/bin/env python3
"""Sample new complete four-direction profiles; blocked sampling profiles are not proofs."""
import argparse
from collections import defaultdict
from pathlib import Path
import random,json,time
from lazy_pb import Engine,P,ID,EXCESS,geometry,priority,weight,save_state,exact_bad
from fibre_ledger import orbit

def points(path):
    return [tuple(map(int,l.split())) for l in path.read_text().splitlines() if l.strip()]

def all_forms(S):
    for k in range(4):
        yield [((23-y,23-x) if k&1 else (23-x,23-y)) if k&2 else (y,x) if k&1 else (x,y) for x,y in S]

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--seconds",type=int,default=390)
    a.add_argument("--count",type=int,default=30)
    a.add_argument("--seed",type=int,required=True)
    o=a.parse_args()
    D=Path("progression")
    D.mkdir(exist_ok=True)
    rnd=random.Random(o.seed)
    old=[D/"proj.profile.txt",D/"proj2.profile.txt",D/"lazy/best-trial.txt"]
    old.extend(sorted(D.glob("scout.pool.*.txt")))
    old.extend(sorted(D.glob("sampler.pool.*.txt")))
    families={}
    for i,(x,y) in enumerate(P):
        for d,k in enumerate((x,y,x+y,x-y)):families.setdefault((d,k),[]).append(i)
    E=Engine(o.seed);X=E.x
    rr=geometry()
    major=[j for j,(k,ls) in enumerate(rr) if priority(k)]
    E.add(E.pb("mk_pbeq",X,[1]*len(X),37))
    budgetX=[X[i] for i in range(len(P)) if EXCESS[i]]
    budgetW=[e for e in EXCESS if e]
    for j in major:
        lk,p=rr[j];atoms=[X[i] for i in p]
        for r in range(1,3):
            w=weight(lk)
            if not w:continue
            occ=E.var(f"occ_{j}_{r}")
            E.add(E.z["mk_iff"](E.ctx,occ,E.at("mk_atleast",atoms,r)))
            budgetX.append(E.Not(occ));budgetW.append(w)
    assert sum(weight(rr[j][0]) for j in major)==4023
    E.add(E.pb("mk_pble",budgetX,budgetW,165))
    E.add(E.Or([E.Not(X[ID[0,0]]),E.Not(X[ID[23,23]])]))
    for e in ((0,0,2),(1,0,2),(0,23,21),(1,23,21)):
        d,k,forbid=e;E.add(E.Or([X[i] for i,p in enumerate(P) if p[d]==k and p[1-d]!=forbid]))
    on=set()
    factor={}
    def plus(j):
        if j not in on:
            E.add(E.at("mk_atmost",[X[i] for i in rr[j][1]],2));on.add(j)
    for j,(k,ls) in enumerate(rr):
        if priority(k) or max(abs(k[0]),abs(k[1]))<=2:plus(j)

    seen=set()
    banned=set()
    def no_good(S):
        k=tuple(orbit(S))
        if k in seen:return
        seen.add(k)
        for U in all_forms(S):
            u={ID[c] for c in U}
            profile=tuple(len(u.intersection(f)) for f in families.values())
            assert max(profile)<=2 and sum(profile)==4*37
            if profile in banned:continue
            banned.add(profile)
            different=[]
            for j,(occ,L) in enumerate(zip(profile,families.values())):
                key=j,occ
                if key not in factor:
                    factor[key]=E.Not(E.pb("mk_pbeq",[X[i] for i in L],[1]*len(L),occ))
                different.append(factor[key])
            E.add(E.Or(different))
    for f in old:
        if f.exists():no_good(points(f))
    prefix=max((int(x.stem.split(".")[-1]) for x in D.glob("sampler.pool.*.txt")),default=0)
    done=0
    start=time.monotonic()
    print("SAMPLE START",len(seen),"blocked profile orbits",len(on),"line constraints","seed",o.seed,flush=True)
    while done<o.count:
        rem=o.seconds-(time.monotonic()-start)
        if rem<=0:break
        info,ss=E.solve(min(85,rem))
        if ss is None:
            print(info,"after",round(time.monotonic()-start,2),"models",done,flush=True)
            if info=="UNSAT":break
            continue
        S=[P[i] for i in ss]
        assert len(set(ss))==37 and tuple(orbit(S)) not in seen
        q=exact_bad(ss);done+=1
        data="".join(f"{x} {y}\n" for x,y in S)
        name=f"sampler.pool.{prefix+done}.txt"
        save_state(D,name,data)
        if not q:
            save_state(D,"sampler.37.txt",data);print("SAT-VERIFIED",name,flush=True);return
        no_good(S)
        free=set(ss)
        bad=[j for j,(_,p) in enumerate(rr) if len(free.intersection(p))>2]
        rnd.shuffle(bad)
        for j in bad[:4]:plus(j)
        print(name,"bad triples",q,"active lines",len(on),"total distinct profiles",len(seen),flush=True)
    print("SAMPLE END",done,"new profiles; no complete valid 37 in this restricted sampling run",flush=True)

if __name__=="__main__":main()
