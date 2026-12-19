#!/usr/bin/env python3
"""Rank exactly the 61 published singleton y=4 survivors by exact-cover size."""
from pathlib import Path
import argparse,json,sys,time
D=Path(__file__).resolve().parent
P=D.parent/'2026-12-19-astra-team-r09-singleton-y4-axis-remaining'
Q=D.parent/'2026-12-19-astra-team-r04-singleton-y4-moments'
sys.path.insert(0,str(Q))
import moment_proof as R
PRIOR='fc3f069c1d463d3c3fd73ce4fdc28a1904b10443'
def load():
 assert R.sha(P/'SHA256SUMS')=='89f2a5826deffb54f265e409502ad90e59eceae77c80657271e09a714e60e05f'
 assert R.sha(P/'FRONTIER.json')=='90925da8aed1392d72f4df5df35b4619b7db7671acdca3370f842b2ceb6c458a'
 assert R.sha(P/'PROFILE_FRONTIER.json')=='d81970a484f14a0a27c43ec362bb3e01ad63b8564ad85ea28774bcc6d6f74c41'
 for ln in (P/'SHA256SUMS').read_text().splitlines():
  h,k=ln.split('  ',1);p=Path(k)
  assert not p.is_absolute()and '..'not in p.parts and R.sha(P/p)==h,k
 par=json.loads((P/'PROFILE_FRONTIER.json').read_bytes());keys=par['remaining_y4_ids']
 f=json.loads((P/'FRONTIER.json').read_bytes())
 assert len(keys)==61 and keys==sorted(set(keys)) and 187 not in keys
 assert par['new_excluded_y4_profiles']==[187] and f['complete_profile'] and f['moment_nodes_verified']==24
 allcases=R.seed()
 assert set(allcases)==set(keys)|{187}
 return {i:allcases[i]for i in keys}

def one(cases,i):
 f,r,s,d,b,m,pool,nt=R.context(cases,i)
 assert nt[2]==sum(p[2]for p in pool.values())
 rootfree=(b[3]&~b[2]).bit_count()
 # All entries are simply costs of solving relaxation gates in a later
 # exact proof. None of the positive-size entries excludes a profile.
 return dict(id=i,words=[s,d],pair_count=nt[2],moment_count=len(pool),full_root_free=rootfree,
      ranks=[nt[2],len(pool),rootfree,i],pinned_r03_branch=f.name,pinned_r03_branch_sha256=R.sha(f))
def put(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n');t.replace(p)
def search(cases,out,old=None):
 if old is not None:
  assert old['prior_commit']==PRIOR and old['eligible']==list(cases)
  checked={x['id']:x for x in old['all']}
 else:checked={}
 for i in cases:
  if i not in checked:
   start=time.process_time();a=one(cases,i)
   checked[i]=a;print('R10 cover forecast',i,a['ranks'],'CPU',round(time.process_time()-start,3),flush=True)
   if out:put(out.with_suffix('.partial.json'),dict(prior_commit=PRIOR,eligible=list(cases),all=list(checked.values())))
 ls=sorted(checked.values(),key=lambda x:x['ranks'])
 return dict(prior_commit=PRIOR,y=4,eligible=list(cases),all=ls,selected=ls[0]['id'],
      rule=['joint exact-cover residue-tag pairs','exact vacancy-moment nodes','root available after inherited cuts','profile ID'])
def main():
 if sys.flags.optimize:raise RuntimeError('Assertions required.')
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--verify',action='store_true');q=a.parse_args()
 p=D/'RANKING.json';d=load()
 old= None if q.verify or not p.with_suffix('.partial.json').exists()else json.loads(p.with_suffix('.partial.json').read_bytes())
 x=search(d,None if q.verify else p,old)
 if q.verify:assert x==json.loads(p.read_bytes())
 else:put(p,x)
 print('R10 deterministic minimum',x['selected'],[r['ranks']for r in x['all'][:10]],flush=True)
if __name__=='__main__':main()
