"""Read-only Stella 6.7.1 telemetry, derived from historical Cabin trace patch.
No input injection, no emulated clock changes, no RAM/register writes. Log all 128 RIOT bytes.
"""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/tia/TIA.cxx'
s=p.read_text()
needle='#include "TIA.hxx"'
assert s.count(needle)==1
s=s.replace(needle,'#include <cstdio>\n#include <cstdlib>\n#include <chrono>\n#include <thread>\n#include "M6532.hxx"\n'+needle,1)
needle='  myFrontBufferScanlines = scanlinesLastFrame();'
assert s.count(needle)==1
s=s.replace(needle,needle+r'''
  if (std::getenv("THECABIN_TIA_TRACE") != nullptr)
  {
    static unsigned long long cabinFrameIndex = 0;
    const uInt8* mem = mySystem->m6532().getRAM();
    char hex[257];
    static const char digits[] = "0123456789abcdef";
    for (unsigned i = 0; i < 128; ++i)
    {
      hex[2*i] = digits[mem[i] >> 4];
      hex[2*i+1] = digits[mem[i] & 15];
    }
    hex[256] = 0;
    std::fprintf(stderr, "CABIN_FRAME,%llu,%u,%s\n",
        ++cabinFrameIndex, static_cast<unsigned>(myFrontBufferScanlines), hex);
    std::fflush(stderr);
    if (std::getenv("THECABIN_REALTIME") != nullptr)
    {
      using namespace std::chrono;
      static auto next = steady_clock::now();
      next += microseconds(16667);
      if (next < steady_clock::now() - milliseconds(100)) next = steady_clock::now();
      std::this_thread::sleep_until(next);
    }
  }
''',1)
for reg, tag, original in [
    ('VBLANK','BLANK','      myInput0.vblank(value);'),
    ('VSYNC','SYNC','      myFrameManager->setVsync(value & 0x02, mySystem->cycles());')]:
    needle='    case '+reg+':\n'+original
    assert s.count(needle)==1,(reg,s.count(needle))
    insert='    case '+reg+':\n      if (std::getenv("THECABIN_TIA_TRACE") != nullptr)\n        std::fprintf(stderr,"CABIN_'+tag+',%u,%llu,%u\\n",static_cast<unsigned>(value&2),static_cast<unsigned long long>(mySystem->cycles()),static_cast<unsigned>(clocksThisLine()));\n'+original
    s=s.replace(needle,insert,1)
p.write_text(s)
