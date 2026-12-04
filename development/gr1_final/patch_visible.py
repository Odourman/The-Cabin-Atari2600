"""Read-only capture of actual RAM at VBLANK release for split-phase gameplay."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/tia/TIA.cxx'
s=p.read_text()
needle='      myInput0.vblank(value);'
assert s.count(needle)==1
s=s.replace(needle,r'''      if (!(value & 2) && std::getenv("THECABIN_TIA_TRACE"))
      {
        const uInt8* mem = mySystem->m6532().getRAM();
        char hex[257]; const char* digits = "0123456789abcdef";
        for (unsigned i=0;i<128;++i) {
          hex[i*2]=digits[mem[i]>>4]; hex[i*2+1]=digits[mem[i]&15];
        }
        hex[256]=0;
        std::fprintf(stderr,"GR_VISIBLE,%s\n",hex);
      }
'''+needle,1)
p.write_text(s)
