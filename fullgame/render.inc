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
        lda GirlX
        clc
        adc #28
        ldx #0
        jsr Position
        if MON_SCALE = 2
        jsr PrepareWideObject
        nop
        nop
        ldx #1
        jsr Position
        lda #$20
        nop
        nop
        else
        lda ObjectX
        clc
        adc #28
        ldx #1
        jsr Position
        lda #$20
        sta $05
        endif
        sta $02
        sta $2A
        lda Facing
        sta $0B
        lda #$1E
        sta $06
        lda ObjectFlip
        sta $0C
        ldx ObjectType
        cpx #12
        bcs MonsterInk
        cpx #7
        bcc MonsterInk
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
        cpx #13
        bcc ObjectValid
        ldx #11
ObjectValid
        lda SpriteLo,x
        sec
        sbc ObjectY
        sta Ptr
        lda SpriteHi,x
        sbc #0
        sta Ptr+1
        lda ObjectY
        cmp #248
        bcc ObjectYPositive
        inc Ptr+1
ObjectYPositive
        lda Ptr
        sta MonsterPtr
        lda Ptr+1
        sta MonsterPtr+1
        lda ObjectMask
        sta RenderMask
        ldy #99
        lda (GirlPtr),y
        sta FinalGirlRow
        lda #1
        sta $26 ; VDELP1: transfer late P1 data on next GRP0 write
        lda #0
        sta PrepFlag
        lda DoorOpen+1
        asl
        ora DoorOpen
        asl
        asl
        asl
        asl
        clc
        adc #2
        sta PrepWall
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
; 27 visible blank preparation lines; 9 middle rows x 3 scanlines.
; Row codes and merged walls occupy only phase-local scratch.
PrepRows
        lda #0
        sta PrepIndex
PrepLoop
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        lda PrepIndex
        clc
        adc #2
        tay
        clc
        adc Base
        tax
        cpx Limit
        beq PrepPartialA
        bcs PrepEmptyA
        lda FullRows,x
        jmp PrepStoreA
PrepPartialA
        lda Partial
        jmp PrepStoreA
PrepEmptyA
        lda #0
PrepStoreA
        sta PrepA
        tya
        clc
        adc Base+1
        tax
        cpx Limit+1
        beq PrepPartialB
        bcc PrepEmptyB
        lda FullRows,x
        jmp PrepStoreB
PrepPartialB
        lda Partial+1
        jmp PrepStoreB
PrepEmptyB
        lda #0
PrepStoreB
        sta PrepB
        sta $02
        ldx PrepA
        ldy PrepB
        lda Mask0,x
        ora Mask0,y
        ldx PrepWall
        ora WallLeft,x
        ldx PrepIndex
        sta Mix0,x
        ldx PrepA
        lda Mask1,x
        ora Mask1,y
        ldx PrepIndex
        sta Mix1,x
        sta $02
        ldx PrepA
        ldy PrepB
        lda Mask2,x
        ora Mask2,y
        ldx PrepWall
        ora WallRightCode,x
        ldx PrepIndex
        sta Mix2,x
        ldx PrepA
        lda Mask3,x
        ora Mask3,y
        ldx PrepIndex
        sta Mix3,x
        inc PrepWall
        inc PrepIndex
        lda PrepIndex
        cmp #9
        beq PrepDone
        jmp PrepLoop
PrepDone
        sta $02
        lda #0
        sta PrepWall ; restore consumed SkipGrow flag before Game
        ldx Length
        beq PrepUpperDone
        lda #2
PrepUpperDone
        sta RootUpper
        ldx DoorOpen
        lda BladeLeft,x
        sta DoorBladeLeft
        lda #1
        sta PrepFlag
        jmp ToTop

; Floor = 100 physical scanlines. P0 gets all 12 bitmap rows.
; Root bands have no inner spans; middle rows have precomputed merged masks.
RowA
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        lda (GirlPtr),y
        sta $1B
        ldx #0
        lda Length
        beq FirstRootMask
        ldx #$10
FirstRootMask
        lda #8
        sta RowEnd
        iny
        lda (MonsterPtr),y
        and RenderMask
        sta $1C
        jmp RootOdd

RootEven
        sta $02
        lda (GirlPtr),y
        sta $1B
        lda #$E0
        sta $0E
        lda #$C0
        sta $0D
        lda #0
        sta $0F
        nop
        nop
        sta $0D
        nop
        nop
        nop
        nop
        sta $0E
        lda #$1E
        bit $80
        nop
        sta $0F
        iny
        lda (MonsterPtr),y
        and RenderMask
        sta $1C
        jmp RootOdd


RootOdd
        sta $02
        lda (GirlPtr),y
        sta $1B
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
        lda #$24
        sta $08
        iny
        cpy RowEnd
        bne RootEven

RootAdvance
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        lda (GirlPtr),y
        sta $1B
        cpy #16
        beq StartMiddle
        cpy #8
        beq SecondUpper
        ; Y=96: last lower root group is four lines.
        ldx #0
        lda Length+1
        beq LastLowerMask
        ldx #$10
LastLowerMask
        iny
        lda (MonsterPtr),y
        and RenderMask
        sta $1C
        jmp LastOdd
SecondUpper
        ldx #0
        lda Length
        cmp #2
        bcc SecondUpperMask
        ldx #$10
SecondUpperMask
        lda #16
        sta RowEnd
        iny
        lda (MonsterPtr),y
        and RenderMask
        sta $1C
        jmp RootOdd
StartMiddle
        ldx #0
        jmp SetupMiddle

MidEven
        sta $02
        lda Mix0,x
        and #$C0
        sta $0D
        lda (GirlPtr),y
        sta $1B
        lda Mix0,x
        and #$F8
        sta $0E
        lda #0
        sta $0F
        sta $0D
        nop
        nop
        sta $0E
        lda RightWallNow
        bit $80
        sta $0F
        iny
        lda (MonsterPtr),y
        and RenderMask
        sta $1C
        jmp MidOdd


MidOdd
        sta $02
        lda (GirlPtr),y
        sta $1B
        lda Mix0,x
        sta $0E
        and #$C0
        sta $0D
        lda Mix1,x
        sta $0F
        lda #$C6
        sta $08
        lda Mix2,x
        sta $0D
        lda Mix3,x
        sta $0E
        lda RightWallNow
        sta $0F
        ; C4: postpone brown by three cycles (9 color clocks).
        ; Keep the whole scanline budget and branch flags unchanged.
        bit $80
        lda #$24
        iny
        cpy RowEnd
        sta $08
        nop
        bne MidEven

MidAdvance
        sta $02
        cpy #56
        beq LeftHingeSeam
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0D
        sta $0E
        sta $0F
        inx
        cpx #9
        bcs StartLower
        cpy #40
        beq RightHingeSeam
SetupMiddle
        lda Mix2,x
        and #$0F
        asl
        sta RightWallNow
        tya
        clc
        adc #8
        sta RowEnd
        iny
        lda (MonsterPtr),y
        and RenderMask
        sta $1C
        jmp MidOdd
LeftHingeSeam
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0D
        sta $0F
        lda DoorBladeLeft
        sta $0E
        inx
        lda Mix2,x
        and #$0F
        asl
        sta RightWallNow
        lda #0
        sta $0E
        lda #64
        sta RowEnd
        iny
        lda (MonsterPtr),y
        and RenderMask
        sta $1C
        jmp MidOdd
RightHingeSeam
        lda DoorOpen+1
        beq RightHingeClosed
        lda #7
        sta $0E
        lda #3
        sta $0F
        lda #$1C
        sta RightWallNow
        bne RightHingeDone
RightHingeClosed
        lda #$1E
        sta RightWallNow
RightHingeDone
        lda #48
        sta RowEnd
        iny
        jmp MidOdd
StartLower
        ldx #0
        lda Length+1
        cmp #2
        bcc FirstLowerMask
        ldx #$10
FirstLowerMask
        lda #96
        sta RowEnd
        iny
        lda (MonsterPtr),y
        and RenderMask
        sta $1C
        jmp RootOdd

LastEven
        sta $02
        lda (GirlPtr),y
        sta $1B
        lda #$E0
        sta $0E
        lda #$C0
        sta $0D
        lda #0
        sta $0F
        iny
        sta $0D
        nop
        nop
        nop
        nop
        sta $0E
        lda #$1E
        bit $80
        nop
        sta $0F
        lda (MonsterPtr),y
        and RenderMask
        sta $1C
        jmp ToBottom
LastOdd
        sta $02
        lda (GirlPtr),y
        sta $1B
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
        jmp LastEven

BladeLeft
        byte 0,$3E
WallLeft
        byte 224,192,224,192,224,224,224,192,224,192,224,192,224,192,224,192,224,192,224,192,224,192,192,192,224,192,224,192,224,192,224,192,224,192,224,192,224,224,224,192,224,192,224,192,224,192,224,192,224,192,224,192,224,192,192,192,224,192,224,192,224,192,224,192
WallRightCode
        byte 15,7,15,7,15,15,15,7,15,7,15,7,15,7,15,7,15,7,15,7,15,15,15,7,15,7,15,7,15,7,15,7,15,7,15,7,15,14,14,7,15,7,15,7,15,7,15,7,15,7,15,7,15,14,14,7,15,7,15,7,15,7,15,7

SpriteLo
        byte <Sprite0,<Sprite1,<Sprite2,<Sprite3,<Sprite4,<Sprite5,<Sprite6,<Sprite7,<Sprite8,<Sprite9,<Sprite10,<Sprite11,<Sprite12
SpriteHi
        byte >Sprite0,>Sprite1,>Sprite2,>Sprite3,>Sprite4,>Sprite5,>Sprite6,>Sprite7,>Sprite8,>Sprite9,>Sprite10,>Sprite11,>Sprite12
        ds 98,0
Sprite0
        byte 56,60,60,24,60,90,90,24,60,126,36,102
        ds 88,0
Sprite1
        byte 56,60,60,24,60,58,88,24,60,126,98,195
        ds 88,0
Sprite2
        byte 56,60,60,24,60,92,26,24,60,126,36,36
        ds 88,0
Sprite3
        byte 0,0,0,0,56,60,60,24,126,255,126,36
        ds 88,0
Sprite4
        byte 0,0,0,0,0,0,0,112,255,254,108,0
        ds 88,0
Sprite5
        include "monster_pose5.inc"
Sprite6
        include "monster_pose6.inc"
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
        if MON_SCALE = 2
; Set width before RESP1, never during the visible kernel. Missile width
; bits remain $20 for the fixed M1 root bridge; axe and empty use single width.
PrepareWideObject
        lda #$20
        ldx ObjectType
        cpx #7
        bcc WideMonster
        cpx #12
        bne ObjectWidthReady
WideMonster
        lda #$25
ObjectWidthReady
        sta $05
        lda ObjectX
        clc
        adc #28
        rts
        endif
        include "render_data.inc"
; Isolated third pose, all signed pointer offsets protected by zero guards.
        ds 100,0
Sprite12
        include "monster_pose12.inc"
        ds 100,0
RenderEnd
