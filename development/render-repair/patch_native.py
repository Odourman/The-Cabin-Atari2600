"""Read-only Stella native frame/audio recorder. No emulated state writes."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/'src/emucore/tia/Audio.cxx'
s=p.read_text()
s=s.replace('#include "Audio.hxx"','#include <cstdio>\n#include <cstdlib>\n#include <cstdint>\n#include "Audio.hxx"',1)
needle='void Audio::phase1()'
assert s.count(needle)==1
s=s.replace(needle,'static uint64_t cabinSamples = 0;\nuint64_t cabinAudioSamples() { return cabinSamples; }\n'+needle,1)
needle='\n  addSample(sample0, sample1);\n#ifdef GUI_SUPPORT'
assert s.count(needle)==1
s=s.replace(needle,r'''\n  if (const char* path = std::getenv("CABIN_NATIVE_AUDIO"))
  {
    static FILE* out = std::fopen(path, "wb");
    if (out)
    {
      const Int16 pcm = myMixingTableSum[sample0 + sample1];
      if (std::fwrite(&pcm, sizeof(pcm), 1, out) == 1) ++cabinSamples;
    }
  }
  addSample(sample0, sample1);\n#ifdef GUI_SUPPORT''',1)
p.write_text(s)
p=root/'src/emucore/tia/TIA.cxx'
s=p.read_text().replace('#include "TIA.hxx"','#include <cstdint>\n#include <zlib.h>\nextern uint64_t cabinAudioSamples();\n#include "TIA.hxx"',1)
needle='    std::fflush(stderr);\n    if (std::getenv("THECABIN_REALTIME")'
assert s.count(needle)==1
s=s.replace(needle,r'''    std::fflush(stderr);
    if (const char* path = std::getenv("CABIN_NATIVE_FRAMES"))
    {
      static gzFile out = gzopen(path, "wb1");
      static bool header = false;
      if (out)
      {
        if (!header)
        {
          const uint32_t size = static_cast<uint32_t>(myFrontBuffer.size());
          gzwrite(out, &size, sizeof(size));
          header = true;
        }
        const uint64_t meta[3] = {static_cast<uint64_t>(cabinFrameIndex),
          static_cast<uint64_t>(mySystem->cycles()), cabinAudioSamples()};
        gzwrite(out, meta, sizeof(meta));
        gzwrite(out, myFrontBuffer.data(), static_cast<unsigned>(myFrontBuffer.size()));
        // Flush in bounded batches; host process terminated after capture.
        if (cabinFrameIndex % 30 == 0) gzflush(out, Z_SYNC_FLUSH);
      }
    }
    if (std::getenv("THECABIN_REALTIME")''',1)
p.write_text(s)
