# The Cabin – Atari 2600

Private Atari 2600 source repository prepared for **Codex Cloud as ROM DEVELOPMENT**, with MAIN III controlling scope and VERIFICATION II performing independent tests.

## Frozen source baselines (imported, NOT promoted)

| Snapshot | Directory | Provenance | Reference ROM SHA-256 |
| --- | --- | --- | --- |
| Step 3A – girl movement and collision | [`baselines/step3a/`](baselines/step3a/) | Exact source and assets from [original developer ZIP on Drive](https://drive.google.com/file/d/1KPUPpBf_ztWWmo7NE7ZlSxt9UMFjOX50/view) | `2608be3528988069e416722df2aa64cd645aac2aa5091d16a8110ef027515443` |
| Step 3B – girl walking animation | [`baselines/step3b/`](baselines/step3b/) | Buildable sources retained in [VERIFICATION II's Step 3B ZIP](https://drive.google.com/file/d/1AWb7TMuG5_H2wgnKxr0pC_Exgg4Q0jGC/view). These were NOT directly sourced from the original developer ZIP for this transfer | `e8acbbac448d9bd75409d9637989bb7fd86067c8cf73b02c5ded37a7db462502` |

Read [IMPORT_PROVENANCE.md](IMPORT_PROVENANCE.md) and [source_sha256_manifest.json](source_sha256_manifest.json) before treating these files as source baselines. The manifest records SHA-256 and Git blob SHA-1 for every transferred file. Both archived generator outputs (`src/data.inc` and `src/raster.inc`) were locally reproduced byte-identically using Python and Pillow. MAIN III did **not** have DASM available locally and has **not** run a fresh assembler build. Codex must do that before claiming build reproduction.

## First Codex assignment: read-only byte-identical rebuild

With DASM 2.20.14.1, Python 3 and `Pillow==12.3.0` installed:

```sh
cd baselines/step3a
sh build.sh
sha256sum build/TheCabin_Steg3A_NTSC.bin reference/TheCabin_Steg3A_NTSC.bin
cmp build/TheCabin_Steg3A_NTSC.bin reference/TheCabin_Steg3A_NTSC.bin
cd ../step3b
sh build.sh
sha256sum build/TheCabin_Steg3B_NTSC.bin reference/TheCabin_Steg3B_NTSC.bin
cmp build/TheCabin_Steg3B_NTSC.bin reference/TheCabin_Steg3B_NTSC.bin
```

Only report what actually executed and whether both builds match their frozen references. If any command fails, record precise output and stop. This is a **reproducibility check, not authorization to implement or promote anything**.

## Current approval gates

- Step 3A has independent PASS within limited 4 KB NTSC scope under MAIN II decision 33.
- Step 3B is implemented, but **overall approval remains withheld** under MAIN II decision 36 / MAIN III status 39.
- D-3B-R2 synchronized F2/GAME RESET is independently PASS. The historical four-pixel debugger-reset discrepancy is still unresolved. A D-3B-R3 report exists and describes a blocked synchronized capture method; no automatic promotion or code-change authorization follows from it.
- O01 startup jitter, PAL, physical hardware, A/C kernel selection, Step 3C, and later gameplay are open/out of scope.

## Rules and source of truth

Read [AGENTS.md](AGENTS.md). Project decisions and proof live on [The Cabin Google Drive](https://drive.google.com/drive/folders/1DQnlYNoR0VhLwJon9hPiSuycj85FYK0z), not in chat memory. [Full source transfer and SHA-256-checked ZIP](https://drive.google.com/file/d/1A_Mll4jRxx0YHdK1IYWwiVrKtpsnBJW1/view) is preserved on Drive.

Codex does not write new gameplay or alter the baselines without explicit MAIN III authorization. Work destined for other chats must be saved on Google Drive and returned with **verified direct Drive URLs and SHA-256**.
