# THE CABIN – Codex handoff reference: door visuals (NON-AUTHORITATIVE MIRROR)

**Date:** 2026-11-06. **Status:** Reference/extracted notes ONLY. This is not a new canon, implementation authorization, nor a substitute for Google Drive originals. If in conflict, original official decision 11 (hinge) supersedes the mirror/symmetry instruction in decision 10. Other master spec and decisions apply in full. For preflight/understanding only. NO ROM or game code changes authorized.

## Source authority

- Door form: MAIN II decision 10: https://drive.google.com/file/d/1V6zCflzbjqRY8awQ5kcuxI3UfLKwZKi6/view
- Superseding hinge clarification: MAIN II decision 11: https://drive.google.com/file/d/18oxaI2fyrs9V78SJw3tsYGjdCxC7zDNL/view
- Master spec / 00–07 originals: https://drive.google.com/drive/folders/1iawY4f8Ci3M3URC8cqC3ohvFHcKyQDs4
- Isolated PoC 2B result: https://drive.google.com/file/d/1xW8qpYmuQLaNdU3MnhXgnHsgMRVta35s/view
- MAIN III decision 45 (advisory preflight mandate): https://drive.google.com/file/d/1QWalu-xbs46eMpVOC-0dJIrx1v1Bh9hR/view
- MAIN II decision 36 (Step 3B gate): https://drive.google.com/file/d/1cYTuQQcFM6Y8JSve0Us-iWGHzjpDn5CO/view

## Visual contract, paraphrased faithfully

1. Two side doors; each has its own OPEN or CLOSED state. The whole screen therefore supports **four combinations** (west closed/east closed, west open/east closed, west closed/east open, west open/east open).
2. CLOSED is a clearly visible vertical brown/dark-brown blade in the respective doorway.
3. OPEN is a visibly free doorway, plus a short horizontal brown door blade opening **inward into the cabin**, immediately shown when the logical state changes. No door rotation or opening animation.
4. Both doors are **left-hinged when viewed while inside the cabin looking toward the respective door**. West hinge at the **south/lower edge** of its doorway. East hinge at the **north/upper edge**. Do not use simple horizontal screen mirroring to infer hinge placement.
5. The v0.2 suggested coordinates (west open x24–43 at y101–104; east open x116–135 at y87–90; door band y87–104) remain **design candidates**, NOT locked collision coordinates or a final pixel oracle. Exact TIA timing, color and visual overlays remain unverified as part of integrated 3B gameplay.
6. The girl may never exit the cabin. Doors do not gain new collision behavior. Monster arrival, timers, touch-to-close etc are governed by the original canon and are NOT implemented by a visual-only test. Do not introduce new mechanics.
7. PoC 2B had an independent limited PASS for A/C candidates switching among 4 defined images, but it did not integrate 3B's moving and animated P0 girl. Neither A nor C has been promoted to the full-game architecture.

## Preparatory requirements only (NOT an executable assignment)

A future visual-only implementation proposal should specify the exact 4 image references or 2 truly independent per-door switchable masks that generate exactly 4 combinations; the pixel oracles must be approved by MAIN. Define a test-only state selector that cannot be confused with actual door timers or monster logic, and provide an independent VERIFICATION II plan for pixels beyond door area, P0 animation/movement, register deadlines, CPU cycles, RAM/stack, normal reset and existing O01 risk. Do not authorize implementation by citing this reference document.
