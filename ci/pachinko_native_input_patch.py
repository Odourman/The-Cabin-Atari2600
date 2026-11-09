#!/usr/bin/env python3
"""Instrument a disposable, pinned Stella 6.7.1 checkout for native Atari input.

Only Stella's temporary test build is changed. The game's .bin and .asm are not.
Frame-based events use the built-in EventHandler -> Joystick -> RIOT/TIA path,
not XTEST, keyboard focus, host sleep timing, or RAM/ROM injection.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
eh = root / "src/emucore/EventHandler.cxx"
tia = root / "src/emucore/tia/TIA.cxx"

def replace_one(src, old, new):
    count = src.count(old)
    if count != 1:
        raise RuntimeError(f"Stella 6.7.1 patch anchor count={count}: {old[:80]}")
    return src.replace(old, new, 1)

s = eh.read_text()
s = replace_one(s, '#include "EventHandler.hxx"',
                '#include <cstdio>\n#include <cstdlib>\n#include "TIA.hxx"\n#include "EventHandler.hxx"')
s = replace_one(s, '  // Update controllers and console switches, and in general all other things',
r'''  // PACHINKO: deterministic test-source events in a disposable Stella build.
  // Applied once per completed TIA frame before the normal RIOT update.
  // Never write game memory, patch a game ROM, or use OS keyboard focus.
  if (myState == EventHandlerState::EMULATION && std::getenv("PACHINKO_CASE"))
  {
    static uInt32 lastFrame = 0xffffffff;
    const uInt32 f = myOSystem.console().tia().frameCount();
    if (f != lastFrame)
    {
      lastFrame = f;
      const string scenario = std::getenv("PACHINKO_CASE");
      const bool hold = f >= 10 && f < 22;
      const bool right = hold && (scenario == "R" || scenario == "RF" || scenario == "RESET");
      const bool left = hold && scenario == "L";
      const bool up = hold && scenario == "U";
      const bool down = hold && scenario == "D";
      const bool fire = hold && (scenario == "F" || scenario == "RF");
      const bool reset = scenario == "RESET" && f >= 24 && f < 26;
      handleEvent(Event::LeftJoystickRight, right ? 1 : 0);
      handleEvent(Event::LeftJoystickLeft, left ? 1 : 0);
      handleEvent(Event::LeftJoystickUp, up ? 1 : 0);
      handleEvent(Event::LeftJoystickDown, down ? 1 : 0);
      handleEvent(Event::LeftJoystickFire, fire ? 1 : 0);
      handleEvent(Event::ConsoleReset, reset ? 1 : 0);
      std::fprintf(stderr,
          "PACHINKO_TX,%u,%s,%u,%u,%u,%u,%u,%u\n",
          f, scenario.c_str(),
          static_cast<unsigned>(right), static_cast<unsigned>(left),
          static_cast<unsigned>(up), static_cast<unsigned>(down),
          static_cast<unsigned>(fire), static_cast<unsigned>(reset));
      if (f >= 50)
      {
        std::fflush(stderr);
        std::exit(0);
      }
    }
  }

  // Update controllers and console switches, and in general all other things''')
eh.write_text(s)

s = tia.read_text()
s = replace_one(s, '#include "TIA.hxx"',
                '#include <cstdio>\n#include "M6532.hxx"\n#include "TIA.hxx"')
s = replace_one(s, '  myFrontBufferScanlines = scanlinesLastFrame();',
r'''  myFrontBufferScanlines = scanlinesLastFrame();
  if (std::getenv("PACHINKO_CASE"))
  {
    const uInt8* mem = mySystem->m6532().getRAM();
    const uInt8 riotSwcha = mySystem->m6532().peek(0x0280);
    const bool firePinHigh = myConsole.leftController().read(Controller::DigitalPin::Six);
    std::fprintf(stderr,
        "PACHINKO_FRAME,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",
        static_cast<unsigned>(myFrameManager->frameCount()),
        static_cast<unsigned>(myFrontBufferScanlines),
        static_cast<unsigned>(riotSwcha),
        static_cast<unsigned>(firePinHigh),
        static_cast<unsigned>(mem[0x00]),  // PlayerX $80
        static_cast<unsigned>(mem[0x02]),  // PlayerY $82
        static_cast<unsigned>(mem[0x0D]),  // Dead $8D
        static_cast<unsigned>(mem[0x11]),  // Swing $91
        static_cast<unsigned>(mem[0x12]),  // PreviousFire $92
        static_cast<unsigned>(mem[0x25]),  // HP0 $A5
        static_cast<unsigned>(mem[0x26]),  // HP1 $A6
        static_cast<unsigned>(mem[0x29]),  // DoorTimer0 $A9
        static_cast<unsigned>(mem[0x2A]),  // DoorTimer1 $AA
        static_cast<unsigned>(mem[0x0E])); // Tick $8E
  }''')
tia.write_text(s)
print(f"PATCHED {eh} and {tia}; no game-source modifications")
