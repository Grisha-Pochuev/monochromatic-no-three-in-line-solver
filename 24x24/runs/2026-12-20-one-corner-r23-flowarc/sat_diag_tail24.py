#!/usr/bin/env python3
"""Alternative proof-producing SAT for one-corner diagonal profile tails.
Only independent DRAT verification can save a certificate. No crypto or
separate problem enters this fixed physical-board calculation.
"""
from pathlib import Path
import argparse,fcntl,gzip,hashlib,itertools as it,json,os,signal,subprocess,tempfile,time,resource,sys
import native_diag_solver as C
A=C.D
class CNF:
 def __init__(self):self.n=288;self.c=[]
 def add(self,*l):
  z=set()
  for q in l:
   if q is True:return
   if q is False:continue
   if -q in z:return
   z.add(q)
  self.c.append(tuple(sorted(z,key=lambda i:(abs(i),i))))
 def and_(self,a,b):
  if a is False or b is False or type(a) is type(b) is int and a==-b:return False
  if a is True:return b
  if b is True or a==b:return a
  self.n+=1;v=self.n;self.add(-v,a);self.add(-v,b);self.add(v,-a,-b)
  return v
 def neg(self,x):return not x if type(x) is bool else -x
 def or_(self,a,b):return self.neg(self.and_(self.neg(a),self.neg(b)))
 def mux(self,c,a,b):
  if c is True:return a
  if c is False:return b
  if type(a) is type(b) and a==b:return a
  self.n+=1;v=self.n
  self.add(self.neg(c),-v,a);self.add(self.neg(c),v,self.neg(a))
  self.add(c,-v,b);self.add(c,v,self.neg(b))
  return v
 def residue(self,l,w,m,target):
  p=[True]+[False]*(m-1)
  for a,t in zip(l,w):
   if t%m:p=[self.mux(a,p[(j-t)%m],p[j]) for j in range(m)]
  self.add(p[target%m])
 def count(self,l,k,w=None):
  if w is None:w=[1]*len(l)
  p=[True]+[False]*k;n=0
  for x,y in zip(l,w):
   n+=y
   p=[True]+[self.or_(p[j],self.and_(p[max(0,j-y)],x)) for j in range(1,min(k,n)+1)]+[False]*max(0,k-n)
  return p
 def cap(self,l,w,k):
  if k<0:self.add();return
  # Eliminate every item which alone costs more than available budget.
  ll=[];ww=[]
  for x,y in zip(l,w):
   if y>k:self.add(self.neg(x))
   else:ll.append(x);ww.append(y)
  if sum(ww)>k:self.add(self.neg(self.count(ll,k+1,ww)[k+1]))
 def exact_small(self,g,r):
  assert len(g)==len(set(g)) and r in (0,1,2)
  if r==0:
   for x in g:self.add(-x)
  elif r==1:
   self.add(*g)
   for a,b in it.combinations(g,2):self.add(-a,-b)
  elif len(g)<2:self.add()
  else:
   # No more than 2 already supplied by physical triple clauses.
   for i,x in enumerate(g):self.add(*(g[:i]+g[i+1:]))
 def dimacs(self):
  return (f'p cnf {self.n} {len(self.c)}\n'+''.join(' '.join(map(str,c))+' 0\n' if c else '0\n' for c in self.c)).encode('ascii')
def build(key,model='weighted-v1'):
 assert model in ('weighted-v1','pairbudget-v1','pairbudget-mod23-v1','pairbudget-flow-v1','pairbudget-flowarc-v2')
 B=C.B;L=C.L;P=B.P;I=B.IX
 t=key.split('@');d=t[0];co,known=L.words(d)
 fixed={I[0,0]};exclude={I[23,23]};group=[]
 if len(t)>=2:
  if t[1].startswith('group:'):
   group=list(map(int,t[1][6:].split(',')))
   assert len(t)==2 and len(group)>=2 and group==sorted(set(group)) and 1<=group[0]<=group[-1]<=22
  else:
   a=int(t[1]);assert 1<=a<=22;fixed.add(I[a,a])
 if len(t)==3:
  raw=list(map(int,t[2].split(',')))
  assert all(1<=abs(v)<=288 for v in raw) and len({abs(v) for v in raw})==len(raw)
  for v in raw:
   if v>0:fixed.add(v-1)
   else:exclude.add(-v-1)
 assert len(t)<=3 and not fixed&exclude
 L0,_=B.lineprep();sets={z for p in L0 for z in it.combinations(p,3)}
 if len(sets)!=50120:raise ValueError('geometry mismatch')
 Q=CNF()
 for i,j,k in sorted(sets):Q.add(-i-1,-j-1,-k-1)
 for i in sorted(fixed):Q.add(i+1)
 for i in sorted(exclude):Q.add(-i-1)
 if group:Q.add(*(I[a,a]+1 for a in group))
 r=165-known-sum(B.EX[i] for i in fixed)
 tt=[];ww=[]
 for i,p in enumerate(P):
  if i not in fixed and i not in exclude and B.EX[i]>0:tt.append(i+1);ww.append(B.EX[i])
 anchor_terms=len(tt)
 for h,g in enumerate(B.G):
  for j,ids in g.items():
   xs=[i+1 for i in ids]
   if h>=2:Q.exact_small(xs,co[h-2][j])
   else:
    w=B.W[h].get(j,0)
    if j in (0,23):Q.exact_small(xs,2)
    if w:
     t1,t2=Q.count(xs,2)[1:]
     tt.extend([Q.neg(t1),Q.neg(t2)]);ww.extend([w,w])
     # Point exhaustion forces saturation conditionally on using this point.
     # The underlying identity assumes exactly 37, already required by both
     # diagonal profile occupancy words.
     for i,p in enumerate(P):
      if i in fixed or i in exclude:continue
      c=B.EX[i]
      if c+w>r:Q.add(-i-1,t2)
      elif c+2*w>r:Q.add(-i-1,t1)
 # With exactly 37 physical selections and all line occupancies at most
 # two, their *actual* total weighted deficit is algebraically 165.
 # Thus the threshold is redundant. The lean encoding keeps unary and
 # binary valid weighted consequences, leaving all geometry unchanged.
 if model=='weighted-v1':Q.cap(tt,ww,r)
 elif r<0:Q.add()
 else:
  z=[]
  for x,w in zip(tt,ww):
   if w>r:Q.add(Q.neg(x))
   else:z.append((x,w))
  for (x,a),(y,b) in it.combinations(z,2):
   if a+b>r:Q.add(Q.neg(x),Q.neg(y))
  if model=='pairbudget-mod23-v1':
   Q.residue(tt,ww,2,r)
   Q.residue(tt,ww,3,r)
  if model in ('pairbudget-flow-v1','pairbudget-flowarc-v2'):
   import flow_budget24 as T
   cuts=model=='pairbudget-flowarc-v2'
   axis=list(zip(tt[anchor_terms:],ww[anchor_terms:]))
   cert=T.board(B,co,fixed,exclude,group,cuts)
   T.add_hints(Q,cert,axis,r)
   if cuts:T.add_arc_hints(Q,cert,axis,r)
 return Q
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def drat(ex,t,raw,secs):
 q=subprocess.run(['nice','-n','19',str(ex),str(t),str(raw)],capture_output=True,timeout=secs,text=True)
 return q.returncode==0 and any(l.strip()=='s VERIFIED' for l in q.stdout.splitlines())
def test(key,sol,ver,s,ttl,proofdir,kissat=False,binary=False,model='weighted-v1',fresh=None):
 cn=build(key,model)
 with tempfile.TemporaryDirectory(prefix='board24-drat-',dir=A) as box:
  p=Path(box);inp=p/'x.cnf';o=p/'x.drat';inp.write_bytes(cn.dimacs())
  with (p/'solver.out').open('wb') as f:
   def filecap():resource.setrlimit(resource.RLIMIT_FSIZE,(640000000,640000000))
   proc=subprocess.Popen(['nice','-n','19',str(sol),*(['--no-binary'] if kissat and not binary else []),str(inp),str(o)],stdout=f,stderr=subprocess.STDOUT,start_new_session=True,preexec_fn=filecap)
   try:z=proc.wait(timeout=s)
   except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait();z=124
  res=dict(key=key,model=model,status='UNKNOWN',exit=z,variables=cn.n,clauses=len(cn.c),cnf_sha256=digest(inp))
  if z==20:
   proof_meta=None
   try:
    if fresh is None:ok=drat(ver,inp,o,ttl)
    else:
     cmd=['nice','-n','19',sys.executable,'-B',str(A/'fresh_drat_check24.py'),
          '--shared',str(fresh),'--verifier',str(ver),'--trace',str(o),
          '--key',key,'--model',model,'--cnf-sha256',res['cnf_sha256'],
          '--seconds',str(ttl)]
     t=subprocess.run(cmd,capture_output=True,text=True,timeout=ttl+60)
     ok=t.returncode==0
     if ok:
      proof_meta=json.loads(t.stdout)
      assert proof_meta['cold_DRAT']=='VERIFIED' and proof_meta['geometry_triples']==50120
      assert all(proof_meta[v]==res[v] for v in ('key','model','variables','clauses','cnf_sha256'))
   except subprocess.TimeoutExpired:ok=False
   if not ok:
    res['status']='PROOF_NOT_ACCEPTED'
    if o.is_file() and o.stat().st_size>0:
     pending=proofdir/'unaccepted';pending.mkdir(exist_ok=True)
     fn=res['cnf_sha256']+'-'+digest(o)+'.drat'
     if not (pending/fn).exists():os.link(o,pending/fn)
     res['unaccepted_raw_file']=fn
    return res
   pref=hashlib.sha256(key.encode()).hexdigest()[:16]
   d=proofdir/(pref+'.drat.gz')
   with d.open('wb') as f:
    with gzip.GzipFile(fileobj=f,filename='',mtime=0,mode='wb',compresslevel=5) as g:
     with o.open('rb') as h:
      while c:=h.read(1024*1024):g.write(c)
   res.update(status='DRAT_VERIFIED',raw_drat_sha256=digest(o),gz_sha256=digest(d),proof_file=d.name)
   if proof_meta is not None:
    assert proof_meta['raw_drat_sha256']==res['raw_drat_sha256']
    res['fresh_replay']=dict(**proof_meta,gz_sha256=res['gz_sha256'],gz_bytes=d.stat().st_size,proof_file=d.name)
  elif z==10:
   ids=set()
   for l in (p/'solver.out').read_text(errors='replace').splitlines():
    if l.startswith('v '): ids.update(int(x)-1 for x in l[2:].split() if 1<=int(x)<=288)
   pts=[C.B.P[i] for i in sorted(ids)]
   valid=len(pts)==37 and sum(i in ids for i in C.B.ECO)==1 and all(len(e&ids)==2 for e in C.B.E)
   if valid:
    for (x,y),(a,b),(c,d) in it.combinations(pts,3):
     if (a-x)*(d-y)==(b-y)*(c-x):valid=False;break
   if valid:
    res.update(status='SAT_GEOMETRIC_WITNESS',coordinates=pts)
    (proofdir/'WITNESS37.json').write_text(json.dumps(res,indent=2))
   else:res['status']='SAT_MODEL_NOT_EXTRACTED'
  return res
def main():
 a=argparse.ArgumentParser()
 a.add_argument('--shared',type=Path,required=True);a.add_argument('--keys',type=Path,required=True)
 a.add_argument('--solver',type=Path,required=True);a.add_argument('--drat',type=Path,required=True);a.add_argument('--kissat',action='store_true');a.add_argument('--binary-output',action='store_true');a.add_argument('--lean',action='store_true');a.add_argument('--modular',action='store_true');a.add_argument('--flow',action='store_true');a.add_argument('--flowarc',action='store_true');a.add_argument('--fresh-replay',action='store_true')
 a.add_argument('--seconds',type=int,default=300);a.add_argument('--per-case',type=int,default=18);a.add_argument('--verify-seconds',type=int,default=180);a.add_argument('--limit',type=int,default=10**9)
 z=a.parse_args();assert sum((z.lean,z.modular,z.flow,z.flowarc))<=1;C.setup(z.shared.resolve());keys=z.keys.read_text().splitlines();f=A/'SAT-drat-proofs';f.mkdir(exist_ok=True)
 out=f/'index.jsonl';stop=time.monotonic()+z.seconds
 with (z.shared/'lane.lock').open('rb') as guard:
  fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
  done={json.loads(row)['key'] for row in out.read_text().splitlines()} if out.is_file() else set()
  def aliases(k):
   t=k.split('@')
   if len(t)!=2:return set()
   if not t[1].startswith('group:'):return {k}
   a=list(map(int,t[1][6:].split(',')))
   assert len(a)>=2 and a==sorted(set(a)) and 1<=a[0]<=a[-1]<=22
   return {t[0]+'@'+str(i) for i in a}
  direct=set()
  q0=A/'cold-drat24-verification.json'
  if z.fresh_replay and q0.is_file():
   older=json.loads(q0.read_text())
   assert all(r['key'] in done and r['cold_DRAT']=='VERIFIED' for r in older)
   for r in older:direct.update(aliases(r['key']))
  with out.open('a') as h:
   for k in keys[:z.limit]:
    if time.monotonic()>stop:break
    w=aliases(k)
    if k in done or (w and w<=direct) or (len(k.split('@'))==3 and k.rsplit('@',1)[0] in direct):continue
    r=test(k,z.solver.resolve(),z.drat.resolve(),z.per_case,z.verify_seconds,f,z.kissat,z.binary_output,'pairbudget-flowarc-v2' if z.flowarc else 'pairbudget-flow-v1' if z.flow else 'pairbudget-mod23-v1' if z.modular else 'pairbudget-v1' if z.lean else 'weighted-v1',z.shared.resolve() if z.fresh_replay else None);print(json.dumps(r,sort_keys=True),flush=True)
    if r['status']=='DRAT_VERIFIED':
     print(json.dumps(r,sort_keys=True),file=h,flush=True)
     if z.fresh_replay:
      p=A/'cold-drat24-verification.json';meta={};q=r['fresh_replay']
      if p.is_file():meta={v['key']:v for v in json.loads(p.read_text())}
      assert k not in meta
      meta[k]=q
      w=p.with_suffix('.tmp');w.write_text(json.dumps(list(meta.values()),indent=2,sort_keys=True)+'\n');w.replace(p)
      direct.update(aliases(k))
    elif r['status'].startswith('SAT_'):return
if __name__=='__main__':main()

