#!/usr/bin/env python3
"""Verify pinned geometry, exact first-exterior scopes, logs, and witnesses."""
from pathlib import Path
from itertools import combinations
from collections import Counter
import hashlib,json,math,re
H=Path(__file__).resolve().parent
R07=H.parent/'2026-12-19-astra-team-r07-construction'
PINS={'away-37.txt':'b9a60c270076d68aa49e5b8e96db5a0b45fc8e6f32354784a1c9af61a6f33619',
      'reverse_repair.cpp':'3bf73e68d1bffb7c28ef31a7244825e3f220441fbacdba423ce172459bc8a645'}
SOURCE='1e013c0590d820df0d937629ca43dab6d4985987125c4b3470f64160da047a95'
FIX='FIXTURES cases 9598 positive 4629 partition_subsets 56 forced 42510 packing_rejected 660 cache_hits 397 triangle_bound_cases 2000 triangle_rejected 82 kernel_high 3930 kernel_leaf 21300'
BOARD='BOARD_FIXTURE forced 2 reserved 0 edges_forward 9 edges_reverse 9 triangles_forward 10 triangles_reverse 10'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def points(p):
  rows=[tuple(map(int,l.split())) for l in p.read_text().splitlines() if l.strip()]
  assert len(rows)==len(set(rows))==37
  assert all(0<=x<24 and 0<=y<24 and not ((x+y)&1) for x,y in rows)
  return sorted(rows)
def col(g):
  (x,y),(a,b),(c,d)=g
  return x*(b-d)+a*(d-y)+c*(y-b)==0
def readlog(p,mode,lo,hi,E,base):
  L=p.read_text().splitlines()
  head=re.fullmatch(r'START d 11 mode (\d+) indices (\d+) (\d+) eligible (\d+) pairs (\d+)',L[0])
  assert head
  m,l,h,q,e=map(int,head.groups())
  assert (m,l,h)==(mode,lo,hi) and (q,e)==(251,29321)
  rows=[]; tail=None; unentered=None
  counts=('nodes','vc','memo','packing','forced','tri_calls','tri_prunes','kernel_high','kernel_leaf')
  nc=len(counts)
  cre=' '.join(k+r' (\d+)' for k in counts)
  for line in L[1:]:
    assert tail is None
    t=re.fullmatch('END '+cre+r' elapsed (\S+)',line)
    if t:
      tail=dict(zip(counts,map(int,t.groups()[:nc])))
      tail['seconds']=float(t[nc+1]);assert math.isfinite(tail['seconds'])
      continue
    t=re.fullmatch(r'NOT_RUN from (\d+)',line)
    if t:
      assert unentered is None
      unentered=int(t[1]);continue
    assert unentered is None and (not rows or rows[-1]['status'] in {'PRUNED','EXHAUSTED'})
    t=re.fullmatch(r'first (\d+) coordinate (\d+) (\d+) status (PRUNED|EXHAUSTED|UNKNOWN|SAT) '+cre+r' seconds (\S+)',line)
    assert t,line
    i,x,y=map(int,t.groups()[:3]);assert i==lo+len(rows) and i<=hi and E[i]==(x,y)
    row=dict(zip(counts,map(int,t.groups()[4:4+nc])))
    if t[4]=='PRUNED':assert not any(row.values())
    if mode==0:assert not any(row[c] for c in counts[5:])
    assert row['tri_prunes']<=row['tri_calls']
    val=float(t[5+nc]);assert math.isfinite(val) and val>=0
    rows.append(dict(row,i=i,point=[x,y],status=t[4],seconds=val))
  # A file without terminal END is deliberately not credited.
  if tail is None:
    return {'mode':mode,'window':[lo,hi],'sha256':sha(p),'uncertified_cut_before_end':True}
  for c in counts:assert sum(r[c] for r in rows)<=tail[c]
  if unentered is not None:assert unentered==lo+len(rows) and unentered<=hi
  if unentered is None and lo+len(rows)<=hi:assert rows[-1]['status']=='SAT'
  result={'mode':mode,'window':[lo,hi],'sha256':sha(p),'eligible':q,'pairs':e,'rows':rows,
          'unentered_start':unentered,'counters':tail}
  if rows and rows[-1]['status']=='SAT':
    f=H/(p.stem[4:]+'.37.txt'); Q=set(points(f))
    assert len(Q&base)==26 and not any(col(g) for g in combinations(sorted(Q),3))
    assert E[rows[-1]['i']]==min(Q-base)
    result['witness']={'sha256':sha(f),'determinants':7770,'overlap':26}
  return result
def boardfixture(base):
  x=[(11,15),(17,15),(8,4),(16,8)]
  force={p for p in base if any(col((p,*s)) for s in combinations(x,2))}
  bad=[set(t) for t in combinations(sorted(base),3) if col(t)]
  assert force=={(1,15),(20,10)} and all(force&t for t in bad)
  tri=[(16,4),(16,10),(22,4)]
  edges=[((0,8),(2,8)),((2,2),(23,9)),((3,21),(4,20)),((4,16),(9,1)),
         ((7,5),(12,0)),((7,9),(22,18)),((8,22),(17,1)),((17,21),(19,23))]
  used=tri+[p for e in edges for p in e]
  assert len(used)==len(set(used))==19 and set(used)<=base-force
  assert all(any(col((*e,v)) for v in x) for e in [*combinations(tri,2),*edges])
  return {'added':x,'forced':sorted(force),'verified_K3':tri,'verified_edges':edges,'further_deletions_at_least':10}
def main():
  assert all(sha(R07/f)==s for f,s in PINS.items()) and sha(H/'shell11_kernel.cpp')==SOURCE
  seed=points(R07/'away-37.txt'); base=set(seed)
  bad=[g for g in combinations(seed,3) if col(g)]
  assert bad==[((0,16),(1,15),(7,9)),((20,10),(21,7),(22,4))]
  E=[(x,y) for x in range(24) for y in range(24) if not ((x+y)&1) and (x,y) not in base]
  assert len(E)==251
  assert (H/'fixtures-kernel.log').read_text().strip()==FIX and (H/'board-fixture.log').read_text().strip()==BOARD
  G=boardfixture(base); logs={};cov={};winners={};seen=set();st=Counter()
  manifest=H/'windows.tsv'
  for line in manifest.read_text().splitlines() if manifest.exists() else []:
    name,secs,l,h,m=line.split();secs,l,h,m=map(int,(secs,l,h,m))
    assert re.fullmatch(r'[a-z0-9][a-z0-9-]*',name) and name not in logs and 0<=l<=h<251 and secs>0 and m in (0,1,2)
    if m==2:
      for i in range(l,h+1):assert i not in seen;seen.add(i)
    p=H/f'run-{name}.log'
    if not p.exists() or not p.stat().st_size:
      logs[name]={'mode':m,'window':[l,h],'unentered':True};continue
    log=logs[name]=readlog(p,m,l,h,E,base)
    if 'witness' in log:winners[name]=log['witness']
    if m!=2:continue
    for row in log.get('rows',[]):
      i=row['i'];assert i not in cov;cov[i]=row['status'];st[row['status']]+=1
  covered=sorted(i for i,s in cov.items() if s in {'PRUNED','EXHAUSTED'})
  print(json.dumps({'shell_only':11,'anchor_board_violations':bad,'source':SOURCE,'pins':PINS,
         'fixtures':{'random_cover_budgets':9598,'positive':4629,'partition_small_subsets':56,'standalone_packing_bounds':2000},
         'geometric_fixture':G,'status_counts':dict(st),'closed_indices':covered,
         'unresolved_indices':sorted(set(range(251))-set(covered)),
         'complete_new_shell':len(covered)==251 and not winners,'witnesses':winners,'runs':logs},indent=2))
if __name__=='__main__':main()
