"""Additional read-only frontbuffer snapshots; no input/state modification."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/tia/TIA.cxx'
s=p.read_text()
needle='    std::fflush(stderr);\n    if (std::getenv("THECABIN_REALTIME")'
assert s.count(needle)==1
s=s.replace(needle,r'''    std::fflush(stderr);
    if (const char* pixelPath = std::getenv("THECABIN_PIXEL_DUMP"); pixelPath && cabinFrameIndex % 5 == 0)
    {
      static std::FILE* pixels = std::fopen(pixelPath, "wb");
      static bool header = false;
      if (pixels)
      {
        if (!header)
        {
          const uInt32 size = static_cast<uInt32>(myFrontBuffer.size());
          std::fwrite(&size, sizeof(size), 1, pixels);
          header = true;
        }
        std::fwrite(&cabinFrameIndex, sizeof(cabinFrameIndex), 1, pixels);
        std::fwrite(myFrontBuffer.data(), 1, myFrontBuffer.size(), pixels);
        std::fflush(pixels);
      }
    }
    if (std::getenv("THECABIN_REALTIME")''',1)
p.write_text(s)
