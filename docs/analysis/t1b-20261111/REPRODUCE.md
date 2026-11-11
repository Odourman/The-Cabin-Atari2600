THE CABIN — reproduce T1B host analysis only

Base T1 commit: 9523f98e2daec6708194f5776cb866d84db1ead1.
Work order: debc8b4ebfdc7781d870de8800c23c245279360f.
reference/T1_COMPLETE_EVIDENCE.zip is the immutable T1 deliverable:
07e50f992421b4aa61d638cf146484dd2c425df6acf33cccd7909c9783b75aef.
All original authority copies and matching technical input source/banks are inside.

Dependencies actually used: Python 3.12.14, Pillow 12.3.0, py65 1.2.0.
No assembler, emulator build, Stella/native video or mapper modification is needed.
After extracting COMPLETE_EVIDENCE_T1B.zip into a separate directory:

    python verify_reference.py
    python verify_local_certificates.py
    python check_transitions.py
    python probe_chase_extended.py
    python render_bypass.py

Or run all five with `python reproduce_all.py`.
These commands never invoke DASM, build a ROM, execute GitHub Actions, change
frozen game sources, or modify main. reference/ is read-only input; mutable results
are written only into this package's results/. t1b_model.py loads the exact T1
host geometry file without rewriting it.

Expected local certificate results:
- 988 single-cell forbidden-anchor formulas equal independent direct AABB tests
  for every one of 8633 anchor positions.
- hybrid4x8: 2 checked roots, 1328 checked extensions.
- uniform4x4: 2 checked roots, 2580 checked extensions.
- All 3912 certificates satisfy the geometric obligations; 12 outward entry
  edges are unreachable because they revisit the rooted simple-path prefix.
- No global state search is claimed by these counts. PROOF.md supplies the
  separate induction that uses these local set inclusions.

Expected transition results:
- Unchecked old root regrowth and two stale-snapshot growth commits each split
  the graph into 4005 and 3649 anchors.
- Checked root regrowth waits, then succeeds after the blocking upper tip is cut.
- Either serial order of the two growth candidates accepts first and rejects
  second, preserving 7709 free anchors in one component.
- All 256 prefix pairs of the positive two-vine fixture remain connected.
- 16 fixed-seed histories x 256 events = 4096 events; 458 suffix cuts and 1285
  terminal-deletion obligations in those histories; all monitored invariants hold.
- No connectivity oracle is used to accept a move. Assertions are diagnostics
  and would abort with a counterexample, not select a different move.
- Histories allow more directions/interleavings than actual game RNG/min-run.
  Their horizon is a test stop, not a vine length cap. They corroborate the
  explicit all-history proof and are not its substitute.

Expected CPU fixture results:
- Existing original ROM SHA-256 remains
  23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5.
- 1536 isolated Combat/DirStrip updates, no actual reset replay/native frame claim.
- Goal (96,62), monster start (64,62), 80-pixel cardinal route in connected terrain.
- Observed x64..72/y56..69, goal not reached.
- Steering key equal at 272,784,1296; 512-period comparison holds for 753 pairs.
- Rand 108/27/232 and other door timer 83/51/19 differ at those boundaries.
- Fixture terrain is built with actual TryGrow and controlled initial Rand;
  chase updates do not inject coordinates, Rand, HP or timers. The harness sets
  scratch inputs, stores actual DirStrip results in MonsterBlock and isolates
  routine entry/exit and bank contents. No full TIA/RIOT/stack-budget claim.
- Reference route is a host BFS oracle, not an implemented replacement monster AI.

The proof's conditions are explicit: fixed T1 floor/body/grids, pixel H12/V16,
rooted simple paths, prefix cuts, guard checking even for roots, current-state
validation of each accepted addition. It does not prove actual ROM conformance,
canon approval, dynamic survival/capture safety or a T2–T5 implementation.
