; Vine logic and vine collision masks (bank 2, runs in vblank under TIM64T).
; Vine 0 grows from the top window (map rows 0..4), vine 1 from the bottom window (rows 5..9).
; Directions: 0 right, 1 left, 2 down, 3 up. Cells are packed as row*16+col; $FF = none.
VineRoot = 8
GrowDelay = 180
VineLogic
        lda Dead
        beq VineAlive
        jmp ToB0Vines
VineAlive
        ; First resolve pending escape / axe hit. All mutations precede cache.
        jsr AxeCutCheck
        lda CutCell
        and CutCell+1
        cmp #$FF
        beq NoPendingCut
        ldx #1
CutBoth
        lda CutCell,x
        cmp #$FF
        beq CutNext
        jsr RetractStep
        ; Actual integrated R3-derived backward traversal.
        ; Split-region interim checkpoint: owner is known from hit row.
        ; The only surviving orthogonal neighbor after clearing a tip is its predecessor.
        stx V3
        lda CutCell,x
        sta V1
        lda TipRow,x
        cmp #$FF
        beq CutEmpty
        asl
        asl
        asl
        asl
        ora TipCol,x
        sta V0
        lda VineDir,x
        eor #1
        sta V2
FastCutLoop
        ldx V0
        ldy FastByte,x
        lda FastMask,x
        eor #$FF
        and VineMap,y
        sta VineMap,y
        jsr FindPacked
        lda V0
        cmp V1
        beq FastCutFinish
        cpx #$FF
        beq CutEmpty
        stx V0
        jmp FastCutLoop
FastCutFinish
        cpx #$FF
        beq CutEmpty
        txa
        pha
        ldx V3
        and #$0F
        sta TipCol,x
        pla
        lsr
        lsr
        lsr
        lsr
        sta TipRow,x
        lda V2
        eor #1
        sta VineDir,x
        lda #$40
        sta VineRun,x
        bne CutTimer
CutEmpty
        ldx V3
        lda #$FF
        sta TipRow,x
        lda InitDir,x
        sta VineDir,x
        lda #0
        sta VineRun,x
CutTimer
        lda #$FF
        sta CutCell,x
        jsr VineRand
        and #$1F
        clc
        adc #120
        sta GrowTimer,x
        rts
FindPacked
        ; Prefer current direction, then perpendicular alternatives.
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
        cpx #160
        bcs PackedMiss
        lda V3
        beq PackedUpper
        cpx #80
        bcc PackedMiss
        bcs PackedCheck
PackedUpper
        cpx #80
        bcs PackedMiss
PackedCheck
        ldy FastByte,x
        lda VineMap,y
        and FastMask,x
        rts
PackedMiss
        lda #0
        rts
PackedDelta
        byte 1,255,16,240

; ------------------------------------------------------------ axe and capture

AxeCutCheck
        ; A TIA frame can overrun VBlank if all six sample points invoke
        ; TestCell. First probe the exact set of six sample cells as three
        ; byte masks per row. If empty, return; if present, run the original
        ; first-hit sample loop ONLY on the row that contains a hit.
        ; All cut/hit semantics and sample priority remain unchanged.
        lda Swing
        bne AxeCheckSwing
        rts
AxeCheckSwing
        lda SwingHit
        beq AxeCheckActive
        rts
AxeCheckActive
        lda AxeX
        sec
        sbc #40                 ; mask table covers x=40..103
        cmp #64
        bcc AxeCheckXValid
        rts                     ; no sample can overlap any vine column
AxeCheckXValid
        tax                     ; presence-mask index; X not live after call
        lda AxeY
        tay
        lda RowOfY,y
        cmp #10
        bcs AxeProbeBottom
        tay
        lda Row3,y
        tay
        lda VineMap,y
        and AxePresence0,x
        bne AxeProbeTopPositive
        lda VineMap+1,y
        and AxePresence1,x
        bne AxeProbeTopPositive
        lda VineMap+2,y
        and AxePresence2,x
        bne AxeProbeTopPositive
AxeProbeBottom
        lda AxeY
        clc
        adc #7
        tay
        lda RowOfY,y
        cmp #10
        bcs AxeCutDone
        tay
        lda Row3,y
        tay
        lda VineMap,y
        and AxePresence0,x
        bne AxeProbeBottomPositive
        lda VineMap+1,y
        and AxePresence1,x
        bne AxeProbeBottomPositive
        lda VineMap+2,y
        and AxePresence2,x
        bne AxeProbeBottomPositive
AxeCutDone
        rts
AxeProbeTopPositive
        lda #0
        beq AxeCutStart
AxeProbeBottomPositive
        lda #3
AxeCutStart
        sta Temp2
AxeCutLoop
        ldy Temp2
        lda AxeX
        clc
        adc AxeSampleX,y
        tay
        lda ColOfX,y
        sta V0
        ldy Temp2
        lda AxeY
        clc
        adc AxeSampleY,y
        tay
        lda RowOfY,y
        sta V1
        tay
        lda V0
        jsr TestCell
        bne AxeCutHit
        inc Temp2
        lda Temp2
        cmp #6
        bcc AxeCutLoop
        rts

AxeCutHit
        ldx #0
        lda V1
        cmp #5
        bcc AxeCutVine
        inx
AxeCutVine
        txa
        clc
        adc #1
        cmp Captured
        beq AxeCutDone
        lda V1
        asl
        asl
        asl
        asl
        ora V0
        sta CutCell,x
        lda #1
        sta SwingHit
        lda #8
        sta $15
        lda #10
        sta $17
        lda #6
        sta SndA
        rts
CaptureCheck
        lda Captured
        bne CaptureDone
        ldx #1
CaptureLoop
        lda VineRun,x
        and #$40
        bne CaptureNext
        lda TipRow,x
        cmp #$FF
        beq CaptureNext
        lda CutCell,x
        cmp #$FF
        bne CaptureNext
        ; Girl box grown by one pixel against the tip cell.
        lda TipCol,x
        asl
        asl
        adc #48
        sta Temp2
        lda PlayerX
        sec
        sbc Temp2
        clc
        adc #8
        cmp #13
        bcs CaptureNext
        ldy TipRow,x
        lda PlayerY
        sec
        sbc RowTopB2,y
        clc
        adc #12
        cmp #21
        bcs CaptureNext
        txa
        clc
        adc #1
        sta Captured
        ; GirlBlock was computed earlier in this VBlank. Set it immediately:
        ; the next InputLine must not permit one final movement after capture.
        lda #$0F
        sta GirlBlock
        lda #0
        sta EscapeCount
        lda #4
        sta $16
        lda #20
        sta $18
        lda #10
        sta SndB
        rts
CaptureNext
        dex
        bpl CaptureLoop
CaptureDone
        rts
VineRand
        lda Rand
        lsr
        bcc VineRandStore
        eor #$B4
VineRandStore
        sta Rand
        rts
VineCols = 14
DirBit
        byte 8,4,2,1
DCol
        byte 1,255,0,0
DRow
        byte 0,0,1,255
Opposite
        byte 1,0,3,2
InitDir
        byte 2,3
RootRow
        byte 0,9
GrowMin
        byte 1,5
GrowEnd
        byte 5,9
RegionLo
        byte 0,5
RegionEnd
        byte 5,10
AxeSampleX
        byte 0,4,7,0,4,7
AxeSampleY
        byte 0,0,0,7,7,7

; Exact presence OR for AxeSampleX={0,4,7}, ColOfX x=48..103.
AxePresence0
        byte $00,$01,$01,$01,$01,$03,$03,$03,$03,$07,$07,$07,$06,$0E,$0E,$0E
        byte $0C,$1C,$1C,$1C,$18,$38,$38,$38,$30,$70,$70,$70,$60,$E0,$E0,$E0
        byte $C0,$C0,$C0,$C0,$80,$80,$80,$80,$00,$00,$00,$00,$00,$00,$00,$00
        byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
AxePresence1
        byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        byte $00,$10,$10,$10,$10,$30,$30,$30,$30,$70,$70,$70,$60,$E0,$E0,$E0
        byte $C0,$C0,$C0,$C0,$80,$80,$80,$80,$00,$00,$00,$00,$00,$00,$00,$00
AxePresence2
        byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        byte $00,$80,$80,$80,$80,$C0,$C0,$C0,$C0,$C0,$C0,$C0,$40,$40,$40,$40
        include "vinetables.inc"
