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
        jsr InitRootM1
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
        jmp ToSelect
AfterLogic
        lda Base
        sta RowIdx
        lda Base+1
        sta RowIdx+1
        jsr PrepFirst
        inc RowIdx
        inc RowIdx+1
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
        lda #$20
        sta $05
        sta $02
        sta $2A
        lda Facing
        sta $0B
        lda #$1E
        sta $06
        lda ObjectFlip
        sta $0C
        ldx ObjectType
        cpx #7
        bcc MonsterInk
        cpx #255
        beq MonsterInk
        lda #$0C
        bne ObjectInk
MonsterInk
        lda ObjectTint
ObjectInk
        sta $07
        sta RenderInk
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
        lda ObjectY
        cmp #248
        bcc ObjectYPositive
        inc MonsterPtr+1
ObjectYPositive
        lda DoorOpen+1
        asl
        ora DoorOpen
        asl
        asl
        asl
        asl
        sta WallIndex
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
        lda #0
        ldx Length
        beq RootUpDone
        lda #2
RootUpDone
        sta RootUpper
        lda #0
        ldx Length+1
        beq RootLowDone
        lda #2
RootLowDone
        sta RootLower
WaitBlank
        lda $0285
        bpl WaitBlank
        sta $02
        lda #0
        sta $01
        jmp ToTop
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
        rts
        ds 4,0 ; preserve every floor-kernel address after root setup relocation
RowA
        sta $02
        lda #$24
        sta $08
        lda #$C0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        lda WallRightMid,x
        sta $0E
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
        lda (MonsterPtr),y
        and ObjectMask
        sta $1C
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        lda #0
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
        lda #$C0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        lda WallRightMid,x
        sta $0E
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
        and ObjectMask
        sta $1C
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        lda #0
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
        lda #$C0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        lda WallRightMid,x
        sta $0E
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
        and ObjectMask
        sta $1C
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        lda #0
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
        lda #$C0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        lda WallRightMid,x
        sta $0E
        lda WallRight,x
        sta $0F
        iny
        inc RowIdx
        inc RowIdx+1
        inc WallIndex
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        lda (MonsterPtr),y
        and ObjectMask
        sta $1C
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        lda #0
        sta $0F
        iny
        jmp RowB

RowB
        sta $02
        lda #$24
        sta $08
        lda #$C0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        lda WallRightMid,x
        sta $0E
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
        lda (MonsterPtr),y
        and ObjectMask
        sta $1C
        lda N0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        lda N0+3
        sta $0E
        lda #0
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
        lda #$C0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        lda WallRightMid,x
        sta $0E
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
        and ObjectMask
        sta $1C
        lda N0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        lda N0+3
        sta $0E
        lda #0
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
        lda #$C0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        lda WallRightMid,x
        sta $0E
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
        and ObjectMask
        sta $1C
        lda N0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        lda N0+3
        sta $0E
        lda #0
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
        lda #$C0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        lda WallRightMid,x
        sta $0E
        lda WallRight,x
        sta $0F
        iny
        inc RowIdx
        inc RowIdx+1
        inc WallIndex
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        lda (MonsterPtr),y
        and ObjectMask
        sta $1C
        lda N0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        lda N0+3
        sta $0E
        lda #0
        sta $0F
        iny
        lda WallIndex
        and #15
        cmp #12
        beq LastB
        jmp RowA
LastB
        jmp LastFour
LastFour
        sta $02
        lda #$24
        sta $08
        lda #$C0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        lda WallRightMid,x
        sta $0E
        lda WallRight,x
        sta $0F
        iny
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        lda (MonsterPtr),y
        and ObjectMask
        sta $1C
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        lda #0
        sta $0F
        iny
        sta $02
        lda #$24
        sta $08
        lda #$C0
        sta $0D
        ldx WallIndex
        lda WallLeft,x
        sta $0E
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0F
        sta $0D
        lda WallRightMid,x
        sta $0E
        lda WallRight,x
        sta $0F
        iny
        sta $02
        lda #0
        sta $0D
        lda #$C6
        sta $08
        lda (MonsterPtr),y
        and ObjectMask
        sta $1C
        lda M0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        lda M0+3
        sta $0E
        lda #0
        sta $0F
        iny
        jmp ToBottom
WallLeft
        byte 224,192,224,192,224,32,32,192,224,192,224,192,224,192,224,192
        byte 224,192,224,192,224,0,252,192,224,192,224,192,224,192,224,192
        byte 224,192,224,192,224,32,32,192,224,192,224,192,224,192,224,192
        byte 224,192,224,192,224,0,252,192,224,192,224,192,224,192,224,192
WallRight
        byte 126,124,126,124,126,2,2,124,126,124,126,124,126,124,126,124
        byte 126,124,126,124,126,2,2,124,126,124,126,124,126,124,126,124
        byte 126,124,126,124,126,3,0,124,126,124,126,124,126,124,126,124
        byte 126,124,126,124,126,3,0,124,126,124,126,124,126,124,126,124
WallRightMid
        byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,0,0,0,0
SpriteLo
        byte <Sprite0,<Sprite1,<Sprite2,<Sprite3,<Sprite4,<Sprite5,<Sprite6,<Sprite7,<Sprite8,<Sprite9,<Sprite10,<Sprite11
SpriteHi
        byte >Sprite0,>Sprite1,>Sprite2,>Sprite3,>Sprite4,>Sprite5,>Sprite6,>Sprite7,>Sprite8,>Sprite9,>Sprite10,>Sprite11
        ds 100,0
Sprite0
        byte 56,56,90,90,24,24,60,60,126,126,102,102
        ds 88,0
Sprite1
        byte 56,56,58,58,24,24,60,60,126,126,195,195
        ds 88,0
Sprite2
        byte 56,56,92,92,24,24,60,60,126,126,36,36
        ds 88,0
Sprite3
        byte 0,0,0,0,56,60,60,24,126,255,126,36
        ds 88,0
Sprite4
        byte 0,0,0,0,0,0,0,112,255,254,108,0
        ds 88,0
Sprite5
        byte 124,124,224,224,254,254,90,90,60,60,198,198
        ds 88,0
Sprite6
        byte 124,124,254,254,248,248,165,165,60,60,102,102
        ds 100,0
Sprite7
        ; Interleaved: down-right rows at even offsets, up-right at odd offsets.
        byte 128,15,64,30,62,32,31,192,0,0,0,0
        ds 99,0
Sprite8
        byte 7,7,255,255,255,255,7,7
        ds 100,0
Sprite9
        byte 24,24,24,24,126,126,255,255
        ds 92,0
Sprite10
        byte 255,255,126,126,24,24,24,24
Sprite11
        ds 100,0
; Fixed missile bridge: position once at hardware reset, then zero HMM1.
; All subsequent HMOVE operations affect P0/P1 only; M1 stays at x80.
InitRootM1
        lda #80
        ldx #3
        jsr Position
        sta $02
        sta $2A
        sta $02 ; wait a complete scanline before clearing HMM1
        lda #0
        sta $23
        rts
        include "render_data.inc"
RenderEnd
