# R5 developer handoff — A5 (2026-12-01)
Issue #22; no product approval, merge or promotion. Draft PR #23.
ROM source: 400d819a35023b49e36b06c01431a37e317a6932
ROM SHA256: ab5e47fbc6650a04c83e1de33143123cefdbbef78fc8dc0db612f2fbbc59cafe (16384 bytes NTSC F6).
Frozen R4 reproduced 46686668803, prior checkpoints unchanged.
A5 native DASM dual build and Gopher2600 600 frames: 46691513979; stress 46691513851: 1152000 logic frames, 69064 clip cases, 99500 sprite guard reads, VB 2530/2600, OV 2064/2150, kernel 75/76, stack 6/16 observed. Input-only 46692427861: 92/96 terminal deaths, 4 pulsed FIRE trials reached 120s.
Actual A5 Stella 46691513801: 540.000s H264/AAC, 32471/32471 post-startup frames 262 lines, 31976 strict active, 1148 growth, 124 destructions, 88 kills, 81 door closures, 19 resets. 68.41/29.54/2.05% occupancy (0/1/2), below guideline. A5 end PNG root x82–85 matching R4 raw. Earlier A4 root x83–86 corrected by startup WSYNC. A4 per-pose raw TIA comparison 46689824905 uses identical character sprite bytes, A5 actual captures separately. Combined A5 raw TIA job 46691633826 not complete at delivery; no result claimed. Six logical paired rows and P1 flicker remain limitations; human and physical hardware test and independent verification outstanding.
Growth comparison 46687751449 selected 3x; door pressure comparison 46688265067 selected strong. No artificial occupancy quota.
Full local manifest verified package, 31 entries, 22789298 bytes SHA256 3f263073fe0e73cdab316bc0b944c28c694e8d077a58e8bba96795a76bb350ec.
Drive https://drive.google.com/file/d/1v1YxRdJUKvTMn7Qs3yT-BEDUJeawgT0O/view — upload and metadata size confirmed; remote bytes not independently rehashed.
