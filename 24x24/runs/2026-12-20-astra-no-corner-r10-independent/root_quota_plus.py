#!/usr/bin/env python3
"""Axis-capacity intersection for physical conditioned mod-3 bounds.
The base checker is unchanged; keep separate ledgers because numerical row
ordering may be different. Both discovery and replay recompute new bounds."""
import root_proof as G
class Root(G.Root):
 def local(self,f,p,g):
  L,U=super().local(f,p,g)
  for axis in (G.X,G.Y):
   low=high=0
   for i,h in enumerate(axis):
    in0=h&g;out=h&~g
    # In controls only those particular edges known exactly are may be fixed.
    n=2 if h in G.EDGE else 0
    low+=max((in0&f).bit_count(),n-(out&p).bit_count())
    high+=min((in0&p).bit_count(),2-(out&f).bit_count())
   L=max(L,low);U=min(U,high)
  return L,U
G.Root=Root
if __name__=='__main__':G.main()
