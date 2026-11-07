# The Cabin – experimental full-game build (16 KB F6)

> **Status 2026-11-07:** `build/TheCabin_NTSC_F6.bin` (16 KB, F6) adds an MM:SS clock (blinks after death),
> collapse animation, a real axe sprite, monster toughness 1–5 / speed / knockback / stun with slow escalation,
> left difficulty switch A/B for door times, and sound effects. **Vines:** kernel drawing, collision masks,
> cutting, capture and three-press escape are implemented, but **growth is effectively disabled**: one growth
> step (`TryGrow` clearance check) can overrun the vblank timer (a 276-line frame was observed), so it stays gated
> until it is made faster. Vine logic has no automated tests yet. Not run in Stella or on hardware.
> The text below describes the earlier doors-only stage.

# The Cabin ALFA-1 – doors sandbox

**Developer sandbox, user-requested 2026-11-07. Not B51 scope, not independently verified. No merge or promotion.**

Copy of `experiments/alpha1-combat-sandbox` (branch `feature/alpha1-combat-sandbox-20261107`, commit `f799420`), extended with two monsters and the door rules from master spec v1.1 §3, §6 and §7. Door graphics are the four PoC1 door-state images (`assets/doors/D00_CC…D03_OO`). Play `build/TheCabin_ALPHA1_DOORS_NTSC_F8.bin` (F8 8K, NTSC).

## Rules implemented (spec §6–7)

- Monster 0 (purple) belongs to the left door, monster 1 (red) to the right door. **Each door lets in at most one monster at a time.**
- Start: both doors closed, no monsters inside, each door gets an independent random closed-door wait.
- A door's timer runs only while its monster is gone. When it expires, the door opens and the monster breaks in immediately at the doorway (no warning).
- When a monster is killed, its door's next wait is short if the door is open, long if it is closed.
- Touching an open door closes it automatically (girl at the wall, overlapping door rows 87–104). If that door's timer is running, `CloseBonus` is added to the remaining time (spec option B). Closing while the monster lives leaves the timer inactive; its later kill then starts a long wait.
- Both door timers are independent; both doors may open in the same frame.
- Contact with any live monster kills the girl and freezes the game; only GAME RESET restarts, restoring closed doors and their PF bytes in the same frame.

## Sandbox values (not canon)

Door waits are counted in 16-frame units (≈0.27 s), from the spec's preliminary Normal table:

| Value | Units | Seconds |
|---|---|---|
| Open-door wait | 22 + 0..15 | ≈5.9–9.9 |
| Closed-door wait | 67 + 0..46 | ≈17.9–30.2 |
| Close bonus | +45 | ≈+12 |

Random numbers come from an 8-bit LFSR advanced every frame and on each draw. Monster speed, toughness (one hit), chase rule and axe geometry are unchanged ALFA-1 sandbox values. No difficulty switch, timer HUD, vines, sound or randomised monster stats.

## Rendering

- **Door rows 87–104:** PF1-left, PF1-right and PF2-right come from nine RAM bytes (`DoorPF`, `$B0–$B8`) prepared each overscan from `DoorTable0–8` (four door states). The kernel reads them with `lda.w`.
- **Colour preload:** to make the schedule fit, blank rows 85–86 preload the door colour, so the door rows skip `COLUPF`. The scheduler then places the last door write at cycle 52 (the object-row limit).
- **Flicker:** P1 is time-multiplexed: monster 0 / monster 1 on alternate frames (30 Hz), with the axe added as a third phase while swinging (20 Hz each).

## Build and checks

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
PATH="$PWD/.venv/bin:$PATH" sh build.sh
.venv/bin/python evidence/test_combat.py
.venv/bin/python evidence/frame_timing.py
.venv/bin/python evidence/render_frames.py
```

DASM 2.20.18. The unchanged ALFA-1 copy reproduced the original ROM hash `aba2842d…0d18c6` with this toolchain before changes.

- **`test_combat.py`:** py65 logic tests for both doors and monsters.
  - Start state and timers are reset correctly.
  - A door opens and its monster enters when the timer expires.
  - The timer is frozen while the monster lives.
  - The next wait is short after a kill with the door open and long with it closed.
  - Touching a door closes it and adds the bonus.
  - Closing a door does not restart its timer while the monster lives.
  - A door does not close when the girl is out of reach.
  - Playfield bytes are correct for all 4 door states.
  - Axe hits work in four directions.
  - Contact kills, the game freezes, and reset restores the start state.
  - Worst-case overscan is ≤ 1047 of 2176 cycles.
- **`frame_timing.py`:** runs the whole ROM in py65 with F8 bank switching, WSYNC, VSYNC and the RIOT timer modelled. Every frame is **262 scanlines** in all tested states, including both doors opening in the same frame, swinging and dead. The GAME RESET press frame is short (15 lines), as in the original ALFA-1.
- **`render_frames.py`:** approximate TIA renderer over the same simulation, producing `door-scenes.png`. Colours are approximate and positions may be off by a few pixels. This is not Stella or hardware output.

## Not verified

Not run in Stella (the Homebrew Stella cask is disabled on this Mac). No hardware, PAL or independent verification. R3/O01 remain open.
