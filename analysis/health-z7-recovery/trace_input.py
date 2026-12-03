from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/'src/emucore/M6532.cxx'
s=p.read_text()
a='uInt8 M6532::peek(uInt16 addr)'
assert s.count(a)==1
s=s.replace(a,'#include <cstdio>\n#include <cstdlib>\n'+a,1)
a='const uInt8 value = (myConsole.leftController().read() << 4) |\n                           myConsole.rightController().read();'
assert s.count(a)==1
s=s.replace(a,a+r'''
      if (std::getenv("THECABIN_TIA_TRACE")) {
        static int prev = -1;
        if (prev != value) {
          std::fprintf(stderr, "HEALTH_SWCHA,%u\n", static_cast<unsigned>(value));
          prev = value;
        }
      }''',1)
a='(myConsole.switches().read() | myDDRB)'
assert s.count(a)==1
# Read and report the same value that the original expression consumes.
s=s.replace(a,r'''([&](){ const auto v = myConsole.switches().read(); if(std::getenv("THECABIN_TIA_TRACE")) { static int prev=-1; if(prev!=v) { std::fprintf(stderr,"HEALTH_SWCHB,%u\n",static_cast<unsigned>(v)); prev=v; }} return v | myDDRB; }())''',1)
p.write_text(s)
p=root/'src/emucore/tia/TIA.cxx'
s=p.read_text()
a='!myConsole.leftController().read(Controller::DigitalPin::Six)'
assert s.count(a)>=1
s=s.replace(a,r'''!([&](){ const auto v=myConsole.leftController().read(Controller::DigitalPin::Six); if(std::getenv("THECABIN_TIA_TRACE")) { static int prev=-1; if(prev!=v) { std::fprintf(stderr,"HEALTH_FIRE,%llu,%u\n",static_cast<unsigned long long>(mySystem->cycles()),static_cast<unsigned>(v)); prev=v; }} return v; }())''',1)
p.write_text(s)
