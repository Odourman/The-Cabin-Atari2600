        org $F000
PairCheck
GRCorpse
        lda MonsterX,x
        sta ObjectX
        lda MonsterY,x
        sta ObjectY
        ldy #$3C
        lda Stun,x
        cmp #9
        lda #0
        bcs GRCorpseMask
        ldy #$18
        lda #0
GRCorpseMask
        sty ObjectMask
        sta ObjectTint
        lda #5
        sta ObjectType
        jmp ToLogic
        ds $F023-*,$EA
; RR1: reserved legacy pair tables (no live data/code).
        if * != $F023
        err
        endif
RR1PairReserved
        include "h5_dual.inc"
; Immediate monotone bounded displacement. Existing monster domain is a
; convex rectangle, no solid interior; ranks slow normal chase, not knockback.
; X actor preserved, Y direction. No additional stack or persistent RAM.
KBPush
        jmp KBChoose
KBPushDelta
        lda MonsterX,x
        clc
        adc KBX,y
        cmp #MON_MAX_X+1
        bcc KBStoreX
        bmi KBZeroX
        lda #MON_MAX_X
        bne KBStoreX
KBZeroX
        lda #0
KBStoreX
        sta MonsterX,x
        lda MonsterY,x
        clc
        adc KBY,y
        cmp #MON_MAX_Y+1
        bcc KBStoreY
        bmi KBZeroY
        lda #MON_MAX_Y
        bne KBStoreY
KBZeroY
        lda #0
KBStoreY
        sta MonsterY,x
        jmp ToGameReturn
KBX
        byte 10,246,0,0,7,7,249,249
KBY
        byte 0,0,10,246,7,249,7,249

        if * > $FA00
        err
        endif
TitleBlank
        lda #0
TitleBlankLine
        sta $02
        sta $0D
        sta $0E
        sta $0F
        dex
        bne TitleBlankLine
        rts
        ds BANK2_TITLE_START-*,$EA
TitleStart
        ldx #54
        jsr TitleBlank
        ldx #0
        lda #5
        jsr TitleRows
        jmp TitleModeDraw
TitleClearLine
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        rts
        ds $FA00-*,$00
        include "durability.inc"
TitleR0
        byte 144,160,176,160,160,96,32,96,64,96,96,160,96,160,160,96,32,96,0,144,208,80
TitleR1
        byte 149,87,149,87,149,176,160,160,160,176,112,32,32,32,32,192,64,64,0,54,178,162
TitleRows
        ldy #6
        sta $BB
TitleRow
        sta $02
        lda #0
        sta $0D
        lda TitleL1,x
        sta $0E
        lda TitleL2,x
        sta $0F
        lda #7
TitleDelay
        lsr
        bne TitleDelay
        lda TitleR0,x
        sta $0D
        lda TitleR1,x
        sta $0E
        lda #0
        sta $0F
        dey
        bne TitleRow
        inx
        ldy #6
        cpx $BB
        bne TitleRow
        jmp TitleClearLine
        ds $FBA3-*,$00
RR1PairReservedEnd
PairEnd

        include "bands.inc"
