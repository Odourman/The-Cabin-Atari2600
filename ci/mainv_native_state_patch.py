#!/usr/bin/env python3
"""Instrument a TEMPORARY official Stella 6.7.1 checkout for frame+RAM telemetry.

Read-only TIA scanline and M6532 getRAM() snapshots. Do not modify CPU cycles,
TIA registers, RIOT RAM, frame manager or cartridge state. The patch is NOT
part of The Cabin and has no independent verification authority.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: script.py STELLA_DIR")
file=Path(sys.argv[1])/"src/emucore/tia/TIA.cxx"
src=file.read_text()
def once(s,old,new):
    assert s.count(old)==1,("Upstream mismatch",old,s.count(old))
    return s.replace(old,new,1)
src=once(src,'#include "TIA.hxx"', '#include <cstdio>\n#include <cstdlib>\n#include "M6532.hxx"\n#include "TIA.hxx"')
old='  myFrontBufferScanlines = scanlinesLastFrame();'
new=r'''  myFrontBufferScanlines = scanlinesLastFrame();
  // MAIN V: read-only instrumentation after each completed TIA frame.
  if (std::getenv("THECABIN_TIA_TRACE") != nullptr)
  {
    static unsigned long long cabinFrameIndex = 0;
    const auto frame = ++cabinFrameIndex;
    const uInt8* mem = mySystem->m6532().getRAM();
    std::fprintf(stderr, "THECABIN_TIA_FRAME,%llu,%u\n",
                 frame, static_cast<unsigned>(myFrontBufferScanlines));
    // CPU-visible zero page $80..$FF maps to these M6532 RAM offsets.
    // Values: Dead ($8D), Tick ($8E), Swing ($91), PreviousFire ($92),
    // PlayerX/Y ($80/$82), HP0/1 ($A5/$A6), DoorTimer0/1 ($A9/$AA),
    // RenderPhase ($98), TipRow0/1 ($C4/$C5), Captured ($EC).
    std::fprintf(stderr,
        "THECABIN_FRAME_STATE,%llu,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",
        frame,
        static_cast<unsigned>(mem[0x0D]), static_cast<unsigned>(mem[0x0E]),
        static_cast<unsigned>(mem[0x11]), static_cast<unsigned>(mem[0x12]),
        static_cast<unsigned>(mem[0x00]), static_cast<unsigned>(mem[0x02]),
        static_cast<unsigned>(mem[0x25]), static_cast<unsigned>(mem[0x26]),
        static_cast<unsigned>(mem[0x29]), static_cast<unsigned>(mem[0x2A]),
        static_cast<unsigned>(mem[0x18]), static_cast<unsigned>(mem[0x44]),
        static_cast<unsigned>(mem[0x45]), static_cast<unsigned>(mem[0x6C]));
  }'''
src=once(src,old,new)
file.write_text(src)
print("Temporary Stella telemetry patch (no game-code changes):",file)
