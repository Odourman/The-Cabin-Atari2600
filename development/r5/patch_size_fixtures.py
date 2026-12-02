"""Test-only exact hardware P1 mask and explicitly labelled directed RAM fixture injection.
Natural gameplay never sets CABIN_FIXTURE_FILE. P1 telemetry does not alter TIA state."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/tia/TIA.cxx';s=p.read_text()
needle='#include "TIA.hxx"'
assert s.count(needle)==1
s=s.replace(needle,needle+r'''
static const bool cabinMaskEnabled = std::getenv("CABIN_P1_MASK") != nullptr;
static unsigned char cabinP1Mask[51200] = {};
''',1)
needle='  myBackBuffer[y * TIAConstants::H_PIXEL + x] = color;'
assert s.count(needle)==1
s=s.replace(needle,r'''  if (cabinMaskEnabled)
    cabinP1Mask[y * TIAConstants::H_PIXEL + x] =
      !myFrameManager->vblank() && myPlayer1.isOn() ? 1 : 0;
'''+needle,1)
needle='      myBackBuffer.begin() + y * TIAConstants::H_PIXEL);'
assert s.count(needle)==1
s=s.replace(needle,needle+r'''
  if (cabinMaskEnabled)
    std::copy_n(cabinP1Mask + (y-1)*TIAConstants::H_PIXEL,
      TIAConstants::H_PIXEL, cabinP1Mask + y*TIAConstants::H_PIXEL);
''',1)
needle='    if (std::getenv("THECABIN_REALTIME")'
assert s.count(needle)==1
s=s.replace(needle,r'''    if (cabinMaskEnabled)
    {
      static gzFile masks = gzopen(std::getenv("CABIN_P1_MASK"), "wb1");
      if (masks) {
        const uint64_t id = cabinFrameIndex;
        if (gzwrite(masks, &id, sizeof(id)) != sizeof(id) ||
            gzwrite(masks, cabinP1Mask, sizeof(cabinP1Mask)) != sizeof(cabinP1Mask))
          std::abort();
        const char* limit = std::getenv("CABIN_RECORD_LIMIT");
        if (limit && id >= std::strtoull(limit, nullptr, 10)) {
          if (gzclose(masks) != Z_OK) std::abort();
          masks = nullptr;
          std::fprintf(stderr, "CABIN_MASK_COMPLETE\n");
        }
      }
      std::fill_n(cabinP1Mask, sizeof(cabinP1Mask), 0);
    }
    if (const char* fixture = std::getenv("CABIN_FIXTURE_FILE"))
    {
      static FILE* input = std::fopen(fixture, "rb");
      if (!input) std::abort();
      if (cabinFrameIndex >= 10)
      {
        unsigned char record[117];
        const size_t count = std::fread(record, 1, sizeof(record), input);
        if (count != 0 && count != sizeof(record)) std::abort();
        if (count == sizeof(record)) {
          // Explicit fixture mode only. Reserved stack bytes F5-FF untouched.
          std::copy_n(record, sizeof(record), const_cast<uInt8*>(mem));
          std::fprintf(stderr,"CABIN_FIXTURE,%llu\n",cabinFrameIndex+1);
        }
      }
    }
'''+needle,1)
p.write_text(s)
