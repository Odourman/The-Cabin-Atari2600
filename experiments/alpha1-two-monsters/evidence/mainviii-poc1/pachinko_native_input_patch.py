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

# Second-stage remediation: Stella's UI poll was only called at f=0 and f=50
# in the first true 50-frame trace. Thus, GUI/EventHandler input is too coarse.
# Model a physical digital joystick on the controller's read side instead:
# SWCHA -> Controller::read(DigitalPin) and INPT4 -> same DigitalPin::Six.
control = root / "src/emucore/Control.cxx"
s = control.read_text()
s = replace_one(s, '#include "Control.hxx"',
                '#include <cstdlib>\n#include <cstring>\n#include "TIA.hxx"\n#include "Control.hxx"')
s = replace_one(s,
'''bool Controller::read(DigitalPin pin)
{
  return getPin(pin);
}''',
r'''bool Controller::read(DigitalPin pin)
{
  // Deterministic test-only virtual left joystick in original Stella hardware
  // read path. No ROM/RAM writes and no dependence on UI polling frequency.
  const char* which = std::getenv("PACHINKO_CASE");
  if (which && myJack == Jack::Left)
  {
    const uInt32 frame = mySystem.tia().frameCount();
    const bool held = frame >= 10 && frame < 22;
    const bool right = held && (!std::strcmp(which, "R") ||
                                !std::strcmp(which, "RF") ||
                                !std::strcmp(which, "RESET"));
    const bool left = held && !std::strcmp(which, "L");
    const bool up = held && !std::strcmp(which, "U");
    const bool down = held && !std::strcmp(which, "D");
    const bool fire = held && (!std::strcmp(which, "F") ||
                               !std::strcmp(which, "RF"));
    switch (pin)
    {
      case DigitalPin::One: return !up;
      case DigitalPin::Two: return !down;
      case DigitalPin::Three: return !left;
      case DigitalPin::Four: return !right;
      case DigitalPin::Six: return !fire;
      default: break;
    }
  }
  return getPin(pin);
}''')
control.write_text(s)

# GAME RESET is a console switch rather than a joystick pin. The temporary
# virtual switch driver supplies the low SWCHB bit only when the ROM reads it.
# It never edits CPU RAM, cartridge data, timer counters, or official source.
riot = root / "src/emucore/M6532.cxx"
s = riot.read_text()
s = replace_one(s, '#include "M6532.hxx"',
                '#include <cstdlib>\n#include <cstring>\n#include "TIA.hxx"\n#include "M6532.hxx"')
s = replace_one(s,
'''      return (myOutB | ~myDDRB) & (myConsole.switches().read() | myDDRB);''',
r'''      const uInt8 swchb = (myOutB | ~myDDRB) &
                            (myConsole.switches().read() | myDDRB);
      const char* which = std::getenv("PACHINKO_CASE");
      const uInt32 frame = mySystem->tia().frameCount();
      if (which && !std::strcmp(which, "RESET") && frame >= 24 && frame < 26)
        return swchb & 0xFE;
      return swchb;''')
riot.write_text(s)
print("PATCHED virtual physical controller and console reset port")
