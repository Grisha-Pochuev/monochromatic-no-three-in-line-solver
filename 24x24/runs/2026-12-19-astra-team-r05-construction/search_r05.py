#!/usr/bin/env python3
"""Fresh all-board/constructive model from five separately guarded sources."""
from pathlib import Path
import argparse,hashlib,itertools,json,random,sys,time
import base64,gzip,struct
H=Path(__file__).resolve().parent
B=H.parent
R03=B/"2026-12-19-astra-team-r03-construction"
R04=B/"2026-12-19-astra-team-r04-construction"
sys.path.insert(0,str(R03));sys.path.insert(0,str(R04))
from broad_pb import Model,P,ID,xysd_key,xysd_turn,save_state,exact_bad
from verified_nogoods import cases_as_clauses,emit
from verify_candidate import audit
from pin_r05 import HBDD,HQUAD,HROW,audit_sd

SIDE=[tuple(itertools.combinations(range(2,23,2),2))]*4
def frame_points(side,pair):
  e,t=pair
  return (((0,e),(0,t)),((23,23-e),(23,23-t)),((e,0),(t,0)),((23-e,23),(23-t,23)))[side]
PAIR=[tuple(frame_points(s,k) for k in SIDE[s]) for s in range(4)]
MODE_NAMES=("no-corner-1357.keys","one-corner-59.keys","singleton20-3.keys","verified-xysd-20.keys")
def sha(b):return hashlib.sha256(b).hexdigest()
def load():
  d=H/"inputs";m=json.loads((d/"manifest.json").read_text())
  F={}
  for k in (*MODE_NAMES,"frame-bdd.nodes","frame-quads.json","frame-bridge-rows.b64"):
    b=(d/k).read_bytes();assert sha(b)==m[k]["sha256"],k;F[k]=b
  T={name:[tuple(l.split()) for l in F[k].decode("ascii").splitlines()]
     for name,k in zip(("no-corner","one-corner","singleton20","verified-xysd"),MODE_NAMES)}
  for k,n,c in zip(MODE_NAMES,(1357,59,3),("none","one","literal")):audit_sd(F[k],n,c)
  Y=T["verified-xysd"]
  assert len(Y)==len({min(xysd_turn(w,t) for t in range(4)) for w in Y})==20
  for w in Y:assert tuple(map(len,w))==(24,24,24,23) and all(sum(map(int,x))==37 and set(x)<={"0","1","2"} for x in w)
  assert sha(F["frame-bdd.nodes"])==HBDD and sha(F["frame-quads.json"])==HQUAD
  original=F["frame-bdd.nodes"].decode("ascii").splitlines()
  bits,num,root=map(int,original[0].split())
  assert (bits,num,root)==(24,20432,20433)
  graph=[tuple(map(int,l.split())) for l in original[1:]]
  assert len(graph)==num
  for i,(v,k,j) in enumerate(graph,2):
    assert 0<=v<bits and 0<=k<i and 0<=j<i and k!=j
    assert all(g<2 or graph[g-2][0]>v for g in (k,j))
  Quad=json.loads(F["frame-quads.json"])
  assert len(Quad["nogoods"])==280
  Q={tuple(sorted(tuple(x) for x in q["not_all"])) for q in Quad["nogoods"]}
  assert len(Q)==280 and all(len(set(g))==4 and set(g)<={t for side in PAIR for p in side for t in p} for g in Q)
  assert sha((R04/"nogoods.audit.json").read_bytes())==m["r04_modular_audit_sha256"]
  modular,clauses=cases_as_clauses()
  assert len(modular)==m["r04_expected_canonical"]==133 and len(clauses)==m["r04_expected_clauses"]==510
  return T,m,graph,root,sorted(Q),clauses
def bdd_value(graph,root,pp):
  k=sum(i<<((3-j)*6) for j,i in enumerate(pp))
  while root>1:
    v,l,r=graph[root-2]
    root=r if (k>>(23-v))&1 else l
  return root==1
def frame_id(S):
  q=set(S); out=[]
  for s in range(4):
    a=[i for i,p in enumerate(PAIR[s]) if set(p)<=q]
    if len(a)!=1:return None
    out.extend(a)
  return tuple(out)
def audit_encoding(m,G,root,Q):
  # Exact Tseitin semantics: these four clauses are equivalent to q=(z?b:a).
  for z,q,a,b in itertools.product((False,True),repeat=4):
    assertion=(not z or not q or b) and (not z or q or not b) and (z or not q or a) and (z or q or not a)
    assert assertion==(q==(b if z else a))
  # Outside the geometric guard even violated boundary pairs cannot force index bits.
  for g,x,y,z,b in itertools.product((False,True),repeat=5):
    clause=not g or not x or not y or (z if b else not z)
    assert clause==(not (g and x and y) or (z==b))
  for s in range(4):
    assert len(set(PAIR[s]))==55
    assert all(frame_id(PAIR[0][i]+PAIR[1][j]+PAIR[2][k]+PAIR[3][l])==(i,j,k,l)
               for i,j,k,l in ((s,13,22,40),(41,s,0,9),(0,54,s,19),(52,38,47,s)))
  B0=H/"inputs"/"frame-bridge-rows.b64"
  raw=gzip.decompress(base64.b64decode(B0.read_bytes()));assert sha(raw)==m["frame_rows_source_sha256"]==HROW
  R=[a[0] for a in struct.iter_unpack("<Q",raw)]
  assert len(R)==55**3 and sum(w.bit_count() for w in R)==m["frame_rows_accepted"]
  rng=random.Random(241961)
  A=[tuple(rng.randrange(64) for _ in range(4)) for _ in range(8192)]
  A+=[tuple(rng.randrange(55) for _ in range(4)) for _ in range(8192)]
  def truth(p):
    a,b,c,d=p
    return max(p)<55 and (R[(a*55+b)*55+c]>>d)&1!=0
  assert all(bdd_value(G,root,p)==truth(p) for p in A)
  edge_dictionary={tuple(sorted(p)):(s,i) for s,v in enumerate(PAIR) for i,p in enumerate(v)}
  quad_check=0
  for q in Q:
    wanted=[edge_dictionary[p] for p in itertools.combinations(q,2) if p in edge_dictionary]
    assert len(wanted)==2 and len({s for s,_ in wanted})==2
    fixed=dict(wanted)
    for x,y in itertools.product(range(55),repeat=2):
      xy=iter((x,y));p=tuple(fixed[s] if s in fixed else next(xy) for s in range(4))
      assert not truth(p)
    quad_check+=55**2
  return {"truth_rows_checked":len(A),"guard_clause_truth_assignments":48,
      "quad_frame_completions_checked":quad_check,"frame_num":root,"table_accepted":m["frame_rows_accepted"]}
def add_frames(C,G,root,Q):
  E=C.E;X=E.x
  guard=C.gates["no-corner"];ng=E.Not(guard)
  atoms=[[E.var(f"r05_f{s}_{i}") for i in range(6)] for s in range(4)]
  for s,A in enumerate(PAIR):
    for k,(a,b) in enumerate(A):
      pre=[ng,E.Not(X[ID[a]]),E.Not(X[ID[b]])]
      for j,z in enumerate(atoms[s]):
        E.add(E.Or(pre+[z if (k>>(5-j))&1 else E.Not(z)]))
  V=[E.z["mk_false"](E.ctx),E.z["mk_true"](E.ctx)];bits=sum(atoms,[])
  for i,(v,k,j) in enumerate(G,2):
    q=E.var(f"r05_shape_{i}");z=bits[v];a,b=V[k],V[j]
    E.add(E.Or([E.Not(z),E.Not(q),b]),E.Or([E.Not(z),q,E.Not(b)]),
          E.Or([z,E.Not(q),a]),E.Or([z,q,E.Not(a)]))
    V.append(q)
  E.add(E.Or([ng,V[root]]))
  for q in Q:E.add(E.Or([ng,*[E.Not(X[ID[x]]) for x in q]]))
  size37=E.pb("mk_pbeq",X,[1]*len(X),37)
  return emit(E,size37)
def check_model(C,G,root,Q,clauses,ss):
  S,edges,corners=C.audit_model(ss)
  ix=set(ss);p=set(S)
  if edges==[2,2,2,2] and corners==[]:
    f=frame_id(S);assert f is not None and bdd_value(G,root,f)
    assert all(not set(q)<=p for q in Q)
  assert all(any((i in ix)==sign for i,sign in row) for row in clauses)
  return S,edges,corners
def main():
  a=argparse.ArgumentParser(description=__doc__)
  a.add_argument("--phase",choices=("exact","lazy"),default="exact")
  a.add_argument("--focus",choices=("global","no-corner","one-corner","singleton20"),default="global")
  a.add_argument("--run",type=Path,required=True)
  a.add_argument("--seed",type=int,required=True)
  a.add_argument("--seconds",type=int,default=300)
  a.add_argument("--chunk",type=int,default=120)
  a.add_argument("--hint",type=Path)
  a.add_argument("--audit-only",action="store_true")
  p=a.parse_args()
  T,m,G,root,Q,U=load()
  print("AUDIT",json.dumps(audit_encoding(m,G,root,Q),sort_keys=True),flush=True)
  if p.audit_only:return
  p.run.mkdir(exist_ok=True,parents=True)
  now=time.monotonic();C=Model(p.seed,T,p.phase,p.focus)
  assert add_frames(C,G,root,Q)==len(U)
  if p.hint:
    A=[tuple(map(int,l.split())) for l in p.hint.read_text().splitlines() if l.strip()]
    assert len(set(A))==37 and set(A)<=set(P);C.E.hint(A)
  cnt=0;best=7771;unk=0
  print("START",json.dumps({"initial_real_lines":len(C.on),"frame_nodes":len(G),"modular_clauses":len(U),
      "four_lit_frame_nogoods":len(Q),"literal_fixed_xysd":len(C.blocked),"phase":p.phase,"focus":p.focus,
      "seed":p.seed,"setup_seconds":time.monotonic()-now,"projection_filters":C.stats}),flush=True)
  start=time.monotonic()
  while time.monotonic()-start<p.seconds:
    t=min(p.chunk,p.seconds-(time.monotonic()-start))
    a,ss=C.E.solve(t)
    if a.startswith("UNKNOWN"):
      unk+=1;print(a,"elapsed",round(time.monotonic()-start,3),"models",cnt,"lines",len(C.on),flush=True);continue
    if a=="UNSAT":
      f=C.E.z["solver_to_string"](C.E.ctx,C.E.s).decode()
      save_state(p.run,"UNSAT-await-independent-replay.smt2",f+"\n(check-sat)\n")
      print("UNSAT-SOLVER-ONLY", "check theorem/table assumptions and replay independently",flush=True);return
    assert ss is not None
    S,b,e=check_model(C,G,root,Q,U,ss);cnt+=1
    k=exact_bad(ss)
    print("MODEL",cnt,"bad triples",k,"edges",b,"corners",e,flush=True)
    s="".join(f"{x} {y}\n" for x,y in S)
    if k<best:best=k;save_state(p.run,"best-trial.txt",s)
    if k==0:
      q=audit(S,37);assert q["valid"]
      save_state(p.run,"solution37.txt",s)
      save_state(p.run,"solution37.audit.json",json.dumps(q,indent=2)+"\n")
      print("SAT-REAL-37",p.run.name,flush=True);return
    assert p.phase=="lazy"
    chosen=set(ss);bad=[j for j,(_,v) in enumerate(C.lines) if len(chosen.intersection(v))>2]
    assert not chosen is None and not any(j in C.on for j in bad)
    for j in bad:C.enable(j)
    save_state(p.run,"state.json",json.dumps({"active":sorted(C.on),"prior_models":cnt,"best_exact_conflicts":best})+"\n")
  print("END",json.dumps({"models":cnt,"active_lines":len(C.on),"best_exact_conflicts":best,"unknown_chunks":unk,
       "elapsed":time.monotonic()-start}),flush=True)
if __name__=="__main__":main()
