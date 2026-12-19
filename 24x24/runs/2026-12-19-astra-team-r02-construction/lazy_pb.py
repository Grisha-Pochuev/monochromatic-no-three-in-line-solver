#!/usr/bin/env python3
"""One-worker lazy pseudo-Boolean feasibility search; Linux libz3 4.13+ via ctypes.

SAT only counts after checking the whole grid. UNSAT is a solver result, not a
release-quality certificate, until proof retention and independent replay.
"""
from argparse import ArgumentParser
from collections import defaultdict
from ctypes import (CDLL, c_void_p as V, c_char_p, c_uint, c_int, c_bool, POINTER, byref)
from ctypes.util import find_library
from itertools import combinations
from math import gcd, comb
from pathlib import Path
import json
import random
import time

N = 24
P = [(x,y) for x in range(N) for y in range(N) if (x+y)%2==0]
ID = {p:i for i,p in enumerate(P)}
REFLECT = lambda x,y: (23-x,23-y)
ROW = [80,63,48,35,24,15,8,3,0,0,0,0,0,0,0,0,3,8,15,24,35,48,63,80]
SUM = [0,0,0,26,48,66,80,93,106,118,126,130,130,126,118,106,93,80,66,48,26,0,0,0]
DIFF = [117,115,109,99,85,72,60,44,24,0,0,0]
EXCESS=[ROW[x]+ROW[y]+SUM[(x+y)//2]+DIFF[abs(x-y)//2]-213 for x,y in P]
assert len(P)==288 and min(EXCESS)>=0


def linekey(p, q):
    x,y=p
    u,v=q
    a,b=y-v,u-x
    d=gcd(a,b)
    a,b=a//d,b//d
    if a<0 or a==0 and b<0:
        a,b=-a,-b
    return (a,b,a*x+b*y)


def geometry():
    pair=defaultdict(set)
    for i,j in combinations(range(len(P)),2):
        pair[linekey(P[i],P[j])].update((i,j))
    lines=[(k,sorted(v)) for k,v in sorted(pair.items()) if len(v)>=3]
    assert len(lines)==3519
    return lines


def link_z3():
    lib=CDLL(find_library("z3") or "libz3.so.4")
    for name,value in [(b"sat.threads",b"1"),(b"parallel.enable",b"false")]:
        lib.Z3_global_param_set.argtypes=(c_char_p,c_char_p)
        lib.Z3_global_param_set.restype=None
        lib.Z3_global_param_set(name,value)
    sig={
      'mk_config': (V, []), 'del_config': (None, [V]),
      'set_param_value': (None, [V,c_char_p,c_char_p]), 'mk_context': (V, [V]),
      'mk_string_symbol': (V, [V,c_char_p]), 'mk_bool_sort': (V, [V]),
      'mk_const': (V, [V,V,V]), 'mk_true':(V,[V]), 'mk_false':(V,[V]), 'solver_set_initial_value':(None,[V,V,V,V]),  'mk_not': (V, [V,V]), 'mk_or': (V, [V,c_uint,POINTER(V)]),
      'mk_iff': (V, [V,V,V]), 'mk_atmost': (V, [V,c_uint,POINTER(V),c_uint]),
      'mk_atleast': (V, [V,c_uint,POINTER(V),c_uint]),
      'mk_pble': (V, [V,c_uint,POINTER(V),POINTER(c_int),c_int]),
      'mk_pbeq': (V, [V,c_uint,POINTER(V),POINTER(c_int),c_int]),
      'mk_solver_for_logic': (V, [V,V]), 'solver_inc_ref': (None,[V,V]),
      'solver_assert': (None,[V,V,V]), 'solver_check': (c_int,[V,V]),
      'solver_get_reason_unknown': (c_char_p,[V,V]), 'solver_get_model': (V,[V,V]),
      'solver_to_string': (c_char_p,[V,V]), 'model_inc_ref': (None,[V,V]),
      'model_dec_ref': (None,[V,V]), 'model_eval': (c_bool,[V,V,V,c_bool,POINTER(V)]),
      'get_bool_value': (c_int,[V,V]), 'mk_params': (V,[V]), 'params_inc_ref': (None,[V,V]),
      'params_set_uint': (None,[V,V,V,c_uint]),'solver_set_params':(None,[V,V,V]),
    }
    out={}
    for k,(rest,args) in sig.items():
        fn=getattr(lib,'Z3_'+k);fn.restype=rest;fn.argtypes=args;out[k]=fn
    return out


class Engine:
    def __init__(self, seed):
        self.z=Z=link_z3()
        config=Z["mk_config"]()
        Z["set_param_value"](config,b"model",b"true")
        self.ctx=c=Z["mk_context"](config);Z["del_config"](config)
        self.s=S=Z["mk_solver_for_logic"](c,self.symbol("QF_FD"));Z["solver_inc_ref"](c,S)
        self.sort=Z["mk_bool_sort"](c)
        self.seed=seed
        self.x=[self.var(f"x_{a}_{b}") for a,b in P]
    def symbol(self,name):return self.z["mk_string_symbol"](self.ctx,name.encode("ascii"))
    def var(self,name):return self.z["mk_const"](self.ctx,self.symbol(name),self.sort)
    def Not(self, x):return self.z["mk_not"](self.ctx,x)
    def at(self, key, z, t):return self.z[key](self.ctx,len(z),(V*len(z))(*z),t)
    def Or(self,z):return self.z["mk_or"](self.ctx,len(z),(V*len(z))(*z))
    def pb(self, key, z, w, t):
        assert len(w)==len(z)
        return self.z[key](self.ctx,len(z),(V*len(z))(*z),(c_int*len(w))(*w),t)
    def add(self,*q):
        for v in q:self.z["solver_assert"](self.ctx,self.s,v)
    def hint(self, names):
        chosen=set(names);v={True:self.z['mk_true'](self.ctx),False:self.z['mk_false'](self.ctx)}
        for i,p in enumerate(P):
            self.z['solver_set_initial_value'](self.ctx,self.s,self.x[i],v[p in chosen])
    def set_timeout(self, sec):
        z=self.z; P=z["mk_params"](self.ctx);z["params_inc_ref"](self.ctx,P)
        for k,v in {"timeout":max(1,int(1000*sec)),"random_seed":self.seed}.items():
            z["params_set_uint"](self.ctx,P,self.symbol(k),v)
        z["solver_set_params"](self.ctx,self.s,P)
    def solve(self,sec):
        self.set_timeout(sec)
        z=self.z;c=self.ctx
        r=z["solver_check"](c,self.s)
        if r==0:return "UNKNOWN:"+z["solver_get_reason_unknown"](c,self.s).decode(), None
        if r==-1:return "UNSAT",None
        m=z["solver_get_model"](c,self.s);z["model_inc_ref"](c,m)
        out=[]
        for i,v in enumerate(self.x):
            a=V()
            assert z["model_eval"](c,m,v,True,byref(a))
            u=z["get_bool_value"](c,a)
            assert u in (-1,1)
            if u==1:out.append(i)
        z["model_dec_ref"](c,m)
        return "SAT-RELAXATION",out


def priority(k):
    a,b,_=k
    return a==0 or b==0 or abs(a)==abs(b)


def weight(k):
    a,b,c=k
    if a==0:return ROW[c]
    if b==0:return ROW[c]
    if a==b:return SUM[c//2]
    if a==-b:return DIFF[abs(c)//2]
    return 0


def save_state(folder, fn, v):
    p=folder / fn
    tm=p.with_suffix(p.suffix+".new")
    tm.write_text(v,encoding="utf-8")
    tm.replace(p)


def exact_bad(S):
    A=[P[i] for i in S]
    return sum((u-x)*(b-y)==(a-x)*(v-y)
               for (x,y),(u,v),(a,b) in combinations(A,3))


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--seconds",type=int,default=540)
    parser.add_argument("--chunk",type=int,default=50)
    parser.add_argument("--seed",type=int,required=True)
    parser.add_argument("--start",type=int,choices=(0,1,2),default=1,
                        help="0: four dirs only; 1: also short directions; 2: all from start")
    parser.add_argument("--profile",type=Path,help="optional fixed four-direction fibre, from a 37-point trial")
    parser.add_argument("--hint",type=Path)
    parser.add_argument("--resume",action="store_true")
    parser.add_argument("--run",type=Path,required=True)
    opt=parser.parse_args()
    opt.run.mkdir(parents=True,exist_ok=True)
    raw=geometry()
    major=[i for i,(k,v) in enumerate(raw) if priority(k)]
    C=Engine(opt.seed);X=C.x
    C.add(C.pb("mk_pbeq",X,[1]*len(X),37))
    if opt.hint:
        h=[tuple(map(int,l.split())) for l in opt.hint.read_text().splitlines() if l.strip()]
        assert len(set(h))==37 and all(p in ID for p in h)
        C.hint(h)
    budgetX=[X[i] for i in range(len(P)) if EXCESS[i]]
    budgetW=[e for e in EXCESS if e]
    for j in major:
        lk,p=raw[j]
        atoms=[X[i] for i in p]
        for r in range(1,3):
            w=weight(lk)
            if not w:continue
            occ=C.var(f"occ_{j}_{r}")
            C.add(C.z["mk_iff"](C.ctx,occ,C.at("mk_atleast",atoms,r)))
            budgetX.append(C.Not(occ));budgetW.append(w)
    assert sum(weight(raw[j][0]) for j in major)==4023
    C.add(C.pb("mk_pble",budgetX,budgetW,165))
    C.add(C.Or([C.Not(X[ID[0,0]]),C.Not(X[ID[23,23]])]))
    edges=[[i for i,(x,y) in enumerate(P) if x==0 and y!=2],
           [i for i,(x,y) in enumerate(P) if y==0 and x!=2],
           [i for i,(x,y) in enumerate(P) if x==23 and y!=21],
           [i for i,(x,y) in enumerate(P) if y==23 and x!=21]]
    for e in edges:C.add(C.Or([X[i] for i in e]))
    on=set()
    def enable(j):
        if j not in on:
            C.add(C.at("mk_atmost",[X[i] for i in raw[j][1]],2))
            on.add(j)
    for j in major:enable(j)
    if opt.start:
        for j,((a,b,c),p) in enumerate(raw):
            if opt.start==2 or max(abs(a),abs(b))<=2:enable(j)
    if opt.profile:
        profile=[tuple(map(int,l.split())) for l in opt.profile.read_text().splitlines() if l.strip()]
        assert len(profile)==len(set(profile))==37 and all(p in ID for p in profile)
        Q={ID[p] for p in profile}
        families={}
        for i,(x,y) in enumerate(P):
            for f,g in enumerate((x,y,x+y,x-y)):families.setdefault((f,g),[]).append(i)
        sig={k:len(Q.intersection(ls)) for k,ls in families.items()}
        if max(sig.values())>2:
            print("INVALID-PROFILE: a required projection already exceeds capacity two.",flush=True)
            return
        for k,ls in families.items():
            C.add(C.pb("mk_pbeq",[X[i] for i in ls],[1]*len(ls),sig[k]))
        save_state(opt.run,"profile.json",json.dumps({str(k):v for k,v in sorted(sig.items())})+"\n")
    state=opt.run/"active.json"
    best=7771;count=0
    if opt.resume and state.exists():
        have=json.loads(state.read_text())
        assert have["n"]==24 and have["ordering"]=="lex-normalized-v1"
        for j in have["active"]:enable(j)
        best,count=have["best"],have["models"]
    start=time.monotonic();seed=random.Random(opt.seed);unknown=0
    print(json.dumps({"seed":opt.seed,"active":len(on),"prior_models":count,"prior_best":best}),flush=True)
    while time.monotonic() - start < opt.seconds:
        remaining=opt.seconds-(time.monotonic()-start)
        rr,s=C.solve(min(opt.chunk,remaining))
        if s is None:
            print(rr,"active",len(on),"after",int(time.monotonic()-start),"models",count,flush=True)
            if rr=="UNSAT":
                save_state(opt.run,"UNSAT.smt2",C.z["solver_to_string"](C.ctx,C.s).decode())
                break
            unknown+=1
            if unknown>=3:break
            continue
        unknown=0;count+=1
        assert len(s)==len(set(s))==37
        ss=set(s)
        bad=[(j,len(ss.intersection(ls))) for j,(k,ls) in enumerate(raw)]
        bad=[(j,o) for j,o in bad if o>2]
        q=sum(comb(o,3) for _,o in bad)
        assert not any(j in on for j,_ in bad)
        coord="".join(f"{P[i][0]} {P[i][1]}\n" for i in s)
        if q<best:
            assert exact_bad(s)==q
            save_state(opt.run,"best-trial.txt",coord);best=q
            print("new best",q,"models",count,"active",len(on),flush=True)
        for j,_ in bad:enable(j)
        save_state(opt.run,"active.json",json.dumps({"n":24,"ordering":"lex-normalized-v1","active":sorted(on),"best":best,"models":count})+"\n")
        if q==0:
            assert exact_bad(s)==0
            save_state(opt.run,"solution37.txt",coord)
            print("SAT-VERIFIED",flush=True);return
        if count%10==0:print("models",count,"active",len(on),"best",best,flush=True)
    print("END",count,"models",len(on),"active lines",best,"best exact triple count",flush=True)
if __name__=="__main__":main()

