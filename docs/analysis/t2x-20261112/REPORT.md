# THE CABIN – T2X / group-clear falsification (2026-11-12)

**Scope:** analysis only, following T2W commit `acab1c3fab7bb0a83baa579a31a02be866c62210`. No gameplay ROM, mapper, main, promotion or independent Verification.

## Reproducible result

Run `python3 docs/analysis/t2x-20261112/test.py`. Exhaustive enumeration over disjoint nonempty subsets of a 12-cell synthetic map (two owners, each 1–6 cells), cutting every nonempty suffix of owner A. Bitmap is partitioned into three 4-cell groups.

**1,771,836 cases checked.** Blind clearing of every touched group disagreed with the exact retained union in **1,650,082 cases**. Minimal counterexample: A={0}, B={1}, cut A at index 0; expected bitmap=2, blind group clear=0. Rebuilding every touched group from authoritative retained paths matched the exact union in **all 1,771,836 cases** (host PASS for this bounded oracle).

**Interpretation:** A group cannot simply be zeroed when removing one vine's suffix; it may contain retained prefix cells or cells of the other vine. A correct group rebuild requires authoritative membership/ordering or an equivalent ownership-preserving update. This test does not establish that any specific G1-valid T1B path exhibits the counterexample. It does not measure 6502 cycles, prove an implementation, or establish F6 feasibility.

## Exact next technical test

1. Read T2V/T2W current source and generate **G1-valid** two-vine path fixtures for provisional hybrid4x8 H12/V16 and uniform4x4 H12/V16, including root cut, middle cut, both vines in one group, simultaneous events.
2. Implement a group rebuild using only the *actual proposed persistent F6 state* (23-byte union plus declared metadata), **not an oracle holding complete paths off-chip**. Test whether ownership and order can be reconstructed after cut, with explicit counterexamples on ambiguity.
3. Assemble isolated 6502 candidate, measure cycle counts and branch/page-crossing worst cases including render, GirlBlock and MonsterBlock cache updates; audit scratch, stack, and raster deadlines. No new game ROM.
4. Compare against T2W conditional 111/115-byte calculations only after lifetime read-before-write proof; retain 8-byte stack reservation.

**Status:** grouped blind clear FAIL; oracle-assisted group rebuild HOST PASS in synthetic bounded domain; full T2 INCONCLUSIVE.

Sources: [T2 handoff](https://github.com/Odourman/The-Cabin-Atari2600/blob/analysis/mainx-t2-handoff-20261111/docs/analysis/t2-20261111/HANDOFF_MAIN_X_T2.md), [Issue #14](https://github.com/Odourman/The-Cabin-Atari2600/issues/14), [T2W commit](https://github.com/Odourman/The-Cabin-Atari2600/commit/acab1c3fab7bb0a83baa579a31a02be866c62210).
