# MAIN IV – Documentation-only update record (2026-11-07)

**Purpose:** remove operational false blockers and integrate the accepted Research guidance in an accessible GitHub/Drive index. This file logs navigation and documentation work **only**; it is not decision 53, does not authorize new gameplay/graphics, and does not approve a ROM.

## What changed in this GitHub documentation commit

- `README.md`: replace obsolete MAIN III read-only next-task paragraph with explicitly active B51/B52 scope, current proof limits, Git-only ALFA handoff and reproducible baseline reference build.
- `AGENTS.md`: replace bootstrap-only B40/R3 intake with MAIN IV B51 and B52, exact frozen code anchor, Code-only handoff fallback, developer L0–L2 and independent L3 boundaries, ALFA P0/P1/M0 safety including NUSIZ0.
- `docs/CURRENT_STATUS.md`: byteidentical status text to Drive `https://drive.google.com/file/d/11WTQAFh28xa88yeBN2rsdyo0mYR_e4Eh/view`, dated and **not** authoritative over original decisions.
- `docs/TECHNICAL_LESSONS_2026-11-07.md`: byteidentical lessons text to Drive `https://drive.google.com/file/d/11mQViLABZcJQE4t_XGRgnnHxyuX4SRiz/view`, notes about research limitations, stage-3B reuse and actual next playable deliverable.
- `docs/SOURCE_INDEX.md`: one authoritative reading order and **one primary ALFA handoff**. Historical source files not rewritten.
- `docs/DOCUMENTATION_UPDATE_2026-11-07.md`: this record.

**Deliberately untouched:** `baselines/**`, `experiments/**`, `.github/workflows/**`, `IMPORT_PROVENANCE.md`, `source_sha256_manifest.json`, reference ROMs, proof archives, existing issues and draft PR #9. This documentation commit is not an implementation of B51/B52, nor a change of any original legal/canon/licensing statement.

## Snapshot and proof state when reviewed

- Frozen source anchor `85c6bad9bc3545c87a955f89a5cfeb85bda9d96c` is the only implementation base authorized by B51, regardless of docs-only `main` updates.
- 3A limited independent PASS; 3B no overall independent PASS (R3/O01 unresolved).
- PoC1 independent overall FAIL on normal F2; existing 12/12 + 1,242 image matches and period/timing partial-PASS retained.
- ALFA-1 no published feature ROM verified at this documentation review.
- Research: 14 Drive items and 13 ZIP members, 12/12 manifest member hashes verified; no new ROM or Stella proof.
- Next action **already** allowed: Codex starts/continues B51 ALFA-1 from pinned 3B, makes own L0–L2 checks, returns one playable candidate, not another preflight.

**Change safety:** This commit only changes Markdown navigation/status; no freeze or promotion gate is reopened.
