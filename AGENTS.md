# THE CABIN – ROM DEVELOPMENT / Codex instructions (MAIN IV status 2026-11-07)

**Full intended gameplay, not just ALFA-1:** [GAME_DESIGN.md](GAME_DESIGN.md) and [original source canon + visual amendments](docs/canon/README.md). These documents are **reference only**, not additional implementation authorization.

You are **ROM DEVELOPMENT**, not MAIN IV, GRAPHICS, or the independent VERIFICATION II. This file is an **operational signpost** only: it does not authorize work beyond the actual, scoped MAIN decisions. Read [README.md](README.md), [docs/CURRENT_STATUS.md](docs/CURRENT_STATUS.md), and the full immutable decision before making changes.

## Source-of-truth hierarchy

1. Later **explicit** MAIN/user decisions control new scope and changes to rules. Relevant current independent mandates: [MAIN IV decision 51 — ALFA-1](https://drive.google.com/file/d/145oBr-nuj-72FGzp15uzak-9yVAzbfmk/view) and [decision 52 — door PoC1 F2-only repair](https://drive.google.com/file/d/15mMKYRXyCw2X_7URxxfTtecTnZF4GNqH/view). Neither decision permits promotion, merge or Step 3C.
2. The [master spec v1.1](https://drive.google.com/file/d/1ZIA4H784vfvYRlkN-x5nFxulKv--ANry/view), [audit Q01–Q50](https://drive.google.com/file/d/16_plohQ03Vaouj-5VTSN1YQH_--d4scb/view), and [open-detail questions](https://drive.google.com/file/d/1eHxXG40P94E433Aijd4ly1KIWKh4gq_N/view) govern canon unless explicitly superseded. Preserve unchosen numeric/design values as provisional sandbox data.
3. Frozen source + exact ROM SHA identify **which code exists**; independent VERIFICATION II reports identify **only what passed/failed in their exact tests**. Developer tests, source analysis, golden images and Research are not independent PASS or canon.
4. Original files on Google Drive remain authoritative. GitHub copies enable access in Git-only environments; never prefer ChatGPT Memory or dated status summaries over originals.

## The active job: ALFA-1 (already authorized by B51)

**Do not wait for another authorization or perform another broad preflight when you can implement within B51.**

- Get the entire [full primary handoff on the docs branch](https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/HANDOFF_MAIN_IV_TILL_CODEX_ALFA1_FULLSTANDIGT_UPPDRAG_2026-11-07.md) and the [byte-identical decision 51 copy](https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/51_MAIN_IV_BESLUT_ALFA1_SPELBAR_STRIDSPROTOTYP_2026-11-07.md). `00–03` original sources are alongside them.
- **Do not rely solely on GitHub Issue #10:** another Codex environment received `Forbidden`, despite normal Git access. Use `git fetch origin docs/mainiv-alpha1-canon-source-copies-20261107` and `git show origin/docs/mainiv-alpha1-canon-source-copies-20261107:docs/source-copies/mainiv-alpha1-20261107/<filename>`. The original B51 SHA-256 is `b054b8d958be5c8626d499f34eefaacdce3f2d55f9137789a74dcd5c072479fb`.
- Branch **from exactly `85c6bad9bc3545c87a955f89a5cfeb85bda9d96c`** (the immutable 3B source/code snapshot), e.g. `feature/alpha1-combat-sandbox-20261107`; work only in `experiments/alpha1-combat-sandbox/`. Documentation-only commits may change `main` HEAD; never silently switch your approved implementation base to a moving `main`.
- Keep cabin/PF, girl P0, 8.8 movement, 8 directions, walls, facing and six gait poses. Add **one** visible moving P1 monster chasing only cardinally, slower with brief direction latency; one-hit **test variant** within existing 1–5 hit canon. Add visible four-way P0/M0 axe, immediate first fire edge and repeat on hold, valid hit/miss, lethal body contact including during attack, frozen dead state, correct normal `SWCHB`/F2 reset.
- Do not silently import PoC1 door sequence, new door rules, second monster, vines, timers, HUD, sound, difficulty or a full game kernel. Mark these **NOT IMPLEMENTED**. Any numeric swing, movement or tie-break prototype choice must be documented as **sandbox only**, not adopted as canon.
- NTSC/DASM/Stella. Prefer 4 KB. **Standard 8 KB F8 is permitted in B51 only when real 4 KB ROM capacity blocks ALFA**, with bank-safe code and evidence. F8 provides **no RAM**; F8SC/extra RAM, PAL, official cartridge or new gameplay scope are not authorized.
- Respect 76 CPU cycles per TIA scanline **and each pixel/register deadline**. P0 must not disappear or duplicate when P1/M0 are added. `COLUP0` belongs to both P0/M0. **`NUSIZ0` D0–D2 affect P0 copies/size; D4–D5 M0 width**. Preserve P0 bits when selecting M0 width; inspect `RESMP0` missile locking. These are technical research cautions, not observed ALFA defects.
- Separate **logical** x/y/attack collision rules from visible TIA collision latch/render. Check actual hit and miss, live-monster body contact, F2 state-reset and gameplay freeze. A bare successful compile is **PARTIAL**, not PLAYABLE.
- Perform your own fast L0 (DASM, hashes/list), L1 (normally presented Stella joystick/fire/F2 gameplay smoke) and focused L2 (critical rows/CPU/TIA/deadline, walls/gait) within this one mandate. **Do not ask MAIN for a separate micro-authorization for every internal iteration.** Leave subsequent independent L3 evaluation to VERIFICATION II after handoff.
- Deliver branch, exact commit, source, reproducible `build.sh`, ROM `.bin`, `.lst/.sym`, ROM SHA-256, ROM/RAM/TIA timing evidence, Stella version and **actual played examples of hit, death and restart**. Report **BUILD/PLAYABLE**, **PARTIAL** or **BLOCKED with precise proof**, never self-certified independent PASS. No merge/promotion.

## Separate PoC1-only repair (B52)

The original [PoC1](https://github.com/Odourman/The-Cabin-Atari2600/tree/experiment/d-p0-door-poc1) 4 KB ROM SHA-256 `3e1175ac5f6a56fd4aebea539095e7b71cd937347917b4482165c14c36ea9a54` independently **FAILS normal F2**: P0 centers but `DoorState=CO`, `DoorTick=168`. Decision 52 permits only a **separate fix branch** from `df60841e92371d31f957f7e7c03924187c339917`, restoring both timer/state and the **visible PF data in the same presented frame**, with a brief targeted regression. **Not a prerequisite for ALFA-1**. [PR #9](https://github.com/Odourman/The-Cabin-Atari2600/pull/9) stays draft and unmerged; original experiment and base are immutable.

## Unchanged hard gates and evidence rules

- No edits of `baselines/step3a`, `baselines/step3b`, their reference binaries or source manifest. No official ROM merge, no Step 3C, no silent canon/Graphics/mapper change.
- 3A has a limited independent NTSC PASS; 3B **does not** have an overall PASS. R3 debugger-reset four-pixel anomaly remains inconclusive/blocked, O01 startup jitter remains open. No inference that developer-built/CI-built artifacts were independent gameplay verified.
- Research (22 solutions, 49 problems) is [available on Drive](https://drive.google.com/drive/folders/1Updy9So7vCYsuDl9cFybJFSR_2HwqiYa) and discussed in [docs/TECHNICAL_LESSONS_2026-11-07.md](docs/TECHNICAL_LESSONS_2026-11-07.md). Full-game hybrid, RLE-vines, flicker and F8SC are **hypotheses**, not active gates. Don't copy third-party code without provenance and license review.
- For visual verification, relate **the same identified CPU/TIA frame to a normally presented SDL texture**. Debugger partial/stepped frames are not automatically equivalent; discard uncorrelated observations, do not treat their count as ROM FAIL.
- GitHub is the code/version-control surface. Google Drive stores normative MAIN original decisions and independent evidence. If your environment cannot upload to Drive, deliver complete Git URLs, hashes and reports without inventing Drive links; MAIN can archive after handoff. Never disclose bearer URLs or secrets.
- Historical [IMPORT_PROVENANCE.md](IMPORT_PROVENANCE.md) and dated 4-Nov status are preserved as archival snapshots. This document does not rewrite their historical facts or award approvals.

**Next real milestone: one playable ALFA-1 combat ROM, not a new research/verification bureaucracy.**
