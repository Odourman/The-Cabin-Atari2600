# THE CABIN — STRESS LAB II supplementary handoff to MAIN XII

2026-12-03. Issue #45 unchanged; no later MAIN decision observed at intake. **PASS_WITH_LIMITATIONS remains the disposition**; no product acceptance. New significant gameplay review item: lethal monster arrival before first render or audible warning. No production modification, no merge, PAL, promotion, HEALTH or VERIFICATION scope change.

## Identity and provenance

Z6 frozen source `fb7839de5a20bbbf9a54022a9625d8d6d8f76cb7`; ROM SHA-256 `f1b5b9db5010ef62dc71b0e7864cc9458bc5041e0c629577d9ebf35f4eed9e4c`, NTSC F6 16384 bytes. Original stress report `31dd5caeb14c668e8a4ddde68f8d120e03e0c69a`. Supplementary test commit `d55b0cabfb3f32b23a335285d1276335b16b05a0` on `test/z6-independent-stress-20261203`. Original campaign https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47078453686; actual Contact replays https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47080573714 and https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47082256713. All new archived observations use the exact same Z6 ROM. Previous C1 exact source `0b5a3ad601e3cac1fa7d721a6e10357de0cae3eb`, SHA-256 `9ec5e3a23ac9e808d0ec8b7e0a79700664b8cbc277f4464ad52c8e610b5dbfd5`, prior natural campaign 46965473258. A2/Z5 preserved.

## New observation: visible vs logical death contact

Analyze all 204 previously recorded native deaths, not a new random play campaign. Exact lethal slot identified by replay ContactLoop priority (slot1 first). Decode real native P1 hardware mask and P0 foreground color 30 inside cabin floor; select previous-rendered live state of actual lethal slot, using eight-frame lookback and excluding prior slot lifetimes. Check hashes for every selected raw witness frame; preserve actual image data separately from instantaneous projected geometry. 139 lethal slots visible in the frame that precedes the Game update in the same recorded frame index; 2 last visible one frame earlier; 63 born on the fatal update before first render. Among 141 rendered killers: hardware mask vs visible P0 gap 0/1/2/3 = 2/30/105/4; exposed black pixel gap = 0/32/105/4. Gaps are Chebyshev raster sample-center distance and not physical screen distances or proof of a human unfair death. Actual pre-update frame does not show simultaneous post-movement Contact state. Of the 16 previously established new Z6-only no-overlap projected deaths relative to Z5, four were newly spawned, 11 had actual pre-update mask gap2, one had overlapping hardware mask but exposed black gap1. No new logical difference against A2/Z5. All 612 actual Contact phase reconstructions already matched.

## Major review item: lethal birth

Natural Z6 selected trace contains 742 monster births including fatal updates (679 prior strict-active births excluded 63 fatal updates). 63/742 (8.49%) births were lethal immediately; 63/204 (30.88%) deaths. All 63 had prior timer=1 and HP0->positive for actual lethal slot. 50 of 63 had door closed before the update (50/438 closed-before births); 13 had open door (13/304 open-before births). These are exposure-confounded descriptive counts, not causal estimates of door risk. Among the 50 closed-before fatal births, 31 ended open and 19 ended closed after DoorTouch. 62 of 63 girls were already within the spawn collision zone in the previous state; consecutive prior residence min/median/max 0/24/295 frames. 30 were there >=30 frames; 22 >=60 frames. Five were movement-locked on fatal update. All 63 wrote spawn AUDC1/AUDF1 (3,28) then death (12,4), with volume1 still zero; 159–290 CPU cycles between control writes. No audible advance warning from the newly arriving monster in these cases. No change to audio is requested or authorized. No human reaction inference from agent behavior.

Actual Game order: MoveGirl -> MonsterStep (may EnterMonster) -> DoorTouch -> Contact -> FireSampled only if alive. SelectRender precedes Game, so birth can be lethal before any rendered appearance. This is inherited timing behavior, not a Z6-only logic regression. C1 archive re-analysis: 677 births, 190 deaths, 25 immediate birth deaths, 23 previously closed, all 25 arrival then death audio while muted. C1 13.16% of deaths vs Z6 30.88%; differing agents, monster sizes and input sequences prevent controlled causal comparison. Source-derived spawn envelope over legal girl coordinates (no new native coverage claimed): C1 left/right x=0..7/89..96, y=33..55; Z6 x=0..12/86..96, y=29..55/30..56; total 368 vs 648 coordinate pairs. Larger region may contribute. Door wait benefit remains supported; do not treat closure as permanent protection. MAIN should decide whether immediate lethal arrivals without warning are acceptable design, particularly where closing a door incentivizes approach. Consider separately authorized design/feasibility review of visual or audible anticipation / grace interval only if MAIN decides required; no implementation or audio change here.

Reproduction: balanced Expert frame1314, girl(10,35), slot0 at(0,40), door closed before, timer1; native recording and exact trace. Additional door Expert frame1582 (actual lethal arrival in closed-before state). CSV for all 63, 204 death last-render measurements, C1 witness JSON, native clip excerpts and example grid. Full original videos remain unmodified. Clips are re-encoded excerpts for viewing, not authoritative PCM.

## New independent sustained FIRE natural-input coverage

CI https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47084273422: 2/2 success. Same DASM hash and pinned source-built Stella 6.7.1, ordinary X11 controls, real host speed 1.0, 3600 selected frames per difficulty, 7200 total, 3,772,800 PCM samples, 120.152866 s video (about 2 minutes). New policy alternates 56-frame hold/release blocks, cycling directions and directing movement inward at boundaries. No fixture injection. Deterministic host policy but read-only RAM observation, not human play. Adapted copies of existing 18000-frame audit scripts to 3600 within CI only. Local ZIP CRC, 117 manifest entries (58 A,59 B), SHA256 of exact ROM, full gzip EOF including warmup/tail, raw frame hashes, P1 pixels, raw PCM trim and sample peak, FFprobe counts and durations independently verified.

| Metric | Normal B | Expert A | Total |
|---|---:|---:|---:|
| Selected frames | 3600 | 3600 | 7200 |
| Active frames | 2319 | 2316 | 4635 |
| Locked frames | 1225 | 1213 | 2438 |
| Held FIRE frames | 1217 | 1199 | 2416 |
| Cooldown-gap locks | 679 | 667 | 1346 |
| Completed >=42-frame holds | 20 | 18 | 38 |
| Max consecutive hold | 56 | 56 | 56 |
| Attack onsets | 91 | 91 | 182 |
| First eligible directional release moved | 24/24 | 24/24 | 48/48 |
| Lock drift / Walk mismatches | 0 | 0 | 0 |
| Extra/missing P1 or scanline deviations | 0 | 0 | 0 |
| PCM clips | 0 | 0 | 0 |

42/48 release transitions moved immediately on sampled FIRE release; other 6 moved on first eligible frame after prior swing lock (1–5 frames). Movement includes fractional fixed-point changes, not necessarily a visible full pixel. All eight aim directions covered combined, seven in Normal and eight in Expert. Every supplementary audit passed including wall, rank color, result and audio. No broader strategy balance claim from these deliberate control-focused agents. Original hour remains 216000 selected frames; now 223200 selected natural-input frames (~62:04.74) across original and supplement, no double-counted replay. No new absolute raster failures; original inherited failure still retained and overall disposition unchanged. Natural late-minute survival/human/hardware review still open. No product acceptance.

## Evidence

Drive existing folder https://drive.google.com/drive/folders/1lFCa3DNVP8orhC3-2Sn_ZLM-RlO3P5N6. Supplementary archive includes portable Python scripts and CSV/JSON outputs, viewing clips and images. Held FIRE A/B ZIPs contain full raw evidence. Original 12 Z6 and 12 C1 AV ZIPs, 12 Z6_CONTACT profile ZIPs are inputs. Re-run `python visible_contact_audit.py INPUT_DIR OUTPUT_DIR`, `python spawn_contact_audit.py INPUT_DIR OUTPUT_DIR`, `python c1_spawn_reference.py INPUT_DIR OUTPUT_DIR` with Python/numpy/Pillow. SHA256 index for new deliveries. Test branch only. No repair, art change, audio change or promotion.
