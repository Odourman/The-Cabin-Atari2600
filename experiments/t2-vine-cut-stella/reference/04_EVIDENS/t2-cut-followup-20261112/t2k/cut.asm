; Dual 23-byte maps at $90 and $a7. Input $81 = hit cell.
; Outputs owner $80 (FF on miss), tips $82..83, lengths $84..85.
    processor 6502
    org $fe00
Start:
    lda #$ff
    sta $80
    ldy $81
    cpy #184
    bcc ValidCell
    jmp Done
ValidCell:
    lda $f100,y
    tax
    lda $f200,y
    eor #$ff
    and $90,x
    bne RankZero
    lda $f200,y
    eor #$ff
    and $a7,x
    bne RankOne
    jmp Done
RankOne:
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
    bne CheckPrefix
    jmp ClearRoot
CheckPrefix:
    lda PrefixOne,x
    cmp $81
    beq KeepOne
    lda PrefixTwo,x
    cmp $81
    beq KeepTwo
    lda ThirdA,x
    cmp $81
    beq KeepThree
    lda ThirdB,x
    cmp $81
    beq KeepThree
    lda ThirdC,x
    cmp $81
    beq KeepThree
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
KeepThree:
    lda #3
    bne ClearRank
KeepTwo:
    lda #2
    bne ClearRank
KeepOne:
    lda #1
    bne ClearRank
ClearRoot:
    lda #0
ClearRank:
    sta $84,x
    sta $88
    lda #0
    ldx $86
    ldy #23
ClearByte:
    sta $90,x
    inx
    dey
    bne ClearByte
    ldx $80
    ldy #$ff
    lda $88
    beq StorePrefix
    lda PrefixOffset,x
    sta $89
PaintPrefix:
    ldx $89
    ldy Prefix,x
    lda $f100,y
    clc
    adc $86
    tax
    lda $f200,y
    eor #$ff
    ora $90,x
    sta $90,x
    inc $89
    dec $88
    bne PaintPrefix
StorePrefix:
    ldx $80
    tya
    sta $82,x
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
    lda $f200,y
    eor #$ff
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
PrefixOne:
    dc.b 1,182
PrefixTwo:
    dc.b 12,172
ThirdA:
    dc.b 11,171
ThirdB:
    dc.b 13,173
ThirdC:
    dc.b 32,152
PrefixOffset:
    dc.b 0,3
Prefix:
    dc.b 0,1,12,183,182,172
End:
