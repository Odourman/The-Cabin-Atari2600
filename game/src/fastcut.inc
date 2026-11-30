; Bank 0 cut service. Split-region interim geometry; R3 directional traversal.
; The cross-bank entry returns via an identical stub, not directly through RTS.
CutBank0
        jsr CutCore
        jmp ToB2CutReturn
CutCore
        stx V3
        lda CutCell,x
        sta V1
        lda TipRow,x
        cmp #$FF
        bne CutStartLive
        jmp CutEmpty
CutStartLive
        asl
        asl
        asl
        asl
        ora TipCol,x
        sta V0
        lda CutLo,x
        sta Temp
        lda CutHi,x
        sta Temp2
        lda VineDir,x
        eor #1
        sta V2
        ldx V0
        jmp CutDispatch
CutDispatch
        lda V2
        cmp #2
        bcs CutVertical
        cmp #0
        bne CutDispatchLeft
        jmp CutRight
CutDispatchLeft
        jmp CutLeft
CutVertical
        cmp #2
        bne CutDispatchUp
        jmp CutDown
CutDispatchUp
        jmp CutUp
CutRight
        stx V0
        ldy FastByte,x
        lda FastClear,x
        and VineMap,y
        sta VineMap,y
        cpx V1
        bne AdvanceRight
        jmp FinishHit
AdvanceRight
        inx
        ldy FastByte,x
        lda FastMask,x
        and VineMap,y
        bne CutRight
TurnRight
        jmp FindTurn
CutLeft
        stx V0
        ldy FastByte,x
        lda FastClear,x
        and VineMap,y
        sta VineMap,y
        cpx V1
        bne AdvanceLeft
        jmp FinishHit
AdvanceLeft
        dex
        ldy FastByte,x
        lda FastMask,x
        and VineMap,y
        bne CutLeft
TurnLeft
        jmp FindTurn
CutDown
        stx V0
        ldy FastByte,x
        lda FastClear,x
        and VineMap,y
        sta VineMap,y
        cpx V1
        bne AdvanceDown
        jmp FinishHit
AdvanceDown
        txa
        clc
        adc #16
        tax
        cpx Temp
        bcc TurnDown
        cpx Temp2
        bcs TurnDown
        ldy FastByte,x
        lda FastMask,x
        and VineMap,y
        bne CutDown
TurnDown
        jmp FindTurn
CutUp
        stx V0
        ldy FastByte,x
        lda FastClear,x
        and VineMap,y
        sta VineMap,y
        cpx V1
        bne AdvanceUp
        jmp FinishHit
AdvanceUp
        txa
        clc
        adc #240
        tax
        cpx Temp
        bcc TurnUp
        cpx Temp2
        bcs TurnUp
        ldy FastByte,x
        lda FastMask,x
        and VineMap,y
        bne CutUp
TurnUp
        jmp FindTurn
FindTurn
        ; The last cleared cell has at most one remaining occupied neighbor.
        ; Straight was already probed, so only perpendicular directions remain.
        lda V2
        eor #2
        and #2
        sta V2
        jsr ProbePacked
        bne TurnFound
        inc V2
        jsr ProbePacked
        bne TurnFound
        jmp CutEmpty
TurnFound
        jmp CutDispatch
FinishHit
        jsr FindPacked
        jmp FastCutFinish

FastCutFinish
        cpx #$FF
        beq CutEmpty
        stx V0
        ; New tip direction is its incoming surviving edge, not the removed edge.
        jsr FindPacked
        cpx #$FF
        beq CutRootDir
        lda V2
        eor #1
        jmp CutSaveNewDir
CutRootDir
        ldx V3
        lda CutInitDir,x
CutSaveNewDir
        ldx V3
        sta VineDir,x
        lda V0
        and #$0F
        sta TipCol,x
        lda V0
        lsr
        lsr
        lsr
        lsr
        sta TipRow,x
        lda #$40
        sta VineRun,x
        bne CutTimer
CutEmpty
        ldx V3
        lda #$FF
        sta TipRow,x
        lda CutInitDir,x
        sta VineDir,x
        lda #0
        sta VineRun,x
CutTimer
        lda #$FF
        sta CutCell,x
        jsr NextRand
        and #$1F
        clc
        adc #120
        sta GrowTimer,x
        rts
FindPacked
        jsr ProbePacked
        bne PackedFound
        lda V2
        eor #2
        and #2
        sta V2
        jsr ProbePacked
        bne PackedFound
        inc V2
        jsr ProbePacked
        bne PackedFound
        ldx #$FF
PackedFound
        rts
ProbePacked
        ldy V2
        lda PackedDelta,y
        clc
        adc V0
        tax
        cpx Temp
        bcc PackedMiss
        cpx Temp2
        bcs PackedMiss
        ldy FastByte,x
        lda FastMask,x
        and VineMap,y
        rts
PackedMiss
        lda #0
        rts
PackedDelta
        byte 1,255,16,240
CutInitDir
        byte 2,3
CutLo
        byte 0,80
CutHi
        byte 80,160
        include "fastcut_tables.inc"
CutServiceEnd
