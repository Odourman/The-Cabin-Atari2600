#!/usr/bin/env python3
"""Synthetic CPU entry only, uses the exact unmodified G6/RR1 ROM instructions.
All 150 table indices including sentinel 0, both call sites. Execute LDA and
its next CMP via actual M6502 instruction decoder. No game reachability claim."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/M6502.cxx';s=p.read_text()
a='        if(rrTracing) std::fprintf(stderr,"RR_S,'
i=s.index(a);assert s.count(a)==1
s=s[:i]+r'''        if(std::getenv("RR_PROBE") && !mySystem->autodetectMode()) {
          static unsigned probeCase=0, probePhase=0;
          if(probePhase==0) {
            if(probeCase==300) {
              std::fprintf(stderr,"RR_PROBE_DONE,300\n"); std::fflush(stderr); std::exit(0);
            }
            rrTracing=true;
            mySystem->cart().bank(1);
            PC=probeCase<150 ? 0xf085 : 0xf0ae;
            X=probeCase%150; A=0xa5; Y=0x5a; SP=0xfd; PS(0x65);
            std::fprintf(stderr,"RR_CASE,%u,%04x,%u\n",probeCase,unsigned(PC),unsigned(X));
            probePhase=1;
          } else {
            // The very next instruction (CMP RectLo) must see the
            // corrected LDA value and bus, not the discarded dummy.
            probePhase=0; ++probeCase;
          }
        }
'''+s[i:]
s=s.replace('#include <cstdio>','#include <cstdio>\n#include <cstdlib>',1)
p.write_text(s)
