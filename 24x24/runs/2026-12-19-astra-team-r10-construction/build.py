#!/usr/bin/env python3
"""Generate the compiler input from the exact published R09 code and the R10 driver."""
from pathlib import Path
import hashlib,re
H=Path(__file__).resolve().parent
R09=H.parent/'2026-12-19-astra-team-r09-construction'
P='1e013c0590d820df0d937629ca43dab6d4985987125c4b3470f64160da047a95'
s=(R09/'shell11_kernel.cpp').read_bytes()
assert hashlib.sha256(s).hexdigest()==P
text,n=re.subn(r'^int main\(int argc,char\*\*argv\)\{',r'int original_r09_driver(int argc,char**argv){',s.decode('utf-8'),flags=re.M)
assert n==1
(H/'.pair19.generated.cpp').write_text(text+'\n#include "pair19_driver.hpp"\n')
