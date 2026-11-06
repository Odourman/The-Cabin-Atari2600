# The Cabin – Atari 2600

Private Atari 2600 source repository prepared for **Codex Cloud as ROM DEVELOPMENT**, with MAIN III controlling scope and VERIFICATION II performing independent tests.

## Frozen source baselines (imported, NOT promoted)

| Snapshot | Directory | Provenance | Reference ROM SHA-256 |
| --- | --- | --- | --- |
| Step 3A – girl movement and collision | [`baselines/step3a/`](baselines/step3a/) | Exact source and assets from [original developer ZIP on Drive](https://drive.google.com/file/d/1KPUPpBf_ztWWmo7NE7ZlSxt9UMFjOX50/view) | `2608be3528988069e416722df2aa64cd645aac2aa5091d16a8110ef027515443` |
| Step 3B – girl walking animation | [`baselines/step3b/`](baselines/step3b/) | Buildable sources retained in [VERIFICATION II's Step 3B ZIP](https://drive.google.com/file/d/1AWb7TMuG5_H2wgnKxr0pC_Exgg4Q0jGC/view). These were NOT directly sourced from the original developer ZIP for this transfer | `e8acbbac448d9bd75409d9637989bb7fd86067c8cf73b02c5ded37a7db462502` |

Read [IMPORT_PROVENANCE.md](IMPORT_PROVENANCE.md) and [source_sha256_manifest.json](source_sha256_manifest.json) before treating these files as source baselines. The manifest records SHA-256 and Git blob SHA-1 for every transferred file. Both archived generator outputs (`src/data.inc` and `src/raster.inc`) were locally reproduced byte-identically using Python and Pillow. MAIN III did **not** have DASM in its initial local environment, but Codex subsequently **reported** successful exact-byte 3A/3B builds. More importantly, a separate GitHub Actions CI runner has now rebuilt both frozen 4,096-byte ROMs and produced byte-identical results with a verified Drive evidence ZIP. This is build identity evidence, not independent gameplay approval.

## Re-running the frozen baseline build (no development authorization)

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

Only report what actually executed and whether both builds match their frozen references. If any command fails, record precise output and stop. This is a **reproducibility check, not authorization to implement or promote anything**. The already-successful [GitHub Actions run 42273861988](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42273861988) used DASM 2.20.14.1, Python 3.12.16 and Pillow 12.3.0. Its 16-file [evidence ZIP is archived and checksum-verified on Google Drive](https://drive.google.com/file/d/105Ljxyy3qHB5kD5-F-NpQ9AxwI-sIySm/view). Source manifest: 27/27. Both original `.bin` references match exactly. [MAIN III status 44](https://drive.google.com/file/d/1XsyHuHMdz0VCYPXg8EPjaM6uB3PFi4g5/view).

## Current approval gates

- Step 3A has independent PASS within limited 4 KB NTSC scope under MAIN II decision 33.
- Step 3B is implemented, but **overall approval remains withheld** under MAIN II decision 36 / MAIN III status 39.
- D-3B-R2 synchronized F2/GAME RESET is independently PASS. The historical four-pixel debugger-reset discrepancy is still unresolved. D-3B-R3 was **BLOCKED** because Stella 6.7.1 debugger-stepped frames could not be bound to the same normally presented SDL frame. [MAIN III decision 43](https://drive.google.com/file/d/1SbHAUUzTMRtKF_S8vrc8_W3rlLqXwrKX/view) retains this as an open risk; no automatic promotion or code-change authorization follows from it.
- O01 startup jitter, PAL, physical hardware, A/C kernel selection, Step 3C, and later gameplay are open/out of scope.

## Rules and source of truth

Read [AGENTS.md](AGENTS.md). Project decisions and proof live on [The Cabin Google Drive](https://drive.google.com/drive/folders/1DQnlYNoR0VhLwJon9hPiSuycj85FYK0z), not in chat memory. [Full source transfer and SHA-256-checked ZIP](https://drive.google.com/file/d/1A_Mll4jRxx0YHdK1IYWwiVrKtpsnBJW1/view) is preserved on Drive.

The next staged Codex assignment is **read-only ROM/TIA/RAM feasibility analysis**, not code work. See [MAIN III decision 45](https://drive.google.com/file/d/1QWalu-xbs46eMpVOC-0dJIrx1v1Bh9hR/view) and [GitHub issue #3](https://github.com/Odourman/The-Cabin-Atari2600/issues/3). No Step 3C or new ROM implementation is authorized.

Codex does not write new gameplay or alter the baselines without explicit MAIN III authorization. Work destined for other chats must be saved on Google Drive and returned with **verified direct Drive URLs and SHA-256**. If a cloud task lacks Drive access, return the complete text report inline, not only an isolated `/workspace` path.
