; Isolated T2M gamma-decoder benchmark, with complete cell-to-mask timing.
; $a7..$c1: byte-aligned streams, MSB first. $80 owner.
; $e3 starting byte offset. $81 hit cell, $82 remaining edge count, $83 output tip, $84 output depth.
; $90..$a6: union bitmap. $85 reports whether hit is on this path.
; Decode continues through the old tip, clearing the hit and suffix.
    processor 6502
    org $8000
Start:
    lda #0
    sta $85
    sta $87
    sta $8d
    lda $e3
    sta $86
    lda #$80
    sta $88
    ldx $80
    lda DirectionPage,x
    sta $8b
    lda #0
    sta $8a
    ldy Root,x
    sty $89
    jsr Visit
NextRun:
    lda $82
    beq Done
    jsr Gamma
    sta $8c
Step:
    ldy $89
    lda ($8a),y
    tay
    sty $89
    inc $8d
    jsr Visit
    dec $82
    dec $8c
    bne Step
    lda $82
    beq Done
    jsr Bit
    ; Pages F4..F7 are down, right, up, left in this test.
    lda $8b
    bcc CounterClockwise
    clc
    adc #1
    jmp StoreDirection
CounterClockwise:
    sec
    sbc #1
StoreDirection:
    and #3
    ora #$f4
    sta $8b
    jmp NextRun
Done:
    nop
Visit:
    lda $85
    bne Remove
    cpy $81
    beq StartRemoving
    sty $83
    lda $8d
    clc
    adc #1
    sta $84
    rts
StartRemoving:
    lda #1
    sta $85
Remove:
    lda $f100,y
    tax
    lda $f200,y
    and $90,x
    sta $90,x
    rts
Gamma:
    lda #0
    sta $8e
GammaZeros:
    jsr Bit
    bcs GammaPayload
    inc $8e
    bne GammaZeros
GammaPayload:
    lda #1
    sta $8f
    lda $8e
    beq GammaDone
GammaLoop:
    jsr Bit
    rol $8f
    dec $8e
    bne GammaLoop
GammaDone:
    lda $8f
    rts
Bit:
    ldx $86
    lda $a7,x
    and $88
    cmp #1
    ; Preserve carry from the bit test across shift and index update.
    ror $87
    lsr $88
    bne BitReady
    lda #$80
    sta $88
    inc $86
BitReady:
    asl $87
    rts
DirectionPage:
    dc.b $f4,$f6
Root:
    dc.b 0,183
End:
