# THE CABIN – MAIN / Full game development handoff (2026-11-30)

## Current authority
User authorized the entire game's development in one mandate, followed by a stop of the unavailable Codex session and authorization of MAIN's infrastructure modernization. No game implementation was completed in that session. All internal implementation gates within the new full-game scope are superseded; no further micro-authorization is needed. MAIN retains product promotion, canon-deviation review and separate independent verification. Technical decisions, balancing and architecture belong to ROM DEVELOPMENT.

## Sources to read
- Project root: https://github.com/Odourman/The-Cabin-Atari2600
- Canon: GAME_DESIGN.md, docs/canon/README.md and the eight Project Sources 00–07. Later user decisions supersede only affected scope.
- Drive project: https://drive.google.com/drive/folders/1DQnlYNoR0VhLwJon9hPiSuycj85FYK0z
- Research: https://drive.google.com/drive/folders/1tluuZUfNK-9wnT7RgRTIRtVNbvXam2NN
- Canon: https://drive.google.com/drive/folders/1AGOStmI3MtCOp9IKn6ZP7NY3hdpxSc31
- ROM evidence: https://drive.google.com/drive/folders/1JE38V5tg0IF5tdcc2KeKnZYhHDW1dPkG
- Technical manuals: https://drive.google.com/drive/folders/1kWPE5XxEx20AELct2khuMRlutz9dCS0x
- Historical 30 tricks: https://docs.google.com/document/d/1ASGA7wDZNsYNILVOswdQJfdvpOBtDKM2/edit
- Research dissertation: https://drive.google.com/file/d/1IHKg63PZGAYoi3fdJdwmOYsomDxumlIv/view
- 30 tricks recombination: https://docs.google.com/document/d/1dFgqNPsUrEuSajvVC8gGB8odt3WPm54KQXlzUAMCbFI/edit
- Per-object reassessment: https://docs.google.com/document/d/1lC3rz6VF8orv4W1rHSHqAFWZnOlAR5UWcmVfnphGcys/edit
- 30-project analysis: https://docs.google.com/document/d/18qjOK_RItYaC6qU7hfUXYd6YwcYsKFLT/edit
- Source project archive: https://drive.google.com/file/d/1kEnKYU8znhBu6TxHL5EfACQWB8-vn0LK/view
- Index: https://drive.google.com/file/d/1m19gVzhROrc52CjU0Ua0n3pNJy1_Qo_y/view
- Full technical report: https://docs.google.com/document/d/1eZc9OLSnBm7yDr2Ip2W-1fJ42-OV69FO/edit

Read the complete original mandate from MAIN (30 November conversation), not only this operational handoff. Research every trick and every indexed historical project, including Name This Game, then implement applicable techniques. Study all user's other Atari repositories and Drive research; other projects are read-only references, preserve licensing/provenance. Never publish private data or credentials into this public repository.

## Infrastructure audit and transferable workflow patterns
Observed on 30 November via GitHub:
- main at d960f90e19856afa6fabea21fd90f397ac63194d had only frozen-baselines.yml. Frozen 4K builds remain unchanged.
- 49 historical branches returned; inventory them before selecting a gameplay base. Later F6 diagnostic branch c2b9ef9023999687a647ca9e68a3ee3c2807c194 has 13 workflow files. Five-minute recording branch 0e435a32cfd5f8cac558d7060b7b0698963b4ec3 has 14. Historical Actions run 43493624938 succeeded in building and recording Stella.
- Fish Sluice E1B, ede9dee6ac610aba29b577429e7c8b58dc0fec19, .github/workflows/rc5-e1b-final.yml: dual native archives, byte comparison, per-bank SHA, Gopher regression, upload evidence even on failure.
- Wrong Track P5a, 8550f35e27d031ea5e0208afd8e513ae51a31c80, production-native.yml / production-measure.yml: actual branch push, native build and separate measurement. Adapt branch triggers; do not copy old paths blindly.
- The Skraun, 691b39d0f262cd3969eed1ecfe3784dfe6c020a9, gameplay5-regression.yml: real Stella scenes, 262-line checks, actual screenshot/log evidence. Earlier F8-specific script not directly reusable for F6.
- Let Me Out historical run 46325468697: runner and dependencies worked, build failed at actual assembly. Preserve failures rather than equate infrastructure failure with technical infeasibility.
- Drive root/research/migration inventory consulted; not a full read of every historical archive. The full-game developer must finish source and research audit.

## CI-first operation
1. Read the updated AGENTS.md in the infrastructure branch and this handoff. Check connector read/write and local terminal separately. If terminal is offline, use GitHub connector to edit files and create commits on the candidate branch; GitHub-hosted Actions performs actual execution. If workflow write permission fails, use a functioning permitted route or report exact blocker; no fabricated success.
2. Infrastructure smoke tests pinned historical diagnostic only, NOT the new candidate. It rebuilds twice using native DASM and checks exact 16KB hash, records bank SHA/list/symbol files, then runs a real Gopher deterministic regression. No assertion of gameplay, raster or canon PASS. Preserve failure evidence.
3. Choose a full-game base after inspecting all relevant branches, not automatically main or the diagnostic. Create feature/full-game-reconstruction-and-completion from chosen source, copy/adapt infrastructure and update actual source paths. Keep candidate workflow triggers explicitly matching candidate branch and PR. No reliance on a moving ref for a frozen run.
4. Build incremental playable checkpoints, use push/PR workflows (manual dispatch may not be available via connector). Read jobs, logs, artifacts and raw data. Use two fresh builds, source/ROM SHA, per-bank occupancy from listings/symbols, RAM lifetime + stack proof, cycle/raster measurements, real input tests and regression, stress, and video. Use read-only runner contents permission and no privileged PR execution.
5. Resolve problems via research, profiling and tested alternative architectures, not prolonged waiting or isolated models. Prefer F6 16KB/128-byte RIOT including stack. If demonstrated insufficient after serious attempts, use justified conventional mapper/extra RAM as last resort under 30 November mandate. NTSC first; PAL later. Any gameplay compromise explicitly documented, never called canon-approved.

## Full-game acceptance summary (canon controls exact details)
Single-screen cabin; two independently opening/closing doors, two monsters with separate timers, girl 8-way normalized movement and four-way axe, immediate held-fire repeat, one target per swing with monster priority; lethal live-monster contact; HP 1–5 and progressive difficulty; two independent dynamic vines using shared floor with clearance, immediate distal cut in visual and collision state, tip-only capture, captured vine stops, other grows, exactly three separate valid FIRE edges to escape, post-cut safe tip period; stable readable girl and both tips, permitted monster flicker; MM:SS, death/freeze/blink, GAME RESET only, Normal/Expert switch, sound effects, no music. All visuals and detailed rules from original canon.
Target stable 262 lines per normal NTSC frame, 76 cycles/line, register deadlines, no RAM/stack corruption or bank error. Native DASM actual build, Stella and Gopher where possible, stress target one million active emulated frames where practical, at least five minutes actual gameplay recording with audio. No synthetic mockup or host model substitute.

## Deliverables
Playable .bin, complete sources/build scripts/listings/symbols, exact commit and hash, bank/RAM/CPU budgets, all 30-trick matrix and other-project transfer report, actual functional and stress evidence, true gameplay video, ZIP manifest and accessible Drive/GitHub links. Separate developer observation from independent verification. Final disposition FULL_GAME_COMPLETE_DEVELOPER_PASS only if actually supported, otherwise FULL_GAME_COMPLETE_WITH_LIMITATIONS / PARTIAL_GAME_COMPLETION / TECHNICAL_BLOCKER_REMAINS. No main merge or product promotion without MAIN decision.
