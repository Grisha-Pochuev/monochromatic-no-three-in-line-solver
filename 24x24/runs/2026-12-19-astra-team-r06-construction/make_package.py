#!/usr/bin/env python3
"""Create deterministic commit-ready source/text ZIP; no executables or hidden files."""
from pathlib import Path
import argparse,hashlib,re,zipfile
HERE=Path(__file__).resolve().parent
EXT={".md",".cpp",".py",".json",".keys",".log",".txt",".jsonl",".smt2",".sh",".sha256"}
def main():
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument("zip",type=Path);z=q.parse_args()
    assert ("R06 complement-first verification complete" in (HERE/"events.log").read_text() or list(HERE.glob("*.37.txt"))),"finish R06 before packaging"
    root=Path("24x24")/"runs"/HERE.name
    files={}
    for f in HERE.rglob("*"):
        r=f.relative_to(HERE)
        if not f.is_file() or f.is_symlink() or f.suffix not in EXT or any(p.startswith(".") for p in r.parts):continue
        raw=f.read_bytes()
        s=raw.decode("utf-8")
        assert "\x00" not in s and "\r" not in s,r
        assert not re.search(r"/(?:workspace|home|tmp|mnt)/|[\w.%+-]+@[\w.-]+\.[A-Za-z]{2,}",s),r
        files[r.as_posix()]=raw
    files["SHA256SUMS"]=b"".join((hashlib.sha256(files[n]).hexdigest()+"  "+n+"\n").encode() for n in sorted(files))
    with zipfile.ZipFile(z.zip,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for n in sorted(files):
            i=zipfile.ZipInfo((root/n).as_posix(),date_time=(2026,12,19,0,0,0))
            i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(i,files[n])
    assert zipfile.ZipFile(z.zip).testzip() is None
    print(len(files),z.zip.stat().st_size,hashlib.sha256(z.zip.read_bytes()).hexdigest())
if __name__=="__main__":main()
