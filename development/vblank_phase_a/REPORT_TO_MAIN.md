# STRICT IMPLEMENTATION GATE — Phase A / T / I / TI

2026-12-13. DEVELOPMENT_PHASE_A_PASS_WITH_LIMITATIONS / TECHNICAL_BUDGET_STILL_FAILS_DIAGNOSTIC. STOP -> MAIN. No promotion or integration. Q/D/L/P4 remain unauthorized. Development evidence, not independent Verification.

Frozen parent: `e1cd01be29c5ea7881a83c455af91103508f5f54`. Frozen OPT II SHA256 `e1af5d05f5c10c8f45b2ed37ec924bc5618d1f955d76be04587d2a9ca17a870a`. The parent and production source remain untouched. This branch is an evidence publication branch; no candidate is integrated into the production source tree.

## Reproducible evidence

[Full evidence ZIP, source trees, T/I/TI exact patches, ROMs, DASM listings and symbols, test scripts, raw native traces, input tapes, PCM/pixel/mask output, manifests, complete report and reproduction instructions](https://drive.google.com/file/d/1VkIYr51fO38cOZULs7fa_UFGfzeWVxrH/view). 41,929,321 bytes; 543 manifest entries; local ZIP test and SHA-256 of every entry pass; Drive metadata size and SHA-256 confirmed identical: `c6fab40f04818f0fd3b40dd5da643868af51d98087fcd0404116b3ce7e56a8d5`.

Shared V1 toolchain actual SMOKE_PASS, two matching native DASM builds per ROM, BASE reproduced byte-exact from frozen generated tables. All ROMs 16384 bytes. Banks 0–2 unchanged; only bank 3 FBFF–FEA4 allowed to differ. FEA5 onward fixed. No permanent RAM or added stack.

| Variant | SHA256 | New contiguous reserve | Changed ROM bytes |
|---|---|---:|---:|
| T | 9d1b7c627ca5df987e69eecde473cc457307b13d9733fea3d012da822c502c47 | 282 | 526 |
| I | f7209d1bddbd0057c6cf0d22e3a2cb2ae15134d7fedf0837f806e69fa2692f0c | 22 | 499 |
| TI | 602298c417f70cf99c2325f5feef20709be98d7b6ae71e6f8d15385542232223 | 297 | 599 |

## Results

Exhaustive normalized lookup oracle: 98,280 cases per slot per ROM, both slots, 786,240 executed lookup cases. No differences in collision, carry, slot, balanced SP. Lookup max BASE/T/I/TI 79/76/74/72 cycles. Delta T -31..+1 (40,590 slower per slot), I -11..-1, TI -39..-1. Full routine 24,000 deterministic cases per ROM (96,000 executions), max 315/317/306/306 cycles; T adds up to 2 cycles, I/TI never slower in tested routine cases. Y differs I/TI, V differs T/TI. Caller liveness audit in archive shows immediate C use, X consumed, Y/V overwritten before relevant uses. No arbitrary-entry ABI proof. Lookup bounds are normalized domain, not global frame WCET. Two additional archived startup frame model comparisons excluded after baseline mismatch; 86 matching CPU-frame pairs per candidate.

Native instrumented Stella: 16 runs, 14,760 total frames, 11,070 paired comparisons. 26 archived fixtures per mode plus 1,800 natural agent frames per mode. Old baseline closure 45/45 each mode verified again; compressed pixel streams match. Zero differences in 117 RAM variables, pixels, P1 masks, input/fixture receipts or ordered audio register/value sequences. Stack max 7 of 11. Timer bit7 zero. No slower paired measured VBLANK or overscan. PCM not bit-exact (T 93,824 / I 6 / TI 99,650 samples differ in total across four lanes); audio event timing differs. Inherited observer legacy guard signatures match, not a complete bus proof. 4/4 Gopher per-ROM video regressions pass at 1800 frames each. Original startup scanline exception excluded from 262-line assertion. No physical hardware, PAL, human playtest, exhaustive reachability or independent verification.

All variants retain the four diagnostic VBLANK overruns per mode (2696,2697,2629,2629 vs budget 2600). Natural max 2166, overscan max 1330, no budget violations in those tapes. TI recommended only as experimental space-saving candidate. T not recommended alone because of demonstrated slower prefix paths. No variant resolves the inherited timing deficit. No product promotion, no new work on later phases. MAIN decision required.
