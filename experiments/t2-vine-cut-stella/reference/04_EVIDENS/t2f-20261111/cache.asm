; Inputs: X pixel positions $d5..$d7, Y positions $d8..$da,
; monster movement directions $db..$dc (0 R,1 L,2 D,3 U).
; Active actors, uncaptured branch. Output $8a..$8c.
; Pixel coordinates within the T2D room, including door-boundary positions.
Start:
    ldx #$00
    stx $8a
Girl:
    stx $8d
    lda $d5
    sta $dd
    lda $d8
    sta $de
    jsr Query
    beq GirlClear
    ldx $8d
    lda $fc20,x
    ora $8a
    sta $8a
GirlClear:
    ldx $8d
    inx
    cpx #$04
    bne Girl
    lda $d6
    sta $dd
    lda $d9
    sta $de
    ldx $db
    jsr Query
    sta $8b
    lda $d7
    sta $dd
    lda $da
    sta $de
    ldx $dc
    jsr Query
    sta $8c
    jmp Done
Query:
    ; Convert box origin to first strip pixel.
    lda $dd
    clc
    adc $fc24,x
    sta $dd
    lda $de
    clc
    adc $fc28,x
    sta $de
    stx $df
    lda #$04
    cpx #$02
    bcc CountReady
    lda #$03
CountReady:
    sta $e0
NextPixel:
    ldx $dd
    ldy $de
    jsr Pixel
    bne Hit
    dec $e0
    beq Miss
    ldx $e0
    ldy $df
    cpy #$02
    bcs AdvanceX
    lda $de
    clc
    adc $fc2c,x
    sta $de
    jmp NextPixel
AdvanceX:
    lda $dd
    clc
    adc $fc2c,x
    sta $dd
    jmp NextPixel
Hit:
    lda #$01
    rts
Miss:
    lda #$00
    rts
Pixel:
    lda $f800,x
    bmi Miss
    sta $e1
    lda $f900,y
    bmi Miss
    tax
    lda $fc10,x
    bne FullRow
    lda $e1
    cmp #$0a
    bne Miss
    lda $fc00,x
    jmp HaveIndex
FullRow:
    lda $fc00,x
    clc
    adc $e1
HaveIndex:
    tay
    lda $f100,y
    tax
    lda $f200,y
    eor #$ff
    and $90,x
    rts
Done:
