; Apply prepared removal sectors to one selected bitmap at $90.
; Stream at $8200. A positive header is a count of (index, mask)
; pairs. $80 is a dense sector: three presence bytes then packed masks.
; Header zero ends the stream. Masks have ones at the bits to remove.
    processor 6502
    org $8000
Start:
    ldy #0
Header:
    lda $8200,y
    iny
    cmp #0
    beq Done
    bmi Dense
    sta $86
SparseLoop:
    lda $8200,y
    tax
    iny
    lda $8200,y
    iny
    eor #$ff
    and $90,x
    sta $90,x
    dec $86
    bne SparseLoop
    jmp Header
Dense:
    lda $8200,y
    sta $86
    iny
    lda $8200,y
    sta $87
    iny
    lda $8200,y
    sta $88
    iny
    ldx #0
DenseLoop:
    lsr $88
    ror $87
    ror $86
    bcc Advance
    lda $8200,y
    iny
    eor #$ff
    and $90,x
    sta $90,x
Advance:
    inx
    cpx #23
    bne DenseLoop
    jmp Header
Done:
    nop
End:
