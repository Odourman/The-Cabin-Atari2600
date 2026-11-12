; Benchmark: union bitmap $90 and rank 1 membership bitmap $a7.
; Occupancy and ownership are checked before mutation. Reverse-ordered
; segment records live at $8200; $e4 points to the rank 1 list.
; Upon hitting the requested cell, erase only its distal side and stop.
    processor 6502
    org $8000
Start:
    lda #0
    sta $85
    ldy $81
    lda $f100,y
    tax
    lda $f200,y
    eor #$ff
    and $90,x
    bne Occupied
    jmp Done
Occupied:
    lda $f200,y
    eor #$ff
    and $a7,x
    beq FirstRank
    ldx $e4
    bne RankReady
FirstRank:
    ldx #0
RankReady:
    lda $8400,y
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
    IF REVERSE = 0
    lda $85
    bne Clear
    ENDIF
    lda $81
    cmp $86
    bcs CheckHigh
    IF REVERSE = 1
    jmp Clear
    ELSE
    jmp Advance
    ENDIF
CheckHigh:
    cmp $87
    beq InBounds
    bcc InBounds
    IF REVERSE = 1
    jmp Clear
    ELSE
    jmp Advance
    ENDIF
InBounds:
    ldx $88
    cpx #2
    bcc Hit
    ldy $86
    lda $8400,y
    cmp $8e
    beq Hit
    IF REVERSE = 1
    jmp Clear
    ELSE
    jmp Advance
    ENDIF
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
    jsr ApplyBoth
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
    jsr ApplyBoth
    inx
    lda #0
Middle:
    cpx $8c
    beq LastByte
    sta $90,x
    sta $a7,x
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
    jsr ApplyBoth
Advance:
    IF REVERSE = 1
    lda $85
    bne Done
    ENDIF
    ldx $89
    jmp Segment
Done:
    nop
ApplyBoth:
    sta $8f
    and $90,x
    sta $90,x
    lda $8f
    and $a7,x
    sta $a7,x
    rts
StartMask:
    dc.b $ff,$7f,$3f,$1f,$0f,$07,$03,$01
EndMask:
    dc.b $80,$c0,$e0,$f0,$f8,$fc,$fe,$ff
End:
