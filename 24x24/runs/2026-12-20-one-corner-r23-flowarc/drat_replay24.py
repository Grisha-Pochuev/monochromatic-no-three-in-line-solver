#!/usr/bin/env python3
"""Cold independent replay of certificates independently accepted by DRAT-trim.
Digest all representations from the actual bytes, and never trust a solver log.
If requested, build a smaller core and accept it only after another cold check.
"""
from pathlib import Path
import argparse,fcntl,gzip,hashlib,json,shutil,subprocess,tempfile
import native_diag_solver as C
import sat_diag_tail24 as F
D=C.D
P=D/'SAT-drat-proofs'
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def unzip(q,p):
 n=0
 with gzip.open(q,'rb') as s,p.open('wb') as o:
  while d:=s.read(1024*1024):n+=len(d);assert n<=800000000;o.write(d)
 return n
def zip(p,q):
 with q.open('wb') as f:
  with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as o,p.open('rb') as s:shutil.copyfileobj(s,o)
def verf(v,a,b,sec,args=()):
 p=subprocess.run(['nice','-n','19',str(v),str(a),str(b),*args],capture_output=True,check=True,text=True,timeout=sec)
 assert any(x.strip()=='s VERIFIED' for x in p.stdout.splitlines()),p.stdout[-500:]
def audit_geometry(Q,key):
 # O(288 choose 3) determinant check, independent of primitive-normal code.
 from itertools import combinations
 P=tuple((x,y) for x in range(24) for y in range(24) if (x+y)%2==0)
 assert tuple(C.B.P)==P and len(P)==288
 triples=[]
 for a,b,c in combinations(range(len(P)),3):
  x,y=P[a];u,v=P[b];s,t=P[c]
  if (u-x)*(t-y)==(v-y)*(s-x):triples.append((-a-1,-b-1,-c-1))
 assert len(triples)==50120 and Q.c[:len(triples)]==triples
 spec=key.split('@')
 s,d=map(lambda x:tuple(map(int,x)),spec[0].split())
 assert len(s)==24 and len(d)==23 and sum(s)==sum(d)==37 and d[11]==2
 assert (1,) in Q.c and (-288,) in Q.c
 if len(spec)==2 and spec[1].startswith('group:'):
  allowed=tuple(P.index((i,i))+1 for i in map(int,spec[1][6:].split(',')))
  assert Q.c[50122]==allowed
 return len(triples)
def main():
 a=argparse.ArgumentParser()
 a.add_argument('--shared',type=Path,required=True);a.add_argument('--verifier',type=Path,required=True)
 a.add_argument('--offset',type=int,default=0);a.add_argument('--limit',type=int,default=10**9);a.add_argument('--seconds',type=int,default=155);a.add_argument('--trim',action='store_true')
 a.add_argument('--record',action='store_true');a.add_argument('--skip-recorded',action='store_true',help='local incremental replay only; use default for a fresh external audit');a.add_argument('--audit-formula',action='store_true');z=a.parse_args();C.setup(z.shared.resolve())
 idx=[json.loads(s) for s in (P/'index.jsonl').read_text().splitlines()]
 assert len({r['key'] for r in idx})==len(idx)
 out=[];already={}
 prior=D/'cold-drat24-verification.json'
 if z.skip_recorded and prior.is_file():
  assert not z.trim
  for r in json.loads(prior.read_text()):
   assert r['cold_DRAT']=='VERIFIED' and r['key'] not in already
   already[r['key']]=r
 with (z.shared/'lane.lock').open('rb') as guard:
  fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
  assert 0<=z.offset<=len(idx) and z.limit>=0
  for r in idx[z.offset:z.offset+z.limit]:
   assert r['status']=='DRAT_VERIFIED' and (Path(r['proof_file']).name==r['proof_file'])
   orig=P/r['proof_file'];assert h(orig)==r['gz_sha256']
   if r['key'] in already:
    assert all(r[k]==already[r['key']][k] for k in ('cnf_sha256','raw_drat_sha256','gz_sha256','proof_file'))
    continue
   with tempfile.TemporaryDirectory(prefix='board24-drat-replay-',dir=D) as tmp:
    t=Path(tmp);cnf=t/'case.cnf';raw=t/'case.drat';core=t/'core.drat'
    formula=F.build(r['key'],r.get('model','weighted-v1'));cnf.write_bytes(formula.dimacs())
    if z.audit_formula and not out:assert audit_geometry(formula,r['key'])==50120
    n=unzip(orig,raw)
    assert h(cnf)==r['cnf_sha256'] and h(raw)==r['raw_drat_sha256']
    assert len(formula.c)==r['clauses'] and r['variables']==formula.n
    args=('-l',str(core),'-C') if z.trim else ()
    verf(z.verifier.resolve(),cnf,raw,z.seconds,args)
    q=dict(key=r['key'],cnf_sha256=h(cnf),raw_drat_sha256=h(raw),gz_sha256=h(orig),raw_bytes=n,gz_bytes=orig.stat().st_size,proof_file=orig.name,cold_DRAT='VERIFIED')
    if z.trim and core.is_file():
     verf(z.verifier.resolve(),cnf,core,z.seconds)
     cp=P/(orig.name[:-8]+'.core.drat.gz')
     zip(core,cp)
     q.update(core_raw_sha256=h(core),core_gz_sha256=h(cp),core_file=cp.name,core_raw_bytes=core.stat().st_size,core_gz_bytes=cp.stat().st_size,core_cold_verified=True)
    out.append(q);print(json.dumps(q,sort_keys=True),flush=True)
    if z.record:
     p=D/'cold-drat24-verification.json';prev={}
     if p.is_file():prev={r['key']:r for r in json.loads(p.read_text())}
     for t in out:prev[t['key']]={**prev.get(t['key'],{}),**t}
     q0=p.with_suffix('.tmp');q0.write_text(json.dumps(list(prev.values()),indent=2,sort_keys=True)+'\n');q0.replace(p)
if __name__=='__main__':main()

