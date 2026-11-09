#!/usr/bin/env python3
"""Read-side, source-informed and open-loop population extension for Stella 6.7.1.

Apply AFTER ci/pachinko_native_input_patch.py to a disposable Stella clone.
Only Stella test build is patched. Never modify game ROM, gameplay code, or
RIOT RAM. DigitalPin read remains on the actual game's hardware input path.
"""
from pathlib import Path
import sys

root=Path(sys.argv[1])
def one(s, a, b):
    if s.count(a)!=1: raise RuntimeError(f"patch anchor count={s.count(a)} for {a[:95]!r}")
    return s.replace(a,b,1)

control=root/"src/emucore/Control.cxx"
s=control.read_text()
s=one(s,'#include "Control.hxx"', '#include "M6532.hxx"\n#include "Control.hxx"')
s=one(s,'    const bool held = frame >= 10 && frame < 22;',r'''    if (std::strncmp(which,"POP_",4)==0)
    {
      // Stable, separately seeded test-player policy. Actions change every
      // 12 native TIA frames, no GUI input, host time, or 6507 intervention.
      const char* rawseed = std::getenv("PACHINKO_SEED");
      const uInt32 seed = rawseed ? std::strtoul(rawseed,nullptr,10) : 1;
      const uInt32 phase = frame/12;
      uInt32 v = (seed ^ (phase*0x9e3779b9U) ^ 0xa5d391d1U);
      v ^= v >> 16; v *= 0x7feb352dU;
      v ^= v >> 15; v *= 0x846ca68bU;
      v ^= v >> 16;
      int direction = static_cast<int>(v%5);
      bool fire = false;
      if (std::strcmp(which,"POP_AGGRESSIVE")==0)
      {
        fire = frame>=10 && (frame%27)<8;
        direction = static_cast<int>((v>>8)%5);
      }
      else if (std::strcmp(which,"POP_AVOID")==0)
      {
        // SOURCE-INFORMED POLICY: consult live but unmodified game RAM
        // for monster locations (not available to a human player).
        // This is a diagnostic bot, never labeled human-style free play.
        const uInt8* mem = mySystem.m6532().getRAM();
        int best=9999, target=-1;
        for (int i=0;i<2;++i)
        {
          if (mem[0x25+i]==0) continue;
          const int dx=static_cast<int>(mem[0])-mem[0x21+i];
          const int dy=static_cast<int>(mem[2])-mem[0x23+i];
          const int dist=std::abs(dx)+std::abs(dy);
          if (dist<best){best=dist;target=i;}
        }
        if (target>=0)
        {
          const int dx=static_cast<int>(mem[0])-mem[0x21+target];
          const int dy=static_cast<int>(mem[2])-mem[0x23+target];
          // 0 R,1 L,2 U,3 D,4 neutral. Move AWAY from nearest monster.
          direction=(std::abs(dx)>=std::abs(dy))
                      ? (dx>=0?0:1) : (dy>=0?3:2);
        }
        else direction=static_cast<int>((v>>11)%5);
        fire=false;
      }
      else if (std::strcmp(which,"POP_RANDOM")==0)
      {
        direction=static_cast<int>(v%5);
        fire=frame>=10 && ((v>>12)%7)==0;
      }
      else return getPin(pin);
      if(frame<10) { direction=4; fire=false; }
      switch(pin)
      {
        case DigitalPin::One: return direction!=2;
        case DigitalPin::Two: return direction!=3;
        case DigitalPin::Three: return direction!=1;
        case DigitalPin::Four: return direction!=0;
        case DigitalPin::Six: return !fire;
        default: return getPin(pin);
      }
    }
    const bool held = frame >= 10 && frame < 22;''')
control.write_text(s)

event=root/"src/emucore/EventHandler.cxx"
s=event.read_text()
s=one(s,'      if (f >= 50)',r'''      const char* rawstop = std::getenv("PACHINKO_STOP_FRAME");
      const uInt32 stop = rawstop ? std::strtoul(rawstop,nullptr,10) : 50;
      if (f >= stop)''')
event.write_text(s)

tia=root/"src/emucore/tia/TIA.cxx"
s=tia.read_text()
s=one(s, '  ++myFramesSinceLastRender;',r'''  if (std::getenv("PACHINKO_STOP_FRAME"))
  {
    const uInt8* mem = mySystem->m6532().getRAM();
    std::fprintf(stderr,
      "PACHINKO_POP_FRAME,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",
      static_cast<unsigned>(myFrameManager->frameCount()),
      static_cast<unsigned>(mem[0x1F]),  // game Rand $9F
      static_cast<unsigned>(mem[0x2B]),  // DoorOpen0 $AB
      static_cast<unsigned>(mem[0x2C]),  // DoorOpen1 $AC
      static_cast<unsigned>(mem[0x21]),  // monster x0 $A1
      static_cast<unsigned>(mem[0x22]),  // monster x1 $A2
      static_cast<unsigned>(mem[0x23]),  // monster y0 $A3
      static_cast<unsigned>(mem[0x24]),  // monster y1 $A4
      static_cast<unsigned>(mem[0x44]),  // tip row0 $C4
      static_cast<unsigned>(mem[0x45]),  // tip row1 $C5
      static_cast<unsigned>(mem[0x6C]),  // captured $EC
      static_cast<unsigned>(mem[0x3C]),  // MinBin $BC
      static_cast<unsigned>(mem[0x3D]),  // SecBin $BD
      static_cast<unsigned>(mem[0x4C]),  // cutcell0 $CC
      static_cast<unsigned>(mem[0x4D]),  // cutcell1 $CD
      static_cast<unsigned>(mem[0x11])); // swing $91
  }
  ++myFramesSinceLastRender;''')
tia.write_text(s)
print("Population extension applied to disposable Stella 6.7.1 only")
