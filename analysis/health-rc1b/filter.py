from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/tia/TIA.cxx'
s=p.read_text()
a='#include "TIA.hxx"'
assert s.count(a)==1
s=s.replace(a,a+r'''
static unsigned long long healthTraceFrame=1;
static bool healthTraceSelected()
{
  if (!std::getenv("HEALTH_TRACE_FILTER")) return true;
  const auto f=healthTraceFrame;
  if ((f>=3786 && f<=3821) || (f>=3842 && f<=3871) ||
      (f>=3963 && f<=3997)) return true;
  static const unsigned reset[]={1891,4275,4643,5635,6195,7275,10319,11279,11831,12791,13467,14311};
  for (auto r:reset) if (f+2>=r && f<=r+1) return true;
  return false;
}
''',1)
a='if (std::getenv("RC1_REGISTERS"))'
assert s.count(a)==1
s=s.replace(a,'if (std::getenv("RC1_REGISTERS") && healthTraceSelected())',1)
a='    if (std::getenv("THECABIN_REALTIME")'
assert s.count(a)==1
s=s.replace(a,'    healthTraceFrame = cabinFrameIndex+1;\n'+a,1)
p.write_text(s)
