#!/usr/bin/env python3
"""Add *read-only* combat-action telemetry to disposable Stella 6.7.1."""
import sys
from pathlib import Path
p=Path(sys.argv[1])/"src/emucore/tia/TIA.cxx"
s=p.read_text()
needle='    if (std::getenv("THECABIN_PACE_MONSTER_TEST") != nullptr)'
assert s.count(needle)==1
logger=r'''    // 5-min recording: observe door state, rank cuts and rank roots only.
    // All addresses are offsets into the M6532 RIOT 128-byte RAM.
    std::fprintf(stderr,
        "THECABIN_ACTION_STATE,%llu,%u,%u,%u,%u,%u,%u\\n",
        frame,
        static_cast<unsigned>(mem[0x2B]), static_cast<unsigned>(mem[0x2C]),
        static_cast<unsigned>(mem[0x4C]), static_cast<unsigned>(mem[0x4D]),
        static_cast<unsigned>(mem[0x42]), static_cast<unsigned>(mem[0x43]));
'''
s=s.replace(needle,logger+needle,1)
assert s.count('std::chrono::milliseconds(12)')==1
s=s.replace('std::chrono::milliseconds(12)','std::chrono::milliseconds(14)')
p.write_text(s)
print("Read-only door/cut telemetry and 14-ms wall-clock pacing installed")
