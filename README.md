# The Cabin – Atari 2600

Private source repository for **The Cabin**, an Atari 2600 game developed under a separate MAIN / ROM DEVELOPMENT / independent VERIFICATION workflow. This repository is being prepared for **Codex Cloud** to replace the previous ROM DEVELOPMENT chat.

## Repository status

**BOOTSTRAP ONLY — official assembler source code has not yet been imported.** Do not treat this repository as a buildable or independently verified game-ROM source until a source-intake and byte-identical rebuild is completed and independently reviewed.

| Existing artifact | Status | ROM SHA-256 |
| --- | --- | --- |
| Steg 3A – girl movement/collision | Independent PASS within narrow 4 KB NTSC scope | `2608be3528988069e416722df2aa64cd645aac2aa5091d16a8110ef027515443` |
| Steg 3B – girl walking animation | Implemented; overall PASS withheld pending debugger-reset disposition | `e8acbbac448d9bd75409d9637989bb7fd86067c8cf73b02c5ded37a7db462502` |

Normal F2/GAME RESET has passed synchronized independent tests for both ROMs (D-3B-R2). Historical debugger-reset 4-pixel mismatch remains unexplained; diagnostic D-3B-R3 is authorized but not yet accepted as complete. O01 startup jitter remains open.

## Codex rules

Read [AGENTS.md](AGENTS.md) before any work. Codex is **ROM DEVELOPMENT only**. MAIN III authorizes scope; VERIFICATION II independently verifies outputs. Do not implement gameplay, change ROMs, or claim final PASS without a separately approved development assignment.

## Project source of truth

- [The Cabin Google Drive root](https://drive.google.com/drive/folders/1DQnlYNoR0VhLwJon9hPiSuycj85FYK0z)
- [Original Project Sources 00–07](https://drive.google.com/drive/folders/1iawY4f8Ci3M3URC8cqC3ohvFHcKyQDs4)
- [Latest applicable MAIN III decision 40 at bootstrap](https://drive.google.com/file/d/1VU64K7qrQdZxwZtENhe5A46UPPMpsmcw/view)

Next planned repository task: import the exact original developer archives and source files into an explicitly labeled baseline, verify source file hashes, and reproduce the 4,096-byte ROM build **without modifying the source**. Any resulting evidence sent between chats must have verified Google Drive links.
