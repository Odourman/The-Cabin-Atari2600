#!/usr/bin/env python3
"""Apply a telemetry-only patch to a TEMPORARY Stella 6.7.1 checkout.

The game sources and ROM are never patched. The insertion sits at the exact
point the official TIA code records the completed frame's scanline count.
The copied emulator is instrumentation, NOT independent verification.
"""
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit("Usage: mainv_instrument_stella.py /path/to/stella-src")
file = Path(sys.argv[1]) / "src/emucore/tia/TIA.cxx"
s = file.read_text()
include_needle = '#include "TIA.hxx"'
include_new = '#include <cstdio>\n#include <cstdlib>\n' + include_needle
if s.count(include_needle) != 1:
    raise SystemExit("Upstream version mismatch: TIA.hxx include not unique")

needle = '  myFrontBufferScanlines = scanlinesLastFrame();'
replacement = r'''  myFrontBufferScanlines = scanlinesLastFrame();
  // MAIN V telemetry ONLY, executed after Stella finishes each TIA frame.
  // Does not modify TIA registers, timing, cartridge memory or CPU state.
  // Buffering only affects wall-clock performance, not emulated color clocks.
  if (std::getenv("THECABIN_TIA_TRACE") != nullptr)
  {
    static unsigned long long cabinFrameIndex = 0;
    std::fprintf(stderr, "THECABIN_TIA_FRAME,%llu,%u\n",
                 ++cabinFrameIndex, static_cast<unsigned>(myFrontBufferScanlines));
  }'''
if s.count(needle) != 1:
    raise SystemExit("Upstream version mismatch: onFrameComplete assignment not unique")
file.write_text(s.replace(include_needle,include_new,1).replace(needle,replacement,1))
print("Patched temporary Stella source:",file)
print("Only a diagnostic include and print after myFrontBufferScanlines assignment")
