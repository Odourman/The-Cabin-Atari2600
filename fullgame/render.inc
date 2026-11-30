        org $F000
Reset
        sei
        cld
        ldx #$FF
        txs
        lda #0
        ldx #$7F
ClearRAM
        sta $80,x
        dex
        bpl ClearRAM
        ldx #$2C
ClearTIA
        sta $00,x
        dex
        bpl ClearTIA
        lda #$A7
        sta Rand
        lda #$FF
        sta Tick
Frame
        lda #2
        sta $01
        sta $02
        sta $00
        sta $02
        sta $02
        sta $02
        lda #0
        sta $00
        lda #43
        sta $0296
        jmp ToLogic
AfterLogic
        lda Base
        sta RowIdx
        lda Base+1
        sta RowIdx+1
        jsr PrepFirst
        lda GirlX
        clc
        adc #28
        ldx #0
        jsr Position
        lda ObjectX
        clc
        adc #28
        ldx #1
        jsr Position
        sta $02
        sta $2A
        lda Facing
        sta $0B
        lda #$1E
        sta $06
        lda #0
        sta $0C
        ldx ObjectType
        cpx #8
        bcc MonsterInk
        cpx #255
        beq MonsterInk
        lda Aim
        cmp #1
        bne AxeInk
        lda #8
        sta $0C
AxeInk
        lda #$0C
        bne ObjectInk
MonsterInk
        lda #$66
ObjectInk
        sta $07
        ldx GirlPose
        lda SpriteLo,x
        sec
        sbc GirlY
        sta GirlPtr
        lda SpriteHi,x
        sbc #0
        sta GirlPtr+1
        ldx ObjectType
        cpx #11
        bcc ObjectValid
        ldx #11
ObjectValid
        lda SpriteLo,x
        sec
        sbc ObjectY
        sta MonsterPtr
        lda SpriteHi,x
        sbc #0
        sta MonsterPtr+1
        lda DoorOpen+1
        asl
        ora DoorOpen
        asl
        asl
        asl
        asl
        sta WallIndex
        lda #0
        sta RowCount
        ; Convert binary clock to four digits for bank2 HUD.
        ldx #0
        lda MinBin
MinDivide
        cmp #10
        bcc MinDigits
        sbc #10
        inx
        bne MinDivide
MinDigits
        stx HudDigit
        sta HudDigit+1
        ldx #0
        lda SecBin
SecDivide
        cmp #10
        bcc SecDigits
        sbc #10
        inx
        bne SecDivide
SecDigits
        stx HudDigit+2
        sta HudDigit+3
WaitBlank
        lda $0285
        bpl WaitBlank
        sta $02
        lda #0
        sta $01
        jmp ToTop
Position
        sta $02
        sta $2A
        lda Facing
        sta $0B
        lda #$1E
        sta $06
        lda ObjectType
        cmp #8
        bcc MonsterInk
        lda #$0C
        bne ObjectInk
MonsterInk
        lda #$66
ObjectInk
        sta $07
        lda #$C6
        sta $08
        lda #$24
        sta $09
        lda GirlY
        sta Tmp
        lda ObjectY
        sta Tmp2
        lda GirlPose
        and #1
        beq GirlPhase0
        lda #128
        bne GirlPhase
GirlPhase0
        lda #0
GirlPhase
        sta RenderTmp
        lda Tmp
        sec
        sbc Tmp2
        eor RenderTmp
        sta MonsterPtr
        lda #>MonsterPage
        sta MonsterPtr+1
        lda ObjectType
        cmp #255
        bne ObjectPresent
        lda #$2A
        sta $07
        lda #0
        sta MonsterPtr
ObjectPresent
        lda #0
        sec
        sbc Tmp
        eor RenderTmp
        tay
WaitBlank
        lda $0285
        bpl WaitBlank
        sta $02
        lda #0
        sta $01
        lda #$22
        sta $09
        ldx #45
Top
        sta $02
        dex
        bne Top
        lda #$2A
        sta $09
        lda #0
        sta RowCount
        ; 12 rows of 8 lines and last 4 lines: 100 floor lines.
        jmp RowA
Position
        sta $02
        sec
PosLoop
        sbc #15
        bcs PosLoop
        eor #7
        asl
        asl
        asl
        asl
        sta $20,x
        sta $10,x
        rts
PrepFirst
        ldx RowIdx
        cpx Limit
        beq FirstPartialA
        bcs FirstEmptyA
        lda FullRows,x
        jmp FirstStoreA
FirstPartialA
        lda Partial
        jmp FirstStoreA
FirstEmptyA
        lda #0
FirstStoreA
        sta CodeA
        ldx RowIdx+1
        cpx Limit+1
        beq FirstPartialB
        bcc FirstEmptyB
        lda FullRows,x
        jmp FirstStoreB
FirstPartialB
        lda Partial+1
        jmp FirstStoreB
FirstEmptyB
        lda #0
FirstStoreB
        sta CodeB
        ldx CodeA
        lda Mask0,x
        ldx CodeB
        ora Mask0,x
        sta M0+0
        ldx CodeA
        lda Mask1,x
        ldx CodeB
        ora Mask1,x
        sta M0+1
        ldx CodeA
        lda Mask2,x
        ldx CodeB
        ora Mask2,x
        sta M0+2
        ldx CodeA
        lda Mask3,x
        ldx CodeB
        ora Mask3,x
        sta M0+3
        ldx CodeA
        lda Mask4,x
        ldx CodeB
        ora Mask4,x
        sta M0+4
        rts
RowA
        sta $02
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        inc RowIdx
        nop
        lda #0
        sta $0F
        sta $0D
        nop
        sta $0E
        nop
        lda WallRight,x
        sta $0F
        iny
        ldx RowIdx
        cpx Limit
        beq PartialA0
        bcs EmptyA0
        lda FullRows,x
        bne StoreA0
PartialA0
        lda Partial
        jmp StoreA0
EmptyA0
        lda #0
StoreA0
        sta CodeA
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        inc RowIdx+1
        nop
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        bit $80
        lda M0+4
        sta $0F
        iny
        ldx RowIdx+1
        cpx Limit+1
        beq PartialA1
        bcc EmptyA1
        lda FullRows,x
        bne StoreA1
PartialA1
        lda Partial+1
        jmp StoreA1
EmptyA1
        lda #0
StoreA1
        sta CodeB
        sta $02
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        nop
        sta $0E
        nop
        lda WallRight,x
        sta $0F
        iny
        ldx CodeA
        lda Mask0,x
        ldx CodeB
        ora Mask0,x
        sta N0+0
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        lda (MonsterPtr),y
        sta $1C
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        bit $80
        lda M0+4
        sta $0F
        iny
        ldx CodeA
        lda Mask1,x
        ldx CodeB
        ora Mask1,x
        sta N0+1
        sta $02
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        nop
        sta $0E
        nop
        lda WallRight,x
        sta $0F
        iny
        ldx CodeA
        lda Mask2,x
        ldx CodeB
        ora Mask2,x
        sta N0+2
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        lda (MonsterPtr),y
        sta $1C
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        bit $80
        lda M0+4
        sta $0F
        iny
        ldx CodeA
        lda Mask3,x
        ldx CodeB
        ora Mask3,x
        sta N0+3
        sta $02
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        nop
        sta $0E
        nop
        lda WallRight,x
        sta $0F
        iny
        ldx CodeA
        lda Mask4,x
        ldx CodeB
        ora Mask4,x
        sta N0+4
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        bit $80
        nop
        nop
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        bit $80
        lda M0+4
        sta $0F
        iny
        inc RowCount
        inc WallIndex
        jmp RowB

RowB
        sta $02
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        inc RowIdx
        nop
        lda #0
        sta $0F
        sta $0D
        nop
        sta $0E
        nop
        lda WallRight,x
        sta $0F
        iny
        ldx RowIdx
        cpx Limit
        beq PartialB0
        bcs EmptyB0
        lda FullRows,x
        bne StoreB0
PartialB0
        lda Partial
        jmp StoreB0
EmptyB0
        lda #0
StoreB0
        sta CodeA
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        inc RowIdx+1
        nop
        lda N0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        lda N0+3
        sta $0E
        bit $80
        lda N0+4
        sta $0F
        iny
        ldx RowIdx+1
        cpx Limit+1
        beq PartialB1
        bcc EmptyB1
        lda FullRows,x
        bne StoreB1
PartialB1
        lda Partial+1
        jmp StoreB1
EmptyB1
        lda #0
StoreB1
        sta CodeB
        sta $02
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        nop
        sta $0E
        nop
        lda WallRight,x
        sta $0F
        iny
        ldx CodeA
        lda Mask0,x
        ldx CodeB
        ora Mask0,x
        sta M0+0
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        lda (MonsterPtr),y
        sta $1C
        lda N0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        lda N0+3
        sta $0E
        bit $80
        lda N0+4
        sta $0F
        iny
        ldx CodeA
        lda Mask1,x
        ldx CodeB
        ora Mask1,x
        sta M0+1
        sta $02
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        nop
        sta $0E
        nop
        lda WallRight,x
        sta $0F
        iny
        ldx CodeA
        lda Mask2,x
        ldx CodeB
        ora Mask2,x
        sta M0+2
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        lda (MonsterPtr),y
        sta $1C
        lda N0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        lda N0+3
        sta $0E
        bit $80
        lda N0+4
        sta $0F
        iny
        ldx CodeA
        lda Mask3,x
        ldx CodeB
        ora Mask3,x
        sta M0+3
        sta $02
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        nop
        sta $0E
        nop
        lda WallRight,x
        sta $0F
        iny
        ldx CodeA
        lda Mask4,x
        ldx CodeB
        ora Mask4,x
        sta M0+4
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        bit $80
        nop
        nop
        lda N0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        lda N0+3
        sta $0E
        bit $80
        lda N0+4
        sta $0F
        iny
        inc RowCount
        inc WallIndex
        lda RowCount
        cmp #12
        beq LastB
        jmp RowA
LastB
        jmp LastFour
LastFour
        sta $02
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        nop
        sta $0E
        nop
        lda WallRight,x
        sta $0F
        iny
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        lda (MonsterPtr),y
        sta $1C
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        bit $80
        lda M0+4
        sta $0F
        iny
        sta $02
        lda #$24
        sta $08
        lda #$F0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        nop
        sta $0E
        nop
        lda WallRight,x
        sta $0F
        iny
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        lda (MonsterPtr),y
        sta $1C
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        bit $80
        lda M0+4
        sta $0F
        iny
        jmp ToBottom
WallLeft
        byte 224,224,224,224,224,32,32,224,224,224,224,224,224,224,224,224
        byte 224,224,224,224,224,0,252,224,224,224,224,224,224,224,224,224
        byte 224,224,224,224,224,32,32,224,224,224,224,224,224,224,224,224
        byte 224,224,224,224,224,0,252,224,224,224,224,224,224,224,224,224
WallRight
        byte 254,254,254,254,254,2,2,254,254,254,254,254,254,254,254,254
        byte 254,254,254,254,254,2,2,254,254,254,254,254,254,254,254,254
        byte 254,254,254,254,254,255,0,254,254,254,254,254,254,254,254,254
        byte 254,254,254,254,254,255,0,254,254,254,254,254,254,254,254,254
SpriteLo
        byte <Sprite0,<Sprite1,<Sprite2,<Sprite3,<Sprite4,<Sprite5,<Sprite6,<Sprite7,<Sprite8,<Sprite9,<Sprite10,<Sprite11
SpriteHi
        byte >Sprite0,>Sprite1,>Sprite2,>Sprite3,>Sprite4,>Sprite5,>Sprite6,>Sprite7,>Sprite8,>Sprite9,>Sprite10,>Sprite11
        ds 100,0
Sprite0
        byte 56,60,60,24,62,124,24,60,126,60,36,102
        ds 88,0
Sprite1
        byte 56,60,60,24,60,126,24,60,126,60,98,195
        ds 88,0
Sprite2
        byte 56,60,60,24,62,60,24,60,126,60,24,24
        ds 88,0
Sprite3
        byte 0,0,0,0,56,60,60,24,126,255,126,36
        ds 88,0
Sprite4
        byte 0,0,0,0,0,0,0,112,255,254,108,0
        ds 88,0
Sprite5
        byte 60,126,219,255,126,60,126,90,90,102,66,195
        ds 88,0
Sprite6
        byte 60,126,255,219,255,126,126,90,90,102,66,195
        ds 88,0
Sprite7
        byte 126,255,219,255,255,126,255,90,90,102,66,195
        ds 88,0
Sprite8
        byte 6,15,15,255,255,15,15,6
        ds 92,0
Sprite9
        byte 24,24,24,24,24,126,255,126
        ds 92,0
Sprite10
        byte 126,255,126,24,24,24,24,24
        ds 92,0
Sprite11
        ds 100,0
        include "render_data.inc"
RenderEnd
