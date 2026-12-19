#!/usr/bin/env python3
"""Deterministic disjoint R11 discovery cohort, not a coverage assumption."""
from pathlib import Path
import hashlib,sys
here=Path(__file__).resolve().parent
def read(n):return set((here/n).read_text().splitlines())
full=read('no-corner-1357.keys');prior=read('prior-attempted.keys');assert len(full)==1357 and len(prior)==325 and prior<=full
# Prefer compact contours but hash-tie-break among equal support sizes.
# The strict proof never assumes a measured complexity or the cohort exhausted.
def cost(k):
 s,d=k.split()
 c=sum(min(2*i+1,47-2*i)for i,n in enumerate(s)if n!='0')+sum(24-abs(2*i-22)for i,n in enumerate(d)if n!='0')
 return c,hashlib.sha256(k.encode()).hexdigest(),k
print(*sorted(full-prior,key=cost),sep='\n')
