"""Test-only external controller schedule at actual sampled bus, not game state mutation.
Every read recorded by the existing input tape; frame ordinal is the prior completed TIA frame.
Cold prefix identical for all arms; diagnostic RAM fixture injection optional, separate lane."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/emucore/tia/TIA.cxx';s=p.read_text()
a='static bool cabinInputsDone = false;'
assert s.count(a)==1
s=s.replace(a,'static uint64_t pachFrame = 0;\n'+a)
a='        const uint64_t id = cabinFrameIndex;'
assert s.count(a)==1
# cabinFrameIndex callback may precede variable declaration; use extern global.
s=s.replace('static uint64_t pachFrame = 0;','uint64_t pachFrame = 0;')
s=s.replace('#include "TIA.hxx"','#include "TIA.hxx"\nextern uint64_t pachFrame;',1)
s=s.replace(a,a+'\n        pachFrame = id;')
a='  if (cabinInputsDone) return live;'
assert s.count(a)==1
s=s.replace(a,a+r'''
  if (const char* cadence = std::getenv("PACH_CADENCE"))
  {
    const unsigned period = std::strtoul(cadence, nullptr, 10);
    const bool fixture = std::getenv("CABIN_FIXTURE_FILE") != nullptr;
    const unsigned mode = std::getenv("PACH_EXPERT") ? 255 : 191;
    const uint64_t n = pachFrame;
    if (tag == 83) live = mode;
    if (tag == 74) {
      // Natural lane: fixed alternating axial navigation, same across cadence arms.
      // Directed lane: same fixed right aim as target fixture.
      const unsigned dirs[] = {7,13,11,14,7,11,13,14};
      live = ((fixture ? 7 : n < 60 ? 15 : dirs[((n-60)/40)%8]) << 4) | 15;
    }
    if (tag == 70) {
      // Controller DigitalPin::Six high means released. First 60 natural
      // frames unpressed; one fixture injected at frame 10, input starts then.
      const uint64_t start = fixture ? 10 : 60;
      live = n < start ? 1 : (period == 0 ? 0 : ((n-start)%period == 0 ? 0 : 1));
    }
  }
  if (const char* gate = std::getenv("PACH_GATE_J"))
  {
    if (tag == 83) live = 191;
    if (tag == 74) live = std::strtoul(gate,nullptr,10);
    if (tag == 70) live = std::getenv("PACH_GATE_PRESS") ? 0 : 1;
  }
  if (std::getenv("PACH_WITNESS_INPUT"))
  {
    if (tag == 83) live = 255;
    if (tag == 74) live = 223;
    if (tag == 70) live = (std::getenv("PACH_WITNESS_PRESS") && pachFrame == 10) ? 0 : 1;
  }
''',1)
p.write_text(s)
