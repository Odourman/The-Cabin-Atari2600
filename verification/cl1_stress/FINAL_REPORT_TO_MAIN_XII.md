# THE CABIN – STRESS LAB III → MAIN XII
## FINAL INDEPENDENT GAMEPLAY & TIMING EVIDENCE CLOSURE
2026-12-04 | Disposition: **STRESS_PASS_WITH_LIMITATIONS** (tested domain only). No new blocking ROM defect identified in completed natural/directed tests. Recommend keeping exact CL1-B v3b frozen; no automatic VERIFICATION authorization, merge, PAL, promotion or release. The 12-minute natural survival aspiration remains unmet; exact full-frame CPU model replay of new worst witnesses remains unqualified, and known visual/audio/fairness residuals and human/hardware acceptance remain open.

## 1. Authority, identity, scope
Original MAIN order: https://github.com/Odourman/The-Cabin-Atari2600/pull/46#issuecomment-7394101494. Recovery order: https://github.com/Odourman/The-Cabin-Atari2600/pull/46#issuecomment-7410070149. Frozen NTSC F6 16,384-byte ROM SHA256 `2dd544bad233ce9dc58ef1341b63f6063b853b7b7c9c849f9d2fb402ff20220b`. Generator commit 7505dea8ea5a1f49901d4c4183dc3558d6d021d5; build authority is B/source.tar.gz inside original native archive https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47195699837/artifacts/15770017731 and Drive https://drive.google.com/file/d/1Q7bzEBM2yk6iMbiLRyXW3PWS7dwFgRKI/view, NOT repository root fullgame (Z7). Source archive SHA256 `7cc6ef6226ec3caa9b39eb88f0636ada696dfe30fd73b04d6a8745836e8ebaa9`. Native double-build and exact comparison in Actions; all successful artifacts verified again from immutable downloads. Stella 6.7.1 instrumented pinned commit bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94; Gopher2600 repeatability jobs 1,800 frames each; Python/py65 logical model; native DASM, FFmpeg and FFprobe in Actions. Local Python/FFmpeg/FFprobe used for raw analysis and clips. No claim local native emulators or physical hardware. Test branch `test/cl1-v3b-stress-iii-20261204`, observed head 751de55813b074ed7c07b988406c7322ff6284e3. Comparison with HEALTH evidence head 6e7b2a34046e1e2ca304848ebae087285c65e2a2: 25 added test/workflow files only, no production or ROM changes. PR46 draft, head 5902dab5410c95fee889c3b1d5330c2fea30b20b, base fb7839de5a20bbbf9a54022a9625d8d6d8f76cb7, unmerged. Monster nominal 16 lines, opaque width8, double NUSIZ1, sprite IDs5/6/12, A-B-C-B and eight ticks per phase preserved. No production modification.

## 2. Interruption recovery – adversarial respawn root cause (P0)
Reused all 16 immutable native archives. Original native.py counted kill→spawn pairs across live RESET; original assertion was [-31,0] phase allowance for 32-frame timers. Independent new `door_closure_audit.py` uses exact bank3 instructions Game/InitGame/MonsterStep/DoorTouch/SetDoorWait. It validates every timer transition across both slots: per-slot 32-frame decrement at Tick&31==slot, spawn on zero, closed/open wait selection after kill, +10 saturating closure bonus only while absent, closure geometry, dead-state hold, and RESET clearing game state but preserving records. In 408,000 selected frames: 354,865 game updates, 709,730 per-slot timer checks, 1,637 births, 1,131 kills, 89 closures (56 empty-door bonuses), 3,026 initialized frames, 50,109 dead-hold frames, zero discrepancies. Original 966 paired intervals: 958 same-epoch in original [-31,0], 8 cross-RESET invalid pairs; zero unexplained. No widened threshold, no discarded same-epoch counterexample. Both adversarial CI failures retained unchanged. Reset-aware interval reanalysis kept all censored boundaries; independent per-frame timer proof does not depend on pair timing heuristic.

`decode_input_tape.py` independently parses all 3,720,202 bytes of actual Stella bus input (tags S/J/F) against frozen Game/SelectRender call order, consuming all recorded bytes, checking mode, sampled joystick/FIRE, reset and Tick transitions over 408,464 poststartup raw records. All 32 native max timing witnesses mapped to exact bus offsets/values and pre/post RAM; all reset frames in the following pairs have SWCHB bit0 clear. Agent X11 key CSV is supplemental, not the bus authority. Exact RAM and inputs in `door-closure-audit-exact-input.json` and `input-tape-map.json`.

|Mode|Slot|Kill frame|New birth frame|Original residual|Reset frames (inclusive)|
|---|---:|---:|---:|---:|---|
|A|0|10333|10542|17|10471–10478|
|A|1|11420|11540|-232|11468–11475|
|A|0|11425|11859|82|11468–11475|
|A|1|17366|17522|-196|17450–17457|
|A|0|17403|17937|214|17450–17457|
|B|1|2283|2567|-132|2495–2502|
|B|0|2276|3078|418|2495–2502|
|B|1|7197|8000|387|7480–7487|

## 3. New input-driven logical gameplay (P1)
60 original trials (6 profiles × 2 modes × 5 seeds; 18,000 frames per trial) completed after test adapter correction: **1,080,000** frames; 993,103 active; 199,997 locked; 4,192 births, 2,407 kills, 4,508 monster hits, 3,986 vine cuts, 130,050 growth, 13,818 rank hits; 1,087 deaths, 1,081 record checks, 153 live resets. Zero oracle discrepancies. Four extended 72,000-frame trajectories (adaptive & longcombat A/B seed313) add 288,000 fresh frames, giving 1,368,000 nonduplicated base+extra frames, 1,267,023 active, 230,387 locks, 5,507 births, 3,457 kills, 6,502 axe hits, 4,766 cuts, 158,202 growth, 1,263 deaths, 1,257 record checks. Max observed logical game-only phase cycles1,691 (not full overscan), stack6/11. Four selected 72k extensions of seeds91/137 reuse identical first18k inputs, verified bytewise decompressed CSV prefix; 216,000 new suffix frames, 72,000 duplicate prefixes. Total logical executions1,656,000; **1,584,000 nonduplicated by exact prefix accounting**, 64 distinct trial starts plus four continuations, not 68 independent trials. Aggregate event counts above omit selected extensions to avoid double counting. All successful jobs zero mismatches; no RAM mutations during input-driven live trials other than controller/timer initial model inputs; logical CPU model not full TIA.

|Profile|Mode|Max HUD seconds|Median completed death seconds|Trials reaching 300 s|Kills|Vine cuts|Door closes|Deaths|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|adversarial|A|16|5|0|144|241|0|127|
|adversarial|B|16|5|0|151|260|0|115|
|balanced|A|40|8|0|131|84|42|119|
|balanced|B|47|8|0|136|121|38|113|
|combat|A|300|157.5|1|547|313|2|4|
|combat|B|300|193|2|452|361|3|3|
|door|A|84|8|0|173|440|154|71|
|door|B|74|7|0|131|416|135|87|
|evasion|A|26|7|0|0|0|63|151|
|evasion|B|26|7|0|0|0|63|151|
|vine|A|48|15.0|0|280|842|22|80|
|vine|B|61|15.5|0|262|908|18|66|

Four extended new seeds: adaptive A22s/B25s; longcombat A497s/B409s. Targeted longer continuations (all had natural completed deaths):

|Mode|Seed|Maximum uninterrupted HUD seconds|New suffix frames|
|---|---:|---:|---:|
|A|91|533|54000|
|A|137|399|54000|
|B|91|356|54000|
|B|137|413|54000|

Best logical completed survival Normal 413s (6:53), Expert 533s (8:53). The adaptive approach was weak; hunting dominates these specific automated policies. No claim that this is globally optimal or human difficulty. No uninterrupted 12-minute run. Separate targeted progression: 7,140 native-instruction spawn cases (minutes0,1,6,11,12,13,99, all nonzero RNG seeds, both slots/modes); HP1–5, Speed capped at minute12 and exact distribution unchanged at13/99, range186–249 at cap; 2,040 SetDoorWait cases (both modes/slots/door states), all range checks pass. Separate diagnostic 99:59 clock and record saturation, reset preserves both mode records. No injected minutes count as natural survival.

## 4. Authentic Stella video/TIA PCM (all 16 sessions)
12 standard profiles × 18,000 frames = 216,000 selected frames; 4 extended sessions ×48,000=192,000; total **408,000 actual selected frames**, 6,808.662424s video (113m28.66s), 213,792,000 native PCM samples, actual 31,400Hz, 524 samples per selected frame; raw indexed records408,480. FFprobe native video & audio, raw frame SHA/sample links checked; no clipping or missing scheduled monsters. Evasion A/B independently executed with distinct mode bits and input tape hashes but identical selected pixels, PCM and MP4; excluding one identical full sequence yields 390,000 selected frames by full-sequence de-duplication, not an assertion every individual frame is unique. Native Vine A has 9 initial Normal active frames before Expert selection; report exact mode counts, not a pure Expert session from first frame. Adversarial intentionally resets. Agent uses RAM state feedback with legal console controls, not human or image-only gameplay.

A=Expert, B=Normal. Max HUD includes completed, live-reset and censored rounds. Last column live/dead shows end of selected recording, not the final result of a still-living round.

|Profile|Frames|Video s|VB max|OS max|Max HUD s|Max completed death s|End HUD s / state|Deaths|Kills|Cuts|Closures|Max invisible gap frames|Normal/Expert active|
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
|ADAPTIVE_A|48000|801.019|1861|1320|9|9|6 / live|68|67|0|0|2|0/37188|
|ADAPTIVE_B|48000|801.019|2177|1667|22|22|9 / dead|53|68|59|0|4|39685/0|
|ADVERSARIAL_A|18000|300.382|2166|1703|16|13|9 / live|21|28|40|0|7|0/14510|
|ADVERSARIAL_B|18000|300.382|2166|1537|16|13|3 / live|23|23|41|0|4|14223/0|
|BALANCED_A|18000|300.382|2088|1559|15|15|0 / live|29|22|25|1|4|0/13389|
|BALANCED_B|18000|300.382|2177|1559|46|46|6 / live|18|25|24|4|4|15131/0|
|COMBAT_A|18000|300.382|2199|1514|237|237|59 / live|1|107|75|1|4|0/17841|
|COMBAT_B|18000|300.382|2221|1417|299|0|299 / live|0|97|80|0|4|17998/0|
|DOOR_A|18000|300.382|2177|1562|24|24|4 / live|19|25|42|20|4|0/14931|
|DOOR_B|18000|300.382|2144|1603|61|61|12 / live|15|30|76|22|4|15609/0|
|EVASION_A|18000|300.382|2089|1624|15|15|8 / live|28|0|0|0|1|0/13542|
|EVASION_B|18000|300.382|2089|1624|15|15|8 / live|28|0|0|0|1|13542/0|
|LONGCOMBAT_A|48000|801.019|2199|1525|329|329|265 / live|2|298|178|2|4|0/47676|
|LONGCOMBAT_B|48000|801.019|2221|1504|427|369|427 / live|1|245|216|0|4|47832/0|
|VINE_A|18000|300.382|2099|1584|66|66|25 / dead|15|52|162|3|4|9/15651|
|VINE_B|18000|300.382|2110|1591|36|36|7 / live|14|44|169|3|4|15773/0|

Native best Normal 427s (7:07, still alive at end of longcombat B; completed max369s), Expert329s (5:29, completed death). No 12m. 354,530 strict active occupancy0/1/2 =126,639/196,756/31,135 (35.72/55.50/8.78%). 41,815 growth, 1,187 cuts, 1,131 kills; direct all-transition timer audit counts1,637 births and89 closures including fatal frames, unlike strict active summary1560/56. Door-focused B/A strict closes22/20; combat longer survival, no causal balance proof. 333 record-preserving resets,334 completed deaths reaching result,38 record updates,26,682 result frames with zero glyph pixel mismatch. All eight FIRE aims, all 16 rank path IDs near sides, all four door states observed; 54,609 locked frames no movement/walk, 5,770 cooldown-gap locks,175 eligible release moves. No new full all-clock cabin HUD sweep or exhaustive reachable rank slowdown trajectory proof; prior HEALTH matched reference preserves tested HUD behavior. Native Gopher repeatability separate from natural gameplay, not additional native video evidence.

## 5. Timing and concurrent load
410,541 nonstartup telemetry frames, all 262, no first TIMINT bit7 timeouts, no VB>2600 or OS>2150. PA7 bit6 in 18,420 frames separate from timeout. Natural max VB2221 (Normal combat and longcombat), OS1703 (Expert adversarial); margin379 VB/447 OS. Every selected raw frame 262; each run one initial29-line startup, excluded only as startup, preserved in raw. Repeated original four extreme HEALTH cases, 24 each:96/96 actual Stella frames262, OS2011, margin139 to2150 and39 to stretch2050. Fresh512 injected joint cases (not natural): VB2167 OS1827, visible76 cycles and stack6/11, no failures. 124 latch/graphics diagnostics from established HEALTH fixtures; inherited six pixels retained, not new regressions. Native maximum pre/post RAM, first-poll cycles/flags and exact bus offsets preserved. Important limitation: the earlier contact-replay whole-phase CPU helper matched VB at all32 selected max witnesses, but none exactly matched native overscan or full persistent RAM. It is not a calibrated full-frame reconstruction of those new extrema, and must not be used as evidence of exact CPU phase equality. The measured native timers and raw frame stability are authoritative here; 32 exact observed input witnesses separately mapped. No formal global WCET. Natural four-lookup-plus-rank metric recorded zero by that specific hook; simultaneous rendering/AI/rank coverage is not exhaustive. Do not equate 512 diagnostic combinations with reachable natural paths.

## 6. Collision fairness, rendering and flimmer
New static decode directly from exact ROM: 30,240 body +6,552 axe vectors =36,792; domain425,340 body and98,235 axe contacts; zero differences from independent ideal/raster union. New logical natural trajectories zero current-state oracle mismatches; no broad extra beyond union. Separate 16 native contact replay jobs success; 335 deaths and2,076 monster hits reproduced at Contact/Attack including priority, compared with frozen logic and independent geometry; zero contact replay mismatches. Distinguish current logical union from previous rendered frame and hardware latches. Death31 ideal-only,6 outside old envelope; 76 birth-frame deaths (68 doors reclosed), 19 existing hidden, 240 shown in preceding frame. Hits15 ideal-only,1 outside old,456 hidden,1,620 shown. Of shown deaths, preceding hardware P1 mask did not overlap expected P0 bitmap in these samples (0/240); contact uses updated logical state, not prior mask. This is NOT a pixel-perfect human fairness claim. Earlier positive latch fixture evidence is separate. Preserved before/phase/after RAM, actual P1 masks, full raw images, frame hashes and clips. All 76 immediate fatal births had muted spawn effect overwritten by death; same known behavior as B v2, not a new audio redesign; important gameplay fairness concern.

Native scheduled monster242,461/242,461 visible; zero missing, mask mismatch/outside floor or unexpected empty P1. P0 checked357,223, zero mismatch. All 3 poses both directions, 38,814 scheduled monster frames with two alive and9,194 swing contention, 39,644 scheduled axe frames; actual P1 widths checked. 227,508 inherited sampling-difference frames; 1,054 18-line spans, 103,648 inherited left hinge seam pixels; no unexplained wall pixels, brown rank or green wall. Max per-actor invisible gap7 frames (~117 ms) in adversarial A, frame2923 witness, not missing scheduled sprite. Current renderer preserved exact frozen bank0/2 vs B v2, but existing sampling/HUD row14/seam and six diagnostic pixels OPEN, not automatically accepted. Actual previous display contact vs logical geometry is a fairness limitation for human playtest.

## 7. Audio and visual evidence
Native PCM no sample clipping, max absolute peak18,724, 332,518 silent selected frames, 354,530 matched live volume frames, 16,078 death pitch writes, 6,364 hit SFX events (includes vine hits),1,637 spawn,89 door,335 death. Matched B v2/v3b reference tape from HEALTH (not a new natural trajectory): 18,000 matched frames, 9,432,000 trimmed samples, register-value/order deviations0, 1,290,882 differing PCM bytes, RMS old3245.96/new3242.06, frame RMS correlation0.990748. Different waveform phase can be audible; no human audition judgement. Paired 480-frame WAVs are unmodified native PCM segments at31,400Hz. Full native video/audio archived, highlight clips re-encoded only for viewing, original bytes retained. Highlight index: fatal birth, hidden/ideal-only death, axe hit, two monsters+axe, P1 gap7, late4:59 and7:07. No human perception verdict, physical console or independent VERIFICATION executed.

## 8. Failure preservation, exact archive index and reproducibility
Original CPU 14 failed due to Game Over render adapter and seed range; original contact 8 failed due nested frame helper accessor; long CPU original2 failed seed range; corrected ordinary12, extended4, selected2, native contact16 all success. Initial CPU recovery adaptive2 failed because seed313 outside byte domain, corrected only test seed mapping. Original native adversarial A/B final respawn assertion failed; all underlying raw/video/timer/P1/audio/result records preserved; independent reset/bus/timer reanalysis resolves exact measurement defect, not relabelled CI status. Original artifact checks retained; do not erase negative evidence. Native 14/16 CI success +2 test measurement failures with verified raw and corrected interpretation. No rerun of already successful campaigns during interruption recovery.

Run index:

- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47321434524 — Original native + initial logical; 12 native success, 2 measurement failures; initial CPU failures.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47321733231 — Ordinary logical 12 success; adaptive2 seed failure.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47322512050 — Extended logical 4 success.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47323110437 — Selected extensions 2 success.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47321637079 — 96 original timing witnesses/124 latch fixtures success.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47324170017 — 512 fresh joint diagnostics success.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47325857693 — Progression and 99:59 diagnostics success.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47322263619 — 2 extended native success, original CPU2 seed failure.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47323966381 — Initial contact adapter failure8 retained.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47324263554 — Contact recovery I8 success.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47325219973 — Contact II4 success.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47325714892 — Contact long2 success.
- https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47326553698 — Contact adaptive2 success.

Archive audit: **80 immutable ZIPs, 2677 inner manifest entries**, CRC and SHA all verified locally; includes 16 native ZIPs, 63 stress core/recovery/diagnostic archives plus original frozen archive. All 16 native ZIPs already uploaded to https://drive.google.com/drive/folders/1ZWzwwMBSZgIRFmZppD9mCARXkpbDyh0i; Drive readback size, SHA256 and exact parent all match local ZIPs. `artifact-index.csv/json` provides per-archive SHA256, byte length, inner manifest entries, run+artifact direct URL and Drive location. `native-profile-index.csv` provides detailed per-profile metrics. Core closure ZIP contains all non-AV ZIPs (including all failed originals), locally generated JSON audits, reproducible scripts, actual PCM clips and highlights; 16 full native archives remain separately in same folder to avoid duplication. Reproduce new postprocessing by placing original CL1_AV_*.zip files beside cl1_stress_review/ and running `python cl1_stress_review/door_closure_audit.py`, `python cl1_stress_review/decode_input_tape.py`, `python cl1_stress_review/reset_intervals.py`, `python cl1_stress_review/verify_native.py` (see script args), and inspect combined JSON. Test scripts and workflows are retained on test branch, no production edits. SHA manifest covers closure package files; no claim that artifact links are permanent beyond repository retention. Historical B v2/HEALTH evidence: https://drive.google.com/file/d/1_2dsJ28sxM_Re1ez1mqM2cG-vhbg7fbV/view; existing prior versions and failed evidence left intact.

## 9. Recommendation and explicit remaining limitations
STRESS_PASS_WITH_LIMITATIONS. P0 respawn issue closed as measurement defect with raw exact bus proof. Minimum logical/video execution targets met. All required natural/directed tests performed to the documented coverage; natural minute12 aspiration not met despite extended tests; diagnostic minute cap and 99:59 pass, not natural evidence. No new blocking raster/timer/collision/state defect in observed scope. Do not silently upgrade status: exact new whole-phase CPU model maxima replay not qualified, no formal global WCET, prior absolute P1/HUD/vine sampling residuals open, 7-frame visibility gap and fatal birth sound overwrite/hidden contacts must be evaluated by humans, paired reference audio waveform differs. No full independent human audio/visual fairness/hardware test or exhaustive new HUD/slowdown checks. Keep CL1-B v3b frozen, submit separately authorized VERIFICATION and human/hardware review for MAIN's decision. No code change, ROM modification, PAL, merge or promotion.
