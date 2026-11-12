; Benchmark of predecoded straight segments, in root-to-tip order.
; $8200 indexed stream: low cell, high cell, direction (0=right,1=left,
; 2=down,3=up), then $ff terminator. Root is a singleton segment.
; Input $81 hit cell, $e3 stream offset. Output $85 hit flag; $90 union map.
    processor 6502
    org $8000
Start:
    lda #0
    sta $85
    ldx $e3
    ldy $81
    lda $8100,y
    sta $8e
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
    lda $85
    bne Clear
    lda $81
    cmp $86
    bcs CheckHigh
    jmp Advance
CheckHigh:
    cmp $87
    beq InBounds
    bcc InBounds
    jmp Advance
InBounds:
    ldx $88
    cpx #2
    bcc Hit
    ldy $86
    lda $8100,y
    cmp $8e
    beq Hit
    jmp Advance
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
    ldx $89
    jmp Segment
Done:
    nop
StartMask:
    dc.b $ff,$7f,$3f,$1f,$0f,$07,$03,$01
EndMask:
    dc.b $80,$c0,$e0,$f0,$f8,$fc,$fe,$ff
End:
