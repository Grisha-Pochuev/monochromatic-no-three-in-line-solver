#!/usr/bin/env python3
"""Independent all-line check of the conditional modular skeleton claims."""
from collections import Counter
import argparse,hashlib,json,sys
from ctypes import CDLL,c_void_p
from ctypes.util import find_library
from itertools import combinations
from pathlib import Path
HERE=Path(__file__).resolve().parent
R02=HERE.parent/"2026-12-19-astra-team-r02-construction"
sys.path.insert(0,str(R02))
from lazy_pb import Engine,P,ID,ROW,SUM,DIFF,geometry
from verify_candidate import audit
BOARD=set(P)
def res(p):
    x,y=p
    return ((x+y)//2%2)*2+(x-y)//2%2
def turn(p,t):
    x,y=p
    if t&1:x,y=y,x
    if t&2:x,y=23-x,23-y
    return x,y
def isok(q):
    return not any((bx-ax)*(cy-ay)==(cx-ax)*(by-ay) for (ax,ay),(bx,by),(cx,cy) in combinations(q,3))
def canonical(mask,s):
    a=[]
    for t in range(4):
        B=[sum(1<<j for j in {res(turn(p,t)) for p in P if mask>>res(p)&1}),sorted(turn(p,t) for p in s)]
        a.append(B)
    return min(a)
def plain_geometry():
    raw=geometry()
    assert {res(p) for p in P}==set(range(4)) and len(raw)==3519
    for _,q in raw:
        assert len({res(P[i]) for i in q})<=2
    assert 4*sum(ROW)+2*sum(SUM)+2*DIFF[0]+4*sum(DIFF[1:])==8046
    D=[ROW[x]+ROW[y]+SUM[(x+y)//2]+DIFF[abs(x-y)//2] for x,y in P]
    assert min(D)==213 and 8046-37*min(D)==165
    return raw
def rows(f):
    for line in f.read_text().splitlines():
        bits,n,*tail=line.split()
        assert len(bits)==4 and set(bits)<=set('01') and bits.count('1') in (1,2)
        mask=sum((b=='1')<<i for i,b in enumerate(bits));n=int(n)
        assert len(tail)==n+2 and tail[-2] in ("SAT","EXHAUSTED","UNKNOWN")
        s=sorted(tuple(map(int,p.split(","))) for p in tail[:n]);k=int(tail[-1])
        assert len(set(s))==len(s) and set(s)<=BOARD and all(mask>>res(p)&1 for p in s)
        assert isok(s) and canonical(mask,s)==[mask,s]
        yield mask,s,tail[-2],k
def solve(seed,seconds,raw,mask,ss):
    C=Engine(seed);x=C.x;s=set(ss)
    C.add(C.at("mk_atleast",x,37),C.at("mk_atmost",x,37))
    for p in P:
        if mask>>res(p)&1:C.add(x[ID[p]] if p in s else C.Not(x[ID[p]]))
    for _,v in raw:C.add(C.at("mk_atmost",[x[i] for i in v],2))
    try:
        ans,q=C.solve(seconds)
    finally:
        z3=CDLL(find_library("z3") or "libz3.so.4")
        libdel=z3.Z3_del_context
        libdel.argtypes=(c_void_p,)
        libdel.restype=None
        libdel(C.ctx)
    if q is not None:
        p=[P[i] for i in q];assert audit(p,37)["valid"]
        assert {k for k in p if (mask>>res(k)&1)}==s
        return "SAT",p
    return ans,None
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("cases",type=Path,nargs="?")
    a.add_argument("--independent",type=int,default=0,help="at most this many exact closed cases")
    a.add_argument("--seconds",type=int,default=10)
    z=a.parse_args();h=plain_geometry()
    print(json.dumps({"cells_per_residue":Counter(map(res,P)),"maximal_lines":len(h),"denominator":213,"integer_budget":165}),flush=True)
    if not z.cases:return
    seen=set();counts=Counter();nodes=0;replayed=0
    for m,s,state,k in rows(z.cases):
        sk=(m,tuple(s));assert sk not in seen;seen.add(sk)
        counts[state]+=1;nodes+=k
        if replayed<z.independent and state=="EXHAUSTED":
            v,p=solve(20261341+replayed,z.seconds,h,m,s)
            d={"fixed_mask":m,"fixed_cells":s,"native_nodes":k,"independent_status":v}
            if p is not None:
                d["points37"]=p
                z.cases.with_suffix(".independent.37.txt").write_text("".join(f"{x} {y}\n" for x,y in sorted(p)))
            print(json.dumps(d),flush=True);replayed+=1
            if p is not None:break
    print(json.dumps({"counts":counts,"nodes":nodes,"independent_replayed":replayed,
                      "case_sha256":hashlib.sha256(z.cases.read_bytes()).hexdigest()}),flush=True)
if __name__=="__main__":main()
