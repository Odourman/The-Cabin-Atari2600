#!/usr/bin/env python3
"""MAIN VI corrected free-axe test on TEMPORARY Stella 6.7.1.

First applies existing read-only TIA/RIOT telemetry, then deliberately
writes ONLY selected RIOT RAM bytes at four completed-frame boundaries.
No changes to ROM bytes, TIA rules, CPU cycles or game source. This is
a controlled stress test, NOT natural gameplay or independent verification.
"""
from pathlib import Path
import sys,runpy
if len(sys.argv)!=2:raise SystemExit("Usage: script.py /path/to/Stella")
root=Path(sys.argv[1])
runpy.run_path(str(Path(__file__).with_name('mainv_native_state_patch.py')),run_name='__main__')
f=root/'src/emucore/tia/TIA.cxx'
s=f.read_text()
old="    const uInt8* mem = mySystem->m6532().getRAM();"
insert=r'''
    // Deliberately forced RIOT state in an instrumented TEST emulator only.
    // The exact cartridge binary stays byte-identical to the pinned candidate.
    if (std::getenv("THECABIN_FORCE_TEST") != nullptr &&
        (frame == 200 || frame == 700 || frame == 1100 || frame == 1500))
    {
      uInt8* w = const_cast<uInt8*>(mem);
      const bool captureTest = (frame == 200 || frame == 700);
      // All following indexes are CPU addresses $80..$FF minus $80.
      w[0x00] = 76;                         // PlayerX
      w[0x02] = captureTest ? 46 : 90;      // PlayerY
      w[0x0D] = 0;                          // Dead
      w[0x09] = 15;                         // neutral Direction at event setup
      w[0x0F] = 2;                          // AttackDir: UP for axe cut
      w[0x10] = 0; w[0x11] = 0;             // Cooldown/Swing
      w[0x12] = 0; w[0x13] = 0;             // PreviousFire/SwingHit
      w[0x21] = 28; w[0x23] = 90;           // distant, living monster 0
      w[0x25] = 2; w[0x26] = 0;             // HP 0/1
      w[0x29] = 200; w[0x2A] = 200;         // no door reentry
      w[0x2B] = 1; w[0x2C] = 0;             // first door open
      w[0x2D] = 32; w[0x2E] = 0;            // slow living monster
      w[0x2F] = 0; w[0x30] = 0;             // speed accumulator
      w[0x31] = 0; w[0x32] = 0;             // no stun
      w[0x42] = 8; w[0x43] = 8;             // both tip columns x80..83
      w[0x44] = captureTest ? 0 : 4;        // top tip row
      w[0x45] = 255;                       // bottom initially empty
      w[0x46] = 2; w[0x47] = 3;             // vine directions
      w[0x48] = 210; w[0x49] = 5;           // bottom vine due imminently
      w[0x4A] = 0; w[0x4B] = 0;             // straight-run counters
      w[0x4C] = 255; w[0x4D] = 255;         // no cut pending
      for (unsigned i = 0; i < 30; ++i) w[0x4E + i] = 0;
      for (unsigned r = 0; r <= (captureTest ? 0u : 4u); ++r)
        w[0x4E + 3*r + 1] = 0x10;              // connected vine at column 8
      w[0x6C] = 0; w[0x6D] = 0; w[0x6E] = 0; // captured/escapes/grace
      w[0x71] = 0;                         // GirlBlock not yet set
      std::fprintf(stderr, "THECABIN_FORCED_STATE,%llu,%s\n",frame,
                   captureTest ? "top_capture_with_monster" : "axe_cut_with_monster");
    }
    std::fprintf(stderr,
        "THECABIN_FORCED_MONITOR,%llu,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",
        frame, static_cast<unsigned>(mem[0x6C]),
        static_cast<unsigned>(mem[0x6D]),
        static_cast<unsigned>(mem[0x71]),
        static_cast<unsigned>(mem[0x00]),
        static_cast<unsigned>(mem[0x44]),
        static_cast<unsigned>(mem[0x45]),
        static_cast<unsigned>(mem[0x4C]),
        static_cast<unsigned>(mem[0x11]),
        static_cast<unsigned>(mem[0x0D]),
        static_cast<unsigned>(mem[0x25]));
     // MAIN VI added read-only post-frame state logging for the corrected free-axe test.
     std::fprintf(stderr,
         "THECABIN_MAINVI_AXE_MONITOR,%llu,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\\n",
         frame,
         static_cast<unsigned>(mem[0x6C]),
         static_cast<unsigned>(mem[0x71]),
         static_cast<unsigned>(mem[0x00]),
         static_cast<unsigned>(mem[0x02]),
         static_cast<unsigned>(mem[0x0F]),
         static_cast<unsigned>(mem[0x1D]),
         static_cast<unsigned>(mem[0x1E]),
         static_cast<unsigned>(mem[0x11]),
         static_cast<unsigned>(mem[0x13]),
         static_cast<unsigned>(mem[0x4C]),
         static_cast<unsigned>(mem[0x44]),
         static_cast<unsigned>(mem[0x42]),
         static_cast<unsigned>(mem[0x5B]),
         static_cast<unsigned>(mem[0x4D]),
         static_cast<unsigned>(mem[0x25]),
         static_cast<unsigned>(mem[0x12]),
         static_cast<unsigned>(mem[0x0D]),
         static_cast<unsigned>(mem[0x09]),
         static_cast<unsigned>(mem[0x10]));

'''
if s.count(old)!=1:raise SystemExit('Mismatch: telemetry RAM access was not found exactly once')
s=s.replace(old,old+insert,1)
f.write_text(s)
print("Added four scripted RIOT state injections to disposable Stella checkout:",f)
