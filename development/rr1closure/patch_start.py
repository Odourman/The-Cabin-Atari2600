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
 s=once(s,'#include "System.hxx"','#include "System.hxx"\n#include "Serializer.hxx"\n#include <cstdio>\n#include <cstdlib>\n#include <string>\nbool rrTracing=false; unsigned rrReset=0;')
 s=once(s,'  mySystemInAutodetect = autodetect;','''  mySystemInAutodetect = autodetect;
  rrTracing=std::getenv("RR_START_DIR") != nullptr;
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
  const unsigned rrBank=rrTracing?myCart.getBank(addr):0;
  const unsigned rrOldBus=rrTracing?myDataBusState:0;
  const PageAccess& access = getPageAccess(addr);''')
 s=once(s,'    myDataBusState = result;\n\n  return result;\n}', '''    myDataBusState = result;

  if(rrTracing) std::fprintf(stderr,"RR_R,%llu,%04x,%02x,%u,%u,%u,%02x,%02x\\n",(unsigned long long)myCycles,unsigned(addr),unsigned(result),rrBank,unsigned(myCart.getBank(addr)),unsigned(flags),rrOldBus,unsigned(myDataBusState));
  return result;
}''')
 s=once(s,'void System::poke(uInt16 addr, uInt8 value, Device::AccessFlags flags)\n{\n  const uInt16 page = (addr & ADDRESS_MASK) >> PAGE_SHIFT;','''void System::poke(uInt16 addr, uInt8 value, Device::AccessFlags flags)
{
  const unsigned rrBank=rrTracing?myCart.getBank(addr):0;
  const unsigned rrOldBus=rrTracing?myDataBusState:0;
  const uInt16 page = (addr & ADDRESS_MASK) >> PAGE_SHIFT;''')
 s=once(s,'    myDataBusState = value;\n}', '''    myDataBusState = value;
  if(rrTracing) std::fprintf(stderr,"RR_W,%llu,%04x,%02x,%u,%u,%u,%02x,%02x\\n",(unsigned long long)myCycles,unsigned(addr),unsigned(value),rrBank,unsigned(myCart.getBank(addr)),unsigned(flags),rrOldBus,unsigned(myDataBusState));
}''')
 return s
modify('System.cxx',system)
def cpu(s):
 s=once(s,'#include "M6502.hxx"','#include "M6502.hxx"\n#include <cstdio>\nextern bool rrTracing; extern unsigned rrReset;')
 s=once(s,'  // Load PC from the reset vector','''  if(rrTracing) std::fprintf(stderr,"RR_CPU_CONFIG,%u,%s,%u\\n",rrReset,cpurandom.c_str(),unsigned(devSettings));
  // Load PC from the reset vector''')
 s=once(s,'  myLastBreakCycle = ULLONG_MAX;','''  myLastBreakCycle = ULLONG_MAX;
  if(rrTracing) std::fprintf(stderr,"RR_CPU_RESET,%u,%04x,%02x,%02x,%02x,%02x,%02x\\n",rrReset,unsigned(PC),unsigned(A),unsigned(X),unsigned(Y),unsigned(PS()),unsigned(SP));''')
 s=once(s,'        IR = peek(PC++, DISASM_CODE);  // This address represents a code section','''        if(rrTracing) std::fprintf(stderr,"RR_S,%llu,%04x,%02x,%02x,%02x,%02x,%02x,%u\\n",(unsigned long long)mySystem->cycles(),unsigned(PC),unsigned(A),unsigned(X),unsigned(Y),unsigned(PS()),unsigned(SP),unsigned(mySystem->cart().getBank(PC)));
        IR = peek(PC++, DISASM_CODE);  // This address represents a code section
        if(rrTracing) std::fprintf(stderr,"RR_OP,%02x\\n",unsigned(IR));''')
 s=once(s,'            FatalEmulationError::raise("invalid instruction");\n        }','''            FatalEmulationError::raise("invalid instruction");
        }
        if(rrTracing) std::fprintf(stderr,"RR_E,%llu,%04x,%02x,%02x,%02x,%02x,%02x,%u\\n",(unsigned long long)mySystem->cycles(),unsigned(PC),unsigned(A),unsigned(X),unsigned(Y),unsigned(PS()),unsigned(SP),unsigned(mySystem->cart().getBank(PC)));''')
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
 s=once(s,'#include "TIA.hxx"','#include "TIA.hxx"\nextern bool rrTracing;')
 s=once(s,'unsigned cabinInput(unsigned tag, unsigned live)\n{','''unsigned cabinInput(unsigned tag, unsigned live)
{
  if(std::getenv("RR_START_DIR")) {
    if(tag==74) live=255;
    if(tag==70) live=1;
    if(tag==83) live=191;
  }''')
 s=once(s,'    std::fflush(stderr);\n    if (const char* path = std::getenv("CABIN_NATIVE_FRAMES"))','''    if(rrTracing) {
      std::fprintf(stderr,"RR_BOUNDARY,%llu\\n",(unsigned long long)cabinFrameIndex);
      if(cabinFrameIndex>=4) rrTracing=false;
    }
    std::fflush(stderr);
    if (const char* path = std::getenv("CABIN_NATIVE_FRAMES"))''')
 return s
modify('tia/TIA.cxx',tia)
