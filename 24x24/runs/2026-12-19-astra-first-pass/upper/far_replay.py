#!/usr/bin/env python3
"""Replay exploratory subgroup for (0,0),(0,22). Python stdlib+two small C++17 programs. No optimizer."""
from pathlib import Path
import tempfile, subprocess,gzip,json,os,collections,sys
D=Path(__file__).parent
import verify24 as V
def keytuple(k):return tuple(map(int,k.split(',')))
def runproof():
 cert=V.load(D/'far-edge.json.gz')
 import io
 # The screen takes 4 complete families including the one-/two-point geometric lines,
 # all zero where unsupplied. Its cross-product generator does not share the search geometry.
 sw=[]
 for key in ['x_weights','y_weights','sum_weights','difference_weights']:
  t=V.inp[key];sw.append(' '.join(str(t[z]if isinstance(t,list) and 0<=z<len(t)else t.get(str(z),0)if isinstance(t,dict)else 0)for z in range(-23,47)))
 def wline(w):return ' '.join(map(str,[len(w)]+[v for k,z in w for v in (k,z)]))
 with tempfile.TemporaryDirectory() as td:
  p=Path(td);cc=os.environ.get('CXX','g++')
  for stem in ('far_screen_ind','far_cuts_ind'):
   subprocess.run([cc,'-O3','-std=c++17',str(D/(stem+'.cpp')),'-o',str(p/stem)],check=True)
  screen=subprocess.check_output([p/'far_screen_ind'],input=('\n'.join(sw)+'\n').encode()).decode().splitlines()
  assert len(screen)==len(set(screen))==7002
  roots=cert['root'];assert set(roots)<=set(screen)
  with tempfile.TemporaryFile(mode='w+b') as g:
   g.write((wline(V.baseW)+'\n'+str(len(roots))+'\n').encode())
   for key,(s,w,_) in roots.items():
    g.write((' '.join(key.split(','))+f" {int(s=='open')} {len(w)}\n").encode())
    for z in w:g.write((wline(z)+'\n').encode())
   g.seek(0);cuts=subprocess.check_output([p/'far_cuts_ind'],stdin=g).decode().splitlines()
  valid={k:int(r) for k,r in (v.split() for v in cuts)}
  assert len(valid)==len(roots)and set(valid)==set(roots)
  stats={b:[3025,0,0,0] for b in range(2,23,2)}
  for key in screen:
   f=keytuple(key);b=next(V.P[i][0]for i in f if V.P[i][0]>0 and V.P[i][1]==0)
   stats[b][0]-=1
   if key not in valid:stats[b][3]+=1;continue
   if valid[key]:stats[b][2]+=1
   else:stats[b][1]+=1
  # The supplementary run's time budget stopped before any nontrivial subtree.
  assert not cert.get('trees')
  print('For 37 with (0,0) and (0,22), the bottom edge forces another point (b,0).')
  print('b; projection cuts; additional integral LP cuts; open relaxation; unchecked')
  for b,a in stats.items():print(b,*a,sep='; ')
  closed=[b for b,a in stats.items()if sum(a[2:])==0]
  print('Excluded b values:',closed)
  print('TOTAL',*[sum(a[k]for a in stats.values())for k in range(4)])
  return stats
if __name__=='__main__':runproof()

