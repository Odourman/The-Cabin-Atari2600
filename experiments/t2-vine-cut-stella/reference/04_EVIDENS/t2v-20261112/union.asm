; Comparison candidate with one union bitmap. G1: both occupied
; components are disjoint induced paths, including cardinal adjacency.
; $81 input cell, $80 output owner, $82..83 tips, $84..85 lengths.
    processor 6502
    org $8900
Start:
    lda #$ff
    sta $80
    ldy $81
    cpy #184
    bcs Done
    lda $f100,y
    tax
    lda $f200,y
    eor #$ff
    and $90,x
    beq Done
    lda #$ff
    sta $e7
Find:
    cpy #0
    beq RankZero
    cpy #183
    beq RankOne
    cpy $82
    beq RankZero
    cpy $83
    beq RankOne
    sty $87
    jsr Neighbor
    lda $87
    sta $e7
    jmp Find
RankZero:
    ldx #0
    beq OwnerReady
RankOne:
    ldx #1
OwnerReady:
    stx $80
    ldy $82,x
    lda #$ff
    sta $e7
Erase:
    sty $87
    lda $f100,y
    tax
    lda $f200,y
    and $90,x
    sta $90,x
    ldx $80
    dec $84,x
    beq Empty
    jsr Neighbor
    lda $87
    cmp $81
    bne Erase
    jmp SaveTip
Empty:
    ldy #$ff
SaveTip:
    ldx $80
    tya
    sta $82,x
Done:
    nop
Neighbor:
    mac Probe
    lda {1},y
    cmp #$ff
    beq .next
    cmp $e7
    beq .next
    tay
    lda $f100,y
    tax
    lda $f200,y
    eor #$ff
    and $90,x
    bne Found
    ldy $87
.next:
    endm
    Probe $f400
    Probe $f500
    Probe $f600
    Probe $f700
    brk
Found:
    rts
End:
