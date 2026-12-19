#!/usr/bin/env python3
"""Re-use raw R01 integer exhaustive trees for exact A/R/F prefix obligations.

Generation and checking use distinct pinned C++ programs, an independent
integer input-domain check, and strict child-exhaustion. Unknown prefixes
do not leave a proofable-looking .proof.gz file.
"""
from pathlib import Path
import argparse,collections, gzip, hashlib, itertools as it,json,math, os, shutil,sys, tempfile, subprocess,time
import lp_prefix24 as B
D=B.ROOT
P=B.P
I=B.IX
UP=D/'pinned_upper'
SRC=D/'native-cases'
A=D/'lane.lock'

def input_text(key):
 fixed,known=B.scopes(key)
 forbidden=set().union(*(B.E[z] for z in known)) - set(fixed)
 forbidden.add(I[23,23])
 groups=[];weights=[]
 for k,h in enumerate((0,1,3,2)): # exact24 family's row,column,difference,sum
  f=B.F[h]
  for c,v in B.G[h].items():
   lo=2 if k in (0,1) and c in (0,23) else 0
   groups.append((k,lo,2,len(v),*v));weights.append(B.W[h].get(c,0)*4695)
 # This scale is merely an algorithmic choice. Any integer vector of row
 # coefficients gives a valid identity for each prospective configuration.
 lines=[(len(groups),1),*groups,weights,[len(forbidden),*sorted(forbidden)],[len(fixed),*fixed]]
 return ''.join(' '.join(map(str,line))+'\n' for line in lines)

def inspect(key,data):
 # Independent physical proof statement validation based on direct coordinate
 # grouping rather than trusting generator's arrays or the "verified-box" flag.
 q=[list(map(int,l.split())) for l in data.splitlines()]
 h,m=q[0];B.demand(h>0 and m==1 and h+4==len(q),'bad certificate header')
 fn=[lambda x,y:x,lambda x,y:y,lambda x,y:x-y,lambda x,y:x+y]
 seen=set()
 for r in q[1:h+1]:
  k,lo,hi,n,*members=r
  B.demand(0<=k<4 and hi==2 and len(members)==len(set(members))==n and n>0 and all(0<=z<288 for z in members),'bad physical line')
  f=fn[k];c=f(*P[members[0]])
  B.demand(members==[i for i,t in enumerate(P) if f(*t)==c] and (k,c) not in seen,'malformed line family')
  B.demand(lo==(2 if k in (0,1) and c in (0,23) else 0),'unsafe occupancy assumption')
  seen.add((k,c))
 B.demand(len(seen)==sum(len({f(*p) for p in P}) for f in fn),'missing partition')
 for v0 in q[1+h:1+h+m]:B.demand(len(v0)==h and all(abs(v)<10**9 for v in v0),'malformed weights')
 for r in q[-2:]:B.demand(r[0]==len(r)-1 and len(set(r[1:]))==r[0] and all(0<=i<288 for i in r[1:]),'malformed boundary choice')
 selected,excluded={P[i] for i in q[-1][1:]},{P[i] for i in q[-2][1:]}
 k,st=key.split(':');nums=list(map(int,st.split(',')))
 L=(0,nums[0]);Bs=(nums[1],0)
 yes={(0,0),L,Bs};reject={(23,23)}
 reject.update((0,y) for y in range(0,24,2) if y not in (0,nums[0]));reject.update((x,0) for x in range(0,24,2) if x not in (0,nums[1]))
 if k in ('R','F'):
  r0,r1=nums[2:4];yes.update(((23,r0),(23,r1)));reject.update((23,y) for y in range(1,24,2) if y not in (r0,r1))
 if k=='F':
  t0,t1=nums[4:];yes.update(((t0,23),(t1,23)));reject.update((x,23) for x in range(1,24,2) if x not in (t0,t1))
 B.demand(selected==yes and excluded==reject and not selected&excluded,'wrong case boxes')
 return True
def sha(x):return hashlib.sha256(x).hexdigest()
def label(k):return k.replace(':','-').replace(',','-')
def decode_table(p):
 return B.parse_rows(p)
def verify(key,decl,input,proof):
 data=input.read_text();inspect(key,data)
 B.demand(data==input_text(key) and sha(data.encode())==decl['input_sha256'],'input changed')
 raw=proof.read_bytes();B.demand(sha(raw)==decl['trace_sha256'],'proof changed')
 cmd=['nice','-n','19',str(D/'native-audit24'),str(input),'2','2','4',str(proof),'verified-box']
 q=subprocess.run(cmd,cwd=D,check=True,capture_output=True,text=True,timeout=300)
 t=q.stdout.strip().split();B.demand(len(t)==3 and t[0]=='VERIFIED','unexpected independent checker result')
 return dict(events=int(t[1]),leaves=int(t[2]))
def existing(log):
 if not log.exists():return {}
 d={}
 for line in log.read_text().splitlines():
  r=json.loads(line)
  if r['status']=='VERIFIED':
   k=r['key'];B.demand(k not in d,'duplicate key');d[k]=r
 return d
def do(key,case_nodes,budget):
 stem=label(key)
 with tempfile.TemporaryDirectory(prefix='tree-'+stem+'-',dir=SRC) as tmp:
  b=Path(tmp);data=input_text(key);inspect(key,data)
  inp=b/'leaf.in';pf=b/'tree.proof';inp.write_text(data)
  st=time.monotonic()
  try:q=subprocess.run(['nice','-n','19',str(D/'native-exact24'),str(inp),str(case_nodes),str(pf)],cwd=D,check=True,capture_output=True,text=True,timeout=budget)
  except subprocess.TimeoutExpired:return dict(key=key,status='UNKNOWN',reason='wall_budget',seconds=round(time.monotonic()-st,3),node_cap=case_nodes)
  t=q.stdout.splitlines();s,*vals=t[-1].split()
  rec=dict(key=key,status=s,seconds=round(time.monotonic()-st,3),nodes=int(vals[0]),depth=int(vals[1]),internal_trace_fingerprint=vals[2],node_cap=case_nodes)
  if s=='UNKNOWN':return rec
  if s=='SAT':
   points=[tuple(map(int,z.split(','))) for z in t[0].split()[1:]]
   B.demand(len(set(points))==37 and all(p in I for p in points) and sum(p in {(0,0),(23,23)} for p in points)==1,'bad witness')
   for e in B.E:B.demand(sum(I[p] in e for p in points)==2,'bad witness edge')
   for (x,y),(a,b),(c,d) in it.combinations(points,3):B.demand((a-x)*(d-y)!=(b-y)*(c-x),'bad witness collinearity')
   rec.update(points=points,checked_triples=math.comb(37,3));return rec
  B.demand(s=='CLOSED','bad solver status')
  raw=pf.read_bytes();rec.update(input_sha256=sha(data.encode()),trace_sha256=sha(raw))
  rec.update(verify(key,rec,inp,pf));rec['status']='VERIFIED'
  rec['proof_file']=stem+'.proof.gz';rec['input_file']=stem+'.in'
  with (b/'body.gz').open('wb') as f:
   with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as g:g.write(raw)
  os.replace(b/'body.gz',SRC/rec['proof_file']);os.replace(inp,SRC/rec['input_file'])
  return rec
def main(argv=None):
 p=argparse.ArgumentParser()
 p.add_argument('action',choices=['run','replay']);p.add_argument('source')
 p.add_argument('--mode',choices=['A','R','F'],default='F');p.add_argument('--prefix',default='')
 p.add_argument('--case',action='append',default=[])
 p.add_argument('--limit',type=int,default=10**9);p.add_argument('--seconds',type=int,default=180);p.add_argument('--per-case',type=float,default=15);p.add_argument('--cap',type=int,default=100000)
 p.add_argument('--skip-failed-at-cap',action='store_true');p.add_argument('--attempt-log',default='native-attempts.jsonl');p.add_argument('--lp-log',default='lp-proofs.jsonl')
 a=p.parse_args(argv);rows=decode_table(a.source);log=D/a.attempt_log;old=existing(log)
 if a.action=='replay':
  totals=collections.Counter();scope=set()
  for k,o in old.items():
   inp=SRC/o['input_file'];data=inp.read_text();inspect(k,data)
   with tempfile.TemporaryDirectory(prefix='audit24-') as path:
    path=Path(path)/'raw';path.write_bytes(gzip.open(SRC/o['proof_file'],'rb').read())
    r=verify(k,o,inp,path);B.demand(all(o[z]==r[z] for z in r),'event counts changed')
   totals.update(r);scope.add(k)
  print(json.dumps(dict(independent_closed_proofs=len(scope),counts=dict(totals),covered_frames=sum(any(k in scope for k in row) for row in rows),total_input=len(rows))))
  return
 SRC.mkdir(exist_ok=True)
 prior={};lp=D/a.lp_log
 if lp.exists():
  for s in lp.read_text().splitlines():
   k,z=json.loads(s);B.verify(k,z);prior[k]=z
 if a.skip_failed_at_cap and log.exists():
  fail={r['key'] for s in log.read_text().splitlines() if (r:=json.loads(s))['status']=='UNKNOWN' and r['node_cap']>=a.cap}
 else:fail=set()
 counts=collections.Counter(row['ARF'.index(a.mode)] for row in rows if not any(k in old or k in prior for k in row))
 keys=a.case or [k for k in sorted(counts,key=lambda k:(-counts[k],k)) if k.startswith(a.prefix)]
 n=0;ok=0;st=time.monotonic()
 with log.open('a') as f:
  for k in keys:
   if k in fail or k in old:continue
   if n>=a.limit or time.monotonic()-st>=a.seconds:break
   n+=1;r=do(k,a.cap,a.per_case);print(json.dumps(r,sort_keys=True),file=f,flush=True)
   if r['status']=='SAT':
    out=D/'WITNESS37.json';t=out.with_suffix('.tmp');t.write_text(json.dumps(r,indent=2));t.replace(out);print('FOUND_37',r,flush=True);return
   if r['status']=='VERIFIED':
    ok+=1
    if ok<=5 or ok%25==0:print('EXACT_TREE_INDEPENDENT',k,counts[k],r['events'],r['leaves'],flush=True)
   if n%25==0:print('EXACT_TREE_PROGRESS',n,ok,flush=True)
 print('EXACT_TREE_BUDGET_COMPLETE',n,ok,len(keys),flush=True)
if __name__=='__main__':main()

