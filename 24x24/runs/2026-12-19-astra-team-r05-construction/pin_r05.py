#!/usr/bin/env python3
"""Materialize immutable guarded mathematical inputs from completed sibling checks."""
import base64,gzip,hashlib,json,re,struct,random
from pathlib import Path
H=Path(__file__).resolve().parent
B=H.parent
N=B/"2026-12-19-astra-team-r02-no-corner"/"diag"
O=B/"2026-12-19-astra-team-r02-one-corner"/"REPORT.md"
S=B/"2026-12-19-astra-team-r02-single-edge"/"diagonal20-open.keys"
R03=B/"2026-12-19-astra-team-r03-construction"
R04=B/"2026-12-19-astra-team-r04-construction"
H1357="87ebc7df0adf1d40c72246a51b19849895bd8e6d64eeed9731bf5eb52d681f55"
H59="e56d8a0fd38d034801f2a9d6385df4b15fdbae49c9bd46d73a25a593bf53267a"
H204="e888de749abd89b7902f862cfc96406b228e3c3897a292673a96f05ec857e701"
HBDD="63d88a60a1c6b61106db4cb1d911d326dadef18059216d01ad888ca9880ded1e"
HROW="620faf83b58d2c713b14690f4cf3605287059aca9a655c39cea6a669e054c010"
HQUAD="34d3d80e80c07cd1c1ab796d489e9734efcac76275d3bc1144b477940d8e42ce"
SID=[45,47,83]
def sha(a):return hashlib.sha256(a).hexdigest()
def audit_sd(raw,num,canonical):
  L=raw.decode("ascii").splitlines()
  assert len(L)==len(set(L))==num
  for l in L:
    assert re.fullmatch(r"[012]{24} [012]{23}",l)
    s,d=l.split()
    assert sum(map(int,s))==sum(map(int,d))==37
    if canonical in ("none","one"):assert d>=d[::-1]
    if canonical=="none":assert s>=s[::-1]
def main():
  D=H/"inputs";D.mkdir(exist_ok=True)
  objects={}
  b=(N/"DIAGONAL-ALLOWED-1357.keys").read_bytes()
  assert sha(b)==H1357;audit_sd(b,1357,"none");objects["no-corner-1357.keys"]=(b,"even, no corners, all four edges exactly two; normalize S and D each")
  marker="## Verified one-corner whitelist v20261219T174811Z"
  f=O.read_text().split(marker,1)[1].split("```text\n",1)[1].split("```",1)[0].encode("ascii")
  assert sha(f)==H59;audit_sd(f,59,"one");objects["one-corner-59.keys"]=(f,"even, selected corner at (0,0), all four edges exactly two; normalize only D")
  l=S.read_bytes();assert sha(l)==H204;audit_sd(l,204,"literal")
  T=l.splitlines();v=b"\n".join(T[i] for i in SID)+b"\n";audit_sd(v,3,"literal")
  objects["singleton20-3.keys"]=(v,"even, literal left singleton (0,20), other three edges each have two")
  p=(R03/"inputs"/"verified-xysd-19.keys").read_bytes();assert sha(p)=="4cef407b90707f9e796bc92428c00cd86caabe09e50f3533a6ca857971aa5b57"
  r=[json.loads(line) for line in (R03/"final-exact"/"ledger.jsonl").read_text().splitlines()]
  assert len(r)==1 and r[0]["pb_agrees"] and r[0]["native_status"].startswith("EXHAUSTED ")
  for a,h in ((r[0]["source"],r[0]["source_sha256"]),(r[0]["pb_log"],r[0]["pb_log_sha256"]),(r[0]["native_log"],r[0]["native_log_sha256"])):
    assert sha((R03/a).read_bytes())==h
  t=" ".join(r[0]["canonical_profile"]).encode("ascii");assert t not in p.splitlines()
  objects["verified-xysd-20.keys"]=(p+t+b"\n","20 independently corroborated full fixed XYSD only")
  bdd=gzip.decompress((N/"FRAME-SURVIVAL-24BITS.nodes.gz").read_bytes());assert sha(bdd)==HBDD
  rows=gzip.decompress((N/"frame-bridge-rows.bin.gz").read_bytes());assert sha(rows)==HROW and len(rows)==8*55**3
  sample=[v[0] for v in struct.iter_unpack("<Q",rows)]
  assert sum(v.bit_count() for v in sample)==7233472
  objects["frame-bridge-rows.b64"]=(base64.b64encode(gzip.compress(rows,mtime=0))+b"\n","verified sibling bridge table, little-endian uint64, compressed and armoured as ASCII")
  objects["frame-bdd.nodes"]=(bdd,"necessary literal frame table, even all-two without corners, 24 bits")
  q=(N/"BOUNDARY-NOGOODS.json").read_bytes();assert sha(q)==HQUAD
  objects["frame-quads.json"]=(q,"literal four-point no-goods, only under even, all-two, no corners")
  data={}
  for fn,(b,scope) in objects.items():
    (D/fn).write_bytes(b);data[fn]={"sha256":sha(b),"scope":scope}
  data["source_204_sha256"]=H204;data["singleton20_row_ids"]=SID
  data["frame_rows_source_sha256"]=HROW;data["frame_rows_accepted"]=7233472
  data["r04_modular_audit_sha256"]=sha((R04/"nogoods.audit.json").read_bytes())
  data["r04_expected_canonical"]=133;data["r04_expected_clauses"]=510
  (D/"manifest.json").write_text(json.dumps(data,indent=2)+"\n")
  print(json.dumps(data,indent=2))
if __name__=="__main__":main()
