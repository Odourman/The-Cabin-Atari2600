# THE CABIN – GOLDEN RATIO BALANCE LAB II
## Experimental ROM implementation and qualification — 2026-12-07

Disposition: **EXPERIMENTAL_ROM_PLAYTEST_RECOMMENDATION_WITH_LIMITATIONS**. Prefer R16A1N4 in Normal for human comparison with R16 (less compressed Anti-Sync floor); R16A1 remains a comparison candidate. No confirmed global optimum, no independent VERIFICATION, no human or physical-console test, no release promotion. HUMAN PLAYTEST HOLD applies to release. H5B-C1 remains frozen. Authorized only by the user's continuation after the explicit LAB II proposal. No H6, merge or PAL.

## Authority and provenance
- LAB I: https://github.com/Odourman/The-Cabin-Atari2600/blob/8ee374bdf606f15e8d6540e0184a03c11e671328/analysis/golden_ratio_lab_i/REPORT.md ; exact evidence SHA-256 73f122a8b883cedf2352fa6c78d8c6da7f5f15c5e139d9f923ff8a386f55f2fe, Drive 1od7IGs6K-fus0R7aEvJ1S5DMS2Yo24Ns. Parameters taken from pressure_holdout_design.json, not inferred from label. Previous C1 independent acceptance with limitations: https://github.com/Odourman/The-Cabin-Atari2600/blob/5580f90dc60967f7f8abccd39b1238fd88258e31/verification/h5b_c1_final/recovery/FINAL_RECOVERY_REPORT.md
- H5B-C1 NTSC F6 16384 byte SHA-256 fd09e1de7392fdd85a28d97d989ed5b9299b436a5704935ea3435d491b6b3b32, frozen source d722009451325609d80f33bb55d1c6ce2a9e6b5f310a407bf18b512f7e126024. Verified Drive identities, fresh original native DASM in LAB I, no writes to these originals.
- Approved ATARI2600 TOOLCHAIN V1 ZIP b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b; shared X11 script 9f9ea24ba4455e2def84802a656775fabded7c90c19975fad296593804427c37. Current run smoke.rc=0 and literal SMOKE_PASS. DASM 2.20.14.1, stock Stella 6.7.1, Gopher 0.55.0. No new toolchain installation. Gopher candidate regression each 1800 frames; total 4 successes includes one shared-kit smoke case.

## Actual binary delta
| Name | SHA-256 |
|---|---|
| R16 | 0d95a4dcb2f3185f8512828459565b54dff720689d01886f2646547e2fb1f8e1 |
| R16A1 | fb8120ffd65b91570f45507352c08647ddb836c761cda0d6c04dce49c79f8418 |
| R16A1N4 | fc445a4258cf7fb35ad759ed6e750aa73f7ef5ceee4a03cc0863127672314ba3 |
Each 16384 bytes, native DASM, 99 changed bytes relative to C1 (bank 0:0, 1:0, 2:2, 3:97). All pre-existing symbols keep original addresses. Only game.inc, h5_dual.inc, result.inc changed; helper in prior alignment padding F8B6..F8FF. No new permanent RAM or bank dispatch. Exact per-byte offsets in identity.json and all source patches included.

| Parameter | C1 | R16 | R16A1 | R16A1N4 |
|---|---|---|---|---|
| Cooldown applies to fire edges and held FIRE | no | yes | yes | yes |
| Cool frames | 14 (held) |16|16|16|
| Nonlethal stun initial counter |10|6|6|6|
| Knockback counter |3|2|2|2|
| Close-while-counting bonus ticks |14|22|22|22|
| Normal both-open timer ticks |8..15|3..6|3..4|4..5|
| Expert both-open timer ticks |4|2|3|3|
| Both-open Anti-Sync slot floors |3,4|2,3|1,2|1,2|
Otherwise original open and closed waits and Anti-Sync 3,4 apply. Conditional based on actual DoorOpen flags at call, prior to EnterMonster. Anti-Sync floor clamping only applies to nonzero other timer, does not impose a new universal arrival-gap guarantee. RNG calls preserved. FireSampled fresh edge tests Cool rather than PrevFire, preserves automatic repeat at ready; swing and attack geometry unchanged. Nonlethal hit stun and both actor paths adjusted together. All door art, render instructions and sound tables and PlaySfx remain byte-identical; door-close audio event definition intact. Event spacing and sound priority interactions can differ because gameplay changes; no cross-variant whole-waveform equivalence claim. Monster base speed/HP, girl base speed, vine paths and growth, collision rules and scoring unmodified. H5Dual architecture retained.

## Model-to-assembled validation
96 paired primary rollouts (BASE + 3 candidates, both modes, styles mobile center/oracle center/mixed/held door, three seeds, capped 18000 steps). 791,690 actual assembled CPU gameplay steps and separately 791,690 matched hooked-model steps, exact persistent fields and controller tape on all completed steps. 1212 sampled full-model frames, no persistent mismatch; maxima VB1933 OS1400 visible76/192 lines stack7. Bounded CPU model is not native raster or TIA. In actual machine-code fast model hooks disabled except observation; no synthetic gameplay replacement. Previous LAB I dependency and original CPU core retained.

Additional robustness: 896 rollouts, 4,572,298 primary assembled-model steps, paired 16-seed cohort, 7 profiles/ablations × two modes × four ROMs. Seeds selected from previous LAB I reserve, not independently new human samples. See robustness.jsonl. Survival at 300 seconds:
| Mode and profile | C1 | R16 | R16A1 | R16A1N4 |
|---|---:|---:|---:|---:|
| Normal adaptive no doors |16/16|0/16|0/16|0/16|
| Normal mixed no doors, 6f delay |10/16|0/16|0/16|0/16|
| Normal mixed intact, 6f delay |12/16|12/16|12/16|13/16|
| Normal mixed intact, 12f delay |0/16|3/16|3/16|3/16|
| Expert adaptive no doors |16/16|0/16|0/16|0/16|
| Expert mixed no doors, 6f |4/16|0/16|0/16|0/16|
| Expert mixed intact, 6f |9/16|9/16|9/16|9/16|
| Expert mixed intact, 12f |0/16|0/16|0/16|0/16|
All mixed 18f, novice/regular profiles failed five-minute criterion even in BASE. No claim these are empirically calibrated human profiles. Door ablation excludes deliberate closure, penalty near door; not optimal-policy proof. No candidate survivor without door visits in these rounds. LAB I 59-seed holdout remains separate; R16A1N4 selected as promising, not statistically established superiority over R16/R16A1. Agent behavior depends on timing. 0/16 is not proof of zero probability. User's goal of discouraging center defense supported in tested profiles, not guaranteed for all players.

## Native tests
12 stock Stella controller-only natural runs, 119,976 actual frame steps, 2005 checkpoint comparisons of persistent game state and sampled input pins, no mismatch. Each mode/style/variant one actual startup with seed label203, not same exact state in all arms (e.g. R16A1 Expert mixed starts Tick0, N4 Tick1). Do not attribute differing Expert results to Normal-only timer constant. Times nominal 60fps; cap 18000 steps.
| ROM | Normal center | Normal mixed | Expert center | Expert mixed |
|---|---:|---:|---:|---:|
| R16 |15050 died|18000 alive|9314 died|11258 died|
| R16A1 |3903 died|16646 died|4228 died|11258 died|
| R16A1N4 |4693 died|18000 alive|4229 died|3397 died|
Full model states and controller tapes, actual checkpoint dumps as parsed JSON, results and scripts retained. No actual 5-minute Expert success in these selected stock mixed runs. R16A1N4 best Normal playtest lead; Expert needs human evaluation and possibly further matched-phase experiment. R16 is an alternative, not a proven better Expert.

Four historic synthetic timing fixtures on each candidate (12 actual stock debugger tests), exact RAM fixture readback, OS1821/1853/1962/2030 unchanged, VB1563/1107/1715/1715, following 262 lines. All 30,928 isolated CPU routine tests including BASE (7,732 each; 23,196 across candidates) match expected outcomes: SetDoorWait 4080, AntiSync 2048, DoorTouch 1536, FireSampled68 per arm. SetDoorWait/AntiSync longest isolated candidate cycles68/49 including harness, increased from56/30; cannot infer global timing from sample maxima. RNG and unaffected timer values preserved. 888 model branches from 148 closure states of the native-validated planned trajectories, latency0/6/12/18/24/30 frames then move inward16 pixels. All escape, no death or same door reopening before exit. Maximum 54f N4 (43 other variants); 840/888 branches had no other active monster, 48 had one; this is a limited directed feasibility check, not a general fairness guarantee. No hidden penalty/death mechanism introduced.

## Instrumented native capture and video
Recovered previously CI-qualified observer from run47698753613 artifact16007783836, ZIP 91fcd5ecea6ec5a1955dd259b33540fa9d8ebe2b4717e77611ae8b31ff28ed1e; executable hash verified against original manifest. Manifest has omitted cache files from transport; not full artifact requalification. New R16A1N4 99-frame held/pulse/identical-replay controls: 6 attacks in both 96-frame input windows, exact same-ROM pulse repeat TIA/poll/latch/RIOT trace, actual framebuffer, mask, PCM prefix and input receipt. Earlier frozen C1 native 7 vs48 attacks in LAB I. This establishes attack initiation cadence, not hit cadence. Short observer probe 20 intervals retained.

R16A1N4 Normal mixed, 18003 actual native intervals incl 3 startup, exactly 18000 mature frames, continuous PCM, actual planned state checks: 0 persistent mismatches. 32 door closures, 33 arrivals and kills, 26 dual-live frames, minimum observed gap95 on this active trajectory, movement 63.13684%, alive at minute5. 209 rank cuts (game counter). All 18000 mature intervals 262 lines/19912 cycles/524 samples. Actual observer: VB1705, OS1326, stack6; 3,456,000 observed visible WSYNC/resume pairs (192 each), max work and resume gap76 cycles, 25,243,951 TIA writes, full latch records 18003. 671 individually logged fourth-cycle hole reads classified (659 known bank1 indexed LDA at F085/F0AE; 12 bank2 branch F31B), 12 raw guard flags preserved, no unclassified hole in captured trace. Original raw flags not erased. No errors in native audit. Directed OS2030 maximum across actual selected witnesses; no new universal maximum proof. Baseline C1 historical verification is not inherited.

Video actual indexed buffer and mixed emulator PCM, 18000 consecutive captured frames, 300.382 s, 9,432,000 source PCM samples mono 31400 Hz, original PCM SHA-256 25f5658505f31543e73743fa6733dd207b6cd4a28bec6aad910cfb4b5c96f0b2. H264/AAC presentation at native cadence; canonical Stella NTSC palette, corrected unused palette index, decoded fully. No simulated frames or fabricated sound. Earlier SDL presentation capture only 30s and had input/held-frame limitations; retained as failed method, not counted as qualifying video or used for main recommendation. No human listening or hardware playback test.

## Remaining gates and recommendation
- Native builds / exact ROM delta / official smoke: PASS.
- Attack cadence / isolated rule checks / model correspondence: PASS in observed scope.
- Native natural replay / targeted timing and N4 long raster and PCM capture: PASS in tested scope.
- Full native cross-candidate long coverage, late-game 1HP arrivals and new adversarial maximum, exhaustive reachability/fairness, full same-ROM long repeat for all variants: OPEN. No cross-ROM full TIA equivalence required for intentionally changed game behavior; no new strict all-scope PASS claimed. Human reaction time >=200ms remains concerning; novices fail even baseline in tested policies. New exact timing and independently qualified real-world balance pending.
- Prefer N4 for Normal trial, R16 for comparison with looser floor. Do not select solely on short Expert replay or claim strongest mathematical optimum. If human tests show undue difficulty, separate authorization to investigate intermediate/less compressed pressure and response margins. Do not alter door art/audio, HP distribution, movement or original frozen C1. No more automatic implementation authorized beyond these three experiments.

## Reproduction
Archive has actual full source snapshots, exact patches, ROMs, symbols, tests and raw results. See README_REPRODUCE.md. Full native trace/PCM/frames/masks/input separate raw ZIP. Verify hashes before use. Current GitHub analysis-derived experiment branch carries report, patch(es), linked source/ROM/raw archives; production branches remain untouched. STOPP → MAIN XIII.

## Permanent publication
Drive folder: https://drive.google.com/drive/folders/1hRQcSdtNPOL94Zj-p4tqTMnE_bBMJUg8
| File | Drive ID | SHA-256 |
|---|---|---|
| R16 ROM | 1tYmp8gN4o-hKU2Amny0hjGI07Ryp4usj | 0d95a4dcb2f3185f8512828459565b54dff720689d01886f2646547e2fb1f8e1 |
| R16A1 ROM | 1VmA5zxNZzRhBTkVFSQGoRUxiz6XM8OcF | fb8120ffd65b91570f45507352c08647ddb836c761cda0d6c04dce49c79f8418 |
| R16A1N4 ROM | 1qoIOq6OtuclNc-lcPpdf5nX2XAlZixiL | fc445a4258cf7fb35ad759ed6e750aa73f7ef5ceee4a03cc0863127672314ba3 |
| Native 5min video | 1_rB7yEOHc-pSiG3F9Sxz99DoUvyxft_T | 2f31133279c8a07c1ecc8c251a10dfe65ef27b978c11e92cc4736065fad58162 |
| Full sources and three patches | 1VwYmpuZMljLrzPt7iq28N1S5JYbQinqq | 275982a9e681363f694e336d204636146d59fd52791df3a6e01cb2528010b90a |
| Compact evidence 2478 manifest files | 1btrVLNcKSQX0NMVY7fBnE56_rF3KRuHN | b0be8be4da63525785fc740a3a77428ca7326cf2dee059727f3bf41787ce96fc |
| Original report | 1NXDp0K4NKU2yc2FKiE-2kfV3asX3yw0t | 8ba7ab2afde4256b6f4cd8ace3fccb997c2542b0a5cae64343444358f2f362fa |
| N4 exact patch | 1p0JWDOvhHr1RKEbh_eBdZyKkovkIHH6- | df34d6221d467e8fa579d9143c8304f39e11709d43ae92dca6555316d316e564 |
| Native raw part00 | 1fMsi3FVnWghb9YUpzh-0SGGewSkt10TW | 616a9bfff98f5f522479eb7771beddf68c8bfdef4167dcae7952cf4b915f560c |
| Native raw part01 | 1G2WewWZ3dbilOYIT-qEIF3WqvcRThK6J | 1976cd8654ae571d812a30f50bc73f0af05614801c4a8c39582d7ea08ea14057 |
| Native raw part02 | 16x2E_2n-7lxQo7nodl4y6ttEItxIJ7oG | 9e7483ccd7ee4ae447d722ce8b96a94900e199d8c2c8ba29c82a4d9b626fae0e |
| Native raw part03 | 1c5586DRFWuE6yf1OXPipML_M6OgAoB8y | da3429f7eff383f39cca3669c8379d3d2325adcb3a252028111dcc1fac6de722 |
Drive metadata hashes match local values on all twelve indexed files. Native raw ZIP exceeded upload limit; split into four parts, local concatenation exactly matches original SHA-256 7dde0503fc861d5cbf1c0ddfb440a077e8e2dfc369e4bdfa63918b16b7fc836b. Reassemble with `cat THE_CABIN_LAB_II_NATIVE_RAW.part{00,01,02,03} > THE_CABIN_GOLDEN_RATIO_LAB_II_NATIVE_RAW.zip` and check against SHA-256. ZIP CRC and manifest checked locally. Drive full raw bytes not downloaded again. No production changes. This GitHub report adds only publication index to report.
