#!/usr/bin/env python3
"""A complete exact tag and short-line cover for open moment (6,2138)."""
from pathlib import Path
import argparse,contextlib,gzip,itertools,json,shutil,subprocess,sys,tempfile
D=Path(__file__).resolve().parent
P=D.parent/'2026-12-19-astra-team-r07-recovery-singleton-y4'
sys.path.insert(0,str(P))
import recover as Old
W,S=Old.W,Old.S
V,L,G,Q,R,SM,SD=W.V,W.L,W.G,W.Q,W.R,S.SM,S.SD
K=(6,2138)
Z=D/'certs'
PRIOR='56d322055229f00875b1f857f878822db64001aa'
Y=4
SUBJECT=187

def inputs():
 assert W.sha(P/'SHA256SUMS')=='6c87f8f67a74edc8afff14b3bc7023ef607cd9d1aa63296fca1d696b7c77149d'
 assert W.sha(P/'FRONTIER.json')=='eb970cd3c2e5939fe27e44466148249fd50894671bde99e256c86d6191c50ae4'
 for row in (P/'SHA256SUMS').read_text().splitlines():
  h,k=row.split('  ',1);p=Path(k)
  assert not p.is_absolute()and '..'not in p.parts and W.sha(P/p)==h,k
 parent=json.loads((P/'FRONTIER.json').read_bytes());rem=[tuple(k)for k in parent['remaining_moment_nodes']]
 assert len(rem)==5 and len(set(rem))==5 and parent['verified_moment_nodes']==19
 assert K in rem and parent['profile']==SUBJECT and parent['y']==Y
 data=Old.safe_predecessor()
 assert set(rem)<=set(data[1])
 W.Z=S.Z=Z;S.D=D
 return data,rem

@contextlib.contextmanager
def masks_ctx(masks):
 state=(V.R,V.M)
 V.R=[tuple(V.bits(m))for m in masks];V.M=list(masks)
 try:yield
 finally:V.R,V.M=state

def disj(C,a,b):
 if not a:return b
 if not b:return a
 u=C.var();C.add(-a,u);C.add(-b,u);C.add(a,b,-u)
 return u

def conj(C,a,b):
 if not a or not b:return 0
 u=C.var();C.add(a,-u);C.add(b,-u);C.add(-a,-b,u)
 return u

def flags(C,free):
 one=two=0
 for x in free:
  two=disj(C,two,conj(C,one,x))
  one=disj(C,one,x)
 return [f for f in (one,two)if f]

def mask_count(C,b,m,goal):
 yes,can=b[2:];free=can&~yes
 S.exact(C,SM.sum_bits(C,[(i+1,1)for i in V.bits(free&m)]),goal-(yes&m).bit_count())

def count_axes(C,b,goals,first,tag,key):
 yes,can=b[2:];free=can&~yes;total=24-key[0]
 for axis in (0,1):
  vals=[p[axis]for p in V.P];haves=[];ls=[]
  for t in range(24):
   ids=tuple(i for i,v in enumerate(vals)if v==t);m=sum(1<<j for j in ids)
   row=L.H[ids]
   h=(yes&m).bit_count();assert h<=b[1][row]<=2
   haves.append(h)
   ls.append(flags(C,(i+1 for i in V.bits(free&m))))
  for coeff,tar in [(lambda i:i*i,goals[axis]),(lambda i:i,first[axis]),(lambda i:i%2,total),
                    *((lambda i,j=j:int(i%3==j),tag[9+3*axis+j])for j in range(3))]:
   ws=[coeff(t)for t in range(24)]
   ts=[(l,w)for w,ll in zip(ws,ls)if w for l in ll]
   S.exact(C,SM.sum_bits(C,ts),tar-sum(w*h for w,h in zip(ws,haves)))

def model(f,tag,b,m):
 key=f['node'];s,d=f['words']
 C=SD.cnf(b,s,d);G.extra(C,b,m,cap=40)
 srows,drows=W.J.C.groups[2:4]
 ws=sum(int(a)*x for a,(x,_,_)in zip(s,srows))
 wd=sum(int(a)*x for a,(x,_,_)in zip(d,drows))
 assert (ws+wd)%2==0
 count_axes(C,b,f['square_totals'],[(ws+wd)//2,(ws-wd)//2],tag,key)
 for t,v in zip(Q.MASK[:9],tag[:9]):mask_count(C,b,t,v)
 # For x=2a+r,y=2b+r, S'/D' parity differs iff r=1.
 u=sum(int(a)for a,(x,_,_)in zip(s,srows)if (x//2)&1)
 v=sum(int(a)for a,(x,_,_)in zip(d,drows)if (x//2)&1)
 assert (u+v-(24-key[0]))%2==0
 h0=(u+v-(24-key[0]))//2;h=(h0,v-h0)
 for r,goal in enumerate(h):
  mm=sum(1<<i for i,(x,y)in enumerate(V.P) if x%2==r and ((x//2)^(y//2))&1)
  mask_count(C,b,mm,goal)
 return C

def true_box(b,m,row=None,option=None,goal=None):
 t=V.clone(b)
 if row is not None:
  mm=m[row]
  sel=sum(1<<j for j in option)
  assert sel&mm==sel and not sel&t[2]
  assert t[0][row]==t[1][row] and sel.bit_count()==t[0][row]-(t[2]&mm).bit_count()
  assert sel&t[3]==sel
  t[3]&=~(mm&~(t[2]|sel));t[2]|=sel
 with masks_ctx(m):ok=W.weighted_prop(t,goal)
 return t if ok else None

def options(b,m,i):
 assert 0<=i<len(L.ROWS) and b[0][i]==b[1][i]
 need=b[0][i]-(b[2]&m[i]).bit_count()
 assert 0<=need<=2
 return list(itertools.combinations(V.bits((b[3]&~b[2])&m[i]),need))

def choose_line(f,b,m):
 # Strict exact cover in one physical line. Selection uses only cheap,
 # integer propagation, not a time-limited solve.
 top=[]
 for i in range(len(L.ROWS)):
  if b[0][i]!=b[1][i] or not b[1][i]:continue
  os=options(b,m,i)
  if not 2<=len(os)<=10:continue
  top.append((len(os),len(L.ROWS[i]),i,os))
 candidates=[]
 for n,l,i,os in sorted(top)[:80]:
  sizes=[]
  for o in os:
   t=true_box(b,m,i,o,f['square_totals'])
   if t is not None:sizes.append((t[3]&~t[2]).bit_count())
  candidates.append((len(sizes),max(sizes,default=0),sum(sizes),n,i,os))
 if not candidates:return None,[]
 k=min(candidates)
 print('Selected exact physical line',k[:5],'cells',[V.P[j]for j in L.ROWS[k[4]]],flush=True)
 return k[4],k[5]

def get_json(p):return json.loads(p.read_bytes())
def put(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n');t.replace(p)
def files(label):return [Z/f'{label}.{s}'for s in ('audit.json','drat.gz','attempt.json')]

def completed(f,b,m,tag,label,scope,args):
 meta,g,attempt=files(label)
 if b is None:
  assert not any(p.exists()for p in files(label))
  return 'EXACT-PROPAGATION'
 if not meta.exists()and (args.verify or attempt.exists()):
  if attempt.exists():
   a=get_json(attempt)
   assert a['scope']==scope and a['status'].startswith('UNKNOWN')
  return 'UNKNOWN'
 with tempfile.TemporaryDirectory(dir=D)as d:
  t=Path(d);inp=t/'formula.cnf';raw=t/'trace.drat'
  C=model(f,tag,b,m);C.write(inp);Csha=W.sha(inp)
  # The earlier only timed-out broad tag must not recreate its DIMACS.
  assert Csha!='02c616e550399036e8c5fccaa88933112083347abfde0ca154916f3fafdaa0fa'
  print(label,'OCCUPANCY DIMACS',C.n,len(C.lines),Csha,flush=True)
  if not meta.exists():
   try:z=subprocess.run([args.solver,'--no-binary',inp,raw],capture_output=True,timeout=args.seconds,preexec_fn=SD.cap_proof_output)
   except subprocess.TimeoutExpired:
    put(attempt,dict(scope=scope,status='UNKNOWN-timeout',seconds=args.seconds,dimacs=Csha));return 'UNKNOWN'
   out=z.stdout.decode(errors='replace')
   if z.returncode==10 and 's SATISFIABLE'in out.splitlines():S.checked_witness(f,out)
   if z.returncode!=20 or 's UNSATISFIABLE'not in out.splitlines():
    put(attempt,dict(scope=scope,status='UNKNOWN-return',ret=z.returncode,dimacs=Csha));return 'UNKNOWN'
   G.verify_trace(G.checker(t),inp,raw)
   with raw.open('rb') as a,g.open('wb')as gg,gzip.GzipFile(filename='',fileobj=gg,mode='wb',mtime=0,compresslevel=5)as w:
    shutil.copyfileobj(a,w)
   put(meta,dict(scope=scope,dimacs=Csha,weighted_sha256=W.sha(W.record(K)),gzip=W.sha(g),raw=W.sha(raw),
        solver=W.sha(args.solver)))
   model(f,tag,b,m).write(inp)
  a=get_json(meta)
  assert a['scope']==scope and a['dimacs']==Csha==W.sha(inp) and a['gzip']==W.sha(g)
  assert a['weighted_sha256']==W.sha(W.record(K))
  with gzip.open(g,'rb')as q,raw.open('wb')as z:shutil.copyfileobj(q,z)
  assert a['raw']==W.sha(raw)
  G.verify_trace(G.checker(t),inp,raw)
 print(label,'INDEPENDENT COMPRESSED DRAT REPLAY',flush=True)
 return 'DRAT'

def snapshot(rem,results,cut,stage,args):
 passed=len(results)+cut==3 and all(not row['unexcluded']for row in results)
 fr=dict(y=4,profile=187,prior_commit=PRIOR,target=K,whole_board_maximum_interval=[36,37],
   complete_target=passed,moment_nodes_verified=19+int(passed),
   remaining_moment_nodes=[j for j in rem if j!=K or not passed],
   weighted_integer_tag_cuts=cut,results=results,stage=stage)
 if not args.verify:put(D/'FRONTIER.json',fr)
 print('CHECKPOINT',19+int(passed),'/ 24',stage,flush=True)
 return fr

def run(args):
 data,rem=inputs()
 if not W.record(K).is_file():
  assert not args.verify
  W.make(data,K)
 f,q,m0,live=W.reopen(data,K)
 assert len(f['tags'])==3
 cut=len(f['tags'])-len(live)
 print('R08 exact fresh tag cover',len(f['tags']),'strict',cut,'remaining',len(live),flush=True)
 results=[]
 expected=get_json(D/'FRONTIER.json')if args.verify else None
 for j,tag in enumerate(sorted(live)):
  if args.verify and not any(r['tag']==list(tag)for r in expected['results']):continue
  b,m=live[tag]
  p=Z/f't{j}-cover.json'
  token=f't{j}-broad'
  scope=dict(tag=list(tag),row=None,option=None,branch='broad',node=list(K))
  broad=completed(f,b,m,tag,token,scope,args)
  row=None;rows=[]
  if broad=='UNKNOWN':
   if not p.exists()and not args.verify:
    row,os=choose_line(f,b,m)
    put(p,dict(row=row,options=os))
   if p.exists():
    a=get_json(p);row=a['row']
    os=options(b,m,row)if row is not None else []
    assert [list(t)for t in os]==a['options']and (row is None or 2<=len(os)<=10)
    for k,o in enumerate(os):
     v=true_box(b,m,row,o,f['square_totals'])
     t=dict(tag=list(tag),row=row,option=list(o),branch='line',node=list(K))
     state=completed(f,v,m,tag,f't{j}-b{k}',t,args)
     rows.append(dict(option=o,status=state))
  bad=([x['option']for x in rows if x['status']=='UNKNOWN']if rows else
       ('entire-tag' if broad=='UNKNOWN' else []))
  results.append(dict(tag=list(tag),broad=broad,line=row,leaves=rows,unexcluded=bad))
  print('TAG RESULT',j,results[-1],flush=True)
  if not args.verify:snapshot(rem,results,cut,'in progress',args)
 actual=snapshot(rem,results,cut,'complete prescribed R08 target sweep',args)
 if args.verify:
  fr=json.loads(json.dumps(actual))
  assert all(expected[k]==v for k,v in fr.items()if k!='stage')

def test():
 from sat_branch_r02 import CNF
 from check_aux_cnf import has_extension
 n=0
 for k in range(8):
  C=CNF();f=flags(C,range(1,k+1))
  assert len(f)==min(k,2)
  for xs in itertools.product((False,True),repeat=k):
   pins=dict(enumerate(xs,1));req=[(v,sum(xs)>=i)for i,v in enumerate(f,1)]
   assert has_extension(C.lines+[((a if ok else -a),) for a,ok in req],pins)
   for a,ok in req: assert not has_extension(C.lines+[((-a if ok else a),)],pins)
   n+=1
 for x,y in itertools.product(range(24),repeat=2):
  if x%2!=y%2:continue
  r=x%2;cross=((x//2)^(y//2))&1
  u=((x+y)//2)&1;v=((x-y)//2)&1
  assert u+v-r==2*cross*(1-r) and v-cross*(1-r)==cross*r
 print('Exact threshold tests',n,'Boolean assignments; exact parity coefficient identities on 288 cells')
def main():
 if sys.flags.optimize:raise RuntimeError('Assertions required.')
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--test',action='store_true');p.add_argument('--verify',action='store_true')
 p.add_argument('--solver',type=Path);p.add_argument('--seconds',type=int,default=45);a=p.parse_args()
 if a.test:test();return
 assert a.verify or a.solver and a.solver.is_file()
 run(a)
if __name__=='__main__':main()
