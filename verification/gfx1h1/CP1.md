# GFX1-H1 independent verification CP1
Date: 2026-12-08. Frozen candidate c3953277460552d0038d7f39f13685315adb1f52. This branch is evidence only; no candidate modification, merge or promotion.

- Official shared toolchain V1 restored from Drive; actual SMOKE_PASS using official X11 helper and isolated configuration. Initial smoke attempts timed out; preserved.
- Eight clean native DASM builds, two per ROM, exact SHA256:
  - GFX1 743165a988654031113feb2e841dbdb96df4e1efa871d94ba0e78da119af28b6
  - top_neutral bd1958f49e4fc43ed8f00277969de109aeefd789ab17a19c2c4a71d6ba3ab9b1
  - cool_neutral 478c80a198c137aba7a1289381b6ad79303726c05b29ff8b694de8109f2265e3
  - H1 5104c4808eab5a38abc39c26e563df3d9c16cf42374e37290de3bfd893aea152
- All 16384 bytes. 32/32 symbol files match development CP1. Exact 18-byte union bank3; 5 cool and 13 top disjoint.
- CP1 481 manifest entries and final development evidence 64 entries verified.
- Observer 2dac0a4ab1881030da14f75c9ee26ace08c153d95cda1ef1d0010b490f9b781c. New separate microprobes for branch/indexed/indirect dummy reads vs live reads, RTS and F6 hotspots. No candidate patch.
- Restored geometry archives: independently recalculated 38 raw captures corresponding to 35 unique GFX1 reference shards (not 48 H1 shards). No raw audit errors after correcting verifier's zero-counter normalization. Remaining earlier shards require separate evidentiary treatment.
- Fresh native H1 Expert run 18003 intervals completed. Differential replay and remaining controls not yet adjudicated at CP1.
- Gopher2600 independently executed Normal and Expert pairs. Full input coverage and emulator-equivalence not claimed here.
- HUMAN PLAYTEST HOLD remains. No release authorization. No overall PASS at this checkpoint.
