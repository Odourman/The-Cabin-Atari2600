# THE CABIN – ROM DEVELOPMENT II → MAIN XIII
## R4 AUDIO TIMING RECOVERY & CPU MARGIN PRESERVATION – 2026-12-05

**R4_AUDIO_CAUSE_CONFIRMED_RECOVERY_NOT_QUALIFIED_CPU_AND_LAYOUT. STOPP.**

Protected SAFE/R4 sources and ROM hashes reproduced twice with the approved toolchain; no game source modification and no new playable ROM. SAFE remains the audio reference, R4 the timing reference. No promotion or merge. HUMAN PLAYTEST HOLD.

- SAFE ROM e68b9858d9837077f84c4cbcda27980917c4b71530e2b7ee20e7249a46d734f8; R4 ROM 3b1e73ce2704b161fb31c471b32afac94b8368fcdf5452a852dbcb320b31a033; both 16384-byte NTSC F6.
- Approved kit SHA256 b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b. 860 historical manifest entries checked, DASM/Gopher smoke passed, stock Stella X11 capture workaround passed. Fresh Gopher 600 frames per frozen ROM passed.
- Reanalyzed 15767 paired archived frames (overlapping lanes), 8259106 samples per arm; 33892 audio writes identical values/order, 496 shifted timestamps (-44..+2 cycles), 248 shifted pairs. No changed AUDV timing. Fresh native run [47562997775](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47562997775) SUCCESS: 640 frames per ROM, exact archive readback; cross-ROM PCM remains FAIL with 1980 differences, samples 319132..328462, maximum difference 10922. Fresh artifact 15950338866, 53/53 manifest entries verified.
- Normal frame609: sole RectService call at bank3 $F195 is 187→180 cycles; spawn writes AUDC1/AUDF1 seven cycles earlier. At CPU cycle 12107183 original divider6 matches AUDF6, resets to zero; R4 AUDF28 already applied, divider advances to7. Oscillator state diverges while muted and becomes audible-output difference when volume rises. Calibrated pinned Stella host oscillator replay reproduces sealed native PCM bit-exactly. AUDF-only shifted counterfactual reproduces entire R4 PCM, control-only does not. 246/248 per-pair substitutions do not change samples; two overlapping occurrences of frame609 do. Exact timestamp requirement remains.
- A padding alone cannot handle six late pairs and 61 one-cycle early pairs. B fixed sound schedule/reorder cannot preserve path-dependent timestamps by construction without further proof. C state-dependent selective old RectService route and D phase-level pending-spawn predictor each achieve 390/390 model sound and RAM matches with **zero-cost host routing only**, max VB1879/OS2056. Four R4 witnesses unchanged 1845/1949/2056/1977. These are not integrated implementations.
- Actual standalone 64-byte selector, 15552 combinations, costs 25–66 cycles per call. Worst diagnostic witness +124 cycles =>2180>2150, before duplication or compensation. Bank1 current padding19 + separate ordinary gap23 bytes; selector alone exceeds them. No qualified code placement or dispatch. Not a proof that no future solution exists. No weakening of exact audio or CPU gate.

## Verified delivery
[Complete Drive folder](https://drive.google.com/drive/folders/1LBKeTJO9NHzfj_PPVSlzlPECXSZ2art1). All five uploaded files checked against local SHA256 by Drive metadata.

- [Full causal report](https://drive.google.com/file/d/1I8SxxK3tjov9kbEeF49lk4Px8kEMemMy/view) SHA256 6f59a4d7a065e06a6d9f93c83e6d3a80dbdd849301dd2b3cdcd96f6c924e4906.
- [Evidence ZIP (161 manifest entries)](https://drive.google.com/file/d/195J-3RjpD86br0h44ez-hLSow0MDc8Dn/view) SHA256 75e0aca9a001db632fbcb1ba72f4c7321e226fa147f15bfeab35165be3fb468c.
- [Fresh native raw ZIP](https://drive.google.com/file/d/1NQbkHTiyz4tbWmSxinWl4E0Gxqxb4zhr/view) SHA256 c9cfda81a3db34d3b36ed7a79aae7cfef7d1dccce5eac59fb4f14819ab614b8e.
- Matched PCM excerpts [SAFE](https://drive.google.com/file/d/1HsLtTUfvhryfrP9ESIoSRUrxuhEe0pam/view) and [R4](https://drive.google.com/file/d/1zT0qNj78j5rmAGS3Jh1OqUZ2WOWFX-8S/view), no candidate audio.
- Workflow-only source commit 60ac1ec5e405b2ab2cd64355dfb96b320c20cf09. No game code changes; no new candidate hash.
Historical physical no-read FAIL and SAFE synthetic overscan2153 FAIL retained. Physical hardware and human audibility not tested. No independent VERIFICATION claim. Return to MAIN XIII.