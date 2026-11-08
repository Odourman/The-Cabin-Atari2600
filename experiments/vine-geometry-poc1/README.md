# The Cabin – VINE-GEOMETRY-PoC1

**Separate runnable Atari 2600 4K NTSC visual proof, NOT integrated F6 gameplay.**

- Two pre-scripted, nonbranching paths share one 16×12 occupancy bitmap of 24 bytes.
- Paths cross the old game's two separated vine-zone boundary. The path is a scripted shape; random growth, cutting and live collisions are NOT implemented in the 6502 PoC.
- The 6502 ROM paints the occupancy map directly to TIA playfield. No room, walls, doors, monsters, player, axe, or light-green independently controlled capture tips; those remain in the untouched F6 gameplay ROM.
- Growth is accelerated to one cell every 32 frames, to make the PoC easy to observe. This is NOT the decided slow game growth rate.
- Build: `sh build.sh` (requires DASM); load the resulting 4096-byte ROM in Stella as mapper 4K and NTSC. Console F2 resets.
- CI builds ROM and records a 25-second screenshot video from unmodified Stella; the video is evidence of this isolated technical ROM, not proof of integration into the game.

The real latest playable game is kept intact at `experiment/mainv-captured-vblank-budget-20261108`, commit `cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede`, rebuild SHA-256 `cd96d4f3bc8f229ac7fadfaaee96f08431d6f7ca00fbc122c30f80f36d43cc4d`. This new isolated technical demo is NOT a merge/promotion candidate.

Critical remaining work: preserve original cabin graphics and doors while rendering the shared map, avoid vine-path ownership ambiguity, implement actual 6502 growth/cut, prove VBlank and ROM/RAM constraints and independent gameplay verification.
