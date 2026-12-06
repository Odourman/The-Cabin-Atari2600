# H4 qualification disposition — 2026-12-06

`H4_QUALIFICATION_FAIL_DIRECTED_TIMING_STRICT_TIA_OPEN`. No ROM changes, merge, or promotion. CAL8B frozen primary gameplay reference. H4 technical experiment only.

Fresh exact DASM builds and approved shared toolchain SMOKE_PASS. 2031 model comparisons, 28 synthetic OS violations, no compared RAM/TIA model divergence. 42 observation anchors (14 natural start, 28 once-injected seeded). New actual stock Stella diagnostic: baseline 2335 -> H4 2274 cycles, 124 over hard budget 2150. Following debugger boundary scanEnd 403/454 respectively; 117 poll RAM bytes match. No proof natural reachability.

Completed instrumented native run 47669916187: Normal 3600, Expert 3600, old directed 14 frames; 7211 frames at 262 lines (3 startup frames 29); 3778735 identical PCM samples, indexed frame/mask/RAM/audio write/reset equality. Natural max stack 6; OS1329 Normal /1200 Expert. Strict TIA trace differs 221/1001/1 frames. Expert raw local classification: only VBLANK and WSYNC, timing offsets -6..+6, identical register/value order. No blanket waiver. Both natural lanes had zero simultaneous-live frames. Old observer guard aborted attempt1 natural lanes; narrow relocated PC guard adaptation allowed complete attempt2. Same-ROM repeats and negative controls pass. Full qualification remains FAIL. Distinct formal independent reviewer, human/hardware and global reachable WCET open.

Raw Actions: https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47669916187 (Expert artifact15996930155; Normal15995923008; diag15996148823). First attempt https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47669370593.

Report (SHA256 1cfb627a99925b3900f6560dd121152669e69aa53fdcfe24212e21adf31456ed): https://drive.google.com/file/d/1ejvo97_kWOqoIoWJq____9NRc-cxTF4m/view
Evidence (73 manifest entries, SHA256 9b3905b4ddbfc40cece3d618b43b9ecf380c4c767ce2f785e0074925c9e6f749): https://drive.google.com/file/d/1vUyTDWPKlHPAsCVP8PzYqmvzRa3xO9-U/view
Both Drive readback metadata hashes verified. Compact bundle excludes full raw CI archives, retained in Actions.

Recommendation: separate HEALTH H5 authorization to address full overscan path, at least 224 cycles saved vs 2274 for this witness to target 2050, bounded timing and native audio/gameplay preservation. No H5 implementation here. Same chat previously participated in development, fresh campaign is not distinct formal independent reviewer signoff.
