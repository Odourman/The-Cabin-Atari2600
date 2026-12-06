# CAL9 Anti-Camping & Vine Balance Lab

Disposition CAL9_LAB_COMPLETE_KEEP_CAL8B_EXPERT_EXPERIMENT_ONLY. CAL8B frozen primary human playtest candidate, SHA256 d21b2395707df357815db17c08417f669c93ceb5c42084974e55783490b117f0. Optional CAL9E is JITTER2, not a balance fix or primary promotion. No merge, R4 integration, PAL, release or independent verification.

Exact CAL9E ROM SHA256 3d763b19d5794ee6c14349a761350359523ae12b19617386f7705db421f3bbd7, NTSC F6 16384 bytes. Source archive SHA256 651d72a2bc4c85b85ee9d9f81ed370a3447f93d179d9879d327f5c8a0f12fb15. Lab evidence ZIP SHA256 96ec745783ab9b13cb7f4b57c2f13ce9a43d0325a358e56397eb5e2d03c9f95d, 999 manifest entries CRC/hash checked. Report SHA256 8faf5d0cf200e562b9fffbc178a8b09c31d031582e86857abfc6f45c610f616d. Artifacts delivered in chat; Drive folder https://drive.google.com/drive/folders/10CBS3Ng2RjZxnpK6kxjR4-_JQ1sQGTmU created, all four upload operations throttled, NOT archived on Drive. Do not treat folder as backup.

CAL8B exact source https://drive.google.com/file/d/1q4w7g_LqjeQCCMf0BvyXTQknXBEY4Z-X/view. Reproduce CAL9E by changing expert open-door wait only: in game.inc under ExpertWait replace lda #4 / sta DoorTimer,x / rts (5 bytes) with jmp ExpertOpenWait / nop / nop. In result.inc immediately after AntiSyncFloor byte 3,4 and before align 256 insert:
```asm
ExpertOpenWait
        lda Rand
        and #3
        tay
        lda ExpertOpenWaitTable,y
        sta DoorTimer,x
        rts
ExpertOpenWaitTable
        byte 4,4,5,6
```
Fresh clean DASM build with approved shared V1 toolchain matches exact ROM. 20 changed bank3 bytes, no new RAM, unchanged old symbols, same RNG calls. Actual SMOKE_PASS including shared X11 helper. Gopher candidate regression pass. Natural Stella Expert 7200 stepped frames, 173/173 RAM/input/mode checkpoints, 60 arrivals, no death, minimum gap95. 4080 paired SetDoorWait routine trials across two jitter variants; only Expert open-door timer can differ in persistent output. CAL9E adds up to 12 modeled cycles in changed routine. Historical OS2153/2150 FAIL unchanged; no full native WCET/audio/hardware or human approval.

Eight variants built. 146 model trials 957159 frames; dedup 129 lanes 909646 frames, 7631 sample persistent checks, 3810 gaps none below95. Model not native raster or calibrated human reaction. Prior 15min seeded native witness reaches both full vines by observed frame1666; 868/868 checks after minute1 approximate body overlaps vine cells; 14/16 catalogue paths pass central zone. No catalogue redesign implemented. Faster later growth ineffective after saturation. Original canon prohibits progressive vine growth; experimental GROW/LATE125 not adopted. D125 reduced seed2161 camper to 415.7s vs900s but two other seeds survive 360s, delayed version still survives 900s. Stronger drag not adopted; fixed agent planner assumes old drag, limitation. Regrow mixed. Keep rank behavior and Normal unchanged. Expert equal exposure windows, four camper seeds: BASE272 vs JITTER2 247 arrivals; gaps95..97 211/268 vs142/243, 9.19% fewer arrivals and less predictable cadence. Stronger jitter had 17.56% fewer arrivals. All four skilled Expert trials survive 120s each. CAL9E optional A/B human experiment, not unequivocal improvement. Recommend human playtest CAL8B with CAL9E as optional Expert comparator, then separately authorized HEALTH and independent Verification. No further code changes authorized by this report.
