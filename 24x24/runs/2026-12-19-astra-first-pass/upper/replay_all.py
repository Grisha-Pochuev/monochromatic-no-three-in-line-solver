#!/usr/bin/env python3
"""Replay packaged mathematical claims. Python stdlib + GCC/libstdc++; no LP/SAT solver or internet."""
from pathlib import Path
from itertools import combinations
import argparse,hashlib,json,tempfile,subprocess,gzip,shutil,sys,os
import verify24 as V
D=V.ROOT
def sha(f):
 h=hashlib.sha256()
 for buf in iter(lambda:f.read(1024*1024),b''):h.update(buf)
 return h.hexdigest()
def audit(root=D, fast=False, proof_dir=None):
 m=json.load(open(root/'manifest.json'))
 pts=json.load(open(root/'Cohen-36.json'))['points'];assert len(pts)==36 and len({tuple(p)for p in pts})==36
 assert all(0<=x<24 and 0<=y<24 and (x+y)%2==0 for x,y in pts)
 count=0
 for (x,y),(a,b),(u,v) in combinations(pts,3):
  assert (a-x)*(v-y)!=(b-y)*(u-x);count+=1
 assert count==7140
 print('Public base: 36 witness and all 7,140 triples; even 4-projection dual <=8046/213<38. Odd colour by reflection.')
 for y,delta in [(2,30),(12,7),(20,28)]:
  assert V.cover[V.I[0,y]]-213==delta and 80+80+delta>165
  for edge in V.E:assert dict(V.baseW)[edge]==80
 print('For x=0={(0,y)}, y=2,12,20, the other three edges have two points by the 165-unit budget alone.')
 if m.get('all_two_both_corners_excluded'):
  import corner_verify
  corner_verify.verify()
 import far_replay
 far=far_replay.runproof()
 assert [x for x,v in far.items() if not sum(v[2:])]==m['extra_edge_family']['excluded_adjacent_boundary_coordinates']
 assert [sum(v[i] for v in far.values()) for i in range(4)]==[m['extra_edge_family'][k] for k in ('projection_exclusions','linear_exclusions','open_frames')]+[0]
 q=V.verify(list(range(2,22,2)))
 keys=list(m['proofs'])
 if fast:keys=[f[:-9] for f in m['distributed_proofs']]
 def lookup(key):
  name=key+'.proof.gz'
  if (root/name).is_file():return root/name
  if proof_dir is not None and (proof_dir/name).is_file():return proof_dir/name
  return None
 with tempfile.TemporaryDirectory() as td:
  td=Path(td);cc=os.environ.get('CXX','g++')
  subprocess.run([cc,'-O3','-std=c++20',str(root/'audit24.cpp'),'-o',str(td/'audit')],check=True)
  need_solver=any(lookup(k) is None for k in keys)
  if need_solver:subprocess.run([cc,'-O3','-std=c++20',str(root/'exact24.cpp'),'-o',str(td/'make_proof')],check=True)
  for key in keys:
   rec=m['proofs'][key]
   typ,u,a,b=key.split('-');u,a,b=map(int,(u,a,b));assert len(q[u]['pending'])>0 and (a,b) in q[u]['pending']
   p=root/(key+'.in');pf=td/'path.bin';z=lookup(key);extra=[]
   assert sha(open(p,'rb'))==rec['input_sha256']
   if typ=='strong':
    import bridge24
    bridge24.inspect(p,u,a,b);extra=['verified-box']
   else:assert typ=='linear'
   if z is not None:
    if z.parent==root:assert sha(open(z,'rb'))==rec['proof_sha256']
    with gzip.open(z,'rb') as src,open(pf,'wb') as dest:shutil.copyfileobj(src,dest)
   else:
    out=subprocess.check_output([str(td/'make_proof'),str(p),str(rec['events']+1),str(pf)]).decode()
    assert out.startswith('CLOSED '),out
   assert sha(open(pf,'rb'))==rec['raw_proof_sha256']
   msg=subprocess.check_output([str(td/'audit'),str(p),str(u),str(a),str(b),str(pf),*extra]).decode().split()
   assert msg==['VERIFIED',str(rec['events']),str(rec['dead_leaves'])],msg
   q[u]['pending'].remove((a,b));print(key,*msg,flush=True)
 for u,v in q.items():print('Cohen singleton y=',u,'pending bottom pairs=',len(v['pending']))
 if fast:
  print('Fast audit passed; it did NOT prove the (0,2) exclusion. Run without --fast for all 21 native proofs.')
  return
 assert {str(u):len(v['pending']) for u,v in q.items()}==m['remaining_by_profile']
 print('All certificates verified. No claim beyond listed subfamilies. The global range is 36–37.')
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--fast', action='store_true')
 parser.add_argument('--proof-dir', type=Path)
 args=parser.parse_args()
 audit(fast=args.fast,proof_dir=args.proof_dir)

