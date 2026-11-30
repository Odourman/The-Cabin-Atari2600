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
CutNext
        dex
        bpl CutBoth
        jmp CaptureAndMasks
NoPendingCut
        ldx #1
VineLoop
        txa
        clc
        adc #1
        cmp Captured
        beq VineNext
        dec GrowTimer,x
        bne VineNext
        lda VineRun,x
        and #$BF
        sta VineRun,x
        lda $0284
        cmp #19
        bcs VineGrowNow
        inc GrowTimer,x
        bne VineNext
VineGrowNow
        jsr TryGrow
VineNext
        dex
        bpl VineLoop
CaptureAndMasks
        jsr CaptureCheck
        lda Captured
        beq GirlMaskDynamic
        lda #$0F
        sta GirlBlock
        jmp GirlMaskReady
GirlMaskDynamic
        ; Girl: one blocked bit per joystick direction.
        lda PlayerX
        sta V0
        lda PlayerY
        sta V1
        lda #0
        sta Temp
        ldx #3
GirlMaskLoop
        txa
        jsr DirStrip
        beq GirlDirFree
        lda DirBit,x
        ora Temp
        sta Temp
GirlDirFree
        dex
        bpl GirlMaskLoop
GirlMaskDone
        lda Temp
        sta GirlBlock
GirlMaskReady
        ; Monsters: is the next pixel in the current move direction a vine?
        ldx #1
MonsterMaskLoop
        lda #0
        sta MonsterBlock,x
        lda HP,x
        beq MonsterMaskNext
        lda MonsterX,x
        sta V0
        lda MonsterY,x
        sta V1
        lda ChaseDir,x
        ldy Stun,x
        beq MonsterDirReady
        lda KnockM,x
MonsterDirReady
        jsr DirStrip
        sta MonsterBlock,x
MonsterMaskNext
        dex
        bpl MonsterMaskLoop
        jmp ToB0Vines

; ------------------------------------------------------------ collision strips
DirStrip
        ; A = direction, box at V0,V1 (8x12). Returns A=1 (Z clear) if the next pixel holds vine.
        cmp #2
        bcs DirVertical
        cmp #1
        beq DirLeft
        lda V0
        clc
        adc #8
        jmp VStrip
DirLeft
        lda V0
        sec
        sbc #1
        jmp VStrip
DirVertical
        bne DirUp
        lda V1
        clc
        adc #12
        jmp HStrip
DirUp
        lda V1
        sec
        sbc #1
        jmp HStrip
VStrip
        ; Column at pixel x=A, rows covering V1..V1+11.
        tay
        lda ColOfX,y
        cmp #VineCols
        bcs StripNone
        sta Temp3
        ldy V1
        lda RowOfY,y
        jsr TestColRow
        bne StripHit
        lda V1
        clc
        adc #6
        tay
        lda RowOfY,y
        jsr TestColRow
        bne StripHit
        lda V1
        clc
        adc #11
        tay
        lda RowOfY,y
        jsr TestColRow
        bne StripHit
StripNone
        lda #0
        rts
StripHit
        lda #1
        rts
TestColRow
        tay
        lda Temp3
        jmp TestCell
HStrip
        ; Row at pixel y=A, columns covering V0..V0+7.
        tay
        lda RowOfY,y
        cmp #10
        bcs StripNone
        sta Temp3
        ldy V0
        lda ColOfX,y
        ldy Temp3
        jsr TestCell
        bne StripHit
        lda V0
        clc
        adc #4
        tay
        lda ColOfX,y
        ldy Temp3
        jsr TestCell
        bne StripHit
        lda V0
        clc
        adc #7
        tay
        lda ColOfX,y
        ldy Temp3
        jsr TestCell
        bne StripHit
        beq StripNone

; ------------------------------------------------------------ cell access
TestCell
        ; A = col, Y = row. Returns A != 0 (Z clear) if the cell is vine. Uses V3.
        cmp #VineCols
        bcs TestMiss
        cpy #10
        bcs TestMiss
        sta V3
        lda Row3,y
        ldy V3
        clc
        adc ColByte,y
        tay
        lda VineMap,y
        ldy V3
        and ColMask,y
        rts
TestMiss
        lda #0
        rts
CellAddress
        ; A = col, Y = row -> V2 = byte index, A = mask. Uses V3.
        sta V3
        lda Row3,y
        ldy V3
        clc
        adc ColByte,y
        sta V2
        lda ColMask,y
        ldy V2
        rts
SetCell
        jsr CellAddress
        ora VineMap,y
        sta VineMap,y
        rts
ClearCell
        jsr CellAddress
        eor #$FF
        and VineMap,y
        sta VineMap,y
        rts

; ------------------------------------------------------------ growth
TryGrow
        ; X = vine. Candidate cell in V0 (col), V1 (row), direction in Temp.
        lda TipRow,x
        cmp #$FF
        bne GrowFromTip
        lda #VineRoot
        sta V0
        lda RootRow,x
        sta V1
        lda InitDir,x
        sta Temp
        sta VineDir,x
        jmp GrowPlace
GrowFromTip
        ; Bit 7 of VineRun flags a delayed perpendicular retry.
        ; Only one direction candidate is checked per VBlank, so a blocked
        ; tip cannot cause multiple expensive clearance passes in one frame.
        lda VineRun,x
        bmi GrowRetryDirection
        jsr VineRand
        ldy VineRun,x
        cpy #2
        bcc GrowStraight
        cmp #192
        bcc GrowStraight
        ; Occasional 90-degree turn.
        lda VineDir,x
        cmp #2
        bcs TurnHorizontal
        lda Rand
        and #1
        ora #2
        bne GrowDirReady
TurnHorizontal
        lda Rand
        and #1
        jmp GrowDirReady
GrowStraight
        lda VineDir,x
        jmp GrowDirReady
GrowRetryDirection
        ; $80: first 90-degree alternative; $81: the other.
        ; VineDir holds the last successful direction until a new cell grows.
        lda VineDir,x
        cmp #2
        bcc RetryFromHorizontal
        lda VineRun,x
        and #1                     ; vertical -> horizontal 0/1
        jmp GrowDirReady
RetryFromHorizontal
        lda VineRun,x
        and #1
        ora #2                     ; horizontal -> vertical 2/3
GrowDirReady
        sta Temp
        tay
        lda TipCol,x
        clc
        adc DCol,y
        sta V0
        cmp #VineCols
        bcs GrowFail
        lda TipRow,x
        clc
        adc DRow,y
        sta V1
        cmp GrowMin,x
        bcc GrowFail
        cmp GrowEnd,x
        bcs GrowFail
        lda V0
        ldy V1
        jsr TestCell
        bne GrowFail
        jsr Clearance
        bne GrowFail
GrowPlace
        jsr CellHitsMonster
        bne GrowFail
        ; Clear retry state only after all cell/monster checks succeeded.
        lda VineRun,x
        bpl GrowPlaceNormal
        lda #0
        sta VineRun,x
GrowPlaceNormal
        lda V0
        ldy V1
        jsr SetCell
        lda Temp
        cmp VineDir,x
        beq GrowSameDir
        sta VineDir,x
        lda #0
        sta VineRun,x
GrowSameDir
        inc VineRun,x
        lda V0
        sta TipCol,x
        lda V1
        sta TipRow,x
        jsr VineRand
        and #63
        clc
        adc #GrowDelay
        sta GrowTimer,x
        rts
GrowFail
        ; On an obstacle, attempt each perpendicular direction on successive
        ; growth events. If both fail, back off and reconsider without
        ; forcing an immediate 180-degree turn or corrupting the path.
        lda VineRun,x
        cmp #$80
        beq GrowFailAlternate
        cmp #$81
        beq GrowFailExhausted
        lda #$80
        bne GrowFailStage
GrowFailAlternate
        lda #$81
        bne GrowFailStage
GrowFailExhausted
        lda #2
GrowFailStage
        sta VineRun,x
        lda #6
        sta GrowTimer,x
        rts
Clearance
        ; Precomputed three-byte PF masks. V0,V1,Temp and X preserved.
        ldy Temp
        lda ClearStartRow,y
        clc
        adc V1
        sta Temp2
        lda ClearEndRow,y
        clc
        adc V1
        sta V2
        lda ClearMaskBase,y
        clc
        adc V0
        sta V3
ClearMaskRow
        ldy Temp2
        cpy #10
        bcs ClearMaskNext
        lda Row3,y
        sta Temp3
        ldy V3
        lda ClearMask0,y
        ldy Temp3
        and VineMap,y
        bne ClearBlocked
        ldy V3
        lda ClearMask1,y
        ldy Temp3
        and VineMap+1,y
        bne ClearBlocked
        ldy V3
        lda ClearMask2,y
        ldy Temp3
        and VineMap+2,y
        bne ClearBlocked
ClearMaskNext
        inc Temp2
        lda Temp2
        cmp V2
        bne ClearMaskRow
ClearFree
        lda #0
        rts
ClearBlocked
        lda #1
        rts

CellHitsMonster
        ; Candidate cell V0,V1 against both live monster boxes. A != 0 if blocked.
        lda V0
        asl
        asl
        adc #48
        sta Temp2
        ldy V1
        lda RowTopB2,y
        sta Temp3
        ldy #1
CellMonsterLoop
        lda HP,y
        beq CellMonsterNext
        lda MonsterX,y
        sec
        sbc Temp2
        clc
        adc #8
        cmp #12
        bcs CellMonsterNext
        lda MonsterY,y
        sec
        sbc Temp3
        clc
        adc #12
        cmp #20
        bcs CellMonsterNext
        lda #1
        rts
CellMonsterNext
        dey
        bpl CellMonsterLoop
        lda #0
        rts

; ------------------------------------------------------------ cutting
RetractStep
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
        cmp RootRow,x
        bne CutKeepDir
        lda TipCol,x
        cmp #VineRoot
        bne CutKeepDir
        lda InitDir,x
        bne CutSaveDir
CutKeepDir
        lda V2
        eor #1
CutSaveDir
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
