#!/usr/bin/env python3
"""A serial exact occupancy cover for the four open moment nodes of profile #187."""
from pathlib import Path
import argparse,json,sys
D=Path(__file__).resolve().parent
P=D.parent/'2026-12-19-astra-team-r08-singleton-y4-axis'
sys.path.insert(0,str(P))
import axis_r08 as A
W,S=A.W,A.S
PRIOR='825ba3a698837fbaa6c5ea9962ac00d875618555'
ORDER=[(6,2122),(6,2118),(4,2124),(6,2126)]
HISTORICAL={
 '80c596eabd60b5cee8e16beb473e7c3b400b3ce15119c82ebc533bbd7e775c69',
 '27c465a091e7c6ea8a6584b649a3f132cdc2c3aad2d9faf23dc9212472baf7b4',
 '95a8e472f576bf948b93f73b4c6a1f268f83f59c0158c7e6d30af22e68ba24c7',
 '02c616e550399036e8c5fccaa88933112083347abfde0ca154916f3fafdaa0fa'}
def load():
 assert W.sha(P/'SHA256SUMS')=='b1eceb5c9c4cf93b5a6a35492e58181c243c01de94415f08904f0a844678f7ba'
 assert W.sha(P/'FRONTIER.json')=='11379eacf3328b50db6eb56a64b6cfe5150f496c225ba3d9873ac1597f1ae309'
 for ln in (P/'SHA256SUMS').read_text().splitlines():
  h,k=ln.split('  ',1);p=Path(k)
  assert not p.is_absolute()and '..'not in p.parts and W.sha(P/p)==h,k
 par=A.get_json(P/'FRONTIER.json')
 keys=[tuple(k)for k in par['remaining_moment_nodes']]
 assert len(keys)==4 and set(keys)==set(ORDER) and par['complete_target'] and par['moment_nodes_verified']==20
 assert par['whole_board_maximum_interval']==[36,37] and par['y']==4 and par['profile']==187 and par['target']==[6,2138]
 data,old=A.inputs()
 assert set(keys)==set(old)-{(6,2138)}
 return data,keys
# A formerly timed-out DIMACS must never be attempted under this label.
model_r08=A.model
def model(f,tag,b,m):
 C=model_r08(f,tag,b,m)
 original=C.write
 def checked_write(path):
  original(path)
  assert W.sha(path)not in HISTORICAL,'Do not repeat a prior DIMACS.'
 C.write=checked_write
 return C

A.model=model

def setup(k,args):
 A.K=k
 A.D=S.D=D
 A.Z=S.Z=W.Z=D/'certs'/f'{k[0]}-{k[1]}'
 if not args.verify: A.Z.mkdir(exist_ok=True)
 return A.Z

def readproof(f,b,m,tag,label,scope,args):
 state=A.completed(f,b,m,tag,label,scope,args)
 aa,_,tt=A.files(label)
 for p in (aa,tt):
  if p.is_file():assert A.get_json(p)['dimacs']not in HISTORICAL
 return state

def status(k,cover,cut,ts,results):
 left=[t for t in ts if t not in {tuple(a['tag'])for a in results}]
 good=(not left and all(not a['unexcluded']for a in results))
 assert len(ts)+cut==cover
 return dict(moment=k,total_exact_tags=cover,weighted_integer_tag_cuts=cut,
    results=results[:],unentered_tags=left,complete_moment=good)
def snapshot(keys,moments,phase,verify):
 closed=[k for k in ORDER if k in moments and moments[k]['complete_moment']]
 roots=[k for k in keys if k not in closed]
 out=dict(y=4,profile=187,prior_commit=PRIOR,prior_verified_moment_nodes=20,
   new_verified_moment_nodes=closed,remaining_moment_nodes=roots,
   moment_nodes_verified=24-len(roots),complete_profile=not roots,
   y4_diagonal_profiles_remaining=62-int(not roots),whole_board_maximum_interval=[36,37],
   new_moments={str(k):a for k,a in moments.items()},stage=phase)
 if verify:
  expect=A.get_json(D/'FRONTIER.json')
  canonical=json.loads(json.dumps(out))
  assert all(expect[k]==v for k,v in canonical.items()if k!='stage')
  ledger=A.get_json(D/'PROFILE_FRONTIER.json')
  p=D.parent/'2026-12-19-astra-team-r03-singleton-y4'/'FRONTIER.json'
  assert W.sha(p)=='e0f1d07060a325c128074511fee8e043e9973ca9954325c2c964e6c63b6e9ef1'
  ids=A.get_json(p)['remaining_y4_ids'];assert ids==sorted(set(ids)) and len(ids)==62 and 187 in ids
  want=[i for i in ids if i!=187 or roots]
  assert ledger==dict(y=4,base_r03_frontier_sha256=W.sha(p),previous_y4_profiles_open=62,
    new_excluded_y4_profiles=[] if roots else [187],remaining_y4_ids=want,remaining_y4_profiles=len(want))
 else:A.put(D/'FRONTIER.json',out)
 print('R09 CHECKPOINT',len(closed),'new',24-len(roots),'/ 24',phase,flush=True)
 return out

def inspect_tag(f,tag,j,b,m,args,expected=None):
 prefix=f't{j}'
 stem=A.Z/f'{prefix}-cover.json'
 basic=dict(tag=list(tag),row=None,option=None,branch='broad',node=list(A.K))
 broad=readproof(f,b,m,tag,prefix+'-broad',basic,args)
 row=None;rows=[]
 if broad=='UNKNOWN':
  if not stem.exists()and not args.verify:
   row,os=A.choose_line(f,b,m)
   A.put(stem,dict(row=row,options=os))
  if stem.exists():
   x=A.get_json(stem);row=x['row']
   os=A.options(b,m,row)if row is not None else []
   assert [list(t)for t in os]==x['options']and (row is None or 2<=len(os)<=10)
   for i,o in enumerate(os):
    ok=A.true_box(b,m,row,o,f['square_totals'])
    sc=dict(tag=list(tag),row=row,option=list(o),branch='line',node=list(A.K))
    r=readproof(f,ok,m,tag,f'{prefix}-b{i}',sc,args)
    rows.append(dict(option=o,status=r))
 left=([r['option']for r in rows if r['status']=='UNKNOWN']if rows else
       ('entire-tag' if broad=='UNKNOWN' else []))
 return dict(tag=list(tag),broad=broad,line=row,leaves=rows,unexcluded=left)

def main():
 if sys.flags.optimize:raise RuntimeError('Assertions required.')
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--test',action='store_true');p.add_argument('--verify',action='store_true')
 p.add_argument('--solver',type=Path);p.add_argument('--seconds',type=int,default=45);a=p.parse_args()
 if a.test:A.test();return
 assert a.verify or a.solver and a.solver.is_file()
 data,keys=load()
 expected=A.get_json(D/'FRONTIER.json')['new_moments']if a.verify else {}
 moments={};stall=0
 for k in ORDER:
  if a.verify and str(k)not in expected:continue
  z=setup(k,a)
  print('R09 ACTIVE EXACT MOMENT',k,flush=True)
  if not W.record(k).is_file():
   assert not a.verify
   W.make(data,k)
  f,q,m0,live=W.reopen(data,k);ts=sorted(live)
  tags=len(f['tags']);cut=tags-len(live)
  # Harder tags last: early durable checkpoints capture the easier new proofs.
  walk=sorted(enumerate(ts),key=lambda j:((live[j[1]][0][3]&~live[j[1]][0][2]).bit_count(),j[1]))
  results=[]
  for j,t in walk:
   ex=None
   if a.verify:
    ex=next((x for x in expected[str(k)]['results'] if x['tag']==list(t)),None)
    if ex is None:continue
   b,m=live[t];r=inspect_tag(f,t,j,b,m,a,ex)
   results.append(r)
   print('R09 TAG RESULT',k,j,r,flush=True)
   moments[k]=status(k,tags,cut,ts,results)
   if not a.verify:snapshot(keys,moments,'serial R09 in progress',False)
  moments[k]=status(k,tags,cut,ts,results)
  print('R09 MOMENT RESULT',k,moments[k]['complete_moment'],flush=True)
  if not a.verify:snapshot(keys,moments,'serial R09 in progress',False)
  achieved=cut+sum(not row['unexcluded']for row in results)
  stall=(stall+1) if not achieved else 0
  if not a.verify and stall>=2:
   snapshot(keys,moments,'two consecutive moments without a whole-tag exclusion; preserve precise residuals',False)
   return
 snapshot(keys,moments,'complete R09 sweep over prescribed residue covers',a.verify)
if __name__=='__main__':main()
