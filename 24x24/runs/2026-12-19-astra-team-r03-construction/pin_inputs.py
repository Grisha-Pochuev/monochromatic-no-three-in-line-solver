#!/usr/bin/env python3
"""Materialize only pinned necessary S/D tables from the coordinated integer checks."""
from pathlib import Path
import hashlib,json,re
HERE=Path(__file__).resolve().parent
R=HERE.parent
OUT=HERE/"inputs"
BASE_NO="d5ee65e76eac9bd9565aa35ca9213909df0070b83528eb7404222373486a3682"
FINAL_NO="37ee13f8ba0ae5adbe34b5be75686a0cef923320dfcb3c481e6d16fe5d390d77"
ONE="cbae1e65510ef977ef672d5764ad204c49df2d6365999b687a8a81750b7e9115"
SINGLE_SOURCE="e888de749abd89b7902f862cfc96406b228e3c3897a292673a96f05ec857e701"
XYSD="877d2ecfa8ffa75d6ce7d62ae8336628ae6b35cbf698b876447c45edb084b124"
SINGLE_IDS=[24,34,44,45,47,53,83,120]

def sha(b):return hashlib.sha256(b).hexdigest()
def valid(lines):
    assert len(lines)==len(set(lines))
    for line in lines:
        assert re.fullmatch(r"[012]{24} [012]{23}",line)
        s,d=line.split()
        assert sum(map(int,s))==sum(map(int,d))==37
def main():
    OUT.mkdir(exist_ok=True)
    no=R/"2026-12-19-astra-team-r02-no-corner"/"diag"
    file=no/"DIAGONAL-ALLOWED-1378.keys"
    b=file.read_bytes()
    assert sha(b)==BASE_NO
    old=b.decode("ascii").splitlines();valid(old)
    assert len(old)==1378
    rep=(no/"coupled-replay.log").read_text()
    replayed=set(re.findall(r"^([012]{24} [012]{23}) CLOSED(?: |$)",rep,re.M))
    # Keep precisely the four proved rows in this snapshot even if another run appends to the journal.
    closed=set((
      "002212222222222221221200 00222222222222222222100",
      "010212222222222222222100 02012222222222222222200",
      "010122222222222222222100 01212222222222222212200",
      "002212222222222222222000 01122212222222222222200",
    ))
    assert len(closed)==4 and closed<=replayed and closed<=set(old)
    no_lines=sorted(set(old)-closed)
    final=("\n".join(no_lines)+"\n").encode("ascii")
    assert len(no_lines)==1374 and sha(final)==FINAL_NO
    assert all(w>=w[::-1] for l in no_lines for w in l.split())
    (OUT/"no-corner-1374.keys").write_bytes(final)
    one=R/"2026-12-19-astra-team-r02-one-corner"/"REPORT.md"
    rpt=one.read_text()
    text=rpt.split("## Verified one-corner whitelist v20261219-171449Z",1)[1].split("```text\n",1)[1].split("```",1)[0]
    b=text.encode("ascii");assert sha(b)==ONE
    L=text.splitlines();valid(L)
    assert len(L)==66 and all(d>=d[::-1] for s,d in map(str.split,L))
    (OUT/"one-corner-66.keys").write_bytes(b)
    src=R/"2026-12-19-astra-team-r02-single-edge"/"diagonal20-open.keys"
    b=src.read_bytes();assert sha(b)==SINGLE_SOURCE
    raw=b.decode("ascii").splitlines()
    assert len(raw)==204;valid(raw)
    L=[raw[i] for i in SINGLE_IDS];valid(L)
    final1=("\n".join(L)+"\n").encode("ascii")
    (OUT/"singleton-20-8.keys").write_bytes(final1)
    f=R/"2026-12-19-astra-team-r02-construction"/"VERIFIED-PROFILES.json"
    d=f.read_bytes();assert sha(d)==XYSD
    T=json.loads(d)["records"]
    assert len(T)==19 and all(x["status"]=="EXHAUSTED_AND_INDEPENDENT_PB_UNSAT" for x in T)
    narrow=[" ".join(x["canonical_profile"]) for x in T]
    assert len(set(narrow))==19
    assert all(re.fullmatch(r"[012]{24} [012]{24} [012]{24} [012]{23}",x) for x in narrow)
    data=("\n".join(narrow)+"\n").encode("ascii")
    (OUT/"verified-xysd-19.keys").write_bytes(data)
    manifest={
      "as_of":"2026-12-19T17:20:00Z",
      "board_coordinates":"even x+y; x,y=0,...,23; S = x+y 0,2,...,46; D = x-y -22,...,22",
      "no-corner":{"count":1374,"sha256":FINAL_NO,"source_1378_sha256":BASE_NO,"removed_exact":sorted(closed),
                   "scope":"all four edges exactly two; neither corner; both words separately lex maximum of forward/reverse"},
      "one-corner":{"count":66,"sha256":ONE,"source_header":"Verified one-corner whitelist v20261219-171449Z",
                    "scope":"all four edges exactly two; chosen corner normalized to (0,0); D lex maximum of forward/reverse"},
      "singleton20":{"count":8,"sha256":sha(final1),"source_204_sha256":SINGLE_SOURCE,"indices_in_source":SINGLE_IDS,
                      "scope":"left edge is exactly (0,20); all other edges exactly two; literal base orientation"},
      "verified-xysd":{"count":19,"sha256":sha(data),"source_ledger_sha256":XYSD,
                       "scope":"fully specified verified four-direction fibres; omit these exact tuples and their board isometries only"},
      "warning":"Whitelists are necessary conditions only. The geometry and all three branch predicates must still be checked."
    }
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps(manifest,indent=2))
if __name__=="__main__":main()

