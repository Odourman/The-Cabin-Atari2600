 processor 6502
Length = $0082
RectX = $00e7
RectY = $00e8
RectW = $00e9
RectH = $00ea
RectLo = $00a7
RectHi = $00a8
RectTop = $00a9
RectBottom = $00aa
QY = $009e
Base = $0080
Limit = $0084
Partial = $0086
FullRows = $f23c
SpanLo = $f53c
SpanHi = $f5d2
HitOwner = $009b
ToGameReturn = $ffc0
 org $f027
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
        tya
        ora Base+1
        cmp Limit+1
        bcc RectUpper
        beq RectLowerPartial
        tax
        lda FullRows,x
RectLowerTest
        tax
        lda RectHi
        cmp SpanLo,x
        bcc RectUpper
        lda SpanHi,x
        cmp RectLo
        bcc RectUpper
        ldx #1
        jmp RectHit
RectUpper
        tya
        ora Base
        cmp Limit
        beq RectUpperPartial
        bcs RectNextRow
        tax
        lda FullRows,x
RectUpperTest
        tax
        lda RectHi
        cmp SpanLo,x
        bcc RectNextRow
        lda SpanHi,x
        cmp RectLo
        bcc RectNextRow
        ldx #0
RectHit
        stx HitOwner
        sec
        jmp ToGameReturn
RectNextRow
        cpy RectBottom
        iny
        bcc RectRow
        dey
RectMiss
        clc
        jmp ToGameReturn
RectLowerPartial
        lda Partial+1
        beq RectUpper
        jmp RectLowerTest
RectUpperPartial
        lda Partial
        beq RectNextRow
        jmp RectUpperTest
