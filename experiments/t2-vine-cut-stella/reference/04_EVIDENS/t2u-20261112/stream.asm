; Reversed straight runs: one byte (direction << 6 | length), zero terminator.
; Input selected bitmap $90, hit $81, tip $e3, stream at $8200.
; Last token is a singleton root. Its unused predecessor may be FF.
    processor 6502
    org $8000
Start:
    lda #0
    sta $85
    ldy $81
    lda $8400,y
    sta $8e
    ldx #0
    stx $89
    lda $e3
    sta $e4
Segment:
    ldx $89
    lda $8200,x
    bne ReadSegment
    jmp Done
ReadSegment:
    inx
    stx $89
    tax
    and #$3f
    sec
    sbc #1
    sta $8f
    txa
    lsr
    lsr
    lsr
    lsr
    lsr
    lsr
    sta $88
    ldy $e4
    cmp #2
    bcs VerticalEnds
    lda $88
    bne RightEnd
    tya
    sec
    sbc $8f
    jmp Order
RightEnd:
    tya
    clc
    adc $8f
    jmp Order
VerticalEnds:
    lda $8500,y
    ldx $88
    cpx #3
    beq DownEnd
    sec
    sbc $8f
    jmp RowReady
DownEnd:
    clc
    adc $8f
RowReady:
    tax
    lda $fc10,x
    beq NarrowEnd
    lda $fc00,x
    clc
    adc $8400,y
    jmp Order
NarrowEnd:
    lda $fc00,x
Order:
    sta $86
    sty $87
    tax
    lda $88
    eor #1
    ora #$f4
    sta $e6
    lda #0
    sta $e5
    txa
    tay
    lda ($e5),y
    sta $e4
    cpy $87
    bcc CheckTarget
    beq CheckTarget
    lda $87
    sty $87
    sta $86
    jmp CheckTarget
CheckTarget:
    lda $81
    cmp $86
    bcs CheckHigh
    jmp Clear
CheckHigh:
    cmp $87
    beq InBounds
    bcc InBounds
    jmp Clear
InBounds:
    ldx $88
    cpx #2
    bcc Hit
    ldy $86
    lda $8400,y
    cmp $8e
    beq Hit
    jmp Clear
Hit:
    lda #1
    sta $85
    lda $88
    and #1
    beq LimitLow
    lda $81
    sta $87
    jmp Clear
LimitLow:
    lda $81
    sta $86
Clear:
    lda $88
    cmp #2
    bcc Horizontal
    ; After selection the order of deletion within this segment is immaterial.
    ldy $86
VerticalCell:
    lda $f100,y
    tax
    lda $f200,y
    and $90,x
    sta $90,x
    cpy $87
    beq Advance
    lda $f600,y
    tay
    jmp VerticalCell
Horizontal:
    ldy $87
    lda $f100,y
    sta $8c
    tya
    and #7
    tax
    lda EndMask,x
    sta $8d
    ldy $86
    tya
    and #7
    tax
    lda StartMask,x
    sta $8b
    lda $f100,y
    tax
    cpx $8c
    beq SameByte
    lda $8b
    eor #$ff
    and $90,x
    sta $90,x
    inx
    lda #0
Middle:
    cpx $8c
    beq LastByte
    sta $90,x
    inx
    bne Middle
LastByte:
    lda $8d
    jmp Apply
SameByte:
    lda $8b
    and $8d
Apply:
    eor #$ff
    and $90,x
    sta $90,x
Advance:
    lda $85
    bne Done
    ldx $89
    jmp Segment
Done:
    nop
StartMask:
    dc.b $ff,$7f,$3f,$1f,$0f,$07,$03,$01
EndMask:
    dc.b $80,$c0,$e0,$f0,$f8,$fc,$fe,$ff
End:
