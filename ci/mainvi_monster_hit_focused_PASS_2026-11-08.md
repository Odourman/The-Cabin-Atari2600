# THE CABIN – MAIN VI: Focused natural monster axe hit (2026-11-08)

## Result

**PASS – bounded developer test**, independent analysis of **real native Stella 6.7.1** per-frame TIA/RIOT telemetry.

- Actions run: https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42525751676
- Evidence ZIP artifact: https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42525751676/artifacts/13636015277
- Unmodified full game: NTSC F6 16384 bytes, SHA-256 `23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5`.
- First actual Swing: **TIA frame 52**.
- Monster 1 actual HP decreases **1 → 0** at **TIA frame 134**, `SwingHit=1` and girl alive.
- Coordinates at strike: girl (76,90), monster (91,90), attack direction RIGHT=1.
- Attempts: **1**, resets: **0**.
- 232 real TIA frames, one special startup frame; remaining **231/231** exactly 262 NTSC scanlines.
- No RAM injection. Real keyboard joystick/FIRE input. Game source and historical ROM frozen.
- Automated host controller's recorded hit was checked against an **independent** per-frame RAM analyzer.
- This test **does not** verify vine cutting, door closing, survival, PAL, physical Atari, or the unrelated shared-grid VINE-GEOMETRY-PoC1. It is **not** an independent VERIFICATION II signoff.

## Previously discovered instrument errors

Earlier long playthroughs sent thousands of KEYUP directions but no KEYDOWN because the controller overwrote its own key-state variable. The first focused attempt then aborted at TIA frame 27 even though a previous good Stella input run did not show movement until frame 52. The final focused controller was fixed to allow startup input latency and require actual Swing before evaluating damage. Historical failed runs and their raw logs remain unchanged.

## Video caveat

An unedited MP4 was captured from the native Stella X11 display. Its first approximately 2.5 seconds are black because the X11 frame recorder did not see a painted screen during emulator startup. The later frames show the cabin but the exact strike may not be visually clear. **The PASS finding comes from the original raw TIA/RIOT trace, not the quality of the MP4.**

## Status and next gate

The focused monster-hit developer gate is satisfied for this exact ROM and one naturally selected right-side monster. For a full session containing a monster hit, vine cut, and door closure, separately verify each action's input and spatial path; do not conflate with this PASS.

No merge or ROM promotion performed. `main` and the earlier experimental F6 candidate are unchanged.
