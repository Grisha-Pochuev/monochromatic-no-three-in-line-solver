#!/usr/bin/env python3
"""Exact reduced costs for one-corner SAT hints. Pure integer arithmetic.

Neither a language solver status nor a guessed optimum is accepted: the saved
flow is feasible and all residual arcs are checked for a nonnegative reduced
price, which is an exact min-cost proof. Diff costs telescope for *every*
choice with the same two diagonal quotas. This module has no I/O.
"""
from collections import Counter
import itertools as it

def solve(S,D,edges,arc_costs=False):
    """S,D map side vertices to remaining quota. edges are (point_id,s,d,c)."""
    ns=len(S); nd=len(D); N=ns+nd+2; src=N-2; sink=N-1
    assert S and D and all(q>=0 for q in (*S.values(),*D.values()))
    sids={s:i for i,s in enumerate(sorted(S))}
    dids={d:i+ns for i,d in enumerate(sorted(D))}
    total=sum(S.values()); assert total==sum(D.values())
    links=[]
    def add(u,v,cap,w):
        k=len(links)
        links.extend([[u,v,cap,w],[v,u,0,-w]])
        return k
    for s,k in sids.items(): add(src,k,S[s],0)
    ee={}; caps={}
    assert len({i for i,*_ in edges})==len(edges)
    for i,s,d,w in edges:
        assert w>=0
        if S[s] and D[d]:
            u=sids[s];v=dids[d];ee[i]=(u,v,w,s,d);caps[i]=add(u,v,1,w)
    for d,k in dids.items(): add(k,sink,D[d],0)
    INF=1+sum(abs(w) for _,_,_,w in links)
    for _ in range(total):
        dist=[INF]*N;dist[src]=0;prev=[-1]*N
        for rep in range(N-1):
            upd=False
            for k,(u,v,c,w) in enumerate(links):
                if c and dist[u]<INF and dist[u]+w<dist[v]:
                    dist[v]=dist[u]+w;prev[v]=k;upd=True
            if not upd:break
        if dist[sink]>=INF:
            # No exclusion is obtained from a failed transport attempt.
            return None
        seen={sink};at=sink;z=0
        while at!=src:
            k=prev[at];assert k>=0 and links[k][2]>0
            links[k][2]-=1;links[k^1][2]+=1
            at=links[k][0];z+=links[k][3]
            assert at not in seen;seen.add(at)
        assert z==dist[sink]
    chosen={i for i in ee if links[caps[i]][2]==0}
    assert len(chosen)==total
    m=sum(ee[i][2] for i in chosen)
    cnts=Counter(ee[i][3] for i in chosen);cntd=Counter(ee[i][4] for i in chosen)
    assert all(cnts[s]==v for s,v in S.items()) and all(cntd[d]==v for d,v in D.items())
    arcs=[(v,u,-w,i,False) if i in chosen else (u,v,w,i,True) for i,(u,v,w,*_) in ee.items()]
    pi=[0]*(ns+nd)
    for _ in range(len(pi)-1):
        changed=False
        for u,v,w,*_ in arcs:
            if pi[u]+w<pi[v]:pi[v]=pi[u]+w;changed=True
        if not changed: break
    # Written as literals of changes: selected reference edge changes at ¬x,
    # absent reference edge changes at x. Constants and signs are exact.
    r=[]
    for u,v,w,i,positive in arcs:
        t=w+pi[u]-pi[v];assert t>=0
        if t:r.append((i+1 if positive else -i-1,t))
    if arc_costs:
        # Distances in nonnegative residual reduced costs. The sentinel
        # is larger than every finite simple (and hence shortest) path.
        ar=[(u,v,w+pi[u]-pi[v],i,positive) for u,v,w,i,positive in arcs]
        INF=1+sum(w for u,v,w,i,positive in ar)
        n=len(pi)
        d=[[0 if u==v else INF for v in range(n)] for u in range(n)]
        for u,v,w,*_ in ar:d[u][v]=min(d[u][v],w)
        for k in range(n):
            dr=d[k]
            for u in range(n):
                du=d[u]
                a=du[k]
                if a<INF:
                    for v,b in enumerate(dr):
                        if a+b<du[v]:du[v]=a+b
        x=[(i+1 if pos else -i-1,None if d[v][u]==INF else w+d[v][u]) for u,v,w,i,pos in ar]
        return m,r,chosen,x
    return m,r,chosen

def board(B,co,fixed,exclude,group,arc_costs=False):
    S=dict(co[0]);D=dict(co[1]);excluded=set(exclude)
    for i in fixed:
        x,y=B.P[i]; S[x+y]-=1;D[x-y]-=1
    if not all(q>=0 for q in (*S.values(),*D.values())):
        return None
    if group:
        assert (0,0) in (B.P[i] for i in fixed) and D[0]==1
        excluded.update(B.IX[a,a] for a in range(1,23) if a not in group)
    e=[(i,x+y,x-y,B.EX[i]) for i,(x,y) in enumerate(B.P) if i not in fixed and i not in excluded]
    return solve(S,D,e,arc_costs)

def add_hints(Q,rr,axis,r):
    if rr is None:return
    m,flips,*_=rr;r-=m
    if r<0:Q.add();return
    live=[]
    for x,w in [*axis,*flips]:
        if w>r:Q.add(Q.neg(x))
        elif w>0:live.append((x,w))
    for (x,a),(y,b) in it.combinations(live,2):
        if a+b>r:Q.add(Q.neg(x),Q.neg(y))
    # A few small prefix-cardinality hints capture multi-literal covers,
    # without a full O(number of literals × budget) weighted circuit.
    used=set()
    for k in (2,3,4):
        t=r//(k+1)+1
        v=tuple(x for x,w in live if w>=t)
        if len(v)>k and len(v)<=90 and v not in used:
            used.add(v)
            Q.add(Q.neg(Q.count(v,k+1)[k+1]))


def add_arc_hints(Q,rr,axis,r):
    if rr is None:return
    m,_,_,switches=rr;r-=m
    if r<0:return  # The existing proof already forbids this whole scope.
    for lit,d in switches:
        if d is None or d>r:Q.add(Q.neg(lit))
        elif d>0:
            # One selected axial vacancy term can be charged alongside
            # this exact bound on the total physical cost, never alongside
            # the individual bound of any other physical edge.
            for x,w in axis:
                if d+w>r:Q.add(Q.neg(lit),Q.neg(x))
