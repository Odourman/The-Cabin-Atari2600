# THE CABIN – VIDEO & GAMEPLAY STRESS LAB I → MAIN XII

2026-12-02 • **GAMEPLAY_STRESS_PASS_WITH_LIMITATIONS** (Issue #39 disposition: **PASS_WITH_LIMITATIONS**). Product approval remains blocked. ROM DEVELOPMENT remains paused. No merge, correction, promotion or PAL.

## Identity / provenance
- C1 commit `0b5a3ad601e3cac1fa7d721a6e10357de0cae3eb`, 16,384-byte NTSC F6, SHA-256 `9ec5e3a23ac9e808d0ec8b7e0a79700664b8cbc277f4464ad52c8e610b5dbfd5`. Original Drive ROM independently hashed; native DASM clean double build byte-identical to it.
- C2 fallback `fa7c97197a54a0ebcdb145359d9370bcacbdb780`, SHA-256 `f0f695f60161c847aa8cb9a8302dac58acb2918aac6d5ac1c481bda65d208ed5`. Exactly 24 ROM byte differences, sprite offsets 0x6c3–0x6ce and 0x727–0x732; no logic or sound byte differences.
- Work order: https://github.com/Odourman/The-Cabin-Atari2600/issues/39. Test-only branch https://github.com/Odourman/The-Cabin-Atari2600/tree/test/c1-independent-stress-20261202. Verified diff at 802cd27f80a51d976ccf03e0ead5b7a9dfca354a: only 10 new test/workflow files; later report only. Candidate source untouched.
- Native campaign https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46965473258 (78bef695409719ed50f9fa44ee6b90592f0c8c5f); corrected CPU https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46966215045 (81d27a04191fab021fbaaa4354fbff5eab04e403); Gopher retry https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46966675484 (2325299543834a2f60ce8b132879f2053908c93b); exact native death replay/regression https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46967237616 (b02b352e94cfb38721bf7e7ba743028b18e9a3d2).
- Pinned source-built Stella 6.7.1 native TIA frontbuffer and 31,400 Hz authentic mono PCM, FFmpeg and FFprobe versions in artifacts. Gopher2600 v0.55.0: 600-frame add/replay video regression, one success zero fail. Python/py65 in CI; local Python/FFmpeg/FFprobe used for independent artifact review. Local native tools unavailable, CI-first used. No physical Atari or human playtest.

## CPU campaign
12/12 corrected CPU matrix jobs success. 60 runs, initial seeds 17/43/91/137/211, 18,000 logical frames per run, 1,080,000 total, 997,033 active. Actual 6502 code with independent phase hooks, modelled console/joystick/timer inputs, not TIA. Per-seed metrics, completed death times, final right-censored rounds and RAM witnesses in CPU JSON/aggregate. Death median excludes final censored rounds. Reset can recreate correlated RNG sequences, not independent samples. `rank_hits` invalid (counter sampled after its changing phase); use measured cuts and targeted rank oracle. Policy shares RAM-based observation and movement scoring; no claim of human reaction or optimality.

| Strategy | Mode | Active | Deaths | Median ended round (s) | Max (s) | Closures | Spawns / active min | Two monsters (%) | Cuts |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| balanced | B | 82985 | 88 | 9.0 | 54 | 50 | 12.234 | 15.20 | 179 |
| balanced | A | 82611 | 93 | 9 | 47 | 53 | 12.420 | 18.45 | 114 |
| door | B | 84349 | 71 | 12 | 76 | 142 | 10.499 | 7.79 | 401 |
| door | A | 85680 | 54 | 14.0 | 75 | 176 | 11.555 | 5.32 | 494 |
| open | B | 79440 | 132 | 9.0 | 31 | 0 | 11.737 | 11.96 | 15 |
| open | A | 80107 | 124 | 9.0 | 43 | 0 | 12.224 | 14.89 | 20 |
| vine | B | 84160 | 73 | 13 | 69 | 18 | 12.704 | 25.82 | 743 |
| vine | A | 83701 | 79 | 14 | 47 | 12 | 13.376 | 32.95 | 707 |
| combat | B | 88800 | 15 | 29 | 245 | 100 | 12.284 | 10.54 | 97 |
| combat | A | 87280 | 34 | 28.0 | 169 | 77 | 15.921 | 10.41 | 160 |
| evasion | B | 78960 | 138 | 8.0 | 31 | 43 | 11.626 | 20.21 | 0 |
| evasion | A | 78960 | 138 | 8.0 | 31 | 43 | 11.626 | 20.21 | 0 |

Door/leave-open comparison: B 71 vs 132 deaths (3.03 vs 5.98 per active minute); A 54 vs 124 (2.27 vs 5.57). All 10 matched seed/mode pairs fewer deaths and higher max for door. Zero accidental closures in open controls. Occupancy double B 7.79% vs 11.96%, A 5.32% vs 14.90%; active closure is materially useful, but different routes and attacks confound causal magnitude. Highest natural CPU time 4:05, native 1:34. Long-run progression at later minutes is directed only. 7,650 spawn samples, 15,300 delay samples, 1,024 closure saturation cases, clock 99:59 fixture; HP mean 1.863→2.235 and speed mean 121.624→217.624 by minute 12, capped thereafter. Delay ranges independent of minute: B open 6–13 / closed 14–29; A 4–11 / 12–27. +10 ticks on closure in inactive countdown, saturates at 255; no repeated extension, active-slot timer unchanged. CPU per-phase assertions cover both slots and kill timing. No assertion-based evidence of stale timer/wrap. No natural 12-minute uninterrupted run. No claim that all RNG states are equally likely in play.

## Native campaign
12 x 18,000 consecutive selected frames, 216,000 total, 3604.585992 seconds video (~60:04.6), 113,184,000 PCM samples, every selected frame hash, 262 scanlines, sequential IDs, cycle and sample counts, gzip footer, ZIP CRC, SHA256 manifests and decoded MP4 counts verified independently. Every clip 300.382166 s video, 300.383 s AAC audio; raw PCM untouched. Natural repeats allowed. Real host-speed emulation, ordinary joystick via X11, read-only telemetry; no RAM manipulation, speedups or synthetic sound. 40 early active frames with wrong difficulty bit (balanced A 23, combat A 17), preserved and disclosed, remaining correct. Counts include these startup frames; all profiles >95% target mode. Native seed 17 policy RNG; CPU multiple fixed seeds. No native matched RNG claim except prior replay C1/C2.

| Profile | Mode | Max s | Resets | Closes | Kills | Cuts | Wrong mode startup | P1 scheduled | P1 span 14 | P1 nonexact |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| balanced | B | 66 | 14 | 2 | 29 | 43 | 0 | 12983 | 169 | 3573 |
| balanced | A | 29 | 20 | 5 | 16 | 13 | 23 | 13880 | 148 | 4869 |
| door | B | 94 | 9 | 34 | 33 | 114 | 0 | 8375 | 30 | 952 |
| door | A | 92 | 8 | 28 | 44 | 86 | 0 | 10102 | 8 | 559 |
| open | B | 23 | 30 | 0 | 3 | 5 | 0 | 13079 | 22 | 6297 |
| open | A | 21 | 19 | 0 | 27 | 10 | 0 | 14112 | 66 | 7563 |
| vine | B | 45 | 10 | 4 | 52 | 158 | 0 | 10106 | 98 | 613 |
| vine | A | 37 | 17 | 2 | 33 | 130 | 0 | 11281 | 220 | 1340 |
| combat | B | 79 | 6 | 12 | 65 | 40 | 0 | 10134 | 0 | 0 |
| combat | A | 58 | 7 | 15 | 65 | 40 | 17 | 10765 | 27 | 125 |
| evasion | B | 17 | 23 | 0 | 0 | 0 | 0 | 14413 | 62 | 614 |
| evasion | A | 17 | 25 | 0 | 0 | 0 | 0 | 14153 | 79 | 750 |

All 216,000 selected frames: zero scanline deviations, 187,316 P0 exact checks (0 mismatches), 17,124 FIRE locked checks (0 drift), 0 bad door panel pixels and 0 green wall pixels in tested areas; 143,383 P1 scheduled, zero missing *correlated* black-region visibility, 929 span-14 observations and 27,255 nonexact mask observations. Correlated P1 is not an object-ID mask: do not infer no missing sprites or all nonexact as defects. Inherited seam and reuse need interpretation. Maximum correlated gaps 3/4 frames by slot (see per-profile JSON). 185,985 strict advancing active frames: occupancy 0/1/2 = 53,282/103,424/29,279. 188 resets, 190 death sounds; death event != resets due capture censoring. Native door B 94s vs open 23s, A 92s vs 21s; 34/28 door closures vs zero. 315 complete natural kill-to-respawn intervals, 72 closure during wait; elapsed minus programmed ticks*32 ranges -31..0 frames, phase accounted. B without closure 2.687–6.925s, with closure 8.511–12.099s; A without 1.652–5.791s, with 6.992–11.131s. Censored intervals excluded, no claim of complete empirical closed-at-kill range; fixtures cover. 2 native closures while monster active and 100 while absent. Per-interval source frames and data retained. Door closure timing extends inactivity ~5.34s.

## Audio
New recordings: zero clipped samples; max absolute PCM 18,724; 2,857 hit / 677 spawn / 126 door / 190 death register onsets. No forbidden audio volume or SFX pair, no live volume/hit event correspondence mismatches. Authentic 31.4 kHz raw PCM per frame 524; encoded AAC derivative is not the raw baseline. No listening-based subjective approval claimed. Prior matched C1/C2 evidence independently reanalysed 18,000 pairs, 9,432,000 samples each: full 128-byte RAM identical per frame, CPU cycles and register writes identical; PCM byte-identical SHA-256 `e051aab47ee577dd6b8ef5151f5638920173c990ed5c12a4825b402caba7064c`, 0 clipping. 257,196 changed pixel samples all black/nonblack in broad P1-correlated region, no changes outside. No sound change authorised or made.

## Collision and visual findings
**Major review item – fairness (not a newly introduced logic failure).** At exact CPU Contact phase, 1,039 lethal actor contacts, C1 784 without opaque pixel overlap vs C2 733, C1-only 56 and C2-only 5, max C1 Chebyshev distance 5 logical coordinate units. Gap 1 is adjacent opaque pixel centres, not one empty pixel. Rectangular hitbox unchanged, so not an observed human unfair-death rate. Exact paired native death witnesses 11622 (actor 1 spawns this frame at right door; girl 92,37 / actor 96,44), 17853 (actor 0; dx=-6, dy=0): directed replays match native persistent subset and death on both ROMs; C1 projected gap 1, C2 0. Captured prior rendered frame can show other actor or axe because of scheduling; actual collision phase reconstructed, not a contemporaneous hardware object-ID pixel mask. Example new CPU witness balanced A seed17 frame4340, actor1, exact pre/move/monster/contact/after RAM. Prior matched 109 span-14 observations common, no new-only span14; 65 old-exact/new-not at seam/neck reuse, 7939 C1 exact vs 7909 C2. These are geometric/pixel regression observations, not proof all new-session nonexact observations inherited. 929 new span14 warrants retained witnesses. No production change. Recommend MAIN decide whether intended rectangle acceptable or authorise separate collision review with user approval; retain approved C1 artwork and exact audio.

## Directed and supplementary regression
Gopher PASS, dual DASM builds PASS, C2 hash PASS. Directed 69,064 axe clipping, 648 axe renders, 8 aim knockback, 2,240 damage transactions, 672 destruction, 128 axe rank hits, 40 monster hit, 4,096 swept-contact cases, 1,146 slowed contact, 1,020 difficulty door wait, 128 priority TIA-hit cases. Strict controls 8,762 locked frames, 9,026 input-oracle frames, 818 attack onsets, 112 immediate eligible motion, 108 long holds, 1,890 cooldown swings, 5 matched SFX envelopes. Reexecuted developer oracles (not independent authorship) on four new profiles, 72,000 frames: 0 unexplained wall pixels, 0 brown rank, 0 result kernel mismatches on 4,080 result frames; 51 record-preserving resets, 14 record updates, 63,887 matched live volume frames, 2,448 death pitch writes, all eight aim values seen. Local supplementary batch timed out after four profiles; other eight lack expanded full-wall/result pixel audit, although all 12 passed independent core checks and frame/PCM integrity. Native policy did not cover prolonged held-FIRE cooldown gaps/release movement (0 measured); directed tests and prior matched recording cover these (prior 5,234 locked, 2,448 cooldown gaps and 87 eligible release moves). No full human viewing/listening of entire hour claimed; automated full-frame and full-sample analysis plus representative visual clips. No complete hardware P1 object-ID audit, no physical console.

## CI deviations / adjudication
Initial CPU matrix inverted difficulty A/B in harness; 10 wrong-oracle fails and 2 evasion successes invalidated (all retained), corrected 12/12 rerun passed. First Gopher attempt lacked SDL runtime; dependency retry passed. All twelve original AV jobs are red solely because final workflow assertion inverted A/B bit. Each log has the assertion after capture and audit; all twelve complete artifacts independently validate. Standalone corrected adjudication at 802cd27f80a51d976ccf03e0ead5b7a9dfca354a `check_mode.py`. No silent reinterpretation of CI status as success. Raw evidence preserved. Local supplemental timeout disclosed. Candidate unchanged. All new CPU profiles and both modes confirmed. No new ROM defects asserted solely from infrastructure/oracle errors.

## MAIN decision / next steps
**PASS_WITH_LIMITATIONS** for stress campaign only, not product approval. Door mechanic passes meaningful utility and timing; progressive HP/speed passes fixtures; exact audio preserved; raster stable at tested conditions. Prioritize C1 contact fairness (major review, reproduction available) before acceptance; no unauthorized fix. Review P1 seam/reuse and remaining detailed result/visual audits; natural long-survival human playtest beyond minute 4 and physical hardware remain open. Independent HEALTH and VERIFICATION only on MAIN order. Keep C1 and C2 frozen.

## Evidence index
Project evidence folder: https://drive.google.com/drive/folders/1EUgAQsG82-fYM9Wl1jaS9KFEl-bCsTwS (under specified parent). Core ZIP includes previous C1 evidence and matching C2 reference, exact ROMs, original failure and corrected CPU/identity artifacts, Gopher and contact replay, independent analysis/CSV/screens/annotated clips. Twelve AV ZIPs contain original MP4, raw gzip/PCM, controller logs, telemetry, hashes and per-frame audits. Supplemental ZIP contains aggregate, door trace, expanded oracle results and scripts, plots, SHA256 manifests. Actions URLs above are canonical raw artifacts; Drive mirror retained. All per-file hashes in supplemental manifest and each ZIP. User-approved C1 sprite/audio preserved.


Drive full report: https://docs.google.com/document/d/1E5v5E_ZqPRfuxkb87YggxHk7AETgrHd5/edit
Core evidence: https://drive.google.com/file/d/18bBkbUD53QZhYTE0hEhF7hQgIfU-y7LB/view
Supplemental evidence: https://drive.google.com/file/d/1bALLB2QQTZ7mvbqSGxBYPPaooczmBpFt/view
SHA256 index: https://drive.google.com/file/d/1FqAczzNDMPcTXU2EJq6PGrm3HLPePtzF/view
