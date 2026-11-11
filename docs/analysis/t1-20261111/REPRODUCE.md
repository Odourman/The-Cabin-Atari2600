THE CABIN — T1 reproducible host analysis

Work order: Git commit debc8b4ebfdc7781d870de8800c23c245279360f,
docs/analysis/MAIN_X_INTEGRERAD_GENOMFORBARHET_2026-11-11.md.
The complete Git-readable authority copies are in authority/.
Technical source: d6bfb7c40a8bd0d11a538ad31a6934a3c770da38.
Preserved matching original source/build snapshot: PoC #12 commit
54a5f090a50b8eab7adfb1261380c18e5ea0cc0d.
Existing ROM SHA-256: 23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5.
The original ROM and original generated inputs are copies, not newly built output.

Use Python 3.12.14, Pillow 12.3.0 and py65 1.2.0 (versions actually used).
If needed, install only these host dependencies in an external virtualenv.
No DASM or Stella invocation is required or performed by these commands.
From the extracted COMPLETE_EVIDENCE.zip directory:

    python verify_inputs.py
    python analyze_geometry.py
    python coverage_and_artwork.py
    python probe_existing_chase.py
    python probe_root_regrowth.py

verify_inputs.py checks every immutable input's size and SHA-256, evaluates the
unchanged historical generator with Path.write_text intercepted in memory, checks
renderlabels against the preserved symbols and checks the existing four-bank ROM.
No generated assembler is written. The closed source image is compared pixel for
pixel against the packaged frozen Step 3A reference. inputs/source_versions.json
records which historical Git files are stale generated outputs/build artifacts.
All non-generated source/generator/assets inputs match the technical anchor.

analyze_geometry.py emits geometry_results.json and two standalone SVG geometric
plots. Its primary geometry and static configuration-space calculations are
checked against an independent ordinary AABB/BFS implementation for empty room,
positive shared-floor fixture, negative clearance fixture and selected sweep
states. The plots are new explanatory geometry plots, not edited game art or
emulator screenshots.

Expected results:
- Logical AABB floor [28,132) x [46,146); 8x12 actors; 8633 integer anchors.
- Positive hybrid fixture: 30 occupied cells, 3+3 segments, 6177 free anchors,
  one cardinal component containing both door spawns.
- Negative uniform4x4 control with unscaled H=12,V=8: components 2581 and 4837,
  different components for the two door spawns. The 8px end passage cannot fit
  a 12px-high actor. This is a deliberately bad host-port model, not a claim
  that the new canon mandates these numbers or the old ROM contains this map.
- Fixed search: 64 cases, 120 events each, 7680 events, 4677 topology checks,
  248 cuts, no disconnected case in the four tested (H,V) combinations.
  This finite search is not an all-state connectivity proof.
- No host length cap: 120 is the search horizon. No maximum vine length is
  checked or applied by the model. The RNG is an external Python test source,
  not the game's shared LFSR. Real growth timers, capture, 2–3s recovery and
  actor movement interleaving are not simulated by this geometry sweep.

coverage_and_artwork.py emits full per-target constructive paths and all source
PNG row color runs. With test H=12,V=16, each vine has a witness to 180/180 ordinary
shared cells when alone, and 173/180 with the other root present. A missing witness
is not an unreachability proof. Both roots' traces and root exemptions are explicit.
The positive paired fixture demonstrates simultaneous opposite-half extension.

probe_existing_chase.py runs actual existing bank0 Combat and bank2 DirStrip code
on a synthetic static terrain fixture; it also uses actual TryGrow to construct
that fixture with controlled Rand only during construction. This is not a normal
reset replay and is not evidence for Issue #13 / 13A-4 capacity or RNG reachability.
During the subsequent 1024 chase updates the harness only supplies scratch V0/V1 and stores the actual DirStrip return in MonsterBlock; it does not inject actor positions, Rand, HP or timer values.
The player is a fixed goal and only the actor's mask is computed, so the full
VineLogic/capture/growth scheduler and native TIA/RIOT timing are not executed.
The second door starts at timer 100 and remains unspawned throughout the fixture.
Expected result: a cardinal route of 80 one-pixel steps exists, but monster0 remains
at x64..72, y56..69; a steering-subsystem state repeats at updates 272 and 784,
period 512. This is not a full-world cycle: Rand, door timer and clock differ.
No game cycles or scanline budgets are asserted by this test.

results/ contains the original deterministic result files and the complete CPU
trace. FULL source inputs, authority copies, code and hash manifests are in
COMPLETE_EVIDENCE.zip. The delivery branch also exposes the principal report,
scripts and results directly. No game code, original source, ROM, canon, main,
existing experiment branch, mapper, PR or official approval is changed.

T1 only. T2–T5 and Issue #13/13A-4 are not executed here.

probe_root_regrowth.py tests a separate, explicit full-grid transition sequence:
upper vine reaches row9 while both roots exist; lower root is cut; upper grows
one cell to row10; lower root returns through the old no-Clearance root branch.
At H=12,V=16 the final root-to-tip gap is only 8 pixels; the free graph splits
into 4005 and 3649 anchors. Ordinary root clearance would reject that placement.
This is a counterexample to blindly reusing the old root exemption on a shared
map, not a canonical game replay. Root absence/regrowth and recovery-time
interleaving are explicit assumptions and must not be called reset-proven.
