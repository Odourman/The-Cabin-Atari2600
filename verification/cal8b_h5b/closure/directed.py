"""Diagnostic controls only; no ROM changes."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/"src/emucore/tia/TIA.cxx"
s=p.read_text()
a='if(tag==74) live=qualMode("diag")?239:qualJoy;'
b='if(tag==74) live=qualMode("diag")?(std::getenv("H5_DIAG_JOY")?std::atoi(std::getenv("H5_DIAG_JOY")):239):qualJoy;'
assert s.count(a)==1
s=s.replace(a,b)
a='else if(tag==83) live=qualMode("diag")?255:'
b='else if(tag==83) live=qualMode("diag")?(std::getenv("H5_DIAG_SWITCH")?std::atoi(std::getenv("H5_DIAG_SWITCH")):255):'
assert s.count(a)==1
p.write_text(s.replace(a,b))
