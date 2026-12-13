# THE CABIN – ROM DEVELOPMENT → MAIN
## STRICT IMPLEMENTATION GATE II – corrective Phase B review

2026-12-13. **PHASE_B_REWORK_REQUIRED / EXACT_TI_LINEAGE_FAIL / Q_TIMING_REGRESSION_CONFIRMED / DIAGNOSTIC_RASTER_REGRESSION / NO_PROMOTION / STOPP → MAIN.** Current order supersedes the earlier campaign: only read-only review of existing Q. D/L and integration from OPT III are experimental, not accepted; responsibility for the premature integration is acknowledged. No new or altered game ROM, no modification to game assembler, no Q rebase, no D/L/P4b/B9U/U/M/N/S/R/Defer implementation, no merge. This is development review, not independent verification.

## 1. Authority, archive identities and exact candidate
MAIN phase A [report](https://github.com/Odourman/The-Cabin-Atari2600/blob/1c5cecf082521eb35dda05fe85babfd62e38c7ce/development/vblank_phase_a/REPORT_TO_MAIN.md), frozen TI archive [Drive](https://drive.google.com/file/d/1VkIYr51fO38cOZULs7fa_UFGfzeWVxrH/view) SHA c6fab40f04818f0fd3b40dd5da643868af51d98087fcd0404116b3ce7e56a8d5. Experimental OPT III [commit](https://github.com/Odourman/The-Cabin-Atari2600/tree/057c39a57a0c42263d28e36b0c196b41bb165020/development/vblank_recovery_iii), [source](https://drive.google.com/file/d/1QcEH5DiXm4ZFihLtuzJVuZH6pXT-1x3L/view) SHA 19e177015ab44f6371548e8dda175ca725b5c89171d4565b2c4bfcb714f2d0fd, [technical](https://drive.google.com/file/d/1uvuRQ9Nnf97SlELx2Srbfz_SKbE_ZI6L/view) SHA e632e81528b52150502bdf9025ea42499011bdc3c64359a772a7db1616f1dad5. OPT II [takeover](https://drive.google.com/file/d/16hJawpchvBczqi5Xm3-luCNETRpw1qQM/view) SHA 1bceba1d8e4dde756bf218df4658f3e54007287e63d876b0650ec39be437ee88. Archive SHA and 2,284 manifest entries across phase A, takeover, source, technical, raw03/raw04 checked from actual bytes; no archive was altered.

| ROM (all NTSC F6 16384B) | SHA256 | Changed bytes vs frozen TI, banks 0/1/2/3 |
|---|---|---|
| OPT II | e1af5d05f5c10c8f45b2ed37ec924bc5618d1f955d76be04587d2a9ca17a870a | 0/0/0/599 |
| TI frozen | 602298c417f70cf99c2325f5feef20709be98d7b6ae71e6f8d15385542232223 | 0/0/0/0 |
| TI experimental | f859151719b759c1a43e93c12eb4950b709fd64e21114f2de7b45cc8651d52c8 | 0/0/0/321 |
| Q archived isolated | b67991e9c5367c8de4a248d7a9a751b98dac0248bbcb85bca26eae45be661d3c | 0/0/0/494 |
| OPT III experimental | 15c421e1ee1bdcc593fd1f8e8e18f5138017110f94a8470e3ed2407ccee52ba6 | 0/165/0/554 |

Q vs experimental TI differs by 193 bytes (bank3 FC08..FCFC). Frozen TI vs experimental TI differences 321 bytes (FC52..FEA4): prefix uses X/TAX/absolute,X vs Y/TAY/absolute,Y; same table data, different labels and fill EA vs 00. Q vs frozen TI differences FC08..FEA4; only game.inc differs in production source. D routine F39D and entry FEA5 fixed; bank1 incl L's RectService/CaptureHitIndex byte-identical. Fixed FEA5 onward identical. Q has both guards (dy<2 except heights24/25; normalized u+dy>=36, carry-inclusive CMP37) but is not built from exact frozen TI. No new build to conceal lineage issue. Experimental TI and frozen TI equal full modeled metrics on all 2352 rows and 57 old anchors, and native paired metrics/pixels/P1/audio values in new 113 mature records. Scope-limited equivalence, not identity or arbitrary-input proof. Previous Phase A 786240 executed lookups and 24000 full-routine cases per variant reused, as is experimental Q 98280 normalized bit proof vs OPT II, 34200 slower vs OPT II. Those are not fresh direct all-mask Q vs frozen TI tests. Preserve exact original variants and their full listings. No D/L in Q, but strict parent gate FAIL.

## 2. Old exact witnesses
57 actual OPT II anchors (52 closure, four RR3/predecessor, one original Normal) reexecuted in existing calibrated instruction model for OPT II and both TI and Q; base all128 RAM and both phase polls exact; protected117 RAM and ordered audio values match. New comparison also reads phase A TI and archived final Q native closure lanes (26 fixtures per mode); new native reruns of RR3/predecessor both modes and original Normal for TI and Q. All 57 key native results in both variants match model and actual128 RAM; native input readbacks same, fixture bytes same. Mature records across seven pairs =1564, excluding first 3 per lane. No protected RAM, RGB, P1, audio value/order, input, RIOT timeout or raster failures introduced here. No claim PCM equality. Original case Manual A2621→OPT I2317→OPT II2241→TI2241→Q2241 (Normal). Four ordinary replay frames slower by76; two closure frame26 instances slower 2317→2393. Q does not monotonically improve.

| Witness (both modes except original) | TI CPU/wait/elapsed | Q CPU/wait/elapsed |
|---|---|---|
| original frame1240 | 2131/110/2241 | 2145/96/2241 |
| RR3 monster | 2300/79/2379 | 2295/84/2379 |
| RR3 axe | 2431/114/2545 | 2426/119/2545 |
| timeout-history 11 | 2587/109/2696 | 2534/162/2696 |
| 13 | 2620/77/2697 | 2526/95/2621 |
| 14 | 2490/139/2629 | 2471/82/2553 |
| 15 | 2524/105/2629 | 2471/82/2553 |

Four old diagnostic overshoots per mode become two (11,13), no TIMINT bit7 in these current lanes; original historical 2772 had bit7 but OPT II already removed it. 36 previous local RR3 two-frame sequences rerun in model only; second-frame max 2629→2620, eight→two budget failures, zero new crossings; protected117 RAM retained in both phases. Not all 36 native. No further general reachability search.

## 3. Exact 2352-case diagnostic comparison (model)
Use archived raw128 states, input255, fire140 and switch63/127 from prior adversarial script. Run all 1176 per mode for frozen TI, experimental TI, Q (7056 full-frame instruction executions); protected117 and ordered audio registers/values match each other and archived integrated protected post. All full-frame timing metrics of both TI versions match per row. Model emulates CPU and WSYNC, not actual RIOT or TIA raster. Nominal 2752 crossing is model proxy only. Actual RIOT and raster in section4.

| metric | Normal TI→Q | Expert TI→Q | combined |
|---|---|---|---|
| maximum VBLANK | 3000→3000 | 3000→3000 | 3000→3000 |
| >2600 | 77→74 | 62→59 | 139→133 |
| newly crosses >2600 | 8 | 7 | 15 |
| repairs crossing | 11 | 10 | 21 |
| elapsed faster / same / slower | 279/699/198 | 280/715/181 | 559/1414/379 |
| CPU work slower | 672 | 672 | 1344 |
| >2752 nominal model | 33→32 | 27→25 | 60→57 |
| new >2752 proxy | 0 | 0 | 0 |

CPU work delta Q−TI -106..+28, elapsed -152..+76. Each mode zero lookup168 (no CPU slowdown), one lookup672 (336 CPU slower), two lookup336 (all CPU slower, 138 Normal and109 Expert elapsed slower). 15 new over-budget cases all double mask lookups. Actual old witness timing unaffected on some paths despite work savings due WSYNC. Max OS1301 in modeled set, no universal WCET. CSV, per-row JSON, raw input, work/waits and result provenance provided. Do not equate 15 new crossings with naturally reachable gameplay.

## 4. Fresh native isolation
Select all15 new crossings, previous32 selected cases per mode, highest Q VBLANK and largest positive work deltas, deduplicated by original mode/index: 40 Normal +43 Expert. Six fresh native lanes (frozen TI, experimental TI, Q, both modes), 58/61 frames per lane, 249 injected key records. Actual observer original SHA 2dac0a4ab1881030da14f75c9ee26ace08c153d95cda1ef1d0010b490f9b781c and Expert SHA f2b4c052d3aa52e24b6d0512cd088b86c5f4ee720def314b1c3ebedde3f80d74 restored exactly. All249 model/native first polls and all128 RAM match; each fixture readback exact; actual loaded ROM and complete marker; mature paired records113. No protected RAM, input readback or ordered audio value divergence. No subjective/PCM identity assertion. New native results reproduce all15 engineering-budget crossings. Native set intentionally biased to worst/new cases, not a population estimate.

| native key fixtures | Normal (40) | Expert (43) | combined |
|---|---|---|---|
| TI→Q >2600 | 17→24 | 18→25 | 35→49 |
| new/fixed budget | 8/1 | 7/0 | 15/1 |
| slower VBLANK | 18 | 17 | 35 |
| actual TIMINT bit7 | 15→15 | 16→15 | 31→30 |
| new bit7 | 0 | 0 | 0 |
| raster !=262 | 15→15 | 14→15 | 29→30 |
| newly bad raster | 0 | 1 | 1 |
| longer raster | 6 | 4 | 10 |
| shorter raster | 5 | 1 | 6 |
| absolute RGB/P1 changed | 11/11 | 5/5 | 16/16 |
| worst VB / lines TI→Q | 3000/265→3000/265 | 3000/265→3000/265 | same |

New bad raster: Expert original index3 anchor0 fallback/fallback, actual TI2772 with bit7 set but 262 lines, Q2848 bit7 set and 263 lines, same OS1261 and protected RAM/audio values, pixel and P1 differ. This is a new raster fault in an inherited timer-overrun state, not a newly created timeout. Other9 longer-raster cases 2924→3000, 264→265; all inherited timeout. No new native bit7 in selected domain. Bound2150 OS retained, max1520 across old witnesses, 1301 new fixtures. Stack ≤7 in the selected runs. Full per-frame polls/flags, RGB/P1 digests, raw images and PCM retained.

## 5. Documented invariant violations
All campaign states injected; no assertion of natural reachability. Report overlapping flags, not disjoint counts. Speed birth bound from C1SpeedBase (148+4*min(MinBin,14)+31, Expert +16; RunMode injected stable, mixed bit clear): at minute12 speed233 impossible in stable Normal (max227); 5 anchors, 840 Normal rows. Expert no speed-bound violation. Door-history constraint from original HEALTH [closure audit](https://github.com/Odourman/The-Cabin-Atari2600/tree/916dcb1824a63d8ff9bc3e57a0578038f6aaf753/analysis/final_technical_closure_i): fresh attack locks movement in preceding OS, previous pending select closes near door unless new spawn; tick207 and timer0, no such spawn consistent with snapshot. Girl95/54 and96/48 with open right door flag 336 per mode, condition under documented stable history, not standalone proof for all arbitrary histories. Source DoorX0/96, x distance<3, y32..56. Random SndA input not constrained by game: direct stores from PlaySfx lengths $43,$66,$6C,$EC and VineAudio $34/$64; decrement by UpdateSound then clear, InitGame clears. Necessary allowed set {0,30..34,40..43,60..6C,E0..EC} (hex, allows low nibble0 at intermediate boundary). 1004 Normal and1007 Expert outside. SndB while Dead=0 cannot exceed18 (other valid live channel1 writes length4/10/18; 48 death-only, reset clears); 489/466 exceed. No new natural claim from an unflagged sample: birth ages, RNG, position histories, previous hits, rank etc not exhaustively proved.

| flag | Normal | Expert | total |
|---|---:|---:|---:|
| stable-mode speed | 840 | 0 | 840 |
| door history | 336 | 336 | 672 |
| SndA outside allowed superset | 1004 | 1007 | 2011 |
| live SndB>18 | 489 | 466 | 955 |
| any of four | 1145 | 1118 | 2263 |
| none detected | 31 | 58 | 89 |

All15 new crossings flagged: six speed, nine door history, twelve SndA, eight SndB; overlaps; thirteen violate a sound constraint. Normal indices337/339/343/344/351/691/840/858, Expert171/175/336/340/347/358/850. New bad raster Expert3 flagged door, SndA A4 and SndB23. No state with all four checks clear newly exceeds2600, but eight of 89 unflagged still slower (four each mode), Expert179 worsens inherited 2621→2697. TI→Q old bad counts in unflagged subgroup 4→3. This is not a reachability proof or waiver of diagnostics. All exact IDs and flags in CSV/JSON. Three new crossings on corrected RR3 anchors5 (Normal840/858, Expert850) satisfy speed/door checks but fail sound constraints. Do not silently drop negative rows.

## 6. Toolchain, limitations and decision
Shared Drive V1 ZIP SHA b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b, X11 helper SHA 9f9ea24ba4455e2def84802a656775fabded7c90c19975fad296593804427c37. Inner archive checked. Fresh generic smoke attempts used shared X11 helper, kit manifest and native DASM smoke build pass, generic Gopher1800 pass, execution limits before overall smoke end. No fresh SMOKE_PASS claimed; actual earlier Phase A SMOKE_PASS re-read from hash-verified archive, earlier OPT III smoke qualification retained. No toolchain change. New native observer runs complete independently of generic smoke. No new game builds required or performed; frozen archived binaries only. No new general reachability search, no full new mask oracle, no complete hardware or independent VERIFICATION, no new ordinary longplay. Actual audio ordered values checked, raw PCM provided, no new sample-level audio phase analysis. Evidence includes negative outcomes, two incomplete generic smoke logs. All experiments held separate, no rebase or modification of TI/Q/OPT III.

**Recommendation:** current Q must not pass Phase B. Rework is preferable to promoting existing Q; preserve it as research only, frozen TI remains experimental reference. If MAIN later authorizes work, first insist exact frozen TI lineage and use a strict per-path guard/fallback budget; consider leaving TI without Q unless a justified design avoids the demonstrated full-mask pass overhead and passes isolated native tests. No reserve implementation or suggested patch is authorized now. D, L and all subsequent phases stay locked. No unconditional WCET or claim natural failure. STOPP → MAIN.

## Permanent corrective-review delivery
[Complete evidence ZIP](https://drive.google.com/file/d/1AvudJEhLNy2m-JS6oGqbs3xBbAjQl0Pr/view) — 27,385,112 bytes, 259 verified manifest records, SHA-256 `013d38772ddeec32a94b07993c45edbe26f569a4b84fe63163fe7721d19244ae`. Local archive re-read and Drive metadata matched exact hash/length. Includes original frozen reference ROM copies, model matrix, invariant flags, source diffs, full raw native new lanes, scripts, negative logs. [Drive folder](https://drive.google.com/drive/folders/1ZveUimacr49kXUrOrlg9Jl800k4XuY8k). Documentation-only branch from phase A; no game source or ROM changes. 
