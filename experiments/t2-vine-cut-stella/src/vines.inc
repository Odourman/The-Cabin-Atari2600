; Diagnostic overscan transaction, no hardware-injected game state.
VineRoot = 8
VineLogic
        jsr DiagnosticTransaction
        jmp ToB0Vines
DiagnosticTransaction
        lda DiagCommand
        cmp #1
        bne DiagNotLoad
        jsr LoadFixture
        jmp DiagMasks
DiagNotLoad
        jsr AdvanceGrowth
        lda DiagCommand
        cmp #2
        bne DiagMasks
        ; Diagnostic hit point is P0 center (+3,+6), not historical axe AABB.
        lda PlayerX
        clc
        adc #3
        tay
        lda ColOfX,y
        sta V0
        lda PlayerY
        clc
        adc #6
        tay
        lda RowOfY,y
        sta V1
        tay
        lda V0
        jsr TestCell
        beq DiagMasks
        ldx #0
        lda V1
        cmp #5
        bcc DiagOwner
        inx
DiagOwner
        lda V1
        asl
        asl
        asl
        asl
        ora V0
        sta CutCell,x
        jsr AtomicCut
        jmp DiagMasks
DiagMasks
        ; Fresh blockers AFTER all accepted writes, before any next input/raster.
        lda PlayerX
        sta V0
        lda PlayerY
        sta V1
        lda #0
        sta Temp
        ldx #3
DiagGirlMask
        txa
        jsr DirStrip
        beq DiagGirlFree
        lda DirBit,x
        ora Temp
        sta Temp
DiagGirlFree
        dex
        bpl DiagGirlMask
        lda Temp
        sta GirlBlock
        sta SecBin             ; DIAGNOSTIC HUD right pair = decimal block mask.
        lda FixtureIndex
        sta MinBin             ; DIAGNOSTIC HUD left pair = fixture 00..04.
        ldx #1
DiagMonsterMask
        lda MonsterX,x
        sta V0
        lda MonsterY,x
        sta V1
        lda ChaseDir,x
        jsr DirStrip
        sta MonsterBlock,x
        dex
        bpl DiagMonsterMask
        lda #0
        sta DiagCommand
        rts
AdvanceGrowth
        ldx #1
DiagGrowLoop
        lda GrowTimer,x
        beq DiagGrowReady
        dec GrowTimer,x
        jmp DiagGrowNext
DiagGrowReady
        jsr FixturePath
        lda Length,x
        cmp FixtureLengths,y
        bcs DiagGrowNext
        tay
        lda (GirlPtr),y
        pha
        and #15
        sta V0
        pla
        lsr
        lsr
        lsr
        lsr
        sta V1
        tay
        lda V0
        jsr SetCell
        lda V0
        sta TipCol,x
        lda V1
        sta TipRow,x
        inc Length,x
        lda #180
        sta GrowTimer,x
DiagGrowNext
        dex
        bpl DiagGrowLoop
        rts

AtomicCut
        ; Tip-to-hit deletion is atomic to all consumers, not constant time.
        lda TipCol,x
        ldy TipRow,x
        jsr ClearCell
        dec Length,x
        lda TipRow,x
        asl
        asl
        asl
        asl
        ora TipCol,x
        cmp CutCell,x
        beq DiagHitRemoved
        jsr FindNeighbour
        jsr StepToNeighbour
        jmp AtomicCut
DiagHitRemoved
        jsr FindNeighbour
        bmi DiagEmpty
        jsr StepToNeighbour
        jmp DiagCutDone
DiagEmpty
        lda #$FF
        sta TipRow,x
DiagCutDone
        lda #$FF
        sta CutCell,x
        lda #150              ; individual 2.5s replay pause at nominal NTSC.
        sta GrowTimer,x
        rts
StepToNeighbour
        tay
        lda TipCol,x
        clc
        adc DCol,y
        sta TipCol,x
        lda TipRow,x
        clc
        adc DRow,y
        sta TipRow,x
        rts
FixturePath
        ; X owner; Y descriptor index; GirlPtr disposable after raster.
        lda FixtureIndex
        asl
        stx Temp
        ora Temp
        tay
        lda FixturePathLo,y
        sta GirlPtr
        lda FixturePathHi,y
        sta GirlPtr+1
        rts
LoadFixture
        lda #$FF
        sta CutCell
        sta CutCell+1
        lda #0
        ldy #29
DiagClearMap
        sta VineMap,y
        dey
        bpl DiagClearMap
        ldx #1
DiagLoadOwner
        jsr FixturePath
        lda FixtureInitialLengths,y
        sta Length,x
        lda #$FF
        sta TipRow,x
        lda #180
        sta GrowTimer,x
        lda Length,x
        beq DiagLoadNext
        sta Temp2
        ldy #0
DiagLoadCell
        sty Temp
        lda (GirlPtr),y
        pha
        and #15
        sta V0
        pla
        lsr
        lsr
        lsr
        lsr
        sta V1
        tay
        lda V0
        jsr SetCell
        lda V0
        sta TipCol,x
        lda V1
        sta TipRow,x
        ldy Temp
        iny
        cpy Temp2
        bcc DiagLoadCell
DiagLoadNext
        dex
        bpl DiagLoadOwner
        ; Two static collision probes, not live monsters.
        lda #72
        sta MonsterX
        lda #88
        sta MonsterX+1
        lda #62
        sta MonsterY
        lda #122
        sta MonsterY+1
        lda #0
        sta ChaseDir
        lda #1
        sta ChaseDir+1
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

FindNeighbour
        ; Direction (0..3) from the tip to an adjacent vine cell of this vine, or $FF.
        lda #3
        sta Temp2
FindLoop
        ldy Temp2
        lda TipRow,x
        clc
        adc DRow,y
        cmp RegionLo,x
        bcc FindNext
        cmp RegionEnd,x
        bcs FindNext
        sta Temp3
        lda TipCol,x
        clc
        adc DCol,y
        ldy Temp3
        jsr TestCell
        bne FindDone
FindNext
        dec Temp2
        bpl FindLoop
FindDone
        lda Temp2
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
        include "vinetables.inc"
        include "fixtures.inc"
