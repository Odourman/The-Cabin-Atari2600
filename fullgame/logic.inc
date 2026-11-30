        org $F000
Logic
        lda InitFlag
        beq LogicDone
        lda Dead
        bne LogicDone
        lda SkipGrow
        beq GrowPhase
        lda #0
        sta SkipGrow
        jsr Cut
        jmp LogicDone
GrowPhase
        lda Tick
        and #1
        tax
        stx Owner
        txa
        clc
        adc #1
        cmp Captured
        beq LogicDone
        dec Timer,x
        bne LogicDone
        lda #0
        sta Safe,x
        jsr Grow
LogicDone
        jmp ToRender
; Bank-3 rectangle service; half-open 8x12 or attack rectangle, coordinates
; relative to floor x28 and y0. Scan up to three rows, both actual prefix spans.
RectService
        lda RectX
        cmp #104
        bcc RectXValid
        jmp RectMiss
RectXValid
        lsr
        lsr
        sta RectLo
        lda RectX
        clc
        adc RectW
        lsr
        lsr
        sta RectHi
        lda RectY
        cmp #100
        bcc RectLong49
        jmp RectMiss
RectLong49
        lsr
        lsr
        lsr
        sta RectTop
        lda RectY
        clc
        adc RectH
        cmp #100
        bcc RectYOK
        lda #99
RectYOK
        lsr
        lsr
        lsr
        sta RectBottom
        ldy RectTop
RectRow
        sty Dir
        ldx #1
RectOwner
        lda Length,x
        beq RectNextOwner
        tya
        clc
        adc Base,x
        cmp Limit,x
        beq RectPartial
        cpx #0
        bne RectBottomOwner
        cmp Limit,x
        bcs RectNextOwner
        bcc RectFull
RectBottomOwner
        cmp Limit,x
        bcc RectNextOwner
RectFull
        tay
        lda FullRows,y
        bne RectCode
        beq RectNextOwner
RectPartial
        lda Partial,x
        beq RectNextOwner
RectCode
        tay
        lda SpanLo,y
        cmp RectHi
        bcc RectCheckHi
        bne RectNextOwner
RectCheckHi
        lda SpanHi,y
        cmp RectLo
        bcc RectNextOwner
        ; Prefer the live tip if this rectangle touches it, otherwise choose
        ; the proximal cell within the overlap. All occupied cells are solid.
        lda SpanLo,y
        cmp RectLo
        bcs RectQX
        lda RectLo
RectQX
        sta QX
        ldy Dir
        sty QY
        ; If the current terminal row overlaps, test exact terminal x.
        tya
        clc
        adc Base,x
        cmp Limit,x
        bne RectFound
        ldy Limit,x
        lda Starts,y
        bmi RectTipLeft
        ldy Partial,x
        lda SpanHi,y
        bne RectTipCheck
        beq RectTipCheck
RectTipLeft
        ldy Partial,x
        lda SpanLo,y
RectTipCheck
        cmp RectLo
        bcc RectFound
        cmp RectHi
        bcc RectTipUse
        bne RectFound
RectTipUse
        sta QX
RectFound
        jsr HitFound
        jmp ToGameReturn
RectNextOwner
        ldy Dir
        dex
        bpl RectOwner
        cpy RectBottom
        beq RectMiss
        iny
        beq RectLong147
        jmp RectRow
RectLong147
RectMiss
        clc
        jmp ToGameReturn
CutService
        jsr Cut
        lda #1
        sta SkipGrow
        jmp ToGameReturn
; GetRow: X owner, Y row, A span code. X and Y preserved.
GetRow
        tya
        clc
        adc Base,x
        cmp Limit,x
        beq GetPartial
        cpx #0
        bne GetBottom
        cmp Limit,x
        bcs EmptyRow
        bcc FullRow
GetBottom
        cmp Limit,x
        bcc EmptyRow
FullRow
        sty Tmp2
        tay
        lda FullRows,y
        ldy Tmp2
        cmp #0
        rts
GetPartial
        lda Partial,x
        rts
EmptyRow
        lda #0
        rts
; Actual occupancy and O(1) hit index from row entry and direction.
HitCell
        lda QX
        cmp #26
        bcs Miss
        lda QY
        cmp #13
        bcs Miss
        ldx #1
HitLoop
        ldy QY
        jsr GetRow
        tay
        beq HitNext
        lda QX
        cmp SpanLo,y
        bcc HitNext
        cmp SpanHi,y
        bcc HitFound
        bne HitNext
HitFound
        stx HitOwner
        lda QY
        clc
        adc Base,x
        tay
        lda Starts,y
        bmi HitLeft
        sta Tmp
        lda QX
        sec
        sbc Tmp
        jmp HitAdd
HitLeft
        and #127
        sec
        sbc QX
HitAdd
        clc
        adc Entries,y
        sta HitIndex
        sec
        rts
HitNext
        dex
        bpl HitLoop
Miss
        clc
        rts
Cut
        ldx HitOwner
        stx Owner
        lda HitIndex
        sta Length,x
        jsr ChooseAlternate
        jsr SyncTip
        ldx Owner
        lda #1
        sta Safe,x
        jsr Random
        and #15
        clc
        adc #60
        sta Timer,x
        inc Cuts
        rts
; Exact prefix compatibility table. Random start, search 7 alternatives.
ChooseAlternate
        ldx Owner
        lda Base,x
        sta OldBase
        lsr
        sta Tmp
        jsr Random
        and #7
        sta Candidate
        lda #8
        sta Probe
AltLoop
        lda Candidate
        ora Tmp
        tay
        lda LCP,y
        cmp Length,x
        bcc AltNext
        lda Candidate
        asl
        asl
        asl
        asl
        cpx #0
        beq AltTop
        ora #128
AltTop
        cmp OldBase
        beq AltNext
        sta Base,x
        inc Switches
        rts
AltNext
        inc Candidate
        lda Candidate
        and #7
        sta Candidate
        dec Probe
        bne AltLoop
        rts
; Reconstruct only current row code, no occupancy map rebuild.
SyncTip
        ldx Owner
        lda Base,x
        sta Limit,x
        cpx #0
        beq SyncStart
        ora #12
        sta Limit,x
SyncStart
        lda Length,x
        bne SyncLive
        sta Partial,x
        lda #255
        sta TipCol,x
        rts
SyncLive
        lda Base,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda PrefixLo,y
        sta Ptr
        lda PrefixHi,y
        sta Ptr+1
        lda Length,x
        sec
        sbc #1
        tay
        lda (Ptr),y
        sta Partial,x
        ; Find the last row whose entry is <= length-1.
        lda Length,x
        sec
        sbc #1
        sta Tmp
        lda Limit,x
        tay
SyncRow
        cpx #0
        bne SyncBottom
        iny
        bne SyncTest
SyncBottom
        dey
SyncTest
        lda Entries,y
        cmp Tmp
        bcc SyncAccept
        bne SyncEnd
SyncAccept
        tya
        sta Limit,x
        jmp SyncRow
SyncEnd
        ldy Limit,x
        lda Starts,y
        bmi SyncTipLeft
        ldy Partial,x
        lda SpanHi,y
        jmp SyncTipStore
SyncTipLeft
        ldy Partial,x
        lda SpanLo,y
SyncTipStore
        sta TipCol,x
        rts
Grow
        ldx Owner
        lda Length,x
        sta OldLen
        lda Base,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda Length,x
        cmp PathLength,y
        bcc GrowAvailable
        jmp GrowBlocked
GrowAvailable
        inc Length,x
        jsr SyncTip
        ldx Owner
        lda Limit,x
        and #15
        sta QY
        ldy Limit,x
        lda Starts,y
        bmi GrowLeft
        ldy Partial,x
        lda SpanHi,y
        jmp GrowCol
GrowLeft
        ldy Partial,x
        lda SpanLo,y
GrowCol
        sta QX
        asl
        asl
        sta NewX
        lda QY
        asl
        asl
        asl
        sta NewY
        ldx #1
GrowMonCheck
        lda HP,x
        beq GrowMonNext
        lda NewX
        clc
        adc #4
        cmp MonsterX,x
        bcc GrowMonNext
        beq GrowMonNext
        lda MonsterX,x
        clc
        adc #8
        cmp NewX
        bcc GrowMonNext
        beq GrowMonNext
        lda NewY
        clc
        adc #8
        cmp MonsterY,x
        bcc GrowMonNext
        beq GrowMonNext
        lda MonsterY,x
        clc
        adc #12
        cmp NewY
        bcc GrowMonNext
        bne UndoJump
GrowMonNext
        dex
        bpl GrowMonCheck
        jmp CheckOther
UndoJump
        jmp UndoGrow
CheckOther
        jsr CheckPair
        bcc UndoGrow

GrowthOK
        inc Growth
        ldx Owner
        jsr Random
        and #15
        clc
        adc #48
        sta Timer,x
        lda NewX
        clc
        adc #4
        cmp GirlX
        bcc GrowDone
        beq GrowDone
        lda GirlX
        clc
        adc #8
        cmp NewX
        bcc GrowDone
        beq GrowDone
        lda NewY
        clc
        adc #8
        cmp GirlY
        bcc GrowDone
        beq GrowDone
        lda GirlY
        clc
        adc #12
        cmp NewY
        bcc GrowDone
        beq GrowDone
        lda Captured
        bne UndoCaptured
        txa
        clc
        adc #1
        sta Captured
        lda #0
        sta Edges
GrowDone
        rts
UndoCaptured
        dec Growth
        jmp UndoGrow
UndoGrow
        ldx Owner
        lda OldLen
        sta Length,x
GrowBlocked
        jsr ChooseAlternate
        jsr SyncTip
        ldx Owner
        lda #20
        sta Timer,x
        rts
CheckPair
        jmp ToPair
PairReturn
        rts
Random
        lda Rand
        lsr
        bcc SaveRandom
        eor #$B4
SaveRandom
        sta Rand
        rts
DX
        byte 1,255,0,0
DY
        byte 0,0,1,255
        include "logic_data.inc"
LogicEnd
