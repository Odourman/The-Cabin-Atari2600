; C3 bank3 standalone result kernel. Record bytes $F0-$F4 survive GAME RESET.
; Only dead/result display uses this overlay; all live data stays untouched.
MenuLeft = $A2 ; 10 rows of packed minute digits
MenuRight = $AC ; 10 rows of packed second digits
MenuD0 = $B6
MenuD1 = $B7
MenuD2 = $B8
MenuD3 = $B9
MenuIndex = $BA
MenuStop = $BB
MenuSec = $BC
MenuTmp = $BD
SaveBest
        bit RunMode
        bmi BestDone ; mixed run is not eligible
        ldx #0
        bvc BestCompare
        ldx #2
BestCompare
        lda MinBin
        cmp BestNormalMin,x
        bcc BestDone
        bne BestStore
        lda SecBin
        cmp BestNormalSec,x
        bcc BestDone
        beq BestDone
BestStore
        lda MinBin
        sta BestNormalMin,x
        lda SecBin
        sta BestNormalSec,x
BestDone
        rts
ResultScreen
        lda #0
        sta $09
        sta $0A
        sta $0D
        sta $0E
        sta $0F
        sta $1B
        sta $1C
        sta $1D
        sta $1E
        sta $1F
        sta $25
        sta $26
        sta $27
        sta $04
        sta $05
        sta $2B
        ldx #0
        lda MinBin
        ldy SecBin
        jsr ResultTime
        ldx #0
        bit RunMode
        bvc ResultBestMode
        ldx #2
ResultBestMode
        lda BestNormalMin,x
        ldy BestNormalSec,x
        ldx #5
        jsr ResultTime
ResultWaitBlank
        lda $0285
        bpl ResultWaitBlank
        sta $02
        lda #0
        sta $01
        ldx #8
        jsr ResultBlank
        lda #$38
        sta $08
        ldx #0
        lda #5
        jsr ResultStatic
        ldx #5
        jsr ResultBlank
        lda #$2A
        sta $08
        ldx #5
        lda #10
        jsr ResultStatic
        ldx #2
        jsr ResultBlank
        lda #$0E
        sta $08
        ldx #0
        lda #5
        jsr ResultDigits
        ldx #6
        jsr ResultBlank
        lda #$2A
        sta $08
        ldx #10
        lda #15
        jsr ResultStatic
        ldx #2
        jsr ResultBlank
        lda #$1E
        sta $08
        ldx #5
        lda #10
        jsr ResultDigits
        ldx #13
        jsr ResultBlank
        sta $02
        lda #2
        sta $01
        lda #35
        sta $0296
        jmp Game
; Four digit offsets (glyph rows contiguous, 5 bytes per digit).
ResultTime
        stx MenuIndex
        sty MenuSec
        jsr ResultDivide
        stx MenuD0
        sty MenuD1
        lda MenuSec
        jsr ResultDivide
        stx MenuD2
        sty MenuD3
        lda MenuIndex
        clc
        adc #5
        sta MenuStop
ResultPrepareRow
        ldx MenuD0
        lda MenuDL0,x
        ldx MenuD1
        ora MenuDL1,x
        ldy MenuIndex
        sta MenuLeft,y
        ldx MenuD2
        lda MenuDR0,x
        ldx MenuD3
        ora MenuDR1,x
        sta MenuRight,y
        inc MenuD0
        inc MenuD1
        inc MenuD2
        inc MenuD3
        inc MenuIndex
        lda MenuIndex
        cmp MenuStop
        bne ResultPrepareRow
        rts
ResultDivide
        ldx #0
ResultDivideLoop
        cmp #10
        bcc ResultDivideDone
        sbc #10
        inx
        bne ResultDivideLoop
ResultDivideDone
        tay
        lda MenuTimes5,y
        tay
        lda MenuTimes5,x
        tax
        rts
        align 256
ResultBlank
        lda #0
ResultBlankLine
        sta $02
        sta $0D
        sta $0E
        sta $0F
        dex
        bne ResultBlankLine
        rts
ResultStatic
        sta MenuStop
        ldy #6
ResultStaticLine
        sta $02
        lda MenuL0,x
        sta $0D
        lda MenuL1,x
        sta $0E
        lda MenuL2,x
        sta $0F
        repeat 7
        nop
        repend
        lda MenuR0,x
        sta $0D
        lda MenuR1,x
        sta $0E
        lda MenuR2,x
        sta $0F
        dey
        bne ResultStaticLine
        inx
        ldy #6
        cpx MenuStop
        bne ResultStaticLine
        jmp ResultClearLine
ResultDigits
        sta MenuStop
        ldy #6
ResultDigitLine
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda MenuLeft,x
        sta $0F
        repeat 9
        nop
        repend
        lda MenuColon,x
        sta $0D
        lda MenuRight,x
        sta $0E
        lda #0
        sta $0F
        dey
        bne ResultDigitLine
        inx
        ldy #6
        cpx MenuStop
        bne ResultDigitLine
ResultClearLine
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        rts
        align 256
        include "result_data.inc"
ResultEnd
