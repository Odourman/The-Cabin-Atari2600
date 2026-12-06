# THE CABIN – VERIFICATION H5B → MAIN XIII

2026-12-06. Disposition: **FAIL** (strict TIA gate; no waiver), with substantial PASS subgates and unresolved coverage. Not a new ROM, no H6, no balance changes, no merge, no promotion. CAL8B, H4, H5B remain frozen.

## Authority and identity
Work order MAIN XIII in current conversation; Project Sources 00–07 (historical snapshot, later MAIN work order controls). HEALTH report pinned at 31eb11c5bbb586264bda46ef2136f6378e693e2e, development/cal8b_health_h5/REPORT_TO_MAIN_XIII.md. H4 report at 8d0aa788604ef29dcf453ffe63c75cd6b66e1036, verification/cal8b_h4/REPORT.md. Drive CAL8B and H5B source and ROM, HEALTH evidence and prior GAMEPLAY STRESS evidence. Readback SHA-256 and exact native DASM builds:
- CAL8B d21b2395707df357815db17c08417f669c93ceb5c42084974e55783490b117f0
- H4 d2700358b228bead2501c3a816373f5ee776edb996094cba5e1db82f61392157
- H5B 2f580c04dc607fd5d2760a34bf135ef178fd9d54563bf90c2ce6ceb86b95dd0f
- 16,384 bytes F6 each. Native DASM builds byte-identical. Approved shared kit b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b, X11 helper 9f9ea24ba4455e2def84802a656775fabded7c90c19975fad296593804427c37. Actual SMOKE_PASS. HEALTH evidence aa96f5dff0eb8ac1c999ea2560b90ae10f582066659a05501dd53fc742340813; prior stress evidence a8f5f36afb115274c8a431afb0351c17a1bebae90b923014a01634e7bfa542b8. Historical native observer not newly built; local stock debugger and separate presentation capture were used.

## New natural stock Stella replays
Controller-only archived input tapes, no injected game state. Three arms CAL8B, H5B, CAL8B repeat; match all 117 nonstack bytes and input boundary state on every checkpoint. Exact start state locked. Inputs received at boundary, not a per-read receipt. Normal0 starts Tick0, Expert-long Tick1; additional Normal Tick1 phase variation is same tape, not independent input corpus. Negative controls mutate copied RAM/ROM/tape (not originals) and detect differences. Initial failed phase comparison retained; do not normalize it into PASS.

| Scenario | Frames per arm | Active H5B | Both-live H5B | Longest both-live | Spawns | HP decreases | Kills | Min same-round arrival gap | Max minute |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Normal0 | 11587 | 11586 | 76 | 58 | 52 | 97 | 51 | 95 | 3 |
| Expert-long | 7200 | 7200 | 182 | 50 | 68 | 115 | 67 | 95 | 2 |
| Normal phase variant | 11587 | 7117 | 0 | 0 | 25 | 0 | 0 | n/a (no two arrivals in same live round) | 0 |

30,374 cross-ROM paired frame steps, 91,122 actual emulator steps including same-ROM repeats. 18,787 paired frame steps in the two intended tape phases (56,361 steps including repeat). 258 natural dual-live snapshots per ROM in intended phases, not routine counts. 95-frame observed minimum same-round arrival gap in both modes. Normal/Expert 97/115 stun increases; numeric knock value increases one each (not full knockback movement oracle); no door closure in either. Max rank lengths 48/44 observed, zero both-vines-full dual snapshots, zero dual minute transition; 3/2 minute transitions total. No natural after minute 14. Full scenario/arrival lists and hashes in results/INDEPENDENT_AUDIT.json. No complete million-frame campaign. Exclude video delta counts and injected/model trials from natural exact comparison corpus.

## Actual natural routine execution
Fresh natural Expert replay to checkpoint 800, then stock debugger breakpoint at overscan entry, restore controller pins after debugger run, collect actual PC and bank per stop. Frame 801 matched exact pre/post 117-byte checkpoints. H5Gate bank3 F877=1; H5Dual bank2 F023=1; H5MonsterAlive F12C=2; H5Chase F154=2. Other named routines not reached in this one frame. First attempt failed post-state due to controller pin mismatch after run; retained; corrected replay passes. No all-corpus call counts. No claim that all 258 snapshots take every critical branch.

## Directed timing (new actual Stella debugger measurements)
Explicit diagnostic RAM injection, exact 117-byte readback, timer PC FDA9/bank2 to poll PC F633/bank3. CPU-cycle delta and frame-relative delta agree; poll RAM identical across all three ROMs. Following raster shown.

| Witness | CAL8B cycles/lines | H4 cycles/lines | H5B cycles/lines |
|---|---|---|---|
| Prior 2335 witness | 2335/403 | 2274/454 | 1962/262 |
| More severe peak | 2453/305 | 2368/375 | 2030/262 |

Both H5B directed overscan tests PASS <=2150 and <=2050; minimum observed margins 120 and 20 cycles. Diagnostic reachability not established, no proven WCET. VB <=2600, visible <=76, stack <=11, universal steady 262 not independently proven across new natural corpus. Prior HEALTH archived diagnostic measured VB1579, OS1821, stack7, 13 stable frames 262, initial 29 lines; these are not new execution results. No general timing waiver.

## Injection readback recovery
Previous failed H4 anchor showed B4/BC/E3 0x1f read as 0x0f. Explicit decimal notation (#31) instead of hex in Stella yields exact 117-byte readback of anchor 800. New anchored diagnostic replay 600 frames per arm, 60 sampled checkpoints identical. Not natural reachability; parser's internal root cause not independently established.

## Independent audit of archived HEALTH native trace (not new emulator runs)
First 14 captured frame intervals; loaded ROM SHA and exact archived input receipts checked, full raw archive manifest verified. Same-ROM TIA trace identical; strict cross-ROM trace FAIL: frame11 reg1=2 at cycle201038→201035 (colorclock204→195), reg2=2 at 201041→201038 (213→204); frame12 reg1=2 220947→220952 (195→210), reg2=2 220950→220955 (204→219). Both WSYNC strobes remain in same raster line, latest at colorclock219 of228, leaves9 color clocks. Following VSYNC=2 at 201049 / 220961 (colorclock9), identical. Earlier VBLANK=2 persists; no change in VBLANK bits including paddle/trigger semantics. No other TIA write difference in these captured intervals. Indexed frames and sprite masks identical; first6869 actual PCM s16 samples identical SHA514d5abc1552dae6fac42e6811d86f86c135b1a4dd089def9953e52e20138c39; audio writes, latches, RAM, reset snapshots equal. Only captured prefix counted, callback tail excluded. Bank event count changes 20→16,18→14. Historical precise RTS dummy read bank2 PC FFBB phys122F at +6 logged, no blanket exemption. Full bus semantics, stack and temporary RAM lifetimes open.

Propose to MAIN only: accept a redundant VBLANK write of unchanged complete register value plus same-row WSYNC provided next raster deadline, VSYNC, subsequent writes, pixels, latches and audio remain identical. Keep strict result separately FAIL. Proposal not authorized. Cannot promote candidate.

## Video evidence
Separate adaptive camper Expert natural gameplay on exact H5B, stock Stella, no injected state. 7201 tick-derived elapsed estimate; 3508 recorded presentation checkpoints, 97 actual observed both-live presentations (200 frame-hold weighted estimate, not exact frame count). 68 observed arrivals, 66 kills, no deaths, about 2 minutes. Accelerated presentation at speed4, 1–8 game-tick intervals, duplicated held presentation frames, actual SDL callback PCM 44.1k stereo float (10,599,116 samples across channels; nonzero 10,300,690). AAC mux for delivery. Not qualified per-read input/timing comparison; 3095/3507 input checks, sample gaps and interpolation/hold limitation; no exact Anti-Sync measurement from this video. First failed presentation tape replay had no dual, retained logs, not offered as qualifying video. Do not equate capture/weighted ticks with exact emulated frame corpus.

## Gates and disposition
ROM identity/native build/official smoke PASS; natural RAM-equivalence and same-ROM replay PASS in sampled corpus; both modes natural dual PASS limited; observed Anti-Sync >=95 PASS limited; directed historical overscan PASS; exact diagnostic readback PASS; specific native routine witness PASS limited. Strict TIA FAIL; functional TIA ACCEPTANCE PROPOSED, not authorized. Full VB/visible/stack/scanline timing, comprehensive PCM/graphics/mask/collision/reset equivalence in fresh dual natural runs, full bus and RAM liveness, global WCET, fully grown dual, dual minute transition, naturally late >14, independent varied seeds and million-frame campaign NOT CLOSED. Inherited canon differences not independently adjudicated: later calibration decisions must be checked before interpreting historical spec arrival timing. No regression in compared RAM states, not proof of global equivalence. SDL headers and direct local network access unavailable for fresh native instrumented Stella build; stock debugger and prior raw audit used. No ROM modified. Preserve candidate and request independent native trace coverage before promotion. Overall FAIL due to strict gate; STOPP → MAIN XIII.
