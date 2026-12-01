# The Cabin ALFA-1 COMBAT SANDBOX

**BUILD/PLAYABLE – isolated developer prototype, not independent PASS.** B51 only. No merge, promotion, official Step 3C or baseline replacement.

## Play and build

Open `build/TheCabin_ALPHA1_NTSC_F8.bin` in **Stella**, NTSC, cartridge **F8 (8K)**. Joystick 0/arrows move; fire/Left Control/Space attacks; F2/GAME RESET restarts. Hold fire for repeat attacks. Left/right take priority over up/down diagonally; neutral retains the last attack direction. Start direction right is a sandbox choice. Fire does not restart after death.

Dependencies: DASM **2.20.14.1**, Python 3, Pillow **12.3.0**. From this directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
PATH="$PWD/.venv/bin:$PATH" sh build.sh
.venv/bin/python evidence/test_combat.py
```

Set `DASM=/absolute/path/to/dasm` if it is not on PATH. Test-only py65 1.2.0 is a CPU emulator dependency, not cartridge/game code. No third-party game code was imported.

## Sandbox values and implementation

- Frozen code anchor: `85c6bad9bc3545c87a955f89a5cfeb85bda9d96c`; isolated feature branch `feature/alpha1-combat-sandbox-20261107`. Original sources remain unchanged.
- One one-hit purple test monster starts at (32,90); girl at (76,90). This immediate encounter is authorized test setup, not canonical spawning.
- Monster advances one pixel every four periods (0.25 pixels/period), chooses the larger-distance cardinal axis every 16 periods, horizontal on distance ties. Room limits x28–124/y46–134. Girl uses original 8.8 movement, clamps, idle/StepA/StepB and reflection.
- First fire edge attacks immediately in the simulation update; held level repeats every 16 periods. Swing lasts six periods. No movement lock.
- Provisional **8×8 yellow M0 block** denotes the axe's active area; this is a technical placeholder, not approved final axe artwork. Left/right x offsets -8/+8, y+4; up/down x+2, y-8/+12. Half-open 8×8 hit area intersects an 8×12 monster body. A miss has no effect. One hit removes the monster. Body contact (absolute dx<8, dy<12) has priority over attack and freezes model updates. This ordering and numeric geometry are sandbox choices.
- P0 is rendered every period. P1 monster and M0 attack alternate periods (about 30 Hz each); flicker is intentional and visible. The inactive object's latch is cleared in blanking. M0 shares COLUP0; NUSIZ0=$30 keeps P0 low copy/size bits zero; RESMP0=0. No P0 copy multiplier is selected.
- Logic/render preparation is in overscan, so fresh input and object placement can trail current P0 movement by one period. This latency is a known prototype limitation, not a canon change or a pixel-perfect moving-hitbox approval.

## Why F8 and bank safety

The initial 4 KB layout overflowed to CodeEnd=$10100 and triggered the assembler ERR limit. Logs of failed iterations are retained. B51 explicitly allows standard F8 upon real ROM capacity pressure. No extra RAM/Superchip is used.

Bank 0 holds player/game logic and tables; bank 1 the raster and sprite pages. Both 4096-byte banks have identical switch stubs at $FF80 (read $FFF9 then jump $F000) and $FF90 (read $FFF8 then jump $F800). Bank 1 reset vectors target $FFA0, which selects bank 0 and jumps to its Reset at $F000. Calls/returns stay in bank 0; raster is entered/left by common-address jumps, not unsafe cross-bank JSR. Build checks confirm equal stub bytes. Three P0 pages and two duplicated 256-byte object pages per object prevent spurious glyphs when Y wraps. RAM variables $80–$A1: 34 bytes plus stack; JSR depth in tested paths is one, two bytes. Stack and RAM are the same physical RIOT memory, not additional capacity.

## Developer evidence

Final ROM is 8192 bytes; SHA-256 is in SHA256SUMS. `build/` contains both bank binaries, list/sym and combined ROM. `evidence/normal-presentations.zip` preserves all 260 original PPM frames captured at SDL_RenderPresent across five normal-loop runs. Selected lossless PNGs and hit/death GIFs are provided for review.

The capture helper observes SDL_RenderReadPixels immediately before the real SDL_RenderPresent and injects normal SDL keyboard/virtual-joystick input. No ROM/RAM patches or debugger stepping are used in these five runs. SDL dummy/software output is used: these are normally rendered SDL presentations, not evidence of a human-operated desktop or physical hardware. Presentation numbers are capture-call ordinals, not asserted CPU frame IDs.

Observed normal-loop examples:

- Hit run: move left at presentation 12, release at 22; attack at 22 misses. A new attack at 85 removes the approaching monster; it remains absent in later P1 periods. F2 at 210 restores centered girl and test monster; release F2 at 218. PNGs 20/25/80/90/100/150/225 illustrate the sequence.
- Death run: no initial fire. Monster approaches, then its position stops after contact. Right/fire inputs at 180 do not move the frozen girl or kill the monster. F2 restores initial positions. The 150/180/190 and 225 PNGs document freeze/restart.
- Up/down/right runs: directional movement followed by a new attack at 22 shows the provisional attack area in each direction. Combined with hit run, all four directions have actual rendered samples.
- `test_combat.py` executes the assembled bank-0 code in py65 with explicit input levels: sustained fire starts at periods 0/16/32/48, four directional hits remove the monster, a miss preserves it, contact during attack kills/freeze, initialization resets combat, eight cardinal/diagonal direction cases pass. These are logical CPU tests, not TIA tests. Early SDL automation did not reliably retain held input; sustained-hold evidence is this explicit-level test, not an asserted normal SDL hold test.
- `cpu-tia-final.log`: 11185 actual Stella debugger trace records, two complete periods numbered 4/5 with scanlines 0–261: **262 lines / 19912 CPU cycles per period** in this sampled neutral state. The solver schedules register windows and prefetch slack; this does not establish every position/path's pixel deadline. Debugger traces are separate from normal presentations and are **not asserted same-frame correlated**.
- `frozen-integrity.json`: 27/27 source manifest hashes unchanged. No PoC1 changes. Baseline/gait code was retained, but comprehensive wall/diagonal/gait/edge-of-room and same-period moving collision regression remains unrun. PAL, hardware, long soak and independent verification are unrun. R3/O01 remain open.

## NOT IMPLEMENTED

Second monster, independent door timers, door closing/spawn logic, vines/growth/cutting/capture, MM:SS/HUD, final death animation, A/B difficulty, sound, final axe/monster artwork and official cartridge choice. PoC1 is not a dependency and no B52 repair is included.

## Delivery status and sources

This is a playable **developer sandbox with limited evidence**, not a fully verified game. Build success alone was not used to claim gameplay: normal Stella hit/miss, death/freeze and F2 examples are included. Known latency/flicker/placeholder graphics and incomplete regression are disclosed above. MAIN IV decides further review; no independent PASS is claimed.

B51 exact copied original and complete handoff plus 00–03 are under `authority/`. The decision matches 7115 bytes and SHA-256 `b054b8d958be5c8626d499f34eefaacdce3f2d55f9137789a74dcd5c072479fb`.

Drive originals:
- B51: https://drive.google.com/file/d/145oBr-nuj-72FGzp15uzak-9yVAzbfmk/view
- Master spec: https://drive.google.com/file/d/1ZIA4H784vfvYRlkN-x5nFxulKv--ANry/view
- Audit: https://drive.google.com/file/d/16_plohQ03Vaouj-5VTSN1YQH_--d4scb/view
- Open details: https://drive.google.com/file/d/1eHxXG40P94E433Aijd4ly1KIWKh4gq_N/view

No additional mandatory source is missing. Drive upload is unavailable; deliver through the isolated GitHub branch. No merge/promotion. STOP → MAIN IV.
