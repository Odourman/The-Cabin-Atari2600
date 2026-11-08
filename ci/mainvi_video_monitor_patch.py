#!/usr/bin/env python3
"""Extend an already read-only-instrumented TEMPORARY Stella 6.7.1 checkout.
Emits current RIOT RAM once per completed TIA frame. No writes/injection.
The original actual F6 game ROM is left byte-for-byte unchanged.
"""
from pathlib import Path
from mainvi_video_state_fields import FIELDS
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: video_monitor_patch.py STELLA_DIR")
p=Path(sys.argv[1])/"src/emucore/tia/TIA.cxx"
s=p.read_text()
needle='    if (std::getenv("THECABIN_PACE_MONSTER_TEST") != nullptr)'
assert s.count(needle)==1,(p,"pace anchor missing",s.count(needle))
format_string="THECABIN_VIDEO_STATE,%llu"+",%u"*len(FIELDS)+r"\n"
expressions=",\n        ".join(f"static_cast<unsigned>(mem[0x{offset:02X}])" for _,offset in FIELDS)
insert='    std::fprintf(stderr,\n        "'+format_string+'",\n        frame,\n        '+expressions+');\n'
assert insert.count("static_cast<unsigned>")==len(FIELDS)
p.write_text(s.replace(needle,insert+needle,1))
print("Added MAIN VI read-only action monitor with",len(FIELDS),"RAM values per native frame")
