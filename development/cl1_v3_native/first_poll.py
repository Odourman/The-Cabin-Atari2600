from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/M6532.cxx';s=p.read_text()
a='      if (std::getenv("THECABIN_TIA_TRACE"))\n        std::fprintf(stderr, "HEALTH_TIMINT'
b='      static unsigned long long cabinLastSetCycle = ~0ULL;\n      if (std::getenv("THECABIN_TIA_TRACE") && (!std::getenv("CABIN_TIMER_FIRST_ONLY") || cabinLastSetCycle != mySetTimerCycle))\n        std::fprintf(stderr, "HEALTH_TIMINT'
assert s.count(a)==1;s=s.replace(a,b)
a='static_cast<unsigned>(myDivider),static_cast<unsigned>(result));'
assert s.count(a)==1;s=s.replace(a,a+'\n      cabinLastSetCycle = mySetTimerCycle;',1);p.write_text(s)
