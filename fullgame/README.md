# The Cabin - MAIN XII R4

Playable NTSC Atari 2600 development candidate, standard 16 KiB F6. ROM source commit 6c1d65380f6b7e465064324f79f4c8e9566018c7. SHA-256 e1f21309176f45ba726a52d3061c40ea8976951295c311ccdd66e9c697bd1662.

## Play
Joystick: eight directions. FIRE: axe attack (hold to repeat). Touch an open door to close it. Monster contact is fatal. Vines are passable but slow the girl and monsters; 2/3/4 hits depending on vine length destroy the whole vine. A destroyed vine regrows after about three seconds. Two independent doors and two independent vines. Survival clock MM:SS; GAME RESET restarts. Left difficulty B = Normal, A = Expert.

## Build
Install Python 3 and DASM. From repository root run `sh fullgame/build.sh`. Output: `fullgame/build/TheCabin_NTSC_F6.bin` (16384 bytes), four banks, listings and symbols.

## Evidence
Native reproducibility and Gopher2600: Actions 46665923029.
CPU stress and directed tests: 46665922755.
Whole CPU phases: 46665922973.
Additional functional tests: 46666760764.
Comparative balance: 46667182641 (30, 40, 50 percent girl speed in vine contact; 40 percent selected).
Actual Stella longplay: 46665922900.

No capture, separate vine tips, suffix removal or release minigame. Two-line raster, P0 girl, P1 time-shared monsters/axe, M1 root bridge; graphical sampling and flicker compromises documented. This branch is a developer delivery, not independent Verification or product approval. P8 and older branches remain preserved. No merge or promotion.
