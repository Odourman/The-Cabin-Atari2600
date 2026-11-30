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
        ; Render stream: path base indexes and one span per current prefix.
        lda Base
        sta RowIdx
        lda Base+1
        sta RowIdx+1
        jsr PrepFirst
        inc RowIdx
        inc RowIdx+1
        lda GirlX
        asl
        asl
        clc
        adc #28
        ldx #0
        jsr Position
        lda MonX
        asl
        asl
        clc
        adc #28
        ldx #1
        jsr Position
        sta $02
        sta $2A
        lda #$1E
        sta $06
        lda #$66
        sta $07
        lda #$C6
        sta $08
        lda #$24
        sta $09
        lda GirlY
        asl
        asl
        asl
        sta Tmp
        lda MonY
        asl
        asl
        asl
        sta Tmp2
        lda Tmp
        sec
        sbc Tmp2
        sta MonsterPtr
        lda #>MonsterPage
        sta MonsterPtr+1
        lda #0
        sec
        sbc Tmp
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
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
        lda M0+4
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
        lda (MonsterPtr),y
        sta $1C
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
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
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
        lda M0+4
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
        lda (MonsterPtr),y
        sta $1C
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
        lda M0+4
        sta $0F
        iny
        ldx CodeA
        lda Mask1,x
        ldx CodeB
        ora Mask1,x
        sta N0+1
        sta $02
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
        lda M0+4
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
        lda (MonsterPtr),y
        sta $1C
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
        lda M0+4
        sta $0F
        iny
        ldx CodeA
        lda Mask3,x
        ldx CodeB
        ora Mask3,x
        sta N0+3
        sta $02
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
        lda M0+4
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
        lda (MonsterPtr),y
        sta $1C
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
        lda M0+4
        sta $0F
        iny
        inc RowCount
        lda RowCount
        cmp #12
        beq LastA
        inc RowIdx
        inc RowIdx+1
        jmp RowB
LastA
        jmp LastFourA
RowB
        sta $02
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
        lda N0+4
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
        lda (MonsterPtr),y
        sta $1C
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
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
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
        lda N0+4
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
        lda (MonsterPtr),y
        sta $1C
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
        lda N0+4
        sta $0F
        iny
        ldx CodeA
        lda Mask1,x
        ldx CodeB
        ora Mask1,x
        sta M0+1
        sta $02
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
        lda N0+4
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
        lda (MonsterPtr),y
        sta $1C
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
        lda N0+4
        sta $0F
        iny
        ldx CodeA
        lda Mask3,x
        ldx CodeB
        ora Mask3,x
        sta M0+3
        sta $02
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
        lda N0+4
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
        lda (MonsterPtr),y
        sta $1C
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
        lda N0+4
        sta $0F
        iny
        inc RowCount
        lda RowCount
        cmp #12
        beq LastB
        inc RowIdx
        inc RowIdx+1
        jmp RowA
LastB
        jmp LastFourB
LastFourA
        sta $02
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
        lda N0+4
        sta $0F
        iny
        sta $02
        lda #0
        sta $0D
        lda (MonsterPtr),y
        sta $1C
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
        lda N0+4
        sta $0F
        iny
        sta $02
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
        lda N0+4
        sta $0F
        iny
        sta $02
        lda #0
        sta $0D
        lda (MonsterPtr),y
        sta $1C
        lda N0+0
        sta $0E
        lda N0+1
        sta $0F
        lda N0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda N0+3
        sta $0E
        nop
        nop
        lda N0+4
        sta $0F
        iny
        jmp Bottom
LastFourB
        sta $02
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
        lda M0+4
        sta $0F
        iny
        sta $02
        lda #0
        sta $0D
        lda (MonsterPtr),y
        sta $1C
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
        lda M0+4
        sta $0F
        iny
        sta $02
        lda #0
        sta $0D
        lda GirlPage,y
        sta $1B
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
        lda M0+4
        sta $0F
        iny
        sta $02
        lda #0
        sta $0D
        lda (MonsterPtr),y
        sta $1C
        lda M0+0
        sta $0E
        lda M0+1
        sta $0F
        lda M0+2
        sta $0D
        nop
        nop
        nop
        nop
        lda M0+3
        sta $0E
        nop
        nop
        lda M0+4
        sta $0F
        iny
        jmp Bottom
Bottom
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        sta $1B
        sta $1C
        lda #$22
        sta $09
        ldx #45
BottomLoop
        sta $02
        dex
        bne BottomLoop
        sta $02
        lda #2
        sta $01
        lda #35
        sta $0296
WaitOver
        lda $0285
        bpl WaitOver
        jmp Frame
        align 256
GirlPage
        byte $60,$60,$60,$60,$F0,$F0,$90,$90
        ds 248,0
        align 256
MonsterPage
        byte $F0,$F0,$B0,$B0,$F0,$F0,$50,$50
        ds 248,0
        byte $F0,$F0,$B0,$B0,$F0,$F0,$50,$50
        ds 248,0
        include "render_data.inc"
RenderEnd
