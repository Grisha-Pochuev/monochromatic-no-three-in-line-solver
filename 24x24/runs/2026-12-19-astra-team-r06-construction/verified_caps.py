#!/usr/bin/env python3
"""Compact reusable overlap cuts supported by two independently completed checks."""
import json,re
from controls import H,R02,SEEDS,read,sha,orbit
def completed(path,kind):
  if not path.is_file():return []
  shells=[]
  for l in path.read_text().splitlines():
    pattern=(r"^d (\d+) .* status NO-WITNESS-WITH-EXACTLY-d-DELETIONS$" if kind=="native" else
             r"^d (\d+) .* status EXHAUSTED$")
    m=re.match(pattern,l)
    if m:assert int(m.group(1))==len(shells);shells.append(int(m.group(1)))
  return shells
def export():
  items=[]
  for i,name in enumerate(SEEDS,1):
    N=H/f"window-{i}-native.log";R=H/f"window-{i}-reverse.log";P=H/f"window-{i}-pb.json"
    d=completed(N,"native")
    if not d:continue
    rr=completed(R,"reverse");pb=json.loads(P.read_text())
    if pb["status"]=="UNSAT":
      assert pb["native_complete_radius"]==max(d) and pb["native_sha256"]==sha(N)
      cap=max(d);proof="PB"
    elif rr:
      cap=min(max(d),max(rr));proof="complement-first vertex cover"
    else:continue
    q=read(R02/name)
    even=[sorted(k) for k in orbit(q) if all((x+y)%2==0 for x,y in k)]
    assert len(even)==4
    cons={"seed":name,"input_sha256":sha(R02/name),"independently_exhausted_through":cap,
          "for_every_isometric_copy_of_this_base_in_a_valid_37":35-cap,
          "native_sha256":sha(N),"confirm_sha256":sha(P if proof=="PB" else R),
          "independent_method":proof,"even_colour_baseline_images":even}
    items.append(cons)
  return items
if __name__=="__main__":
 print(json.dumps({"scope":"only a valid 37 on 24×24 and these fixed baselines or their isometries",
    "items":export()},indent=2))
