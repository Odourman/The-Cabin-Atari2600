# THE CABIN – CURRENT SOURCES, AUTHORITY AND HANDOFF INDEX

**All full-game rules for contributors:** [Complete Gameplay & Design Specification](../GAME_DESIGN.md) (English), [source canon and later decisions](canon/README.md). The current one-monster ALFA-1 implementation must not be mistaken for the fully specified game.

**2026-11-07, MAIN IV documentation index.** Navigation and derived status only. Neither this index nor README/AGENTS changes canon or authorizes new work.

## Normative authority by scope

1. **Explicit current MAIN/user decisions:** [B51 isolated ALFA-1 combat sandbox](https://drive.google.com/file/d/145oBr-nuj-72FGzp15uzak-9yVAzbfmk/view), [B52 isolated PoC1 F2-only fix](https://drive.google.com/file/d/15mMKYRXyCw2X_7URxxfTtecTnZF4GNqH/view). They are **separate**; no dependency, merge, Step 3C or promotion.
2. **Gameplay canon unless superseded:** [Original master spec v1.1](https://drive.google.com/file/d/1ZIA4H784vfvYRlkN-x5nFxulKv--ANry/view), [Q1–Q50 decision audit](https://drive.google.com/file/d/16_plohQ03Vaouj-5VTSN1YQH_--d4scb/view), [open test/detail boundaries](https://drive.google.com/file/d/1eHxXG40P94E433Aijd4ly1KIWKh4gq_N/view).
3. **What was built:** exact [frozen Steg 3B source commit](https://github.com/Odourman/The-Cabin-Atari2600/commit/85c6bad9bc3545c87a955f89a5cfeb85bda9d96c), SHA-256 references in [README](../README.md) and [IMPORT_PROVENANCE](../IMPORT_PROVENANCE.md).
4. **What was independently tested:** [PoC1 original FAIL report](https://drive.google.com/file/d/1TvM_1QHD3e7oW_4Wthy3RptXGVMa6f_T/view), [PoC1 raw evidence](https://drive.google.com/file/d/1UW4KWPJ4DuuZipPjQ7YNxyqvr_pBQH8s/view), limited 3A/3B verification on Drive. A test PASS never migrates to a changed ROM by implication.
5. **Advisory technical research:** [14-file final package](https://drive.google.com/drive/folders/1Updy9So7vCYsuDl9cFybJFSR_2HwqiYa), including [22-solution report](https://drive.google.com/file/d/1rdvIdyILYyIEXTmFAcbceE3j-BAZ7gvG/view), [decision summary](https://drive.google.com/file/d/1Ii_DyiA5A1FTAGFS0GW0iGOBeU07-b1m/view), [49-problem register](https://drive.google.com/file/d/1Rqo0Bo_ORc7pREAoKIBK0VDY9I7nbhtv/view), [test candidates NOT AUTHORIZED](https://drive.google.com/file/d/1eIiPZKyVeTim9zPe52pYoTwmyGz8xRO5/view).
6. **Derived current docs:** [OPERATIV STATUS](CURRENT_STATUS.md) with [Drive original](https://drive.google.com/file/d/11WTQAFh28xa88yeBN2rsdyo0mYR_e4Eh/view), [LEARNINGS](TECHNICAL_LESSONS_2026-11-07.md) with [Drive original](https://drive.google.com/file/d/11mQViLABZcJQE4t_XGRgnnHxyuX4SRiz/view). Keep them current when new original decisions/deliveries arrive; do not quietly rewrite old decisions.

## Current executable handoffs

| Track | Scope | Primary complete Git handoff | State |
|---|---|---|---|
| **ALFA-1 (priority 1)** | B51, 3B P0 + one P1 monster + visible four-way M0/P0 axe + death/reset | [Complete handoff](https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/HANDOFF_MAIN_IV_TILL_CODEX_ALFA1_FULLSTANDIGT_UPPDRAG_2026-11-07.md), [byte-identical B51 mirror](https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/51_MAIN_IV_BESLUT_ALFA1_SPELBAR_STRIDSPROTOTYP_2026-11-07.md) | Authorized, **no published playable ROM observed as of 2026-11-07** |
| **PoC1 F2 repair (priority 2)** | B52, one fix only, separate branch | [Normative B52](https://drive.google.com/file/d/15mMKYRXyCw2X_7URxxfTtecTnZF4GNqH/view); original [PoC1 branch](https://github.com/Odourman/The-Cabin-Atari2600/tree/experiment/d-p0-door-poc1) | Authorized, original PoC1 **FAIL** / PR #9 draft |

The **primary ALFA handoff** is the file named `HANDOFF_MAIN_IV_TILL_CODEX_ALFA1_FULLSTANDIGT_UPPDRAG_2026-11-07.md`. Other brief chat messages and GitHub Issue #10 are **summaries/history**; do not substitute them for full instruction or decision. The standalone B51 copy is byteidentical to Drive original (SHA-256 `b054b8d958be5c8626d499f34eefaacdce3f2d55f9137789a74dcd5c072479fb`). GitHub issue may be inaccessible to Codex despite Git access.

## Historical statuses, NOT current gates

- `04_AKTUELL_STATUS_BESLUT_OCH_GATES.md` on Drive is a **2026-11-04 snapshot**. It predates B51/B52 and does not prohibit later B51 implementation. Preserve it; **superseded AS CURRENT STATUS only**, not retroactively invalidated as historical evidence.
- `IMPORT_PROVENANCE.md` is a **2026-11-06 transfer snapshot**; preserve its wording, file hashes and acquisition conditions. Later CI and source comparisons can add evidence but not change what that old import actually did.
- Earlier MAIN III B45 read-only preflight was for its own narrower scope; it is **not** the only current Codex task.
- Duplication in older Drive archives may have provenance value. No deletion, silent file rewrite, reclassification of canon or unconditional license assumption is authorized by this documentation update.

## Current explicit non-goals

No official Step 3C, ALFA merge or promotion; no alteration to 3A/3B source baselines, original PoC1, player/monster/vine canon, A/B switches, HUD, PAL, licensed code imports, F8SC or extra RAM. Documented provisional ALFA test choices remain **sandbox values**. Independently verified results require their own evidence and MAIN handling.
