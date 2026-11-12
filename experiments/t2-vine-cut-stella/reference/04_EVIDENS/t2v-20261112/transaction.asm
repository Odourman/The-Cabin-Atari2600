; Isolated T2K transaction wrapper, not the game cartridge ABI.
; $8e,$8f = candidate pixel x,y. One point, not the entire axe box.
; $e3 = prevalidated growth cell, $e4 = growth owner.
    processor 6502
    org $8000
CutAndCache:
    ldx $8e
    ldy $8f
    lda $f900,y
    bmi Miss
    tay
    lda $f800,x
    bmi Miss
    ldx $fc10,y
    beq Neck
    clc
    adc $fc00,y
    jmp Store
Neck:
    cmp #10
    bne Miss
    lda $fc00,y
    jmp Store
Miss:
    lda #$ff
Store:
    sta $81
CutDispatch:
    IF UNION = 1
    jsr $8900
    ELSE
    jsr $fe00
    ENDIF
    jsr $fa00
CutDone:
    nop
GrowAndCache:
    ldy $e3
    lda $f100,y
    IF UNION = 0
    ldx $e4
    beq SelectMap
    clc
    adc #23
SelectMap:
    ENDIF
    tax
    lda $f200,y
    eor #$ff
    ora $90,x
    sta $90,x
    ldx $e4
    tya
    sta $82,x
    inc $84,x
    jsr $fa00
GrowDone:
    nop
End:
