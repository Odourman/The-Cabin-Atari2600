# THE CABIN — VIDEO & GAMEPLAY STRESS LAB II → MAIN XII

**Disposition: PASS_WITH_LIMITATIONS.** 2026-12-03. No product acceptance. Independent HEALTH, VERIFICATION, human/physical-console review remain separate. Issue 45 scope: https://github.com/Odourman/The-Cabin-Atari2600/issues/45.

## 1. Identity and authority

Frozen Z6 source `fb7839de5a20bbbf9a54022a9625d8d6d8f76cb7`, NTSC F6, 16,384 bytes, SHA-256 `f1b5b9db5010ef62dc71b0e7864cc9458bc5041e0c629577d9ebf35f4eed9e4c`. Native DASM double build and downloaded Drive ROM independently agree. Gopher2600 v0.55.0 600-frame regression passed. Stella 6.7.1 pinned `bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94`; instrumented emulator only, actual CPU/TIA execution, input-only natural play. Python 6502 model, FFmpeg and FFprobe verified in Actions; local Python/FFprobe independently verified downloaded artifacts. No local native emulator claim. No source/ROM edits, merge, PAL, promotion or hitbox fix; A2 and Z5 frozen. Test-only branch `test/z6-independent-stress-20261203` initial test commit `24950a3b57df621e28d7f660b508f102a32c9edd`; correction `af9d305599d0f55b69efe0b80b89fa3ba92fc0e9`; replay additions through `b57ac1f905a1165f08a48c05147786d07a4ccbce`.

## 2. Campaign and reproducibility

Main run https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47078453686: identity + 12 CPU jobs passed, 11/12 native jobs passed; vine-A P1 absolute gate failed but complete footage and all other audit products retained. 1,080,000 modelled logical frames, 986,249 active frames; 60 input runs across six distinct policies, both modes, seeds 17,43,91,137,211. A=Expert bit 1, B=Normal bit 0. 12 native runs at host speed 1.0, seed 17, 18,000 selected consecutive frames each (11–18,010), 216,000 selected frames; 216,360 raw records including warmup/tail; 3604.585992 s video, 3604.596 s audio; 113,184,000 selected 16-bit PCM samples. All 12 extended audits processed all selected frames; local ZIP CRC, 773 manifest entries, full raw/P1 gzip EOF, raw frame hashes, frame counter, 262 scanlines, 524 samples/frame, PCM peak/trim, MP4 decoded frame counts and A/V durations verified independently. Eight active startup frames of vine-A in Normal before switch to Expert; all other active frames match requested mode. Failed artifacts preserved. Automated analysis of every selected frame and PCM sample, not human viewing/listening to all footage.

CPU phases use actual assembled routines with modelled registers and no TIA; native frame audit uses authentic TIA object mask and protected state. Directed fixtures and accelerated replay not counted toward natural coverage. CPU mask projection originally incorrectly used P1 odd-row sampling for P0; corrected in test-only commit and all archived contact RAM reprocessed locally (`cpu_analysis.py`, `corrected-contact-witnesses.json`). Original sampled values superseded; logical assertions and input outcomes unchanged. No production modification.

## 3. CPU gameplay results

Each row aggregates five 18,000-frame runs. Median is completed rounds; max includes active round. Rates and full seed-level metrics in cpu-summary.json and CPU archives.

|Policy|Mode|Active frames|Deaths|Median s|Max s|Door closes|Spawns|Double occupancy %|Rank cuts|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|balanced|A|80240|122|8.0|54|26|292|9.26|100|
|balanced|B|80461|120|8.0|68|28|287|10.56|114|
|combat|A|86320|46|20.5|85|33|488|8.79|229|
|combat|B|87200|35|29|205|27|419|5.15|281|
|door|A|85280|59|9|137|167|291|3.79|530|
|door|B|83772|78|8.0|61|145|272|2.58|476|
|evasion|A|77440|157|7|15|55|277|11.23|0|
|evasion|B|77440|157|7|15|55|277|11.23|0|
|open|A|80000|125|7|37|0|297|12.15|78|
|open|B|79776|128|7.5|36|0|277|11.14|64|
|vine|A|83840|77|16|41|25|419|17.01|870|
|vine|B|84480|69|16|72|12|373|17.87|918|

CPU totals: 99,620 locked frames, 3,969 spawns, 2,193 kills, 3,660 rank cuts, 12,472 rank hits, 120,645 growth events, 1,170 record/reset checks, 1,173 deaths. Maximum game cycles 1,599. Longest 205 s (combat Normal). No modelled logical assertion failures. Door vs open: Normal deaths 78 vs 128 and Expert 59 vs 125; 10/10 matched mode/seed pairs lower deaths and higher max survival. Double occupancy Normal 2.58% vs 11.14%; Expert 3.79% vs 12.15%. Deaths per active minute 3.352 vs 5.776 and 2.491 vs 5.625 respectively. Doors offer real tactical utility; policies differ in movement and targeting, so not isolated causal estimates. Offensive combat strongest median; pacifist evasion weak. No proof of exploit absence or human difficulty. STRESS LAB I C1 1,080,000 logical / 997,033 active, max 245 s, 1,039 lethal contacts; earlier C1 door benefit corroborated. Do not equate different dimensions/agent tuning with causal regressions.

## 4. Native profile table

Each row 18,000 frames, 9,432,000 PCM samples, 300.382166 s. Absolute P1 gate FAIL only vine-A. All other extended gates passed.

|Profile|Max survival s|Deaths|Resets|Monster frames|Extra P1 pixels/frames|Doors|Cuts|Spawns|Kills|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|BALANCED_A|15|24|24|13416|0/0|3|12|45|20|
|BALANCED_B|64|17|16|12805|0/0|2|41|50|31|
|COMBAT_A|130|6|6|9317|0/0|4|62|99|92|
|COMBAT_B|60|8|8|9042|0/0|6|49|80|72|
|DOOR_A|71|15|15|9752|0/0|24|83|43|29|
|DOOR_B|82|7|7|7480|0/0|37|125|47|40|
|EVASION_A|17|25|25|14146|0/0|0|0|37|0|
|EVASION_B|18|25|25|14149|0/0|0|0|37|0|
|OPEN_A|14|26|26|13643|0/0|0|4|44|15|
|OPEN_B|29|26|26|13126|0/0|0|14|44|16|
|VINE_A|33|14|14|8831|14/3|1|171|81|56|
|VINE_B|35|11|11|7909|0/0|4|185|72|57|

Native totals: 204 deaths, 203 record-preserving resets, 32 record updates, 679 spawns, 428 kills, 746 cuts, 81 door closures. Native longest 130 s (combat Expert). All four door states observed; 343 respawn timing checks within [-31,0] frame phase. Door utility corroborated: Normal door 7 deaths vs open 26; Expert door 15 vs open 26. Six paired historical policies vs C1 not controlled for altered geometry; do not infer direct balance causation.

## 5. Collision fairness — independent geometry and actual contact

Z6 differs from frozen Z5 by 6 bytes and A2 by 10 bytes solely in sprite tables. Same 8x16 collision envelope (monster x+5..12), same 8x12 P0, scale 2 and actual sampled rows. Ideal geometry 2,212/9,720 empty logical body contacts (Z5 2,034; A2 2,136). Independent sampled raster model across 772,920 logical body cases: A2 174,820 empty, Z5 166,156, Z6 179,452. Z6 vs Z5 +15,012 new empty and 1,716 recovered; 924 new outside-envelope overlaps but 1,920 removed (total 7,020 vs 8,016). Axe uses logical 8x8 rectangle (not an exact simultaneous rendered mask): 112,980 cases, A2 9,956 empty, Z5 8,932, Z6 9,924; vs Z5 +992 new, zero recovered. These are geometric state counts, not occurrence frequencies or human unfairness proof. Collision logic unchanged.

|Dataset|Version|Overlap 0|Adjacent 1|Gap 2|Gap 3|Gap 4|
|---|---|---:|---:|---:|---:|---:|
|CPU lethal actor contacts|A2|483|529|151|6|4|
|CPU lethal actor contacts|Z5|496|621|46|6|4|
|CPU lethal actor contacts|Z6|446|656|61|6|4|
|Native actual Contact reconstruction|A2|82|80|40|2|0|
|Native actual Contact reconstruction|Z5|83|100|19|2|0|
|Native actual Contact reconstruction|Z6|67|115|20|2|0|

CPU 1,173 lethal actor contacts, Z6 vs Z5 54 new empty / 4 recovered; vs A2 54 new / 17 recovered. Native 204 deaths × 3 ROMs = 612 matched actual Contact-phase reconstructions, all persistent states and logical outcomes agree. Z6 vs Z5 16 new empty, none recovered, all adjacent (gap=1, not a fully empty pixel). A2 vs Z6 16 new / 1 recovered. Exact witness: balanced Expert seed211 CPU frame15624 girl(50,88), monster(49,73), Z6 gap2 vs A2/Z5 overlap. Natural balanced Expert frame2192 girl(96,11), monster(84,12), Z6 gap1 vs A2/Z5 overlap. Real native clip and separately labelled projected contact diagram supplied; actual sprite rendering precedes movement/contact, not identical to projected instantaneous pose. Modelled outside-envelope case girl(40,16) idle, monster(34,0) pose6 no flip: Z6 visible overlap, logical noncontact, Z5/A2 no visible overlap. Actual sampled mask reconstruction uses P0 contiguous rows; P1 odd row repetition and hinge. Severity: measurable geometry degradation vs Z5; player-visible potential, no evidence of changed logical behavior; no new native gap >=2 relative to Z5 among recorded contacts. CPU witness demonstrates separation possible. Recommend preserve Z5 as strongest fairness alternative and MAIN explicitly adjudicate user's visual preference vs fairness. No hitbox or art change authorised.

Previous paired native baseline 18,000 matched frames each A2/Z5/Z6, verified separately: protected RAM/cycles equal; A2 vs Z6 117,321 changed pixels, Z5 vs Z6 65,861, none outside actual P1 union, none nonmonster, zero lost scheduled visibility. 12 old deaths × 3 variants matched by separate run https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47079560248. New contacts waves https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47080573714 and https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47082256713 (all 12 passed). No natural replays counted twice.

## 6. Raster, sprite, flimmer, controls

216,000 selected frames at 262 scanlines each. 133,616 scheduled monster frames all visible; all 4 pose/direction combinations. Actual object-mask spans 87,126×14, 46,029×16, 458×18, three anomalous 151/157-line extents due to distant extra pixels (not literal tall monsters). 125,446 differ from ideal unsampled geometry; existing odd-row/hinge sampling accounts for nominal variation. Max consecutive invisible slots 3/4 frames (about 50/67 ms), P1 duty 66,278/80,850 and 67,338/81,680; two-monster cadence/swing contention expected. No lost scheduled monster, nonblack unoccluded, or empty P1 mask pixels. Prior clean paired A2/Z5/Z6 identical height counts 6,284/2,074/51 (14/16/18). Historical A2 anomalous tapes Z1 and Z3 replayed on Z6: 18,000 each, 6 frames/24 extra pixels and 2 frames/16 extra pixels respectively, exact pixel-level residual equality, no new outside-expected difference, state and PCM equal. Old absolute failures remain inherited, not repaired. Run https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47081260720.

**New absolute gate failure:** vine Expert frames 11806 (x36,y71 pose1), 14996 (x28,y76 pose0), 15000 (x29,y76 pose0), 1/7/6 extra P1 pixels outside floor, total 14. Full artifacts retained. 
Matched A2 replay results: {"frames": 18000, "base_extra": 14, "candidate_extra": 14, "base_missing": 0, "candidate_missing": 0, "extra_diff": 0, "missing_diff": 0, "visible_outside_expected": 0, "base_residual_frames": 3, "new_residual_frames": 3}; exact coordinates in supplemental archive. Run https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47081997211. Absolute gate remains failed; no blanket PASS.

P0 185,055 verified live frames, 0 mismatches; 19,932 locked frames 0 movement and walking discrepancies, 3,327 FIRE direction observations all eight, 17,133 scheduled axe frames no width>8. Native pulse-policy coverage did not exercise eligible release/cooldown gaps (0 new eligible release moves). Previous exact Z6 matched native 4,887 lock frames, 2,265 cooldown-gap locks, 101 eligible release moves, no lock motion; new CPU strict fixtures 8,762 locked, 9,026 input oracle frames, 112 first eligible motion, 108 long holds, 1,890 cooldown swings, 818 attack onsets. Separate fixtures verify axes, fractional lock, asynchronous latch and repress. All four door panels, 78,299,256 checked pixels no mismatch, 91,320 inherited hinge seam pixels permitted; 89,073,787 green rank pixels, zero brown rank/green wall/unexplained wall pixels; 15/16 near-side paths naturally covered (path10 not observed in native). Directed 2,240 damage transactions, 672 destruction, 1,600 rank drag, 128 regrowth, 32 growth persistence. 22,428 body positions, 16,728 axe positions, 69,064 axe clipping, 648 render cases, 5,408 edge steps, 4,096 swept contact, 1,146 slowed cases; phase VBlank 2396/2600, overscan1690/2150, visible 76/76, stack 6 bytes observed, 98,500 sprite guard reads. 16,257 result pixels frames exact, all 203 completed resets preserve records, 32 updates; directed cold reset, mode split, aborted death and clock99:59. No subjective animation/physical hardware verdict.

## 7. Progression and audio

7,650 spawn samples and 15,300 delay samples across 30 mode/minute groups ×255 seeds, 1,024 closure saturation checks. Average HP 1.8627 at min0, 1.8902 at1, 2.0471 at6, 2.2353 at12/13/99. Average speed 121.6235,129.6235,169.6235,217.6235,217.6235,217.6235; range 90–153 at0,186–249 at12. Progression caps at12. Normal open6–13 and closed14–29 ticks, Expert4–11/12–27; +10 ticks on closure (~5.34s), frozen live. Natural longest 3:25 CPU, 2:10 native, later minutes fixture-only. No claim of natural 12-minute survival. Audio: 113,184,000 PCM samples, peak18,724, zero clips, 183,583 live volume frames, 158,760 silent live frames. 3,327 hit, 742 spawn, 204 death and 100 door register events; event counts not identical to gameplay counts because audio transitions. Original TIA register pairs only, no music/bass. Previous matched A2/Z5/Z6 9,432,000 samples per ROM byte-identical SHA256 b4061353eeada8522b64ebe4f0fa8697dde4bd647334cb1a054a5e60fc05d853. Historical corner replays same PCM. No production audio changes. All selected frame/PCM manifests, full raw gzip streams and decoded MP4 counts validated; algorithms do not certify subjective sound quality.

## 8. MAIN decision recommendation

Retain frozen Z6 as provisional visual candidate, Z5 as fairness-preferred alternative and A2 reserve. Full stress coverage reached, 11/12 absolute native jobs PASS, one absolute P1 residual failure retained. Inherited P1 and seam limitations not fixed. Explicit MAIN decision required for visual/fairness trade-off and raster residual acceptance; independent HEALTH and VERIFICATION only on separate authorisation. No product acceptance. Do not repair, merge, promote, or convert to PAL. Human review and physical console tests not performed.

## 9. Evidence index

Project Drive: https://drive.google.com/drive/folders/1lFCa3DNVP8orhC3-2Sn_ZLM-RlO3P5N6

Primary CI https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47078453686; prior development reference https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47065372066; A2 outlier originals https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46992186394 and recovery https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46993840875; C1 STRESS LAB I report https://github.com/Odourman/The-Cabin-Atari2600/blob/619a74c5b8c9292ea9591e587e367f542e366640/verification/c1_stress/REPORT_MAIN_XII.md.

Core ZIP includes frozen ROM, exact build/CPU/fixture results and reference archives, independent scripts, masks/geometry summaries. Twelve native ZIPs include input, actual PCM, MP4, full raw streams, CSVs, logs and images. Supplement ZIP includes all new Contact replay archives, historical and new differential raster replay archives when available, aggregate summaries, scripts and witnesses. SHA-256 index accompanies all packages. Original failure retained.
