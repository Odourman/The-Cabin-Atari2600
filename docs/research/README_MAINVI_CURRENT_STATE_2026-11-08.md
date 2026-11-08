# The Cabin – MAIN VI research and current-state video (2026-11-08)

## What is current and playable

The most developed **existing gameplay ROM** is still the experimental 16,384-byte NTSC F6 candidate at `cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede`, rebuilt SHA-256 `cd96d4f3bc8f229ac7fadfaaee96f08431d6f7ca00fbc122c30f80f36d43cc4d`.
It retains **two isolated vine growth bands**. It is **not** the proposed fully shared vine grid.

- Unmodified gameplay ROM: [experimental source](https://github.com/Odourman/The-Cabin-Atari2600/tree/experiment/mainv-captured-vblank-budget-20261108)
- Captured authentic 60s gameplay from the immutable ROM: [GitHub Actions 42501108857](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42501108857), artifact `mainvi-one-minute-actual-stella-gameplay`.
- Controlled native Stella axe/capture proof: [GitHub Actions 42494097296](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42494097296). Developer test only.
- Independent VERIFICATION II for this exact F6 version is **not** complete.

## What the latest research adds (NOT IMPLEMENTED)

[Full technical research report](MAINVI_vine_geometry_resource_flicker_study_2026-11-08.md) reviews the constraints and recommends exploring a shared 16×12 grid (24-byte bitmap floor) with nonbranching vines, light-green tips and protected cut/retraction paths.

[Pixel-coordinate concept reference](MAINVI_16x12_vines_video_concept.json) is an illustrative unbranched two-vine geometry used for a **labelled conceptual section of a 60-second video** (25s actual ROM + 35s illustrative growth). **The concept frames do not come from an Atari 2600 executable** and are not evidence that the shared-grid design compiles or works. The complete [60-second comparison video is archived on Google Drive](https://drive.google.com/file/d/1xSP8gyAudKGA-z63a8hYuxWh0yrDYSgf/view), SHA-256 `ed5fb35eab703674fa1ec08a277ddea3777c9146244421039fd0b2fc43090025` (25s actual Stella + 35s illustrative concept). For preservation, the separate unmodified 60-second ROM recording is also available in the GitHub Actions artifact above.

The technical study is also archived on [Google Drive](https://drive.google.com/file/d/1_Xu726ZSYLsqauy4JaKvFMKcpjm4BV9E/view); supporting budget scripts and data are in the [study ZIP](https://drive.google.com/file/d/1zdlU_LoZSnFbg1wEacqT9pmJ5b74kIJm/view).

## Why the sources are not simply merged into main

The proposed unified-grid implementation has not yet passed memory, bank, collision-path or TIA-kernel feasibility tests. Historical proof and independent verification gates are deliberately preserved. This branch **adds research material only**, and does not modify `main`, gameplay source, ROM bytes, canonical rules, archived frozen baselines, or draft PRs.

## Next technical gate

Isolated `VINE-GEOMETRY-PoC1` should first prove a shared 16×12 coordinate model, each vine's unique retrace path and preservation of the two black-window roots. Only then attempt the new PF raster, cycle measurements and a separate ROM build and independent verification. **Nothing in this folder is a promoted or finished playable ROM.**
