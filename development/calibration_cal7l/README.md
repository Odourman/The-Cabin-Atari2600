# CAL7L — targeted balance refinement, 2026-12-06

Disposition: CAL7L_RECOMMENDED_FOR_HUMAN_BALANCE_PLAYTEST_WITH_LIMITATIONS.
CAL6 remains frozen reserve. User authorized balance experiments after video review. No promotion, merge, PAL, R4 integration or release. Prior timing/audio FAIL remains. This branch is a reproduction recipe, not a replacement of repository root fullgame.

CAL6 exact source: https://drive.google.com/file/d/1P0Vtkcvj10puOJVAIfV66YjRZbrq3m_r/view
SHA256 d287cf2c93326a978ba774a2c53a83700847b3cb6fdbb7baf12a7ca03c4feba8
CAL7L ROM: https://drive.google.com/file/d/1yhPLEfuEsWo-KEtyjVFkUhMQ8Hzt_srj/view
SHA256 d759e7cff6a3471f352bf73a8b18100add10d81807152a5bef1495a982c977ce (16384 bytes NTSC F6)
CAL7L actual clean source: https://drive.google.com/file/d/1vJK2iZXWeQOv8phdxKgbGBX62w6uNw9p/view
SHA256 8c8439738359e65aad77956342053c659e1107a4b78f2fe613b2514274a418ab
Report: https://drive.google.com/file/d/1_u5RCYX9KIWzvxvL7D0mSUJXAeqP3DOc/view
Evidence: https://drive.google.com/file/d/1HmSBbVmhd_D-dFUBTXMRcCmLo-XlCeEd/view
SHA256 1c98e0baa61485e6f905def7fe49809068d52d37579df26efb155be1f2210074, 7611 entries CRC and manifest verified. All four Drive object hashes read back match.

Reproduce: extract exact CAL7L source, restore approved ATARI2600 TOOLCHAIN V1 https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F and run sh build.sh in fullgame. Compare ROM hash exactly. Only game.inc changes: extra LSR for 6-bit minute HP bias, remove redundant CLC on Expert speed branch (148+56+31<=235, BIT preserves carry), preserving layout except internal HpReady +1. 36 changed bytes bank3. No extra permanent RAM. 51000 paired routine trials across 100 minutes, both modes, all nonzero seeds: only HP and its shadow can differ among 117 nonstack bytes, speed/RNG/ordered SFX register values same. Normal spawn routine +2..15 cycles, Expert +0..13. Minute-zero gameplay retained; no door or growth acceleration. 188 model trials 993600 frames; 10096 matched minute-zero checkpoints; 560 sampled fast/full persistent comparisons. Actual stock Stella 10800 frames across CAL6 and CAL7L, 2700/2700 input/mode/RAM checkpoints. Candidate 7200 Normal,1800 Expert, no deaths, no restart anchors. Gopher 1800-frame regression pass. Historical synthetic OS2153/2150 FAIL persists. No full native cycle/audio/hardware or independent validation. No new gameplay video. Limited model evidence suggests later camp disadvantage, not universal survival reduction. Human playtest hold on product acceptance.
