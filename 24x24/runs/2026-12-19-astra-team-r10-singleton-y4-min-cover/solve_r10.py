#!/usr/bin/env python3
"""Prove only the profile chosen by the complete published-frontier ranking."""
from pathlib import Path
import argparse,itertools,json,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'2026-12-19-astra-team-r09-singleton-y4-axis-remaining'))
import rank_r10 as Ranking
import run_r09 as Old
A,W,S,LP=Old.A,Old.W,Old.S,Ranking.R
assert A.R is LP
Z=D/'certs'

def checkrank(cases):
 r=A.get_json(D/'RANKING.json')
 assert r['prior_commit']==Ranking.PRIOR and r['eligible']==list(cases) and r['y']==4
 assert [x['id']for x in r['all']]==[x['id']for x in sorted(r['all'],key=lambda x:x['ranks'])]
 assert len(r['all'])==61 and {x['id']for x in r['all']}==set(cases)
 i=r['selected'];assert i==r['all'][0]['id'] and i!=187 and i in cases
 assert r['all'][0]==Ranking.one(cases,i)
 return i

def setup(i,k,a):
 Old.D=D
 A.K=k
 A.D=S.D=D
 W.INDEX=A.Q.INDEX=i
 sub=Z/f'{k[0]}-{k[1]}'
 if not a.verify:sub.mkdir(exist_ok=True)
 A.Z=W.Z=S.Z=sub
 LP.Z=Z

def check_witness(i,f,out):
 pts=[W.V.P[j-1]for j in sorted({int(x)for l in out.splitlines()if l.startswith('v ')for x in l.split()[1:]})if 1<=j<=len(W.V.P)]
 assert len(pts)==len(set(pts))==37 and [y for x,y in pts if x==0]==[4] and all((x+y)%2==0 for x,y in pts)
 assert sum(x==23 for x,y in pts)==sum(y==0 for x,y in pts)==sum(y==23 for x,y in pts)==2
 assert all((u-x)*(z-y)!=(v-y)*(w-x)for (x,y),(u,v),(w,z)in itertools.combinations(pts,3))
 assert [''.join(str(sum(fn(x,y)==v for x,y in pts))for v in seq)for fn,seq in (
     (lambda x,y:x+y,range(0,47,2)),(lambda x,y:x-y,range(-22,23,2)))]==f['words']
 A.put(D/'WITNESS-37-Y4.json',dict(points=pts,y=4,profile=i))
 print('INDEPENDENT GEOMETRIC 37-POINT WITNESS',i,flush=True)
 raise SystemExit(37)

def snap(cases,i,b,live,rows,stage,a):
 cut=b['nodes']
 assert {tuple(r['bucket'])for r in cut if r['status']=='UNKNOWN'}==set(live)
 done=sorted(k for k,t in rows.items()if t['complete_moment'])
 rem=sorted(set(live)-set(done))
 solved=not rem
 total=len(cut);lp=total-len(live)
 f=dict(y=4,profile=i,prior_commit=Ranking.PRIOR,root_accepted_initial_cover=total,initial_integer_moment_cuts=lp,
     new_fully_excluded_moment_nodes=done,residual_moment_nodes=rem,complete_profile=solved,
     counts=dict(closed=total-len(rem),total=total),new_moments={str(k):t for k,t in rows.items()},
     prior_profile_count=61,remaining_y4_ids=sorted(set(cases)-({i}if solved else set())),
     whole_board_maximum_interval=[36,37],stage=stage)
 if a.verify:
  want=A.get_json(D/'FRONTIER.json')
  now=json.loads(json.dumps(f))
  assert all(want[k]==v for k,v in now.items()if k!='stage')
 else:A.put(D/'FRONTIER.json',f)
 print('R10 CHECKPOINT',i,total-len(rem),'/',total,'moment nodes',len(f['remaining_y4_ids']),'full y4 profiles remain',stage,flush=True)
 return f

def run(a):
 cases=Ranking.load();i=checkrank(cases)
 LP.Z=Z
 if not LP.front(i).exists():
  assert not a.verify
  LP.prepare(cases,i)
 base,root,_,live=LP.reopen(cases,i)
 data=({},list(live),base,root,live)
 cstats={tuple(t['bucket']):t for t in base['nodes']}
 order=sorted(live,key=lambda k:(cstats[k]['tag_pairs'],(live[k][0][3]&~live[k][0][2]).bit_count(),k))
 rows={};expected=A.get_json(D/'FRONTIER.json')['new_moments']if a.verify else {}
 stall=0
 S.checked_witness=lambda ff,oo:check_witness(i,ff,oo)
 for k in order:
  if a.verify and str(k)not in expected:continue
  setup(i,k,a)
  print('R10 ACTIVE MOMENT',i,k,flush=True)
  if not W.record(k).is_file():
   assert not a.verify
   W.make(data,k)
  f,q,m0,tags=W.reopen(data,k)
  keys=sorted(tags)
  n=len(f['tags']);cut=n-len(keys)
  assert n==cstats[k]['tag_pairs']
  walk=sorted(enumerate(keys),key=lambda j:((tags[j[1]][0][3]&~tags[j[1]][0][2]).bit_count(),j[1]))
  res=[]
  for j,t in walk:
   ex=None
   if a.verify:
    ex=next((x for x in expected[str(k)]['results']if x['tag']==list(t)),None)
    if ex is None:continue
   b,m=tags[t];z=Old.inspect_tag(f,t,j,b,m,a,ex)
   res.append(z);rows[k]=Old.status(k,n,cut,keys,res)
   print('R10 TAG RESULT',i,k,j,z,flush=True)
   if not a.verify:snap(cases,i,base,live,rows,'in progress',a)
  rows[k]=Old.status(k,n,cut,keys,res)
  print('R10 MOMENT RESULT',i,k,rows[k]['complete_moment'],flush=True)
  if not a.verify:snap(cases,i,base,live,rows,'in progress',a)
  got=cut+sum(not x['unexcluded']for x in res)
  stall=(stall+1) if not got else 0
  if not a.verify and stall>=2:
   snap(cases,i,base,live,rows,'stalled after two moments with no exact tag exclusions',a)
   return
 snap(cases,i,base,live,rows,'complete R10 selected-profile sweep',a)

def main():
 if sys.flags.optimize:raise RuntimeError('Assertions required.')
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--test',action='store_true');p.add_argument('--verify',action='store_true')
 p.add_argument('--solver',type=Path);p.add_argument('--seconds',type=int,default=45);a=p.parse_args()
 if a.test:LP.A.indep_fixture();A.test();return
 assert a.verify or a.solver and a.solver.is_file()
 run(a)
if __name__=='__main__':main()
