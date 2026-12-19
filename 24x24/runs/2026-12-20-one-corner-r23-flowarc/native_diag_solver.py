#!/usr/bin/env python3
"""Private portable exact tail solver for the diagonal covering."""
from pathlib import Path
import argparse,collections,fcntl,gzip,itertools,json,os,subprocess,sys,time
D=Path(__file__).resolve().parent
def setup(s):
 global S,B,L,N
 S=s
 sys.path.insert(0,str(S))
 import lp_prefix24 as B
 import diag_lp24 as L
 import native_prefix24 as N
def data(k):
 C,_=L.words(k)
 rec=[];w=[]
 for d,f in enumerate((0,1,3,2)):
  for z,p in B.G[f].items():
   lo,hi=(C[f-2][z],)*2 if f>=2 else (2 if z in (0,23) else 0,2)
   rec.append((d,lo,hi,len(p),*p));w.append(B.W[f].get(z,0)*4695)
 v=[(len(rec),1),*rec,w,[1,B.IX[23,23]],[1,B.IX[0,0]]]
 return ''.join(' '.join(map(str,row))+'\n' for row in v)
def audit_input(k,raw):
 s,d=(tuple(map(int,x)) for x in k.split(' '))
 f=(lambda x,y:x,lambda x,y:y,lambda x,y:x-y,lambda x,y:x+y)
 z=[sorted({u(*p) for p in B.P}) for u in f];assert len(z[2])==len(d) and len(z[3])==len(s)
 h=[list(map(int,l.split())) for l in raw.splitlines()];n,p0=h[0]
 assert p0==1 and n==sum(map(len,z)) and len(h)==n+4 and len(h[n+1])==n and all(abs(v)<10**9 for v in h[n+1])
 W=[{}, {}, dict(zip(z[2],d)),dict(zip(z[3],s))]
 seen=set()
 for d,lo,hi,n,*g in h[1:n+1]:
  assert 0<=d<4 and n==len(g)==len(set(g)) and n and all(0<=i<288 for i in g)
  x=f[d](*B.P[g[0]]);p=[j for j,y in enumerate(B.P) if f[d](*y)==x]
  assert g==p and (d,x) not in seen;seen.add((d,x))
  assert (lo,hi)==((W[d][x],)*2 if d>=2 else (2 if x in (0,23) else 0,2))
 assert len(seen)==sum(map(len,z)) and h[-2:]==[[1,B.IX[23,23]],[1,B.IX[0,0]]]
def compile():
 for src,exe in [('exact24.cpp','native-exact24'),('audit24.cpp','native-audit24')]:
  f=D/exe
  if not f.exists():subprocess.run(['nice','-n','19','g++','-O3','-std=c++20',str(S/'pinned_upper'/src),'-o',str(f)],check=True)
 N.D=D;N.SRC=D/'proofs';N.input_text=data;N.inspect=audit_input;N.label=lambda k:k.replace(' ','-')
def census():
 B.matrix=L.matrix
 all0=(S/'diagonal-open.keys').read_text().splitlines();assert len(all0)==len(set(all0))==381
 dup={}
 for l in (S/'diag-lp-exact.jsonl').read_text().splitlines():
  k,r=json.loads(l);assert k not in dup;B.verify(k,r);dup[k]=r
 nf=D/'journal-exact.jsonl';nr={}
 if nf.exists():
  for l in nf.read_text().splitlines():
   r=json.loads(l);k=r['key'];assert r['status']=='VERIFIED' and k not in nr;nr[k]=r
 assert set(dup)|set(nr)<=set(all0) and set(dup).isdisjoint(nr)
 return all0,dup,nr
def go():
 a=argparse.ArgumentParser()
 a.add_argument('action',choices=['list','run','replay']);a.add_argument('--shared',type=Path,required=True)
 a.add_argument('--seconds',type=int,default=300);a.add_argument('--per-case',type=float,default=10)
 a.add_argument('--limit',type=int,default=10**9);a.add_argument('--cap',type=int,default=25000);a.add_argument('--skip-failed-at-cap',action='store_true')
 t=a.parse_args();setup(t.shared.resolve())
 A,co,nr=census();left=[k for k in A if k not in co and k not in nr]
 print('VERIFIED_CURRENT_COUNTS',len(A),len(co),len(nr),len(left),flush=True)
 if t.action=='list':
  print('\n'.join(left));return
 with (S/'lane.lock').open('rb') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  compile()
  N.SRC.mkdir(exist_ok=True)
  if t.action=='replay':
   import tempfile
   sums=collections.Counter()
   for k,r in nr.items():
    inp=N.SRC/r['input_file'];audit_input(k,inp.read_text())
    with tempfile.TemporaryDirectory(prefix='board24-diagnostic-') as ff:
     path=Path(ff)/'replay-tree';path.write_bytes(gzip.open(N.SRC/r['proof_file'],'rb').read())
     q=N.verify(k,r,inp,path);assert all(r[x]==q[x] for x in q);sums.update(q)
   print('INDEPENDENT_REPLAY',len(nr),dict(sums));return
  fail=D/'attempts-unknown.jsonl'
  seen=set()
  if t.skip_failed_at_cap and fail.exists():
   for l in fail.read_text().splitlines():
    r=json.loads(l)
    if r['node_cap']>=t.cap:seen.add(r['key'])
  start=time.monotonic();n=j=0
  with (D/'journal-exact.jsonl').open('a') as f,fail.open('a') as g:
   for k in left:
    if k in seen:continue
    if n>=t.limit or time.monotonic()-start>=t.seconds:break
    n+=1;r=N.do(k,t.cap,t.per_case)
    if r['status']=='VERIFIED':
     assert r['key']==k;j+=1;print(json.dumps(r,sort_keys=True),file=f,flush=True)
     print('INDEPENDENT_DIAGONAL_TREE',k,r['events'],r['leaves'],flush=True)
    elif r['status']=='SAT':
     p=D/'WITNESS37.json';p.write_text(json.dumps(r,indent=2));print('FOUND_37',r,flush=True);return
    else:
     print(json.dumps(r,sort_keys=True),file=g,flush=True)
     if n%8==0:print('DIAGONAL_TREE_SEARCH',n,j,len(left),k,flush=True)
  print('BUDGET_COMPLETE',n,j,len(left),flush=True)
if __name__=='__main__':go()

