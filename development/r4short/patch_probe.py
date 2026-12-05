from pathlib import Path
import sys
root=Path(sys.argv[1])/'src/emucore'
p=root/'M6502.cxx';s=p.read_text()
a='        if(rrActive) {\n          rrPc=PC;rrX=X;rrBegin=mySystem->cycles();'
assert s.count(a)==1
s=s.replace(a,r'''        if(std::getenv("R4_PROBE") && !mySystem->autodetectMode()) {
          static unsigned probeCase=0, probePhase=0;
          if(probePhase==0) {
            if(probeCase==300) {
              std::fprintf(stderr,"RR_PROBE_DONE,300\n"); std::fflush(stderr); std::exit(0);
            }
            rrTracing=true;
            mySystem->cart().bank(1);
            PC=std::getenv("R4_CANDIDATE")?(probeCase<150 ? 0xf07d : 0xf09e):(probeCase<150 ? 0xf085 : 0xf0ae);
            X=probeCase%150; A=0xa5; Y=0x5a; SP=0xfd; PS(0x65);
            std::fprintf(stderr,"RR_CASE,%u,%04x,%u\n",probeCase,unsigned(PC),unsigned(X));
            probePhase=1;
          } else {
            probePhase=0; ++probeCase;
          }
        }
'''+a)
s=s.replace('#include <cstdio>','#include <cstdio>\n#include <cstdlib>',1);p.write_text(s)
p=root/'tia/TIA.cxx';s=p.read_text();a='unsigned cabinInput(unsigned tag, unsigned live)\n{';assert s.count(a)==1
s=s.replace(a,a+r'''
  if(std::getenv("R4_FIXTURE_INPUT")) {
    if(tag==74) live=std::strtoul(std::getenv("R4_JOY"),nullptr,10);
    if(tag==83) live=std::strtoul(std::getenv("R4_SWITCH"),nullptr,10);
    if(tag==70) live=1;
  }
''')
p.write_text(s)
