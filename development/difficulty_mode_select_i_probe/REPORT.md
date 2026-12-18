# DIFFICULTY & MODE SELECT I - initial pressure layout probe

Status: IMPLEMENTATION_INCOMPLETE / PROBE_DOES_NOT_ASSEMBLE / NO_CANDIDATE / NO_PROMOTION.

Base: HELD AXE IV INTEGRATED, source commit 3b3fe693e1a724de0d818c4c79d48e1ee7f6f0fb; baseline ROM SHA-256 26e76960dbc6f2603b13c25655bf4cec7f79856692248dce5428a94e3d3169a9. Two clean builds and SMOKE_PASS from prior checkpoint reused.

The accompanying pressure_unbuildable.patch is an experiment against CORE intwork/integrated, not a deliverable ROM. It implements a prospective SetDoorWait table with 42 base bytes and 42 mask bytes. It does not implement initialization, bonus, menu, full liveness, timing, audio or tests. It has not been executed. Apply via patch -p1 in a copy of that directory, then run PATH=<qualified-kit>/bin:$PATH bash build.sh.

DASM terminates with result.inc error at its existing $F900 guard. LabAntiFloor ends at $F95E, 94 bytes past the guard. Baseline LabAntiFloor ends at $F8FA, leaving six bytes before $F900. This proves only that this straightforward placement fails; it does not prove that no compliant implementation fits. Baseline has other padding, but it has not been established to be safe or accessible for this purpose. No guard or bank gate was altered to force a build.

A separate abstract Python table calculation covered 28,672 combinations (7 levels, 2 modes, 2 slots, 4 door states, 256 RNG values) and checked interval endpoints and equal counts against a manually transcribed table. It is not a test of assembled 6502 code, RNG progression or a substitute for the required evidence. Initial timers and door bonuses remain unimplemented.

No mode-select implementation, measured post-change timing, qualifying 16 KiB build, video, independent verification, merge or promotion exists. Remaining work includes safe space and liveness analysis, isolated P/M, integration and all specified functional, timing, raster and audio tests. Preserve baseline and existing technical limitations.
