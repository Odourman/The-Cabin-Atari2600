from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/'src/emucore/CartEnhanced.cxx';s=p.read_text()
a='#include "CartEnhanced.hxx"';assert s.count(a)==1
s=s.replace(a,a+r'''
#include <cstdio>
#include <cstdlib>
#include <cstdint>
static bool rrEnabled = false;
static uint64_t rrHash = 14695981039346656037ULL, rrFull=14695981039346656037ULL, rrCount=0, rrGhostCount=0, rrCPU=14695981039346656037ULL, rrIns=0;
unsigned rrPC=0,rrIR=0,rrX=0,rrY=0; bool rrGhost=false,rrCPURead=false;
static void rrMixInto(uint64_t& h,uint64_t x) { for(unsigned i=0;i<8;++i) { h ^= (x >> (8*i)) & 255; h *= 1099511628211ULL; } }
void rrInstruction(unsigned pc,unsigned op,unsigned a,unsigned x,unsigned y,unsigned sp,uint64_t cycle) { if(rrEnabled) { ++rrIns; for(uint64_t v : {uint64_t(pc),uint64_t(op),uint64_t(a),uint64_t(x),uint64_t(y),uint64_t(sp),cycle}) rrMixInto(rrCPU,v); } }
void rrSeal(unsigned long long frame) {
  if(rrEnabled) {
    std::fprintf(stderr,"RR_BUS,%llu,%llu,%016llx,%016llx,%llu,%llu,%016llx\n",frame,(unsigned long long)rrCount,(unsigned long long)rrHash,(unsigned long long)rrFull,(unsigned long long)rrGhostCount,(unsigned long long)rrIns,(unsigned long long)rrCPU);
    rrHash=rrFull=rrCPU=14695981039346656037ULL; rrCount=rrGhostCount=rrIns=0;
  }
}
static void rrMix(uint64_t x) {
  for(unsigned i=0;i<8;++i) { rrHash ^= (x >> (8*i)) & 255; rrHash *= 1099511628211ULL; }
}
''',1)
a='  std::copy_n(image.get(), std::min(mySize, size), myImage.get());';assert s.count(a)==1
s=s.replace(a,a+r'''
  if(const char* dump=std::getenv("RR_LOADED_ROM")) {
    if(size != 16384 || mySize != 16384) std::abort();
    rrEnabled=true; myDirectPeek=false;
    FILE* f=std::fopen(dump,"wb");
    if(!f || std::fwrite(myImage.get(),1,mySize,f)!=mySize || std::fclose(f)!=0) std::abort();
  }
''',1)
a='  return myImage[romAddressSegmentOffset(peekAddress) + (peekAddress & myBankMask)];';assert s.count(a)==1
s=s.replace(a,r'''
  const auto off=romAddressSegmentOffset(peekAddress) + (peekAddress & myBankMask);
  const uInt8 val=myImage[off];
  if(rrEnabled) {
    const bool hole=(off>=0x143c && off<0x153c)||(off>=0x2023 && off<0x2ba3);
    if(hole) {
      // Physical read is always an explicit violation of strict no-read gate.
      // Continue ONLY CPU-classified discarded dummy reads to test behavior.
      std::fprintf(stderr,"RR_HOLE_READ,%04x,%02x,%u,%04x,%02x,%u,%u,%llu\n",unsigned(off),unsigned(val),unsigned(rrCPURead&&rrGhost),rrPC,rrIR,rrX,rrY,(unsigned long long)mySystem->cycles());
      if(!rrCPURead || !rrGhost) { std::fprintf(stderr,"RR_FORBIDDEN_READ,%04x\n",unsigned(off)); std::abort(); }
      ++rrGhostCount;
    }
    ++rrCount; rrMix(off); rrMix(hole ? 0 : val); rrMix(mySystem->cycles());
    rrMixInto(rrFull,off); rrMixInto(rrFull,val); rrMixInto(rrFull,mySystem->cycles());
  }
  return val;''',1)
p.write_text(s)
p=root/'src/emucore/tia/TIA.cxx';s=p.read_text()
a='#include "TIA.hxx"';assert s.count(a)==1
s=s.replace(a,a+'\nextern void rrSeal(unsigned long long frame);',1)
a='    std::fflush(stderr);\n    if (const char* path = std::getenv("CABIN_NATIVE_FRAMES"))';assert s.count(a)==1
s=s.replace(a,'    rrSeal(cabinFrameIndex);\n'+a,1)
a='    return static_cast<unsigned>(v);';assert s.count(a)==1
s=s.replace(a,r'''    if(const char* receipt=std::getenv("RR_INPUT_RECEIPT")) {
      static FILE* f=std::fopen(receipt,"wb");
      if(!f || std::fputc(t,f)==EOF || std::fputc(v,f)==EOF) std::abort();
      std::fflush(f);
    }
'''+a,1)
p.write_text(s)

p=root/'src/emucore/M6502.cxx';s=p.read_text()
a='#include "M6502.hxx"';assert s.count(a)==1
s=s.replace(a,a+r'''
#include <cstdint>
#ifndef DEBUGGER_SUPPORT
#error RR1 needs distinct DISASM_NONE/DATA/CODE flags
#endif
extern unsigned rrPC,rrIR,rrX,rrY;
extern bool rrGhost,rrCPURead;
extern void rrInstruction(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned,uint64_t);
''',1)
a='  const uInt8 result = mySystem->peek(address, flags);';assert s.count(a)==1
s=s.replace(a,r'''  rrPC=PC;rrIR=IR;rrX=X;rrY=Y;rrGhost=(flags==DISASM_NONE);rrCPURead=true;
  const uInt8 result = mySystem->peek(address, flags);
  rrCPURead=false;''',1)
a='        IR = peek(PC++, DISASM_CODE);  // This address represents a code section';assert s.count(a)==1
s=s.replace(a,a+'\n        rrInstruction(unsigned(PC-1),IR,A,X,Y,SP,mySystem->cycles());',1)
p.write_text(s)
