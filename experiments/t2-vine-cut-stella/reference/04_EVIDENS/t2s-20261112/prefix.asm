; Rebuild the selected bitmap from its retained straight segments.
    processor 6502
    org $8000
Start:
    lda #0
    sta $85
    ldx #22
ClearRank:
    sta $90,x
    dex
    bpl ClearRank
    ldy $81
    lda $8400,y
    sta $8e
    ldx $e3
Segment:
    lda $8200,x
    cmp #$ff
    bne ReadSegment
    jmp Done
ReadSegment:
    sta $86
    lda $8201,x
    sta $87
    lda $8202,x
    sta $88
    inx
    inx
    inx
    stx $89
    lda $81
    cmp $86
    bcs CheckHigh
    jmp Paint
CheckHigh:
    cmp $87
    beq InBounds
    bcc InBounds
    jmp Paint
InBounds:
    ldx $88
    cpx #2
    bcc Hit
    ldy $86
    lda $8400,y
    cmp $8e
    beq Hit
    jmp Paint
Hit:
    lda #1
    sta $85
    lda $88
    and #1
    bne RetainHigh
    ldy $81
    cpy $86
    beq EmptySegment
    lda $88
    cmp #2
    bcc LeftCell
    lda $f700,y
    jmp StoreHigh
LeftCell:
    dey
    tya
StoreHigh:
    sta $87
    jmp Paint
RetainHigh:
    ldy $81
    cpy $87
    beq EmptySegment
    lda $88
    cmp #2
    bcc RightCell
    lda $f600,y
    jmp StoreLow
RightCell:
    iny
    tya
StoreLow:
    sta $86
    jmp Paint
EmptySegment:
    jmp Done
Paint:
    lda $88
    cmp #2
    bcc Horizontal
    ; After selection the order of deletion within this segment is immaterial.
    ldy $86
VerticalCell:
    lda $f100,y
    tax
    lda $f200,y
    eor #$ff
    ora $90,x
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
    ora $90,x
    sta $90,x
    inx
    lda #$ff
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
    ora $90,x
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
