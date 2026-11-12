; Dual 23-byte maps at $90 and $a7. Input $81 = hit cell.
; Outputs owner $80 (FF on miss), tips $82..83, lengths $84..85.
    processor 6502
    org $f000
Start:
    lda #$ff
    sta $80
    ldy $81
    cpy #184
    bcs Done
    lda $f100,y
    tax
    lda $fe00,y
    and $90,x
    bne RankZero
    lda $fe00,y
    and $a7,x
    beq Done
    lda #23
    ldx #1
    bne Begin
RankZero:
    lda #0
    tax
Begin:
    stx $80
    sta $86
    tya
    cmp Roots,x
    beq ClearRoot
    ldy $82,x
Erase:
    ; Remove the current tip before asking for its unique surviving neighbor.
    sty $87
    lda $f100,y
    clc
    adc $86
    tax
    lda $f200,y
    and $90,x
    sta $90,x
    ldx $80
    dec $84,x
    jsr Neighbor
    lda $87
    cmp $81
    bne Erase
    ldx $80
    tya
    sta $82,x
Done:
    nop
ClearRoot:
    ldy #$ff
    tya
    sta $82,x
    lda #0
    sta $84,x
    ldx $86
    ldy #23
ClearByte:
    sta $90,x
    inx
    dey
    bne ClearByte
    jmp Done
Neighbor:
    ; Search cardinal neighbors on this rank's map only. The G1 path
    ; invariant leaves exactly one after removing a non-root tip.
    mac Probe
    lda {1},y
    cmp #$ff
    beq .next
    tay
    lda $f100,y
    clc
    adc $86
    tax
    lda $fe00,y
    and $90,x
    bne NeighborFound
    ldy $87
.next:
    endm
    Probe $f400
    Probe $f500
    Probe $f600
    Probe $f700
    brk
NeighborFound:
    rts
Roots:
    dc.b 0,183
End:
