; G3 shared floor, G1 H12/V16 clearance, no per-vine region split.
VineCols = 20
VineLogic
        lda Dead
        beq LiveVines
        jmp ToB0Vines
LiveVines
        lda CutTarget
        cmp #$FF
        bne CutPending
        jsr AxeCutCheck
        lda CutTarget
        cmp #$FF
        beq DoGrowth
CutPending
        jsr RetractStep
        jmp CaptureAndMasks
DoGrowth
        ldx #1
GrowLoop
        txa
        clc
        adc #1
        cmp Captured
        beq GrowNext
        dec GrowTimer,x
        bne GrowNext
        lda VineState,x
        and #$BF
        sta VineState,x
        lda $0284
        cmp #20
        bcs DoGrowNow
        inc GrowTimer,x
        bne GrowNext
DoGrowNow
        jsr TryGrow
GrowNext
        dex
        bpl GrowLoop
CaptureAndMasks
        jsr CaptureCheck
        lda Captured
        beq GirlMaskDynamic
        lda #$0F
        sta GirlBlock
        jmp GirlMaskReady
GirlMaskDynamic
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
        lda Temp
        sta GirlBlock
GirlMaskReady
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
RetractStep
        jmp ToB0Cut
CutReturn
        rts
GrowStep
        jmp ToB0Grow
GrowReturn
        rts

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
        adc #4
        tay
        lda RowOfY,y
        jsr TestColRow
        bne StripHit
        lda V1
        clc
        adc #8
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
        cmp #13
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


TestCell
        cmp #20
        bcs TestMiss
        cpy #13
        bcs TestMiss
        cpy #2
        bcc TestRoot
        cpy #11
        bcs TestRoot
        sta V3
        lda RowBase,y
        ldy V3
        clc
        adc ColByte,y
        tay
        lda VineMap,y
        ldy V3
        and ColMask,y
        rts
TestRoot
        cmp #10
        bne TestMiss
        lda RootMask,y
        sta V3
        lda RowBase,y
        tay
        lda VineMap,y
        and V3
        rts
TestMiss
        lda #0
        rts
GridID
        cmp #20
        bcs GridMiss
        cpy #13
        bcs GridMiss
        cpy #2
        bcc GridRoot
        cpy #11
        bcs GridRoot
        clc
        adc RowId,y
        rts
GridRoot
        cmp #10
        bne GridMiss
        lda RowId,y
        rts
GridMiss
        lda #$FF
        rts
DecodeID
        cmp #2
        bcc DecodeTop
        cmp #182
        bcs DecodeBottom
        sec
        sbc #2
        ldy #2
DecodeLoop
        cmp #20
        bcc DecodeRegular
        sbc #20
        iny
        bne DecodeLoop
DecodeRegular
        sta V0
        sty V1
        rts
DecodeBottom
        sec
        sbc #171
DecodeTop
        sta V1
        lda #10
        sta V0
        rts
TryGrow
        lda TipId,x
        cmp #$FF
        bne GrowFromTip
        lda #10
        sta V0
        lda RootRow,x
        sta V1
        txa
        clc
        adc #2
        sta Temp
        jmp GrowCheckCell
GrowFromTip
        jsr DecodeID
        lda VineState,x
        and #$30
        bne GrowRetry
        jsr VineRand
        and #7
        bne GrowStraight
        lda VineState,x
        eor #2
        and #2
        sta Temp
        lda Rand
        and #1
        ora Temp
        jmp GrowDir
GrowStraight
        lda VineState,x
        and #3
        jmp GrowDir
GrowRetry
        cmp #$10
        bne RetryOther
        lda VineState,x
        eor #2
        and #2
        jmp GrowDir
RetryOther
        lda VineState,x
        eor #2
        and #2
        ora #1
GrowDir
        sta Temp
        tay
        lda V0
        clc
        adc DCol,y
        sta V0
        lda V1
        clc
        adc DRow,y
        sta V1
GrowCheckCell
        lda V1
        cmp #13
        bcs GrowFail
        cmp #2
        bcs CheckBottom
        cpx #0
        bne GrowFail
        beq CheckCell
CheckBottom
        cmp #11
        bcc CheckCell
        cpx #1
        bne GrowFail
CheckCell
        tay
        lda V0
        jsr GridID
        cmp #$FF
        beq GrowFail
        lda V0
        ldy V1
        jsr TestCell
        bne GrowFail
        jsr Clearance
        bne GrowFail
        jsr CellHitsMonster
        bne GrowFail
        lda Temp
        sta VineState,x
        lda V0
        ldy V1
        jsr GridID
        sta CutTarget
        jsr GrowStep
        rts
GrowFail
        lda VineState,x
        and #$30
        cmp #$10
        beq Retry2
        cmp #$20
        beq RetryReset
        lda #$10
        bne RetrySave
Retry2
        lda #$20
        bne RetrySave
RetryReset
        lda #0
RetrySave
        sta V2
        lda VineState,x
        and #3
        ora V2
        sta VineState,x
        lda #6
        sta GrowTimer,x
        rts
Clearance
        ldy Temp
        lda ClearRowBase,y
        clc
        adc V1
        tay
        lda ClearStartRow,y
        sta Temp2
        lda ClearEndRow,y
        sta V2
        ldy Temp
        lda ClearMaskBase,y
        clc
        adc V0
        sta V3
ClearRow
        ldy Temp2
        lda RootMask,y
        beq ClearRegular
        ldy V3
        lda ClearRootOK,y
        beq ClearNext
        ldy Temp2
        lda RootMask,y
        sta Temp3
        lda RowBase,y
        tay
        lda VineMap,y
        and Temp3
        bne ClearBlocked
        beq ClearNext
ClearRegular
        lda RowBase,y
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
ClearNext
        inc Temp2
        lda Temp2
        cmp V2
        bne ClearRow
        lda #0
        rts
ClearBlocked
        lda #1
        rts
CellHitsMonster
        lda V0
        asl
        asl
        clc
        adc #40
        sta Temp2
        ldy V1
        lda RowTopB2,y
        sta Temp3
        lda RowEndB2,y
        sec
        sbc Temp3
        clc
        adc #12
        sta V2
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
        cmp V2
        bcs CellMonsterNext
        lda #1
        rts
CellMonsterNext
        dey
        bpl CellMonsterLoop
        lda #0
        rts
AxeCutCheck
        lda Captured
        bne AxeDone
        lda Swing
        beq AxeDone
        lda SwingHit
        bne AxeDone
        lda #0
        sta Temp2
AxeLoop
        ldy Temp2
        lda AxeX
        clc
        adc AxeSampleX,y
        cmp #160
        bcs AxeNext
        tay
        lda ColOfX,y
        sta V0
        ldy Temp2
        lda AxeY
        clc
        adc AxeSampleY,y
        cmp #160
        bcs AxeNext
        tay
        lda RowOfY,y
        sta V1
        tay
        lda V0
        jsr TestCell
        bne AxeHit
AxeNext
        inc Temp2
        lda Temp2
        cmp #9
        bcc AxeLoop
AxeDone
        rts
AxeHit
        lda V0
        ldy V1
        jsr GridID
        sta CutTarget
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
        lda VineState,x
        and #$40
        bne CaptureNext
        lda TipId,x
        cmp #$FF
        beq CaptureNext
        jsr DecodeID
        lda V0
        asl
        asl
        clc
        adc #40
        sta Temp2
        lda PlayerX
        sec
        sbc Temp2
        clc
        adc #9
        cmp #14
        bcs CaptureNext
        ldy V1
        lda RowEndB2,y
        sec
        sbc RowTopB2,y
        clc
        adc #14
        sta V2
        lda PlayerY
        sec
        sbc RowTopB2,y
        clc
        adc #13
        cmp V2
        bcs CaptureNext
        txa
        clc
        adc #1
        sta Captured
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
DirBit
        byte 8,4,2,1
DCol
        byte 1,255,0,0
DRow
        byte 0,0,1,255
RootRow
        byte 0,12
AxeSampleX
        byte 0,4,7,0,4,7,0,4,7
AxeSampleY
        byte 0,0,0,4,4,4,7,7,7
        include "vinetables.inc"
