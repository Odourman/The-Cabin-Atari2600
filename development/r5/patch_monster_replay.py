"""Test harness only: record/replay external controller and console input samples.
No ROM/RAM/timer/raster mutation. A fixed endpoint closes gzip and input files.
Actual TIA frame/audio capture remains source-built Stella 6.7.1.
"""
from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/'src/emucore/tia/TIA.cxx'
s=p.read_text()
needle='uInt8 TIA::peek(uInt16 address)'
assert s.count(needle)==1
s=s.replace(needle,r'''static bool cabinInputsDone = false;
static FILE* cabinInputFile = nullptr;
static bool cabinReplay = false;
unsigned cabinInput(unsigned tag, unsigned live)
{
  if (cabinInputsDone) return live;
  const char* record = std::getenv("CABIN_INPUT_RECORD");
  const char* replay = std::getenv("CABIN_INPUT_REPLAY");
  if (!record && !replay) return live;
  if (!cabinInputFile) {
    cabinReplay = replay != nullptr;
    cabinInputFile = std::fopen(cabinReplay ? replay : record, cabinReplay ? "rb" : "wb");
    if (!cabinInputFile) std::abort();
  }
  if (cabinReplay) {
    int t = std::fgetc(cabinInputFile), v = std::fgetc(cabinInputFile);
    if (t != static_cast<int>(tag) || v < 0) {
      std::fprintf(stderr, "CABIN_INPUT_MISMATCH,%u,%d,%d\\n", tag,t,v);
      std::abort();
    }
    return static_cast<unsigned>(v);
  }
  std::fputc(tag,cabinInputFile);
  std::fputc(live,cabinInputFile);
  return live;
}
void cabinStopInputs()
{
  if (cabinInputFile) {
    if (cabinReplay && std::fgetc(cabinInputFile) != EOF) {
      std::fprintf(stderr, "CABIN_INPUT_REPLAY_TRAILING_BYTES\\n");
      std::abort();
    }
    std::fclose(cabinInputFile);
    cabinInputFile = nullptr;
  }
  cabinInputsDone = true;
  std::fprintf(stderr, "CABIN_INPUT_COMPLETE\\n");
}
'''+needle,1)
# Use the original fire input latch, not a bypass of TIA input logic.
a='!myConsole.leftController().read(Controller::DigitalPin::Six)'
assert s.count(a)>=1
s=s.replace(a,'!cabinInput(70, myConsole.leftController().read(Controller::DigitalPin::Six))',1)
# Close a complete capture before terminating the host process.
a='        if (cabinFrameIndex % 30 == 0) gzflush(out, Z_SYNC_FLUSH);'
assert s.count(a)==1
s=s.replace(a,r'''        if (cabinFrameIndex % 30 == 0) gzflush(out, Z_SYNC_FLUSH);
        const char* limit = std::getenv("CABIN_RECORD_LIMIT");
        if (limit && cabinFrameIndex >= std::strtoull(limit, nullptr, 10)) {
          if (gzclose(out) != Z_OK) std::abort();
          out = nullptr;
          cabinStopInputs();
          std::fprintf(stderr, "CABIN_GZIP_COMPLETE\\n");
        }''',1)
# Functions are used by frame-completion callback; declare before any use.
s=s.replace('#include "TIA.hxx"','void cabinStopInputs();\n#include "TIA.hxx"',1)
p.write_text(s)
p=root/'src/emucore/M6532.cxx'
s=p.read_text()
a='uInt8 M6532::peek(uInt16 addr)'
assert s.count(a)==1
s=s.replace(a,'extern unsigned cabinInput(unsigned tag, unsigned live);\n'+a,1)
a='const uInt8 value = (myConsole.leftController().read() << 4) |\n                           myConsole.rightController().read();'
assert s.count(a)==1
s=s.replace(a,'const uInt8 value = static_cast<uInt8>(cabinInput(74, (myConsole.leftController().read() << 4) | myConsole.rightController().read()));',1)
a='(myConsole.switches().read() | myDDRB)'
assert s.count(a)==1
s=s.replace(a,'(cabinInput(83, myConsole.switches().read()) | myDDRB)',1)
p.write_text(s)
