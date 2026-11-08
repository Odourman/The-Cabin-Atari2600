#!/usr/bin/env python3
"""Add read-only monster positions to the disposable, already-instrumented Stella.
Only observes actual RAM after each TIA frame. Does not write cartridge/RAM.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: patch.py STELLA_DIRECTORY")
f=Path(sys.argv[1])/"src/emucore/tia/TIA.cxx"
s=f.read_text()
# Optional pacing is wall-clock only, after each completed TIA frame.
# It never changes RIOT RAM, ROM, scanlines or CPU cycle count.
s=s.replace('#include <cstdio>', '#include <chrono>\\n#include <thread>\\n#include <cstdio>',1)
old="static_cast<unsigned>(mem[0x6C]));\n  }"
addition=r'''static_cast<unsigned>(mem[0x6C]));
    // MAIN VI: enemy positions and girl collision mask, all read-only.
    std::fprintf(stderr,
        "THECABIN_MAINVI_MONSTER_FRAME,%llu,%u,%u,%u,%u,%u,%u,%u\n",
        frame,
        static_cast<unsigned>(mem[0x21]), static_cast<unsigned>(mem[0x22]),
        static_cast<unsigned>(mem[0x23]), static_cast<unsigned>(mem[0x24]),
        static_cast<unsigned>(mem[0x25]), static_cast<unsigned>(mem[0x26]),
        static_cast<unsigned>(mem[0x71]));
    if (std::getenv("THECABIN_PACE_MONSTER_TEST") != nullptr)
      std::this_thread::sleep_for(std::chrono::milliseconds(12));
  }'''
assert s.count(old)==1,(f,s.count(old))
f.write_text(s.replace(old,addition,1))
print("Added read-only monster XY + girl mask logger; no ROM or RAM modification")
