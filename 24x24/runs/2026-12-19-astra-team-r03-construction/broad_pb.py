#!/usr/bin/env python3
"""Global 37 search with guarded, verified broad S/D tables from the R02 lanes."""
import argparse
from collections import defaultdict, Counter
from functools import lru_cache
import hashlib,json,random,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
R02=HERE.parent/"2026-12-19-astra-team-r02-construction"
sys.path.insert(0,str(R02))
from lazy_pb import Engine,P,ID,EXCESS,geometry,priority,weight,save_state,exact_bad
from verify_candidate import audit

TAG=(("no-corner-1374.keys",1374,"sha256","no-corner"),
     ("one-corner-66.keys",66,"sha256","one-corner"),
     ("singleton-20-8.keys",8,"sha256","singleton20"),
     ("verified-xysd-19.keys",19,"sha256","verified-xysd"))
AX=[list(range(24)),list(range(24)),list(range(0,47,2)),list(range(-22,23,2))]
GROUPS=[lambda x,y:x,lambda x,y:y,lambda x,y:x+y,lambda x,y:x-y]
G={d:{k:[i for i,p in enumerate(P) if GROUPS[d](*p)==k] for k in AX[d]} for d in range(4)}
EDGE=((0,0),(0,23),(1,0),(1,23))

def turn(p,t):
    x,y=p
    if t&1:x,y=y,x
    if t&2:x,y=23-x,23-y
    return (x,y)

def sd_key(S):
    c=Counter(x+y for x,y in S);d=Counter(x-y for x,y in S)
    return "".join(str(c[i]) for i in AX[2]),"".join(str(d[i]) for i in AX[3])

def sd_turn(key,t):
    s,d=key
    return (s[::-1] if t&2 else s, d[::-1] if bool(t&1)^bool(t&2) else d)

def xysd_turn(key,t):
    x,y,s,d=key
    if t&1:x,y=y,x
    if t&2:x,y=x[::-1],y[::-1]
    return (x,y,*sd_turn((s,d),t))

def xysd_key(S):
    c=Counter(x for x,y in S);d=Counter(y for x,y in S)
    return ("".join(str(c[i]) for i in AX[0]),"".join(str(d[i]) for i in AX[1]),*sd_key(S))

def mapped_edge(e,t):
    a=sorted({turn(P[i],t) for i in G[e[0]][e[1]]})
    q=[(d,r) for d,r in EDGE if a==sorted(P[i] for i in G[d][r])]
    assert len(q)==1
    return q[0]

def read_tables():
    m=json.loads((HERE/"inputs"/"manifest.json").read_text())
    out={}
    for name,n,k,title in TAG:
        b=(HERE/"inputs"/name).read_bytes()
        assert hashlib.sha256(b).hexdigest()==m[title][k],title
        words=[tuple(l.split()) for l in b.decode("ascii").splitlines()]
        assert len(words)==len(set(words))==n
        dimensions=(24,24,24,23) if n==19 else (24,23)
        assert all(tuple(map(len,T))==dimensions and all(set(w)<={"0","1","2"} and sum(map(int,w))==37 for w in T) for T in words)
        out[title]=words
    return out

def audit_tables(T):
    rng=random.Random(241937)
    controls=[rng.sample(P,37) for _ in range(64)]
    controls+=[list(map(lambda x:tuple(map(int,x.split())),(R02/f).read_text().splitlines())) for f in
               ("relaxation37-four-directions.txt","new-36-witness.txt","second-new-36-witness.txt","third-new-36-witness.txt")]
    for S in controls:
        for t in range(4):
            Q=[turn(p,t) for p in S]
            assert xysd_turn(xysd_key(S),t)==xysd_key(Q)
            assert sd_turn(sd_key(S),t)==sd_key(Q)
            for e in EDGE:
                a=mapped_edge(e,t)
                assert sum(p[e[0]]==e[1] for p in S)==sum(p[a[0]]==a[1] for p in Q)
    assert all(w>=w[::-1] for q in T["no-corner"] for w in q)
    assert all(d>=d[::-1] for s,d in T["one-corner"])
    closed={min(xysd_turn(q,t) for t in range(4)) for q in T["verified-xysd"]}
    assert len(closed)==19
    return {
        "no_corner_expanded":len({sd_turn(q,t) for q in T["no-corner"] for t in range(4)}),
        "one_corner_0_expanded":len({sd_turn(q,t) for q in T["one-corner"] for t in (0,1)}),
        "one_corner_1_expanded":len({sd_turn(q,t) for q in T["one-corner"] for t in (2,3)}),
        "singleton_each_expanded":[len({sd_turn(q,t) for q in T["singleton20"]}) for t in range(4)],
        "xysd_fully_excluded_expanded":len({xysd_turn(q,t) for q in T["verified-xysd"] for t in range(4)}),
        "transformations_verified_on":len(controls)
    }

class Model:
    def __init__(self,seed,T,phase,focus):
        self.E=E=Engine(seed)
        self.atoms={}
        self.X=X=E.x
        self.lines=geometry()
        E.add(E.pb("mk_pbeq",X,[1]*len(X),37))
        priced=[i for i,(k,p) in enumerate(self.lines) if priority(k)]
        assert sum(weight(self.lines[j][0]) for j in priced)==4023
        z=[X[i] for i in range(len(P)) if EXCESS[i]]
        w=[c for c in EXCESS if c]
        for j in priced:
            k,ls=self.lines[j];q=weight(k)
            if q:
                for r in (1,2):
                    z.append(E.Not(E.at("mk_atleast",[X[u] for u in ls],r)));w.append(q)
        self.E.add(E.pb("mk_pble",z,w,165))
        self.on=set()
        for j,(k,w) in enumerate(self.lines):
            if phase=="exact" or priority(k) or max(abs(k[0]),abs(k[1]))<=2:self.enable(j)
        c0,c1=(X[ID[p]] for p in ((0,0),(23,23)))
        E.add(E.Or([E.Not(c0),E.Not(c1)]))
        for t in range(4):
            l=mapped_edge((0,0),t)
            v=turn((0,2),t)
            E.add(E.Or([X[i] for i in G[l[0]][l[1]] if P[i]!=v]))
        all_two=self.And([self.eq(d,k,2) for d,k in EDGE])
        no_corner=self.And([all_two,E.Not(c0),E.Not(c1)])
        one0=self.And([all_two,c0,E.Not(c1)])
        one1=self.And([all_two,c1,E.Not(c0)])
        self.gates={}
        self.tables={}
        self.gates["no-corner"]=no_corner
        self.gates["one0"]=one0;self.gates["one1"]=one1
        self.tables["no-corner"]={sd_turn(u,t) for u in T["no-corner"] for t in range(4)}
        self.tables["one0"]={sd_turn(u,t) for u in T["one-corner"] for t in (0,1)}
        self.tables["one1"]={sd_turn(u,t) for u in T["one-corner"] for t in (2,3)}
        for t in range(4):
            l=mapped_edge((0,0),t);p=turn((0,20),t)
            cond=[X[ID[p]],self.eq(*l,1)]+[self.eq(d,k,2) for d,k in EDGE if (d,k)!=l]
            key=f"singleton20-{t}"
            self.gates[key]=self.And(cond)
            self.tables[key]={sd_turn(u,t) for u in T["singleton20"]}
        self.board_filter=focus
        v={"global":None,"no-corner":no_corner,"one-corner":E.Or([one0,one1]),
           "singleton20":E.Or([self.gates[f"singleton20-{t}"] for t in range(4)])}
        if v[focus] is not None:E.add(v[focus])
        stats={}
        for name,rows in self.tables.items():
            B,n=self.table(rows)
            E.add(E.Or([E.Not(self.gates[name]),B]))
            stats[name]={"literal_rows":len(rows),"decision_nodes":n}
        self.blocked={xysd_turn(u,t) for u in T["verified-xysd"] for t in range(4)}
        for k in sorted(self.blocked):
            obs=[self.eq(d,a,int(v)) for d,w in enumerate(k) for a,v in zip(AX[d],w)]
            E.add(E.Not(self.And(obs)))
        self.stats=stats
    def And(self,ls):
        if not ls:return self.E.z["mk_true"](self.E.ctx)
        if len(ls)==1:return ls[0]
        return self.E.Not(self.E.Or([self.E.Not(x) for x in ls]))
    def eq(self,d,k,v):
        key=(d,k,v)
        if key not in self.atoms:
            A=[self.X[i] for i in G[d][k]]
            self.atoms[key]=self.E.pb("mk_pbeq",A,[1]*len(A),v)
        return self.atoms[key]
    def enable(self,j):
        if j not in self.on:
            self.E.add(self.E.at("mk_atmost",[self.X[i] for i in self.lines[j][1]],2))
            self.on.add(j)
    def table(self,entries):
        keys=list(sorted(s+d for s,d in entries))
        dims=[(d,k)for d in (2,3)for k in AX[d]]
        assert all(len(k)==47 for k in keys)
        # Least-varying coordinates come first so constant requirements and subtries can be shared.
        order=sorted(range(47),key=lambda j:(len({k[j]for k in keys}),-max(Counter(k[j] for k in keys).values()),j))
        perm=tuple(sorted({"".join(word[j] for j in order)for word in keys}))
        @lru_cache(maxsize=None)
        def recurse(suffixes):
            d=47-len(suffixes[0])
            if d==47:return self.E.z["mk_true"](self.E.ctx)
            R=defaultdict(set)
            for w in suffixes:R[w[0]].add(w[1:])
            choices=[self.And([self.eq(*dims[order[d]],int(v)),recurse(tuple(sorted(R[v])))]) for v in sorted(R)]
            return choices[0] if len(choices)==1 else self.E.Or(choices)
        out=recurse(perm)
        return out,recurse.cache_info().currsize
    def audit_model(self,ss):
        S=[P[i]for i in ss]
        assert len(S)==len(set(S))==37
        s=set(S);sd=sd_key(S);xy=xysd_key(S)
        occ=[len(set(P[i] for i in G[d][r])&s) for d,r in EDGE]
        corners={(0,0),(23,23)}&s
        assert xy not in self.blocked
        if occ==[2,2,2,2]:
            if not corners:assert sd in self.tables["no-corner"]
            if corners=={(0,0)}:assert sd in self.tables["one0"]
            if corners=={(23,23)}:assert sd in self.tables["one1"]
        for t in range(4):
            l=mapped_edge((0,0),t);p=turn((0,20),t)
            if p in s and occ[EDGE.index(l)]==1 and sum(occ)==7:
                assert sd in self.tables[f"singleton20-{t}"]
        return S,occ,sorted(corners)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,required=True)
    p.add_argument("--seconds",type=int,default=540)
    p.add_argument("--chunk",type=int,default=135)
    p.add_argument("--phase",choices=("lazy","exact"),default="exact")
    p.add_argument("--focus",choices=("global","no-corner","one-corner","singleton20"),default="global")
    p.add_argument("--run",type=Path,required=True)
    p.add_argument("--hint",type=Path)
    p.add_argument("--audit-only",action="store_true")
    p.add_argument("--resume",action="store_true",help="retain a saved lazy-stage true geometric line set")
    a=p.parse_args()
    T=read_tables()
    print("AUDIT",json.dumps(audit_tables(T),sort_keys=True),flush=True)
    if a.audit_only:return
    start=time.monotonic()
    a.run.mkdir(parents=True,exist_ok=True)
    C=Model(a.seed,T,a.phase,a.focus)
    if a.hint:
        A=[tuple(map(int,l.split())) for l in a.hint.read_text().splitlines() if l.strip()]
        assert len(set(A))==37 and all(c in ID for c in A)
        C.E.hint(A)
    best=7771;count=0;unknown=0
    if a.resume:
        assert a.phase=="lazy","only a lazy state has a limited enabled-line set"
        old=json.loads((a.run/"state.json").read_text())
        kept=set(old["active"])
        assert all(type(j) is int and 0<=j<len(C.lines) for j in kept)
        assert C.on<=kept,"starting line set changed"
        for j in kept:C.enable(j)
        count=old["models"];best=old["best_triples"]
        b=[tuple(map(int,l.split())) for l in (a.run/"best-trial.txt").read_text().splitlines() if l.strip()]
        assert len(b)==len(set(b))==37 and all(c in ID for c in b)
        C.audit_model([ID[c] for c in b])
        assert exact_bad([ID[c] for c in b])==best
        print("RESUME",count,"models",len(C.on),"genuine lines",best,"previous best exact triple count",flush=True)
    print("START",json.dumps({"phase":a.phase,"focus":a.focus,"line_constraints":len(C.on),
         "fixed_xysd_forbidden":len(C.blocked),"seed":a.seed,"tables":C.stats}),flush=True)
    while time.monotonic() - start<a.seconds:
        remaining=a.seconds-(time.monotonic()-start)
        k,ss=C.E.solve(min(a.chunk,remaining))
        if ss is None:
            print(k,"after",round(time.monotonic()-start,2),"models",count,"active lines",len(C.on),flush=True)
            if k=="UNSAT":
                save_state(a.run,"UNSAT.smt2",C.E.z["solver_to_string"](C.E.ctx,C.E.s).decode()+"\n(check-sat)\n")
                break
            unknown+=1
            if unknown>=4:break
            continue
        unknown=0;count+=1
        S,occ,c=C.audit_model(ss)
        q=exact_bad(ss)
        print("MODEL",count,"bad",q,"edge counts",occ,"corners",c,flush=True)
        s="".join(f"{x} {y}\n" for x,y in S)
        if q<best:
            best=q;save_state(a.run,"best-trial.txt",s)
        if not q:
            assert audit(S,37)["valid"]
            save_state(a.run,"solution37.txt",s)
            print("SAT-VERIFIED",flush=True)
            return
        assert a.phase=="lazy"
        Tset=set(ss)
        bad=[j for j,(key,ls) in enumerate(C.lines) if len(Tset.intersection(ls))>2]
        assert not any(j in C.on for j in bad)
        for j in bad:C.enable(j)
        save_state(a.run,"state.json",json.dumps({"models":count,"active":sorted(C.on),"best_triples":best})+"\n")
    print("END",count,"models",len(C.on),"active lines",best,"best exact triple count",flush=True)

if __name__=="__main__":main()

