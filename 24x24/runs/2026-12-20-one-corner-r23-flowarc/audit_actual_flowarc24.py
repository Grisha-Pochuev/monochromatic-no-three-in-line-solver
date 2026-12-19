#!/usr/bin/env python3
"""Independent forced-cell audit of three real remaining 24x24 anchors."""
from collections import Counter
import hashlib,heapq,json
from pathlib import Path
import flow_budget24 as T
import native_diag_solver as C
import sat_diag_tail24 as F
import drat_replay24 as R

BASE='3e29d02a39edfa12a34a3b66db09c433e34d307caae9e9cd65711fb32232781d'
PROF='100222222222222222222000 01122222222222222221200'
B=Path(__file__).resolve().parent
P=tuple((x,y) for x in range(24) for y in range(24) if (x+y)%2==0)
N=lambda x:x if isinstance(x,dict) else dict(enumerate(x))
weights=json.loads((B/'pinned_upper/dual_certificates.json').read_text())['certificates'][0]
wx,wy,ws,wd=tuple({int(a):v for a,v in N(weights[k]).items()} for k in ('x_weights','y_weights','sum_weights','difference_weights'))
X=lambda x,y:wx.get(x,0)+wy.get(y,0)+ws.get(x+y,0)+wd.get(x-y,0)-213
assert len(P)==288 and min(X(*p) for p in P)>=0 and X(0,0)==64
assert 2*sum(sum(q.values()) for q in (wx,wy,ws,wd))-37*213==165

def physical(a):
    s,d=[tuple(map(int,w)) for w in PROF.split()]
    S=dict(zip(range(0,47,2),s));D=dict(zip(range(-22,23,2),d))
    assert len(S)==24 and len(D)==23 and sum(s)==sum(d)==37 and D[0]==2
    r=165-sum(ws.get(k,0)*(2-v) for k,v in S.items())-sum(wd.get(k,0)*(2-v) for k,v in D.items())-X(0,0)-X(a,a)
    for x,y in ((0,0),(a,a)):
        S[x+y]-=1;D[x-y]-=1
    assert min((*S.values(),*D.values()))>=0 and sum(S.values())==sum(D.values())==35
    E={}
    for i,(x,y) in enumerate(P,1):
        if (x,y) in ((0,0),(a,a),(23,23)) or S[x+y]==0 or D[x-y]==0:continue
        E[i]=(x+y,x-y,X(x,y))
    return S,D,E,r

def independent(S0,D0,E,lit=0):
    """Integer SSP using Dijkstra, followed by a standalone residual optimality check.

    Force a literal by deleting its edge or reserving one unit at both of its
    endpoints. No algorithm from the CNF hint generator is reused.
    """
    S=dict(S0);D=dict(D0);paid=0
    if lit>0:
        s,d,paid=E[lit];S[s]-=1;D[d]-=1
        assert S[s]>=0 and D[d]>=0
    sm={a:i+1 for i,a in enumerate(sorted(S))}
    dm={b:1+len(sm)+i for i,b in enumerate(sorted(D))}
    sink=1+len(sm)+len(dm);n=sink+1
    g=[[] for _ in range(n)]
    def edge(a,b,k,w):
        o=[b,k,w,len(g[b])];back=[a,0,-w,len(g[a])]
        g[a].append(o);g[b].append(back)
        return o
    for s,k in S.items():edge(0,sm[s],k,0)
    for d,k in D.items():edge(dm[d],sink,k,0)
    pe=[]
    for i,(s,d,c) in E.items():
        if i==abs(lit) or not S[s] or not D[d]:continue
        pe.append((s,d,c,edge(sm[s],dm[d],1,c)))
    target=sum(S.values());assert target==sum(D.values())
    pi=[0]*n
    inf=10**14
    for aug in range(target):
        dd=[inf]*n;pred=[None]*n;dd[0]=0
        q=[(0,0)]
        while q:
            v,u=heapq.heappop(q)
            if v!=dd[u]:continue
            for j,(b,k,w,rev) in enumerate(g[u]):
                if not k:continue
                red=w+pi[u]-pi[b];assert red>=0,(lit,aug,u,b,red)
                nv=v+red
                if nv<dd[b]:
                    dd[b]=nv;pred[b]=(u,j);heapq.heappush(q,(nv,b))
        if dd[sink]==inf:
            reach={k for k,q in enumerate(dd) if q<inf}
            assert 0 in reach and sink not in reach
            assert not any(k>0 and b not in reach for u in reach for b,k,w,rev in g[u])
            return None
        for u,v in enumerate(dd):
            if v<inf:pi[u]+=v
        here=sink;seen=set()
        while here:
            assert here not in seen;seen.add(here)
            u,j=pred[here];e=g[u][j];back=g[here][e[3]]
            assert e[0]==here and back[0]==u and e[1]>0
            e[1]-=1;back[1]+=1;here=u
    sa=Counter();da=Counter();m=paid
    for s,d,c,e in pe:
        if e[1]==0:m+=c;sa[s]+=1;da[d]+=1
    assert all(sa[k]==v for k,v in S.items()) and all(da[k]==v for k,v in D.items())
    # Optimality certificate: a non-negative reduced cost on every residual
    # arc, using a fresh artificial-origin potential, not Dijkstra's state.
    ar=[(u,v,w) for u,zz in enumerate(g) for v,k,w,rev in zz if k]
    p=[0]*n
    for _ in range(n-1):
        upd=False
        for u,v,w in ar:
            if p[v]>p[u]+w:p[v]=p[u]+w;upd=True
        if not upd:break
    assert all(w+p[u]-p[v]>=0 for u,v,w in ar),lit
    return m

def norm(lits):
    r=set()
    for x in lits:
        if x is True:return None
        if x is False:continue
        if -x in r:return None
        r.add(x)
    return tuple(sorted(r,key=lambda i:(abs(i),i)))
def neg(a):
    return not a if type(a) is bool else -a

def main():
    before=(B/'restore-r22-ledger.txt').read_text().splitlines()
    j=json.loads(before[0]);rows=before[1:]
    assert (j['remaining_profiles'],len(rows))==(29,387)
    assert hashlib.sha256(''.join(i+'\n' for i in rows).encode()).hexdigest()==BASE
    keys=[p for p in rows if p.split('@')[0]==PROF]
    assert keys==[f'{PROF}@{a}' for a in (18,19,20)]
    C.setup(B)
    pr=[json.loads(i) for i in (B/'base-index-r22.jsonl').read_text().splitlines()]
    assert len(pr)==125
    for r in pr:
        b=F.build(r['key'],r.get('model','weighted-v1')).dimacs()
        assert hashlib.sha256(b).hexdigest()==r['cnf_sha256'],r['key']
    rep=[]
    baseline_modes={'pairbudget-flow-v1','pairbudget-flowarc-v2'}
    for key in keys:
        a=int(key.rsplit('@',1)[1]);S,D,E,r=physical(a);m0=independent(S,D,E)
        assert m0 is not None
        orig=T.add_arc_hints; seen=[]
        def audit_hook(Q,rr,axis,r_from_formula):
            assert rr is not None and r==r_from_formula
            m,fl,chosen,sc=rr
            assert m==m0 and len(sc)==len({abs(i) for i,d in sc})==len(E)
            assert {abs(i) for i,d in sc}==set(E)
            assert {abs(i)-1 for i,d in sc if i<0}==chosen
            budget=r-m
            expected=[]
            stats=dict(switches=len(sc),unreachable=0,switches_over_budget=0,combined_vacancy_bins=0)
            for x,c in sc:
                got=independent(S,D,E,x)
                d=None if got is None else got-m
                assert d==c,(key,x,c,d)
                stats['unreachable']+=(d is None)
                if d is None or d>budget:
                    if budget>=0:
                        expected.append(norm((neg(x),)))
                    stats['switches_over_budget']+=1
                elif d>0:
                    for vac,w in axis:
                        if d+w>budget:
                            q=norm((neg(x),neg(vac)))
                            if q is not None:expected.append(q);stats['combined_vacancy_bins']+=1
            prev=len(Q.c);orig(Q,rr,axis,r_from_formula)
            assert Q.c[prev:]==expected,(key,len(expected),len(Q.c)-prev)
            assert len(expected)>0
            seen.append(dict(stats,relaxed_minimum=m,remaining_budget=budget,expected_appended_clauses=len(expected)))
        old=F.build(key,'pairbudget-flow-v1')
        try:
            T.add_arc_hints=audit_hook
            new=F.build(key,'pairbudget-flowarc-v2')
        finally:T.add_arc_hints=orig
        assert len(seen)==1 and old.c==new.c[:len(old.c)] and new.n==old.n
        assert R.audit_geometry(new,key)==50120
        hh={k:hashlib.sha256(q.dimacs()).hexdigest() for k,q in (('v1',old),('v2',new))}
        assert hh['v1']!=hh['v2']
        rep.append(dict(key=key,digests=hh,variables=new.n,clauses=new.c.__len__(),**seen[0]))
    result=dict(scope=j['scope'],public_source_commit='9b6f5aa6bcaac41762fc7a01b22711f504072a3d',old_cnf_sha_matches=len(pr),base_anchors_sha=BASE,profile=PROF,checks=rep,contains_DRAT=False)
    assert (B/'r23-actual-profile.keys').read_bytes()==''.join(k+'\n' for k in keys).encode('ascii')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
