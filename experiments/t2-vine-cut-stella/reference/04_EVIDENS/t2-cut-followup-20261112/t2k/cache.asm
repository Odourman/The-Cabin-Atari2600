; Same actor ABI as T2F. One read per vertical band or horizontal bitmap byte.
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
    cpx #$02
    bcs Horizontal
    lda $dd
    clc
    adc $fc24,x
    tax
    lda $f800,x
    bmi Miss
    sta $e1
    ldy $de
    lda $f900,y
    bmi Miss
    sta $df
    lda $fcd2,y
    sta $e0
VerticalRow:
    ldy $df
    lda $fc10,y
    beq VerticalRoot
    lda $fc00,y
    clc
    adc $e1
    jmp VerticalBit
VerticalRoot:
    lda $e1
    cmp #$0a
    bne NextRow
    lda $fc00,y
VerticalBit:
    tay
    lda $f100,y
    tax
    lda $f200,y
    eor #$ff
    sta $e2
    lda $90,x
    ora $a7,x
    and $e2
    bne Hit
NextRow:
    lda $df
    cmp $e0
    beq Miss
    inc $df
    jmp VerticalRow
Miss:
    lda #$00
    rts
Hit:
    lda #$01
    rts
Horizontal:
    lda $de
    clc
    adc $fc28,x
    tay
    lda $f900,y
    bmi Miss
    tay
    ldx $dd
    cpx #$21
    bcc Miss
    cpx #$78
    bcs Miss
    lda $fc10,y
    beq HorizontalRoot
    ; Select one of 24 mask pairs by span (1..3 cells) and start bit.
    lda $fc77,x
    sec
    sbc $fc1f,x
    asl
    asl
    asl
    sta $df
    lda $fc00,y
    clc
    adc $fc1f,x
    tay
    lda $f100,y
    sta $e0
    tya
    and #$07
    ora $df
    tax
    ldy $e0
    lda $f340,x
    sta $e2
    lda $0090,y
    ora $00a7,y
    and $e2
    bne Hit
    lda $f358,x
    beq Miss
    sta $e2
    iny
    lda $0090,y
    ora $00a7,y
    and $e2
    bne Hit
    jmp Miss
HorizontalRoot:
    cpx #$49
    bcc Miss
    cpx #$54
    bcs Miss
    lda $fc00,y
    tay
    lda $f100,y
    tax
    lda $f200,y
    eor #$ff
    sta $e2
    lda $90,x
    ora $a7,x
    and $e2
    beq RootMiss
    lda #$01
    rts
RootMiss:
    lda #$00
    rts
Done:
