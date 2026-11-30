TopBand
        lda #$2A
        sta $09
        lda HudInk
        sta $08
        lda #0
        sta $0D
        sta $0E
        sta $0F
        sta $1B
        sta $1C
        ldy #3
HudRow0
        sta $02
        lda #0
        sta $0D
        sta $0E
        ldx HudDigit
        lda HL0,x
        ldx HudDigit+1
        ora HO0,x
        sta $0F
        lda #0
        nop
        sta $0D
        ldx HudDigit+2
        lda HR0,x
        ldx HudDigit+3
        ora HS0,x
        sta $0E
        lda #0
        sta $0F
        dey
        bne HudRow0
        ldy #3
HudRow1
        sta $02
        lda #0
        sta $0D
        sta $0E
        ldx HudDigit
        lda HL1,x
        ldx HudDigit+1
        ora HO1,x
        sta $0F
        lda #32
        nop
        sta $0D
        ldx HudDigit+2
        lda HR1,x
        ldx HudDigit+3
        ora HS1,x
        sta $0E
        lda #0
        sta $0F
        dey
        bne HudRow1
        ldy #3
HudRow2
        sta $02
        lda #0
        sta $0D
        sta $0E
        ldx HudDigit
        lda HL2,x
        ldx HudDigit+1
        ora HO2,x
        sta $0F
        lda #0
        nop
        sta $0D
        ldx HudDigit+2
        lda HR2,x
        ldx HudDigit+3
        ora HS2,x
        sta $0E
        lda #0
        sta $0F
        dey
        bne HudRow2
        ldy #3
HudRow3
        sta $02
        lda #0
        sta $0D
        sta $0E
        ldx HudDigit
        lda HL3,x
        ldx HudDigit+1
        ora HO3,x
        sta $0F
        lda #32
        nop
        sta $0D
        ldx HudDigit+2
        lda HR3,x
        ldx HudDigit+3
        ora HS3,x
        sta $0E
        lda #0
        sta $0F
        dey
        bne HudRow3
        ldy #3
HudRow4
        sta $02
        lda #0
        sta $0D
        sta $0E
        ldx HudDigit
        lda HL4,x
        ldx HudDigit+1
        ora HO4,x
        sta $0F
        lda #0
        nop
        sta $0D
        ldx HudDigit+2
        lda HR4,x
        ldx HudDigit+3
        ora HS4,x
        sta $0E
        lda #0
        sta $0F
        dey
        bne HudRow4
; Tip raster masks preserve logical footprint, same color, both every frame.
TipPrep
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        sta TipZero
        sta TipZero+1
        sta TipZero+2
        sta TipZero+3
        lda #TipZero
        sta TipLast
        sta $02
        lda #TipZero
        sta TipRows
        sta TipRows+1
        sta TipRows+2
        sta TipRows+3
        sta TipRows+4
        sta TipRows+5
        sta TipRows+6
        sta TipRows+7
        sta TipRows+8
        sta TipRows+9
        sta TipRows+10
        sta TipRows+11
        sta $02
        ldx TipCol
        cpx #26
        bcs TipPrepUpperDone
        lda TipMask0,x
        sta TipUpper
        lda TipMask1,x
        sta TipUpper+1
        lda TipMask2,x
        sta TipUpper+2
        lda TipMask3,x
        sta TipUpper+3
        lda Limit
        and #15
        tax
        lda #TipUpper
        sta TipRows,x
TipPrepUpperDone
        sta $02
        ldx TipCol+1
        cpx #26
        bcs TipPrepLowerDone
        lda TipMask0,x
        sta TipLower
        lda TipMask1,x
        sta TipLower+1
        lda TipMask2,x
        sta TipLower+2
        lda TipMask3,x
        sta TipLower+3
TipPrepLowerDone
        sta $02
        lda TipCol+1
        cmp #26
        bcs TipPrepEnd
        lda Limit+1
        and #15
        cmp #12
        bne TipPrepLowerInner
        lda #TipLower
        sta TipLast
        jmp TipPrepEnd
TipPrepLowerInner
        tax
        lda TipRows,x
        cmp #TipUpper
        beq TipPrepUnion
        lda #TipLower
        sta TipRows,x
        jmp TipPrepEnd
TipPrepUnion
        lda TipUpper
        ora TipLower
        sta TipUpper
        lda TipUpper+1
        ora TipLower+1
        sta TipUpper+1
        lda TipUpper+2
        ora TipLower+2
        sta TipUpper+2
        lda TipUpper+3
        ora TipLower+3
        sta TipUpper+3
TipPrepEnd
        ldx #5
TopGap
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        dex
        bne TopGap
        ldx #20
TopWood
        sta $02
        lda #$00
        sta $09
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        lda #$FF
        sta $0E
        sta $0F
        ; Dark center window. Right PF0 clear until x96.
        nop
        nop
        nop
        nop
        nop
        lda #0
        sta $0D
        dex
        bne TopWood
        lda #$2A
        sta $09
        ldy #0
        jmp ToFloor
BottomBand
        ldx #20
BottomWood
        sta $02
        lda #0
        sta $1B
        sta $1C
        sta $09
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        lda #$FF
        sta $0E
        sta $0F
        nop
        nop
        nop
        nop
        lda #0
        sta $0D
        dex
        bne BottomWood
        ldx #26
BottomGap
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        lda #$22
        sta $09
        dex
        bne BottomGap
        sta $02
        lda #2
        sta $01
        lda #35
        sta $0296
        jmp ToGame
HL0
        byte 7,2,7,7,5,7,7,7,7,7
HO0
        byte 112,32,112,112,80,112,112,112,112,112
HR0
        byte 224,64,224,224,160,224,224,224,224,224
HS0
        byte 14,4,14,14,10,14,14,14,14,14
HL1
        byte 5,3,4,4,5,1,1,4,5,5
HO1
        byte 80,48,64,64,80,16,16,64,80,80
HR1
        byte 160,192,32,32,160,128,128,32,160,160
HS1
        byte 10,12,2,2,10,8,8,2,10,10
HL2
        byte 5,2,7,7,7,7,7,4,7,7
HO2
        byte 80,32,112,112,112,112,112,64,112,112
HR2
        byte 160,64,224,224,224,224,224,32,224,224
HS2
        byte 10,4,14,14,14,14,14,2,14,14
HL3
        byte 5,2,1,4,4,4,5,4,5,4
HO3
        byte 80,32,16,64,64,64,80,64,80,64
HR3
        byte 160,64,128,32,32,32,160,32,160,32
HS3
        byte 10,4,8,2,2,2,10,2,10,2
HL4
        byte 7,7,7,7,4,7,7,4,7,7
HO4
        byte 112,112,112,112,64,112,112,64,112,112
HR4
        byte 224,224,224,224,32,224,224,32,224,224
HS4
        byte 14,14,14,14,2,14,14,2,14,14
BandEnd

TipMask0
        byte 16,8,4,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
TipMask1
        byte 0,0,0,0,0,1,2,4,8,16,32,64,128,0,0,0,0,0,0,0,0,0,0,0,0,0
TipMask2
        byte 0,0,0,0,0,0,0,0,0,0,0,0,0,16,32,64,128,0,0,0,0,0,0,0,0,0
TipMask3
        byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,128,64,32,16,8,4,2,1,0
