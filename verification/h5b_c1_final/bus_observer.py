"""Read-only instruction-relative bus observer. Does not exempt or suppress any guard."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/System.cxx';s=p.read_text()
needle='    if(hole && !h5Allocated && !h5RtsDummy) {'
assert s.count(needle)==1
replacement='''    if(hole && !h5Allocated && !h5RtsDummy) {
      std::fprintf(stderr,"C1_BUS_CYCLE,%llu,%llu,%llu,%u,%04x,%04x,%02x,%u\\n",(unsigned long long)myCycles,rrBegin,(unsigned long long)myCycles-rrBegin,rrBank,rrPc,unsigned(addr),unsigned(result),unsigned(myCart.getBank(addr)));
'''
p.write_text(s.replace(needle,replacement))
