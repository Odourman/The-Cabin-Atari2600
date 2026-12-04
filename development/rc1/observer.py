#!/usr/bin/env python3
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/tia/TIA.cxx';s=p.read_text()
a='unsigned cabinInput(unsigned tag, unsigned live)\n{'
assert s.count(a)==1
s=s.replace(a,a+'\n  if (tag == 70 && std::getenv("RC1_HELD_FIRE")) live = 0;')
a='bool TIA::poke(uInt16 address, uInt8 value)\n{\n  updateEmulation();'
assert s.count(a)==1
s=s.replace(a,a+r'''
  if (std::getenv("RC1_REGISTERS"))
    std::fprintf(stderr,"VERIFY_TIA_UPDATED,%u,%u,%llu,%u\n",unsigned(address & 63),unsigned(value),static_cast<unsigned long long>(mySystem->cycles()),unsigned(clocksThisLine()));
''')
p.write_text(s)
