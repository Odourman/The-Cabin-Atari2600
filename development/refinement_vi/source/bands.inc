TopBand
        lda PrepFlag
        beq TopHud
        jmp TopWoodStart
TopHud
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
        jmp ToPrep
TopWoodStart
        lda #1
        sta $0A
        lda #$24
        sta $08
        lda #$C6
        sta $07
        ldx #20
TopWood
        sta $02
        lda WoodBG-1,x
        sta $09
        lda WoodPF0-1,x
        sta $0D
        lda WoodPF1-1,x
        sta $0E
        lda WoodPF2-1,x
        sta $0F
        lda TopRoot-1,x
        and RootUpper
        sta $1E
        dex
        cpx #1
        bne TopWood
        ; Final top plank line. M1 bridge remains visible through x83,
        ; then disable it and restore the selected P1 ink before floor.
        sta $02
        lda #$2A
        sta $09
        lda #$C0
        sta $0D
        lda #$FF
        sta $0E
        sta $0F
        lda RootUpper
        sta $1E
        bit $80
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        lda #0
        sta $1E
        sta $0A
        lda RenderInk
        sta $07
        ldy #0
        jmp ToFloor
BottomBand
        sta $02
        lda FinalGirlRow
        sta $1B
        nop
        lda #$E0
        sta $0E
        lda #$C0
        sta $0D
        lda #0
        sta $0F
        nop
        nop
        lda #$C6
        sta $08
        stx $0D
        lda #0
        sta $0E
        bit $80
        nop
        nop
        lda #$1E
        sta $0F
        bit $80
        nop
        nop
        lda #$24
        sta $08
        iny
BottomWoodFirst
        ; First lower plank line also clears both actor graphics.
        sta $02
        lda #0
        sta $1B
        sta $1C
        sta $26
        lda #$24
        sta $08
        lda #$C0
        sta $0D
        lda #$FF
        sta $0E
        sta $0F
        lda #$2A
        sta $09
        lda #1
        sta $0A
        lda #$C6
        sta $07
        lda #0
        ldx Length+1
        beq BottomRootReady
        lda #2
BottomRootReady
        sta RootLower
        sta $1E
        ldx #19
BottomWood
        sta $02
        lda WoodBG-1,x
        sta $09
        lda WoodPF0-1,x
        sta $0D
        lda WoodPF1-1,x
        sta $0E
        lda WoodPF2-1,x
        sta $0F
        lda BottomRoot-1,x
        and RootLower
        sta $1E
        dex
        bne BottomWood
        lda #0
        sta $1E
        sta $0A
        ldx #8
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

WoodBG
        byte 42,42,42,42,42,42,42,0,0,0,0,0,0,42,42,42,42,42,42,42
WoodPF0
        byte 192,192,192,192,192,192,0,240,240,240,240,240,240,0,192,192,192,192,192,192
WoodPF1
        byte 255,255,255,255,255,255,0,255,255,255,255,255,255,0,255,255,255,255,255,255
WoodPF2
        byte 255,255,255,255,255,255,0,63,63,63,63,63,63,0,255,255,255,255,255,255

TopRoot
        byte 2,2,2,2,2,2,2,2,2,2,0,0,0,0,0,0,0,0,0,0
BottomRoot
        byte 0,0,0,0,0,0,0,0,0,0,2,2,2,2,2,2,2,2,2,2
