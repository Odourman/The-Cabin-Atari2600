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
static uint64_t rrHash = 14695981039346656037ULL, rrCount=0;
void rrSeal(unsigned long long frame) {
  if(rrEnabled) {
    std::fprintf(stderr,"RR_BUS,%llu,%llu,%016llx\n",frame,(unsigned long long)rrCount,(unsigned long long)rrHash);
    rrHash=14695981039346656037ULL; rrCount=0;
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
    if((off>=0x143c && off<0x153c)||(off>=0x2023 && off<0x2ba3)) {
      std::fprintf(stderr,"RR_FORBIDDEN_READ,%04x\n",unsigned(off)); std::abort();
    }
    ++rrCount; rrMix(off); rrMix(val); rrMix(mySystem->cycles());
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
