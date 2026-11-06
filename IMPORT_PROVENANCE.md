# THE CABIN – CODEX source import (read-only baseline)

Date: 2026-11-06. Role: MAIN III. This is a source-transfer snapshot, NOT a new game implementation or an approval of Step 3B.

## Sources

- **Step 3A**: `TheCabin_Steg3A_ROM_DEVELOPMENT_ORIGINAL_2026-11-06.zip`, SHA-256 `898d93edff37a978ae5871f2b14abcc367c636c53f44332185543f629ac65f99`, [developer original on Google Drive](https://drive.google.com/file/d/1KPUPpBf_ztWWmo7NE7ZlSxt9UMFjOX50/view). Copied unchanged: `build.sh`, `src/`, `assets/`. Binary reference extracted from the SAME developer archive, SHA-256 `2608be3528988069e416722df2aa64cd645aac2aa5091d16a8110ef027515443`. Step 3A's independent limited PASS is documented in [decision 33](https://drive.google.com/file/d/1gaHIzaAk1_qFidTP2qF07iW-2Z1VWW0P/view).

- **Step 3B**: preserved `build/` sources from **VERIFICATION II's** archive `TheCabin_Verification_II_Steg3B_2026-11-06.zip`, SHA-256 `b77f2d1d8469f94e005653ebd40b29d90281507aa7b52117977cb588e8d24dd3`, [archived on Drive](https://drive.google.com/file/d/1AWb7TMuG5_H2wgnKxr0pC_Exgg4Q0jGC/view). Copied unchanged from `build/build.sh`, `build/src/`, and `build/assets/`; reference ROM from `build/build/TheCabin_Steg3B_NTSC.bin`, SHA-256 `e8acbbac448d9bd75409d9637989bb7fd86067c8cf73b02c5ded37a7db462502`. Independent verification reported the ROM as rebuilt byte-identically to the original developer ZIP with SHA-256 `4c9786f837f60317539f59d133770068fc000ed88d186184383c32791223cb61`; the original ZIP itself was not directly available as Drive bytes for this import. **Do not call these retrieved source files an independently byte-compared copy of the original developer ZIP source members.** Their own source SHA-256 values are recorded in `source_sha256_manifest.json`.

For both snapshots, a separate local test reran `python3 src/generate.py` using Pillow 12.3.0 with the required `evidence/` directory present. Generated `data.inc` and `raster.inc` matched the archived files byte-for-byte. No local DASM binary was available in MAIN III, so a freshly compiled ROM has **not** been checked by MAIN III. Codex Cloud must run that separate build check with DASM 2.20.14.1 before any further work.

## Build (Codex Cloud)

Install Python 3 + Pillow and DASM 2.20.14.1. Run from the repository root:

```
cd baselines/step3a && sh build.sh
sha256sum build/TheCabin_Steg3A_NTSC.bin reference/TheCabin_Steg3A_NTSC.bin
cmp build/TheCabin_Steg3A_NTSC.bin reference/TheCabin_Steg3A_NTSC.bin
cd ../step3b && sh build.sh
sha256sum build/TheCabin_Steg3B_NTSC.bin reference/TheCabin_Steg3B_NTSC.bin
cmp build/TheCabin_Steg3B_NTSC.bin reference/TheCabin_Steg3B_NTSC.bin
```

The reference ROMs are fixed, small binary fixtures, NOT candidate new game versions. Local build output, emulator traces, and new ZIP evidence must not be committed as game baseline files. `baselines/step3a/evidence/.gitkeep` is a new packaging helper: Git does not store otherwise empty directories and the unchanged Step 3A generator writes an evidence file.

## Gate

No modification of these frozen source trees, no new ROM functionality, no merge of unapproved changes. MAIN III decides scope; VERIFICATION II independently checks runtime. Step 3B overall PASS is withheld under decision 36/status 39. O01 remains open; R3 is a separate diagnostic and has no automatic promotion effect.

For any deliverable to other chats, put report and evidence ZIP on Google Drive, read back and verify them, and include direct Google Drive links and SHA-256. A GitHub PR alone is not a verification handoff.
