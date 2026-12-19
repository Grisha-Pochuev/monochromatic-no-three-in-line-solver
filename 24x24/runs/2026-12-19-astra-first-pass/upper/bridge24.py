#!/usr/bin/env python3
"""Strengthen the starting boxes *only* by previously verified integral dual certificates."""
import verify24 as V
from pathlib import Path
import gzip,json,itertools
D=V.ROOT
def certified_box(y,a,c):
 b=V.profile(y);s,w,ds=V.load(D/f'profile{y}.json.gz');assert s=='open' and V.apply(b,w)
 k=V.E[1];i=V.I[a,0];j=V.I[c,0];V.select(b,k,[i,j])
 s,w,ds=V.load(D/f'branch{y}.json.gz')[f'{i},{j}'];assert s=='open' and V.apply(b,w)
 return b
def inspect(path,y,a,b):
 q=certified_box(y,a,b);rows={r:k for k,r in enumerate(V.R)}
 lines=path.read_text().splitlines();h,np=map(int,lines[0].split())
 for s in lines[1:1+h]:
  f,l,u,m,*p=map(int,s.split());assert len(p)==m and len(set(p))==m
  k=rows.get(tuple(p))
  if k is None:assert m<=2 and l==0 and u==2
  else:assert l<=q[0][k]and u>=q[1][k],(l,u,k,q[0][k],q[1][k])
 def pts(s):
  z,*p=map(int,s.split());assert z==len(p) and len(set(p))==z;return p
 for j in pts(lines[1+h+np]):assert not (q[3]>>j)&1
 for j in pts(lines[2+h+np]):assert(q[2]>>j)&1
def upgrade(path,y,a,b):
 q=certified_box(y,a,b);L,U,l,u=q
 lines=path.read_text().splitlines();h,np=map(int,lines[0].split());rows={r:k for k,r in enumerate(V.R)};seen=set();out=[]
 for s in lines[1:1+h]:
  f,lo,hi,m,*p=map(int,s.split());r=tuple(p);seen.add(r)
  if r in rows:k=rows[r];lo=L[k];hi=U[k]
  out.append([f,lo,hi,m,*p])
 for k,r in enumerate(V.R):
  if r not in seen and (L[k] or U[k]!=2):out.append([-1,L[k],U[k],len(r),*r])
 nadd=len(out)-h;res=[f'{len(out)} {np}']+[' '.join(map(str,row)) for row in out]
 for s in lines[1+h:1+h+np]:res.append(s+' 0'*nadd)
 z=list(V.bits(V.allmask^u));one=list(V.bits(l))
 res+=[' '.join(map(str,[len(p),*p])) for p in (z,one)]
 path.write_text('\n'.join(res)+'\n');inspect(path,y,a,b)
if __name__=='__main__':
 import sys
 p=Path(sys.argv[1]);y,a,b=map(int,p.name.split('.')[0].split('-')[1:]);inspect(p,y,a,b)

