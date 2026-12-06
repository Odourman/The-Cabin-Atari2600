# CAL6 – experimental Normal difficulty calibration

Disposition: CAL6_RECOMMENDED_FOR_HUMAN_BALANCE_PLAYTEST_WITH_LIMITATIONS.
No promotion, merge, PAL or release. No R4 integration. Protected ROMs unchanged. This branch is a reproduction recipe, not a replacement of repository root fullgame.

Authoritative RR1-SAFE source: https://drive.google.com/file/d/1nIaQ29o2cJLc-EcGDEEmzyP6JbWnDccS/view
SHA256 5d2f37329bbd46b5c72e910ddb5abf4d74aa902075eec08571c1548cb2da3ce8
CAL6 actual clean source: https://drive.google.com/file/d/1P0Vtkcvj10puOJVAIfV66YjRZbrq3m_r/view
SHA256 d287cf2c93326a978ba774a2c53a83700847b3cb6fdbb7baf12a7ca03c4feba8
ROM: https://drive.google.com/file/d/1IXifiGqkAohhkKbAvdriz6teNbUPC8xP/view
SHA256 03c752ed1109ac1a49f011addcce15168990d627b134d87e4f2e519440454a26 (16384 bytes NTSC F6)
Report REV2: https://drive.google.com/file/d/1Laww4dALwUTwUzc0Dj2rl9pKjxFxVEUH/view
Evidence REV2: https://drive.google.com/file/d/1Tde0U-8GPu8Ifh_8-dtcQH38IlaLsccL/view
SHA256 d2aa2a6f6a55128982c6e71b1eda26789b3ed39802fb0ec974660829aea0c7d4
REV2 corrects the per-bank SAFE comparison: 17 bytes in bank 1 and 42 in bank 3; 29 bytes in bank 3 vs CAL2. No ROM changes from REV1.
Extract CAL6 source, use approved ATARI2600 TOOLCHAIN V1 https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F and run sh build.sh in fullgame. Compare ROM hash exactly.
Evidence includes SAFE-to-CAL6.patch, CAL2-to-CAL6.patch, all model candidates, native debugger inputs/dumps, build listings, host tests, report and manifest. 3372 manifest entries.
125 model runs / 799200 frames, 255000 monster routine tests, 5100 door routine tests, 4800 fresh Stella frames including synthetic late-minute diagnostic, 1200 controller/mode checkpoints, 1195 exact RAM comparisons with five explicitly anchored real restarts. Gopher 1800-frame regression pass. Not independent verification or human approval. Synthetic OS2153 remains FAIL. Human playtest hold on product promotion.
CAL2's opening and girl speed retained. CAL6 caps elapsed-minute progression at 14 and increases HP-bias probability; no acceleration of respawn intervals as time passes. No guarantee of better survival for all seeds or strategies. CAL2 is reserve.
