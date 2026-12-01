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
        dec Timer,x
        bne LogicDone
        jsr Grow
LogicDone
        jmp ToRender
; Bank-3 rectangle service; half-open 8x12 or attack rectangle, coordinates
; relative to floor x28 and y0. Scan up to three rows, both actual prefix spans.
RectService
        lda Length
        ora Length+1
        bne RectNonempty
        jmp RectMiss
RectNonempty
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
        bcc RectYValid
        jmp RectMiss
RectYValid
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
; Same row-major, lower-owner-first selection as F4.
RectRow
        sty QY
        lda Length+1
        beq RectUpper
        tya
        clc
        adc Base+1
        cmp Limit+1
        bcc RectUpper
        beq RectLowerPartial
        tay
        lda FullRows,y
        jmp RectLowerCode
RectLowerPartial
        lda Partial+1
RectLowerCode
        beq RectUpper
        tay
        lda SpanLo,y
        cmp RectHi
        bcc RectLowerHi
        bne RectUpper
RectLowerHi
        lda SpanHi,y
        cmp RectLo
        bcc RectUpper
        ldx #1
        jmp RectHit
RectUpper
        lda Length
        beq RectNextRow
        lda QY
        clc
        adc Base
        cmp Limit
        beq RectUpperPartial
        bcs RectNextRow
        tay
        lda FullRows,y
        jmp RectUpperCode
RectUpperPartial
        lda Partial
RectUpperCode
        beq RectNextRow
        tay
        lda SpanLo,y
        cmp RectHi
        bcc RectUpperHi
        bne RectNextRow
RectUpperHi
        lda SpanHi,y
        cmp RectLo
        bcc RectNextRow
        ldx #0
RectHit
        stx HitOwner
        sec
        jmp ToGameReturn
RectNextRow
        ldy QY
        cpy RectBottom
        beq RectMiss
        iny
        jmp RectRow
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
Cut
        ldx HitOwner
        stx Owner
        inc VineHits
        inc VineDamage,x
        lda Length,x
        cmp #9
        bcc RankHP2
        cmp #21
        bcc RankHP3
        lda #4
        bne RankHP
RankHP2
        lda #2
        bne RankHP
RankHP3
        lda #3
RankHP
        cmp VineDamage,x
        beq RankDestroy
        bcc RankDestroy
        lda Timer,x
        cmp #6
        bcs RankHitDone
        lda #6
        sta Timer,x
RankHitDone
        rts
RankDestroy
        lda #0
        sta Length,x
        sta VineDamage,x
        jsr ChooseAlternate
        jsr SyncTip
        ldx Owner
        lda #90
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
        jsr CheckPair
        bcc UndoGrow
        inc Growth
        ldx Owner
        jsr Random
        and #15
        tay
        lda GrowthDelay,y
        sta Timer,x
        rts

UndoGrow
        ldx Owner
        lda OldLen
        sta Length,x
GrowBlocked
        jsr ChooseAlternate
        jsr SyncTip
        ldx Owner
        lda #7
        sta Timer,x
        rts
GrowthDelay
        byte 16,16,16,17,17,17,18,18,18,19,19,19,20,20,20,21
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
