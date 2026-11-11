#!/usr/bin/env python3
"""READ-ONLY 6507 PC/cycle tracing plus controlled *boot* RNG for f650 diagnosis.

Apply AFTER the existing native input and population Stella patches in a
disposable Stella 6.7.1 source tree. Never edit TheCabin_NTSC_F6.bin.
Only PACHINKO_DIAG_BOOT_RAND changes the power-on RIOT Rand byte ($9F)
before the original reset vector executes; the actual game LFSR, live RAM,
ROM, timer, and CPU instructions are never changed afterward.

PACHINKO_TRACE_PC prints the actual CPU PC/bank/cycles and raw RIOT timer
state without calling M6532::peek() from the tracer (no timer side effects).
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
def once(s, old, new):
    n = s.count(old)
    if n != 1: raise RuntimeError(f"Stella 6.7.1 patch mismatch {n}: {old[:95]!r}")
    return s.replace(old, new, 1)

hdr = root/"src/emucore/M6532.hxx"
s = hdr.read_text()
s = once(s, '    const uInt8* getRAM() const { return myRAM.data(); }',
'''    const uInt8* getRAM() const { return myRAM.data(); }
    // Diagnostics: raw timer internals only, never updates state.
    uInt8 pachinkoTimerRaw() const { return myTimer; }
    uInt32 pachinkoDivider() const { return myDivider; }
    uInt32 pachinkoSubTimer() const { return mySubTimer; }
    uInt64 pachinkoLastCycle() const { return myLastCycle; }
    uInt64 pachinkoSetTimerCycle() const { return mySetTimerCycle; }
    uInt8 pachinkoInterruptFlag() const { return myInterruptFlag; }''')
hdr.write_text(s)

riot = root/"src/emucore/M6532.cxx"
s = riot.read_text()
s = once(s, '#include "M6532.hxx"', '#include <cstdio>\n#include <cstdlib>\n#include "M6532.hxx"')
s = once(s, '  myTimer = mySystem->randGenerator().next() & 0xff;',
r'''  // Optional boot-only seed to reproduce a preserved historical natural
  // run. In normal runs no change at all. Controlled seed is always declared
  // in logs and must be matched to the historical internal game RNG trace.
  if (const char* rawseed = std::getenv("PACHINKO_DIAG_BOOT_RAND"))
  {
    myRAM[0x1f] = static_cast<uInt8>(std::strtoul(rawseed,nullptr,10));
    std::fprintf(stderr, "PACHINKO_BOOT_SEED,%u\n",
                 static_cast<unsigned>(myRAM[0x1f]));
  }
  myTimer = mySystem->randGenerator().next() & 0xff;''')
riot.write_text(s)

cpu = root/"src/emucore/M6502.cxx"
s = cpu.read_text()
s = once(s, '#include "Settings.hxx"', '#include <cstdio>\n#include <cstdlib>\n#include "Settings.hxx"')
s = once(s, '        IR = peek(PC++, DISASM_CODE);  // This address represents a code section',
r'''        // Sample BEFORE opcode fetch: actual CPU PC and elapsed CPU cycles.
        // RIOT timer snapshot is raw, lazy-update internal state + last-cycle
        // watermark, not an emulated INTIM read (which can alter TIMINT).
        if (std::getenv("PACHINKO_TRACE_PC"))
        {
          const uInt32 ff = mySystem->tia().frameCount();
          if (ff >= 645 && ff <= 654)
          {
            const M6532& riot = mySystem->m6532();
            const uInt8* m = riot.getRAM();
            std::fprintf(stderr,
              "PACHINKO_PC,%u,%llu,%04X,%u,%u,%u,%u,%u,%u,%u,%u,%u,%llu,%llu,%u,%u,%u,%u,%u,%u,%u\n",
              static_cast<unsigned>(ff),
              static_cast<unsigned long long>(mySystem->cycles()),
              static_cast<unsigned>(PC),
              static_cast<unsigned>(mySystem->cart().getBank(PC)),
              static_cast<unsigned>(A),
              static_cast<unsigned>(X),
              static_cast<unsigned>(Y),
              static_cast<unsigned>(SP),
              static_cast<unsigned>(riot.pachinkoTimerRaw()),
              static_cast<unsigned>(riot.pachinkoDivider()),
              static_cast<unsigned>(riot.pachinkoSubTimer()),
              static_cast<unsigned>(riot.pachinkoInterruptFlag()),
              static_cast<unsigned long long>(riot.pachinkoLastCycle()),
              static_cast<unsigned long long>(riot.pachinkoSetTimerCycle()),
              static_cast<unsigned>(m[0x1f]), // Rand
              static_cast<unsigned>(m[0x6c]), // Captured
              static_cast<unsigned>(m[0x4d]), // CutCell1
              static_cast<unsigned>(m[0x45]), // TipRow1
              static_cast<unsigned>(m[0x47]), // VineDir1
              static_cast<unsigned>(m[0x4b]), // VineRun1
              static_cast<unsigned>(m[0x49])); // GrowTimer1
          }
        }
        IR = peek(PC++, DISASM_CODE);  // This address represents a code section''')
cpu.write_text(s)

control = root/"src/emucore/Control.cxx"
s = control.read_text()
s = once(s, '      if(frame<10) { direction=4; fire=false; }',
'''      // Counterfactual: suppress only the third escape-press FIRE window.
      // No CPU, timer, RNG, ROM, or game-RAM state is overridden here.
      if (std::getenv("PACHINKO_DIAG_SKIP_FIRE") &&
          frame >= 648 && frame <= 650) fire = false;
      if(frame<10) { direction=4; fire=false; }''')
control.write_text(s)

print("PACHINKO f650 tracer ready: boot-only seed, read-only PC/cycle/timer, optional real input counterfactual")
