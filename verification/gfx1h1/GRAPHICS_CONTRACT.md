# GRAPHICS conditional construction contract — H1 2026-12-08
Frozen SHA256 5104c4808eab5a38abc39c26e563df3d9c16cf42374e37290de3bfd893aea152.
This contract is verification evidence, not implementation authorization.

| Bank | Inclusive range | Bytes | Existing bounds |
|---|---|---:|---|
| 0 | FB96–FBFF | 106 | Mask0 F15D/F160 index 0..149 |
| 0 | FC96–FCFF | 106 | Mask1 F16E/F171 index 0..149 |
| 2 | F600–F7FF | 512 | Keep H5Full F400/F500, H5Span F800/F900 |
| 2 | FA00–FBA2 | 419 | Keep H5Span producer and consumer domains |
Total 1143 conditional. Existing data in these ranges was not modified. No universal free-code grant. No additional permanent RAM or visible cycles.

New consumer obligations: exact source and ROM identity, prove legal index, pointer, effective address, bank and cross-page address bounds; verify both functional reads and dummy/page-cross reads, branch dummy, RTS return and next-byte access and hotspots, plus open-bus safety. Preserve ABI56, bank gateways FF70–FFFF, spriteguards, existing lifetime overlays, all 117 allocated RIOT bytes and 11 stack reserve. Bank1 F500..F53B discard only at proven sites F085/F0AE cycle4 X46..105; bank3 FF6E observed read; bank2 Aimpad has branch-dummy candidates. Preserve sprite black ink, RR3, exact collision, FIRE hold, HUD, sounds, timers, rank/door logic, eight aims, six swing phases. All 8 diagonal exceptions remain unchanged unless separately authorized. Each future implementation needs its own 262-line, <=76-cycle, exact register deadline, native pixel/PCM/logic regression, stack, timer and resource proof. No global WCET. No free placement based merely on absent observed bus reads.
