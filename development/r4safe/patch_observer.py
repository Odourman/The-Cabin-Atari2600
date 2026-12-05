#!/usr/bin/env python3
"""Read-only short startup observer; only explicit RR_SEED changes emulator initialization.
No cartridge byte, input latch, cycle, or game RAM mutation. External input fixed.
System::peek/poke sees direct page access as well as dispatch path."""
from pathlib import Path
import sys
root=Path(sys.argv[1])/'src/emucore'
def modify(path,fn):
 p=root/path;p.write_text(fn(p.read_text()))
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
def random(s):
 return once(s,'    void initSeed(uInt32 seed)','    uInt32 rrValue() const { return myValue; }\n    void initSeed(uInt32 seed)')
modify('Random.hxx',random)
def system(s):
 s=once(s,'#include "System.hxx"','#include "System.hxx"\n#include "Serializer.hxx"\n#include <cstdio>\n#include <cstdlib>\n#include <string>\nbool rrTracing=false,rrActive=false; unsigned rrReset=0,rrWatch=0,rrPc=0,rrX=0,rrStack=255,rrDead=0; unsigned long long rrBegin=0;')
 s=once(s,'  mySystemInAutodetect = autodetect;','''  mySystemInAutodetect = autodetect;
  rrTracing=rrActive=std::getenv("RR_START_DIR") != nullptr;
  if(rrTracing) {
    ++rrReset;
    std::fprintf(stderr,"RR_RESET_BEFORE,%u,%u,%u\\n",rrReset,unsigned(autodetect),myRandom.rrValue());
    if(const char* seed=std::getenv("RR_SEED")) myRandom.initSeed(std::strtoul(seed,nullptr,10));
    std::fprintf(stderr,"RR_RESET_SEED,%u,%u\\n",rrReset,myRandom.rrValue());
  }''')
 s=once(s,'  myM6502.reset();  // Must always be reset last','''  myM6502.reset();  // Must always be reset last
  if(rrTracing) {
    const std::string prefix=std::string(std::getenv("RR_START_DIR"))+"/reset-"+std::to_string(rrReset);
    auto dump=[&](const std::string& tag, const auto& device) {
      Serializer ser(prefix+"-"+tag+".bin",Serializer::Mode::ReadWriteTrunc);
      if(!ser || !device.save(ser)) std::abort();
    };
    dump("cpu",myM6502); dump("riot",myM6532); dump("tia",myTIA); dump("cart",myCart); dump("random",myRandom);
    std::fprintf(stderr,"RR_RESET_AFTER,%u,%u,%u,%u,%llu\\n",rrReset,myRandom.rrValue(),unsigned(myCart.getBank(0xf000)),unsigned(myDataBusState),(unsigned long long)myCycles);
  }''')
 s=once(s,'uInt8 System::peek(uInt16 addr, Device::AccessFlags flags)\n{\n  const PageAccess& access = getPageAccess(addr);','''uInt8 System::peek(uInt16 addr, Device::AccessFlags flags)
{
  const unsigned rrBank=rrActive?myCart.getBank(addr):0;
  const unsigned rrOldBus=rrActive?myDataBusState:0;
  const PageAccess& access = getPageAccess(addr);''')
 s=once(s,'    myDataBusState = result;\n\n  return result;\n}', '''    myDataBusState = result;

  if(rrActive) {
    const unsigned phys=addr&0x1fff;
    const bool hole=(phys>=0x143c && phys<=0x153b && rrBank==1)||(phys>=0x1023 && phys<=0x1ba2 && rrBank==2);
    if(hole) {
      std::fprintf(stderr,"SAFE_HOLE,%llu,%04x,%02x,%u,%04x,%u,%u\\n",(unsigned long long)myCycles,unsigned(addr),unsigned(result),rrBank,rrPc,rrX,rrWatch);
      if(rrWatch!=1 || rrBank!=1 || (std::getenv("R4_CANDIDATE") ? (rrPc!=0xf07d&&rrPc!=0xf09e) : (rrPc!=0xf085&&rrPc!=0xf0ae)) || rrX<46 || rrX>105 ||
         addr!=0xf500+rrX-46 || myCycles!=rrBegin+4 || unsigned(myCart.getBank(addr))!=1) {
        std::fprintf(stderr,"SAFE_FORBIDDEN_READ\\n"); std::abort();
      }
    }
    const unsigned z=addr&0x1fff;
    if((z==0xa6||z==0xbb||z==0xab) && (rrDead&(z==0xa6?1:z==0xbb?2:4)) && flags!=Device::NONE) {
      std::fprintf(stderr,"SAFE_SCRATCH_READ_BEFORE_WRITE,%04x,%04x\\n",rrPc,unsigned(addr));std::abort();
    }
  }
  if(rrTracing||rrWatch) std::fprintf(stderr,"RR_R,%llu,%04x,%02x,%u,%u,%u,%02x,%02x\\n",(unsigned long long)myCycles,unsigned(addr),unsigned(result),rrBank,unsigned(myCart.getBank(addr)),unsigned(flags),rrOldBus,unsigned(myDataBusState));
  return result;
}''')
 s=once(s,'void System::poke(uInt16 addr, uInt8 value, Device::AccessFlags flags)\n{\n  const uInt16 page = (addr & ADDRESS_MASK) >> PAGE_SHIFT;','''void System::poke(uInt16 addr, uInt8 value, Device::AccessFlags flags)
{
  const unsigned rrBank=rrActive?myCart.getBank(addr):0;
  const unsigned rrOldBus=rrActive?myDataBusState:0;
  const uInt16 page = (addr & ADDRESS_MASK) >> PAGE_SHIFT;''')
 s=once(s,'    myDataBusState = value;\n}', '''    myDataBusState = value;
  if(rrActive) {
    const unsigned z=addr&0x1fff;
    if((z==0xa6||z==0xbb||z==0xab) && (rrDead&(z==0xa6?1:z==0xbb?2:4))) {
      std::fprintf(stderr,"SAFE_SCRATCH_OVERWRITE,%llu,%04x,%04x\\n",(unsigned long long)myCycles,rrPc,unsigned(addr));
      rrDead &= ~(z==0xa6?1:z==0xbb?2:4);
    }
  }
  if(rrTracing||rrWatch) std::fprintf(stderr,"RR_W,%llu,%04x,%02x,%u,%u,%u,%02x,%02x\\n",(unsigned long long)myCycles,unsigned(addr),unsigned(value),rrBank,unsigned(myCart.getBank(addr)),unsigned(flags),rrOldBus,unsigned(myDataBusState));
}''')
 return s
modify('System.cxx',system)
def cpu(s):
 s=once(s,'#include "M6502.hxx"','#include "M6502.hxx"\n#include <cstdio>\nextern bool rrTracing,rrActive; extern unsigned rrReset,rrWatch,rrPc,rrX,rrStack,rrDead; extern unsigned long long rrBegin;')
 s=once(s,'  // Load PC from the reset vector','''  if(rrTracing) std::fprintf(stderr,"RR_CPU_CONFIG,%u,%s,%u\\n",rrReset,cpurandom.c_str(),unsigned(devSettings));
  // Load PC from the reset vector''')
 s=once(s,'  myLastBreakCycle = ULLONG_MAX;','''  myLastBreakCycle = ULLONG_MAX;
  if(rrTracing) std::fprintf(stderr,"RR_CPU_RESET,%u,%04x,%02x,%02x,%02x,%02x,%02x\\n",rrReset,unsigned(PC),unsigned(A),unsigned(X),unsigned(Y),unsigned(PS()),unsigned(SP));''')
 s=once(s,'        IR = peek(PC++, DISASM_CODE);  // This address represents a code section','''        if(rrActive) {
          rrPc=PC;rrX=X;rrBegin=mySystem->cycles();
          const unsigned bank=mySystem->cart().getBank(PC);
          rrWatch=bank==1 && (std::getenv("R4_CANDIDATE") ? (PC==0xf07d||PC==0xf09e) : (PC==0xf085||PC==0xf0ae)) ? 1 :
                  bank==1 && (std::getenv("R4_CANDIDATE") ? (PC==0xf080||PC==0xf0a1) : (PC==0xf088||PC==0xf0b1)) ? 2 : 0;
          if(bank==1 && PC==0xf20c) {
            rrDead=7;std::fprintf(stderr,"SAFE_GROW_RETURN,%llu\\n",rrBegin);
          }
          if(rrWatch) std::fprintf(stderr,"SAFE_WATCH,%u,%llu,%04x,%u\\n",rrWatch,rrBegin,unsigned(PC),unsigned(X));
          rrStack=std::min(rrStack,unsigned(SP));
        }
        if(rrTracing||rrWatch) std::fprintf(stderr,"RR_S,%llu,%04x,%02x,%02x,%02x,%02x,%02x,%u\\n",(unsigned long long)mySystem->cycles(),unsigned(PC),unsigned(A),unsigned(X),unsigned(Y),unsigned(PS()),unsigned(SP),unsigned(mySystem->cart().getBank(PC)));
        IR = peek(PC++, DISASM_CODE);  // This address represents a code section
        if(rrTracing||rrWatch) std::fprintf(stderr,"RR_OP,%02x\\n",unsigned(IR));''')
 s=once(s,'            FatalEmulationError::raise("invalid instruction");\n        }','''            FatalEmulationError::raise("invalid instruction");
        }
        if(rrActive) rrStack=std::min(rrStack,unsigned(SP));
        if(rrTracing||rrWatch) std::fprintf(stderr,"RR_E,%llu,%04x,%02x,%02x,%02x,%02x,%02x,%u\\n",(unsigned long long)mySystem->cycles(),unsigned(PC),unsigned(A),unsigned(X),unsigned(Y),unsigned(PS()),unsigned(SP),unsigned(mySystem->cart().getBank(PC)));
        rrWatch=0;''')
 return s
modify('M6502.cxx',cpu)
def riot(s):
 s=once(s,'#include "M6532.hxx"','#include "M6532.hxx"\n#include <cstdio>\n#include <cstdlib>')
 s=once(s,'  myTimer = mySystem->randGenerator().next() & 0xff;','''  myTimer = mySystem->randGenerator().next() & 0xff;
  if(std::getenv("RR_START_DIR")) {
    std::fprintf(stderr,"RR_RIOT_RESET,%u,%u,",unsigned(myTimer),mySystem->randGenerator().rrValue());
    for(auto byte:myRAM) std::fprintf(stderr,"%02x",unsigned(byte));
    std::fprintf(stderr,"\\n");
  }''')
 return s
modify('M6532.cxx',riot)
def cart(s):
 return once(s,'  std::copy_n(image.get(), std::min(mySize, size), myImage.get());','''  std::copy_n(image.get(), std::min(mySize, size), myImage.get());
  if(const char* dump=std::getenv("RR_LOADED_ROM")) {
    if(size != 16384 || mySize != 16384) std::abort();
    FILE* f=std::fopen(dump,"wb");
    if(!f || std::fwrite(myImage.get(),1,mySize,f)!=mySize || std::fclose(f)!=0) std::abort();
  }''')
modify('CartEnhanced.cxx',cart)
def tia(s):
 s=once(s,'#include "TIA.hxx"','#include "TIA.hxx"\nextern bool rrTracing,rrActive; extern unsigned rrStack,rrDead;')
 s=once(s,'    return static_cast<unsigned>(v);',r'''    if(const char* receipt=std::getenv("RR_INPUT_RECEIPT")) {
      static FILE* f=std::fopen(receipt,"wb");
      if(!f || std::fputc(t,f)==EOF || std::fputc(v,f)==EOF) std::abort();
      std::fflush(f);
    }
    return static_cast<unsigned>(v);''')
 s=once(s,'    std::fflush(stderr);\n    if (const char* path = std::getenv("CABIN_NATIVE_FRAMES"))','''    if(rrActive) {
      std::fprintf(stderr,"SAFE_STACK,%llu,%u,%u\\n",(unsigned long long)cabinFrameIndex,rrStack,rrDead);rrStack=255;
    }
    if(rrTracing) {
      std::fprintf(stderr,"RR_BOUNDARY,%llu\\n",(unsigned long long)cabinFrameIndex);
      if(cabinFrameIndex>=4) rrTracing=false;
    }
    std::fflush(stderr);
    if (const char* path = std::getenv("CABIN_NATIVE_FRAMES"))''')
 return s
modify('tia/TIA.cxx',tia)
