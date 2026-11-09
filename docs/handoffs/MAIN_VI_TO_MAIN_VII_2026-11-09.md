# THE CABIN — MAIN VI → MAIN VII handoff (2026-11-09)

**Status:** documentation-only migration after MAIN VI's response failed with "Unknown error". **NOT** a new ROM, implementation approval, merge, verified game build, or revision of canon.

## Live-checked anchors (2026-11-09)

- Repository: `Odourman/The-Cabin-Atari2600`.
- Official `main`: `d960f90e19856afa6fabea21fd90f397ac63194d` (unchanged).
- Contributor experiment `experimental-the-cabin`: `bd702a3df828bff3ac3b16b5be7082e71a3ac0c2` (unchanged).
- F6 study baseline `experiment/mainv-captured-vblank-budget-20261108`: `cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede` (unchanged).
- Archived rebuilt NTSC F6 16,384-byte ROM SHA-256 **as reported by MAIN VI's prior archive byte audit**, *not newly independently recalculated in this handoff*: `cd96d4f3bc8f229ac7fadfaaee96f08431d6f7ca00fbc122c30f80f36d43cc4d`.
- Later **explicitly user-decided** start-arrival timing (MAIN VI documented 2026-11-08): first monster approximately 1 second after start; second monster 5–10 seconds after start; the first door is randomized. This later decision supersedes older default start-wait numbers **for this exact aspect**. Implemented only in separate experiment `experiment/mainvi-monster-start-1s-5to10s-20261108` at `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`. Not merged/promoted or independently verified; existing post-kill respawn waits unchanged.
- 34 project branches existed at check; PR [#9](https://github.com/Odourman/The-Cabin-Atari2600/pull/9) and [#11](https://github.com/Odourman/The-Cabin-Atari2600/pull/11) remained **open drafts, unmerged**. No Actions runs were `in_progress` or `queued` at the readback.
- The documentation branch holding this file is **not** a new default/production branch.

## Correction entered 2026-11-09: first/second monster arrivals

The previous handoff incorrectly described the 1-second / 5–10-second start as unapproved. MAIN VI's 2026-11-08 experiment explicitly documents the user's later decision and its scope. This correction does not authorize integration, merge, or independent test results. Source: [MAIN VI monster start experiment](https://github.com/Odourman/The-Cabin-Atari2600/blob/d6bfb7c40a8bd0d11a538ad31a6934a3c770da38/experiments/alpha1-two-monsters/MAINVI_MONSTER_START_2026-11-08.md), [targeted Stella run](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42510704687).

## MAIN VI's last results — evidence boundaries

| Test / evidence | Result and actual scope |
|---|---|
| [MAIN VI 3x right-key test, 42554196101](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42554196101) | CI failure; 3/3 starts/focus/X11 key sends, but **0/3 observed rightward movement**. Stella joystick ingestion NOT established; not proof that player movement code is broken. |
| [Natural vine cutting, 42530996482](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42530996482) | Failure/NEEDS REVIEW; no natural cut proved by unreliable automated controls; no definitive vine-cut implementation failure proved. |
| [Focused actual monster hit, 42525751676](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42525751676) | Development-test success within the targeted scenario; not full gameplay or independent verification. |
| [Artificial capture/free/cut, 42494097296](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42494097296) | Developer-controlled injection PASS in narrow native-Stella scenarios; not natural play. |
| [Earlier forced-cut stress, 42462394670](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42462394670) | Overall FAIL, two intended cuts not seen; cause unresolved; retain evidence. |

The user reports that the girl's movement works reliably in every ROM version they played manually. Respect this observation and keep an automated X11/SDL/Stella input-harness issue distinct from an actual player-control bug.

## Architectural findings — advisory, not implementation

Based on [MAIN VI's full technical study](https://drive.google.com/file/d/1_Xu726ZSYLsqauy4JaKvFMKcpjm4BV9E/view):

- Existing F6 vine map is **14×10 across two separate five-row bands**; missing central playable rank rows. The **standalone 16×12 vine demonstration is a different ROM**, not full integration.
- Archived matching build symbol data suggest RIOT variable use **120/128 bytes**, with **8 bytes left for stack**, not free variables. Bank 2 `CodeEnd=$FF38`, **about 72 bytes** before the bank limit. Do not mistake an older checked-in `.sym` for the actual rebuilt ROM's symbol file.
- A 16×12 bitmap theoretically occupies 24 bytes for raw occupancy, but this says nothing about path identity, cut/retract correctness, door bands, PF rendering, timing, or stack.
- The current five-phase P1 rendering schedule implies potential flicker near **15 Hz per active object** with four contending objects or **12 Hz** with five; this is code-based analytical risk, **not a physical-console measurement**.
- Extra cartridge RAM (F6SC), altered gameplay limits or visual compromises **require explicit user decisions**.

Canon is the Swedish Master Spec v1.1, questions 1–50 and later explicit user/MAIN decisions. Two slow, connected vines must start at the black top/bottom windows; no silent gameplay maximum length. Girl capture stops movement immediately; three separate button presses free her while the other vine keeps growing. Monster strikes have priority over vine cuts. Older original door timers and initial waits are superseded **only for first/second game-start arrival timings** by the user's later explicit decision (first ≈1s; second 5–10s, random which door goes first). The implementation remains an unmerged experiment and has only targeted developer verification, not independent full-game PASS.

## Migration sources, in priority order

1. [MAIN VI → VII Google Drive migration folder](https://drive.google.com/drive/folders/1txgNI6OK3uwFNnn_B_LmDhrRyAARbVDO)
   - [00 READ FIRST](https://docs.google.com/document/d/1eFh47j2KqYNV0ETo_d3fd7o985V26FsXLfJIWSu1PWs/edit)
   - [01 Detailed status, evidence and gates](https://docs.google.com/document/d/18JfgEHSdUFt_atNrbhOBiLPQOuCbp4kIskhAfIY2HmY/edit)
   - [02 MAIN VII receiver start prompt](https://docs.google.com/document/d/1SDQLxXHQw8ISu288MKTdeogOEMK48z7wN-5s4izxNlo/edit)
2. [MAIN V → VI older source migration](https://drive.google.com/drive/folders/1F2XMoUnA-To5-mwiXPaHe_KLfDf7Wv3e)
3. [MAIN VI architectural study (2026-11-08)](https://drive.google.com/file/d/1_Xu726ZSYLsqauy4JaKvFMKcpjm4BV9E/view)
4. [Project Sources 00–07 (historical dated base)](https://drive.google.com/drive/folders/1iawY4f8Ci3M3URC8cqC3ohvFHcKyQDs4)
5. [Original Swedish Master Spec v1.1](https://drive.google.com/file/d/1ZIA4H784vfvYRlkN-x5nFxulKv--ANry/view), [questions 1–50](https://drive.google.com/file/d/16_plohQ03Vaouj-5VTSN1YQH_--d4scb/view), [open questions](https://drive.google.com/file/d/1eHxXG40P94E433Aijd4ly1KIWKh4gq_N/view)

## NEW USER DECISION – vine-tip safe cooldown/color (2026-11-09)

**Decision, not yet implemented:** After an axe cut, the removed distal vine segment disappears immediately, and the newly exposed tip is harmless and the same dark green as the vine body for approximately 2–3 seconds. Only when it becomes dangerous again does the tip change to light green, in the **same gameplay frame** as its ability to capture. Dark green must never capture; light green always means dangerous. The same rule applies after freeing the girl with three valid button presses. The exact cooldown frame count remains test-tunable. This supplements Master Spec v1.1 §8, and supersedes old F6 implementation behavior for this point.

- **Authoritative dated decision record:** [2026-11-09 vine tip color/recovery decision](../decisions/DECISION_2026-11-09_VINE_TIP_RECOVERY_COLOR.md).
- **Google Drive canon supplement:** https://docs.google.com/document/d/1IFQUsFNPV9oKLKe5TxQwqAt1_zOHEQhqMAAJaFarSNE/edit
- This is NOT a new implementation, test, ROM approval or authority to merge. The prepared Codex/verification drafts must respect this rule in their future separately authorized scope.

## MAIN VII preparation package (2026-11-09; drafts, not authorization)

- [03 — Technical integrated-vine analysis](03_TEKNISK_INTEGRATIONSANALYS_VINRANKOR_MAIN_VII_2026-11-09.md): shared grid, cut ownership, F6 128-byte RIOT-RAM, TIA/deadline and test gates.
- [04 — Prepared Codex implementation task; NOT AUTHORIZED](04_CODEX_UPPDRAG_UTKAST_F6_VINRANKOR_MAIN_VII_2026-11-09.md): proposes exact d6bfb7c4 F6 starting commit to retain user's later monster-start decision, but requires a fresh explicit decision before code changes.
- [05 — Prepared independent verification plan; NOT ORDERED](05_VERIFICATION_II_TESTPLAN_UTKAST_F6_VINRANKOR_MAIN_VII_2026-11-09.md): no target integrated ROM exists yet, so no actual verification has been performed.
- [06 — Read-only pre-Codex code preflight](06_MAIN_VII_PRE_CODEX_KODKONTROLL_2026-11-09.md): exact grid/8-bit mapping math, PF1R door-band register conflict, M1 root overlap, ownership-of-cut and RAM/stack limits; 04 and 05 were amended accordingly.

[Google Drive folder with all six documents](https://drive.google.com/drive/folders/1txgNI6OK3uwFNnn_B_LmDhrRyAARbVDO)

## Gates / what this handoff **does not** authorize

- Do not merge PR #9/#11, promote any experiment, touch official `main` or start new Actions just because this document exists.
- Do not silently change vine geometry, spawn randomness, colors, door rules, mapper/cartridge requirements, or other canon.
- Do not turn a developer test into independent VERIFICATION II PASS, and do not hide failures.
- The historical B53 independent-verification task targets a different, earlier ALFA-1 F8 commit/ROM; it does not cover this F6 experiment.
- **Proposed next separate scope, not yet approved:** a small isolated `VINE-GEOMETRY-PoC1` testing a connected vine map, unique path/cut invariant, correct window roots, RAM/stack, NTSC scanline deadlines, VBlank, passability, sprite visibility/flicker. Authorization must come from the user/MAIN before ROM DEVELOPMENT begins.

**Actions during this migration:** source reads; new docs-only branch and this markdown file; three Google Drive handoff docs in a dedicated folder. No emulator run, compiled ROM, implemented gameplay change, or independent verification.
