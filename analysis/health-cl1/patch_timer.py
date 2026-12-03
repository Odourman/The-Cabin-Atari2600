from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/M6532.cxx'
s=p.read_text()
a='uInt8 M6532::peek(uInt16 addr)'
assert s.count(a)==1
s=s.replace(a,'#include <cstdio>\n#include <cstdlib>\n'+a,1)
a='      const uInt8 result = myInterruptFlag;'
assert s.count(a)==1
s=s.replace(a,a+r'''
      if (std::getenv("THECABIN_TIA_TRACE"))
        std::fprintf(stderr, "HEALTH_TIMINT,%llu,%llu,%u,%u\n",
          static_cast<unsigned long long>(mySystem->cycles()),
          static_cast<unsigned long long>(mySystem->cycles()-mySetTimerCycle),
          static_cast<unsigned>(myDivider),static_cast<unsigned>(result));
''',1)
p.write_text(s)
