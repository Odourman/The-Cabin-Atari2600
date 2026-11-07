# The Cabin – Original canon and later visual decisions

This directory gives GitHub collaborators direct access to the **full original Swedish game-design source texts**, in addition to the English [Complete Gameplay & Design Specification](../../GAME_DESIGN.md).

The **English guide is explanatory, not new canon**. The original authoritative decisions live on Google Drive. GitHub mirrors make those decisions readable to contributors who cannot access Drive. Later explicit decisions take precedence for the particular points they change.

## Primary originals (4 November 2026)

- [00 – Source hierarchy and read-first guidance](sources/00_READ_FIRST_sv.md)
- [01 – Complete Master Spec v1.1](sources/01_MASTER_SPEC_v1_1_sv.md)
- [02 – All 50 original design decisions, with supersessions](sources/02_DECISION_AUDIT_01_50_sv.md)
- [03 – Open questions and unresolved edge cases](sources/03_OPEN_QUESTIONS_sv.md)

These four files reuse the exact existing source-copy Git blobs already checked against the Drive originals. Their historic statements about "no ROM built yet" or "Step 3 not authorized" are **dated status snapshots**, not a veto over later implementation decision 51.

## Later binding visual design decisions (5 November 2026)

- [10 – Closed vertical door and open horizontal leaf](sources/10_DOOR_VISUAL_sv.md), [Drive original](https://drive.google.com/file/d/1V6zCflzbjqRY8awQ5kcuxI3UfLKwZKi6/view).
- [11 – Both doors inward-opening, left-hinged as seen from inside](sources/11_DOOR_HINGES_sv.md), [Drive original](https://drive.google.com/file/d/18oxaI2fyrs9V78SJw3tsYGjdCxC7zDNL/view).
- [17 – Higher tolerance for visible sprite flicker](sources/17_FLICKER_TOLERANCE_sv.md), [Drive original](https://drive.google.com/file/d/1w1vsxffziby8JjRbIndYWXcHkbcLmzHO/view).
- [18 – Minimize flicker where reasonably possible; no zero-flicker demand](sources/18_MINIMIZE_FLICKER_sv.md), [Drive original](https://drive.google.com/file/d/13n5OWdoaV23AC1OnpeKvNXIxvZBbFIlA/view). **Clarifies #17**.
- [19 – Monster flicker is acceptable; axe may be visually short but recognizable](sources/19_MONSTER_FLICKER_AND_AXE_sv.md), [Drive original](https://drive.google.com/file/d/1Y5zWtwLfijonc1szXzsLXDZqvjHiGJy3/view).

The five later source files are **readable text mirrors of retrieved Drive content**, not independent new decisions.

## Implementation and independent verification are different

- [MAIN IV B51 – ALFA-1 combat sandbox implementation scope](https://drive.google.com/file/d/145oBr-nuj-72FGzp15uzak-9yVAzbfmk/view).
- [MAIN IV B52 – separate PoC1 GAME RESET correction only](https://drive.google.com/file/d/15mMKYRXyCw2X_7URxxfTtecTnZF4GNqH/view).
- [MAIN IV B53 – scoped independent ALFA-1 verification](https://drive.google.com/file/d/1xHxifMmPotLStJPSNtHX9tQ3_oMu7LL0/view).
- [Current status](../CURRENT_STATUS.md), [technical lessons](../TECHNICAL_LESSONS_2026-11-07.md) and [GitHub contributor-facing code README](../../README.md).

**ALFA-1 is a one-monster testing sandbox, not the complete game.** The final-game requirements in these source documents are a design target, not permission for contributors to start implementing unassigned later features. Preserve original source files and frozen ROMs.
