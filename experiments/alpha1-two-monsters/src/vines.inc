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
        ; Captured means movement is blocked in ALL directions. The old path
        ; still called four expensive DirStrip scans before overriding GirlBlock.
        ; Avoid wasting VBlank here, preserving time for the OTHER live vine.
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
        jsr AxeCutCheck
        jsr CaptureCheck
        ldx #1
VineLoop
        lda CutCell,x
        cmp #$FF
        beq VineGrowth
        ; Feasibility candidate 2: no timer gate and no per-frame truncation.
        ; The complete suffix is removed before the following raster.
        jsr RetractStep
        jmp VineNext

VineGrowth
        txa
        clc
        adc #1
        cmp Captured
        beq VineNext
        dec GrowTimer,x
        bne VineNext
        lda $0284
        ; TODO: TryGrow can exceed the remaining vblank time; growth stays gated until it is faster.
        cmp #19
        bcs VineGrowNow
        inc GrowTimer,x
        bne VineNext
VineGrowNow
        jsr TryGrow
VineNext
        dex
        bpl VineLoop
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
        ; Cache the column byte and mask once, rather than repeating three
        ; general TestCell calls. X and V0/V1 stay unchanged.
        tay
        lda ColOfX,y
        cmp #VineCols
        bcs StripNone
        tay
        lda ColByte,y
        sta Temp3
        lda ColMask,y
        sta V3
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
        cmp #10
        bcs RowMaskMiss
        tay
        lda Row3,y
        clc
        adc Temp3
        tay
        lda VineMap,y
        and V3
        rts
RowMaskMiss
        lda #0
        rts
HStrip
        ; EXPERIMENTAL: evaluate exactly the existing 0/4/7 pixel probes by
        ; reusing the three AxePresence byte masks. No new lookup table or RAM.
        ; This is a mask-equivalent fast path, NOT the final instant-cut logic.
        tay
        lda RowOfY,y
        cmp #10
        bcs StripNone
        sta Temp3
        ; AxePresence covers exactly X=40..103. For X<40, even X+7
        ; misses the first vine cell (x=48); for X>=104 all miss.
        stx V2
        lda V0
        sec
        sbc #40
        cmp #64
        bcs HStripMaskMiss
        tax
        ldy Temp3
        lda Row3,y
        tay
        lda VineMap,y
        and AxePresence0,x
        bne HStripMaskHit
        lda VineMap+1,y
        and AxePresence1,x
        bne HStripMaskHit
        lda VineMap+2,y
        and AxePresence2,x
        beq HStripMaskMiss
HStripMaskHit
        ldx V2
        jmp StripHit
HStripMaskMiss
        ldx V2
        jmp StripNone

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
        ; Candidate 2: complete the suffix in one CPU call. The bitmap is
        ; the current-region ownership source; parent-first neighbour walk.
        lda TipRow,x
        cmp #$FF
        beq InstantEmpty
InstantLoop
        ldy TipRow,x
        lda Row3,y
        sta V2
        ldy TipCol,x
        lda ColByte,y
        clc
        adc V2
        sta V2
        lda ColMask,y
        eor #$FF
        ldy V2
        and VineMap,y
        sta VineMap,y
        lda TipRow,x
        asl
        asl
        asl
        asl
        ora TipCol,x
        cmp CutCell,x
        bne InstantFind
        lda #$FF
        sta CutCell,x
InstantFind
        jsr FindNeighbour
        bmi InstantEmpty
        tay
        lda TipCol,x
        clc
        adc DCol,y
        sta TipCol,x
        lda TipRow,x
        clc
        adc DRow,y
        sta TipRow,x
        lda Opposite,y
        sta VineDir,x
        lda CutCell,x
        cmp #$FF
        bne InstantLoop
        jsr FindNeighbour
        bmi InstantRoot
        tay
        lda Opposite,y
        sta VineDir,x
InstantRoot
        lda #1
        sta VineRun,x
        jsr VineRand
        and #63
        clc
        adc #120
        sta GrowTimer,x
        rts
InstantEmpty
        lda #$FF
        sta TipRow,x
        sta CutCell,x
        ; Empty-tip direction is set by GrowFromTip on the next placement.
        lda #0
        sta VineRun,x
        rts
FindNeighbour
        ldy VineDir,x
        lda Opposite,y
        sta Temp2
        lda #4
        sta V0
FastFindLoop
        ldy Temp2
        lda TipRow,x
        clc
        adc DRow,y
        cmp RegionLo,x
        bcc FastFindNext
        cmp RegionEnd,x
        bcs FastFindNext
        tay
        lda Row3,y
        sta V2
        ldy Temp2
        lda TipCol,x
        clc
        adc DCol,y
        cmp #VineCols
        bcs FastFindNext
        tay
        lda ColByte,y
        clc
        adc V2
        sta V2
        lda ColMask,y
        ldy V2
        and VineMap,y
        bne FastFindDone
FastFindNext
        inc Temp2
        lda Temp2
        and #3
        sta Temp2
        dec V0
        bne FastFindLoop
        lda #$FF
        rts
FastFindDone
        lda Temp2
        rts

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
        lda Grace
        beq CaptureReady
        dec Grace
        rts
CaptureReady
        lda Captured
        bne CaptureDone
        ldx #1
CaptureLoop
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
