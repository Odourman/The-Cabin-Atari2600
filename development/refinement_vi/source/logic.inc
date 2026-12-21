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
RectMissEarly
        clc
        jmp ToGameReturn
RectNonempty
        lda RectX
        cmp #104
        bcs RectMissEarly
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
        bcs RectMissEarly
RectYValid
        lsr
        lsr
        lsr
        tay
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
; Same row-major, lower-owner-first selection as F4.
RectRow
        bit QY
        bmi RectUpper
        tya
        ora Base+1
        cmp Limit+1
        bcc RectUpper
        beq RectLowerPartial
        tax
        lda FullRows,x
        beq RectUpper
        tax
RectLowerSpan
        lda RectHi
        cmp SpanLo,x
        bcc RectUpper
        lda SpanHi,x
        cmp RectLo
        bcc RectUpper
        ldx #1
        stx HitOwner
        jmp CaptureHitIndex
RectUpper
        bit QY
        bvs RectNextRow
        tya
        ora Base
        cmp Limit
        beq RectUpperPartial
        bcs RectNextRow
        tax
        lda FullRows,x
        beq RectNextRow
        tax
RectUpperSpan
        lda RectHi
        cmp SpanLo,x
        bcc RectNextRow
        lda SpanHi,x
        cmp RectLo
        bcc RectNextRow
        ldx #0
RectHit
        stx HitOwner
        jmp CaptureHitIndex
RectNextRow
        cpy RectBottom
        beq RectMiss
        iny
        bne RectRow ; row is bounded 0..12, never wraps
RectMiss
        clc
        jmp ToGameReturn
RectLowerPartial
        ldx Partial+1
        beq RectUpper
        bne RectLowerSpan
RectUpperPartial
        ldx Partial
        beq RectNextRow
        bne RectUpperSpan
        ds $F0C9-*,$EA
RegrowSelect
        lda RunMode
        and #$40                ; bit 7 is mixed-mode history, not difficulty
        beq RegrowNormal
        lda #84
        ; Taken page-crossing branch costs 4 cycles, versus Normal JMP's 3.
        bne RankRegrowStore
RegrowNormal
        lda #84                ; both modes inherit prior Expert regrowth
        jmp RankRegrowStore
        if * != $F0D8
        err
        endif

; VCL-I: exact earliest rootward intersection within the original chosen row.
; All catalogue rows are contiguous and traversed monotonically. Y is the
; selected row, X the original selected owner. Use first prefix span to
; recover the starting column without a cell walk. The former HP slot is
; phase-local pending index (HitIndex itself aliases ObjectTint in B1).
CaptureHitIndex
        tya
        ora Base,x
        tay
        lda Entries,y
        sta Probe
        tya
        lsr
        lsr
        lsr
        lsr
        tay
        lda PrefixLo,y
        sta Ptr
        lda PrefixHi,y
        sta Ptr+1
        ldy Probe
        lda (Ptr),y
        tay
        lda SpanLo,y
        cmp RectLo
        bcc HitFromLeft
        cmp RectHi
        bcc HitAtStart
        sbc RectHi ; carry set by CMP, includes equality
        bcs HitAdd
HitFromLeft
        lda RectLo
        sec
        sbc SpanLo,y
        bcs HitAdd
HitAtStart
        lda #0
HitAdd
        clc
        adc Probe
        asl                 ; pack rootward index and owner in phase-local HitOwner
        ora HitOwner
        sta HitOwner
        sec
        jmp ToGameReturn

        ds $F11D-*,$EA
; VCL-I: one logical length store, rebuild existing prefix/row cache.
; Other owner's length/timer/base/limit/partial untouched. N=1 -> all;
; N=2 -> inner or outer (middle absent). Monster priority unchanged.
Cut
        lda HitOwner
        lsr
        tay
        lda #0
        rol
        tax
        stx Owner
        nop
        nop
        jsr DurabilityCall
        cpy #$FF
        beq DurableNoCommit
        lda #2
        sta SkipGrow
        tya
CommitCut
        sta Length,x
        jsr ChooseAlternate
        jsr SyncTip
        jmp RegrowSelect
DurableNoCommit
        lda #1
        sta SkipGrow
        rts
        if * > $F146
        err
        endif
        ds $F146-*,$EA

RankRegrowStore
        sta Timer,x
        nop
        nop
        rts
; Exact prefix alternatives: descending LCP+1 thresholds and cumulative masks.
; All eight cyclic start positions retained; Random called exactly once.
; X is owner from Cut, preserved by durability and Random.
ChooseAlternate
        lda Base,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda AltOffset,y
        tay                     ; Random preserves Y
        jsr Random
        and #7
        sta Candidate
        lda Length,x
        cmp AltRows,y
        bcs AltDone              ; no other path can retain this prefix
AltEligible
        iny
        iny
        cmp AltRows,y
        bcc AltEligible          ; zero sentinel always stops, even Length=0
        dey
        lda AltRows,y            ; singleton ordinal 0..7, otherwise mask >= 17
        cmp #8
        bcc AltOrdinal
        sta Tmp
        ldy Candidate
AltLoop
        lda CLBitMask,y          ; original 15 entries repeat first seven bits
        and Tmp
        bne AltFound
        iny
        bne AltLoop              ; at most seven rejected bits, Y<=14
AltFound
        tya
        and #7
AltOrdinal
        asl
        asl
        asl
        asl
        cpx #0
        beq AltTop
        ora #128
AltTop
        sta Base,x
AltDone
        rts
; Reconstruct only current row code, no occupancy map rebuild.
SyncTip
        lda Base,x
        bpl SyncStart           ; Base bit 7 is owner
        ora #12
SyncStart
        sta Limit,x
        lda Length,x
        bne SyncLive
        sta Partial,x
        rts
SyncLive
        ; A is still the nonzero Length from SyncStart.
        sec
        sbc #1
        sta Tmp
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
        ldy Tmp
        lda (Ptr),y
        sta Partial,x
        ; P2: choose the direction once; use exclusive length threshold.
        ; Defer the Limit store until the first out-of-prefix row.
        ldy Limit,x
        txa
        bne SyncBottom
SyncRow
        iny
        lda Entries,y
        cmp Length,x
        bcc SyncRow
        dey
        sty Limit,x
        rts                     ; caller does not consume A/Y/flags
SyncBottom
        dey
        lda Entries,y
        cmp Length,x
        bcc SyncBottom
        iny
        sty Limit,x
        rts
        if * > $F1DD
        err
        endif
        ds $F1DD-*,$EA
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
        nop
        nop
        ldx Owner
        jsr Random
        and #15
        tay
        lda GrowthDelay,y
        sta Timer,x
        rts

GrowBlocked
        ; RR1 SAFE: generated catalogue forbids full-path extension.
        ; Consume the exact same RNG draw; retain SyncTip.
        jsr Random
        jsr SyncTip
        ldx Owner
        lda #7
        sta Timer,x
        rts
GrowthDelay
        byte 12,12,12,12,12,12,12,12,17,17,17,17,17,17,17,17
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
