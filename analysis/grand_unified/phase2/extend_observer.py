from pathlib import Path
import sys
root=Path(sys.argv[1]);p=root/'src/emucore/M6502.cxx';s=p.read_text();a='extern unsigned long long rrBegin;';assert s.count(a)==1;s=s.replace(a,a+'\nextern unsigned p2Y,p2A,p2P,p2SP;');a='rrPc=PC;rrX=X;rrBegin=mySystem->cycles();';assert s.count(a)==1;s=s.replace(a,a+'p2Y=Y;p2A=A;p2P=PS();p2SP=SP;');p.write_text(s)
p=root/'src/emucore/System.cxx';s=p.read_text();a='unsigned long long rrBegin=0;';assert s.count(a)==1;s=s.replace(a,a+'\nunsigned p2Y=0,p2A=0,p2P=0,p2SP=0;');a='    const bool hole=';i=s.index(a);s=s[:i]+'''    // Observe real System::peek including direct-mapped ROM pages.
    // No additional reads: log exactly the value returned by the original implementation.
    const bool p2Target=(phys>=0x1000 && ((rrBank==0 && ((phys>=0x10f3&&phys<0x10fe)||(phys>=0x1b96&&phys<0x1c00)||(phys>=0x1c96&&phys<0x1d00)||(phys>=0x1f1c&&phys<0x1f70))) ||
      (rrBank==1 && ((phys>=0x10c9&&phys<0x10d8)||(phys>=0x10e2&&phys<0x1109)||(phys>=0x14f4&&phys<0x153c)||(phys>=0x1f59&&phys<0x1f70))) ||
      (rrBank==2 && ((phys>=0x13d1&&phys<0x1400)||(phys>=0x1600&&phys<0x1800)||(phys>=0x1896&&phys<0x1900)||(phys>=0x1996&&phys<0x1ba3)||(phys>=0x1eef&&phys<0x1f70))) ||
      (rrBank==3 && ((phys>=0x106f&&phys<0x107e)||(phys>=0x13f5&&phys<0x13fc)||(phys>=0x1564&&phys<0x1574)||(phys>=0x15dc&&phys<0x15e4)||(phys==0x1733)||(phys>=0x1f4d&&phys<0x1f52)||(phys>=0x1f6e&&phys<0x1f70))))) || (phys>=0x1ff6&&phys<=0x1ff9);
    if(std::getenv("P2_BUS_ALL") || (std::getenv("P2_BUS") && p2Target))
      std::fprintf(stderr,"P2_BUS_R,%llu,%llu,%u,%04x,%04x,%02x,%u,%u,%u,%u,%u,%u,%u,%02x\\n",(unsigned long long)myCycles,rrBegin,rrBank,rrPc,unsigned(addr),unsigned(result),unsigned(myCart.getBank(addr)),unsigned(flags),rrX,p2Y,p2A,p2P,p2SP,rrOldBus);
'''+s[i:];a='  if(rrTracing||rrWatch) std::fprintf(stderr,"RR_W,';i=s.index(a);s=s[:i]+'''  if(rrActive && std::getenv("P2_BUS_ALL")) std::fprintf(stderr,"P2_BUS_W,%llu,%llu,%u,%04x,%04x,%02x,%u,%u,%u,%u,%u,%u,%u,%02x\\n",(unsigned long long)myCycles,rrBegin,rrBank,rrPc,unsigned(addr),unsigned(value),unsigned(myCart.getBank(addr)),unsigned(flags),rrX,p2Y,p2A,p2P,p2SP,rrOldBus);
'''+s[i:];p.write_text(s)
