; THE CABIN / VINE-GEOMETRY-PoC1
; ISOLATED NTSC 4KB visual hardware demonstration, not merged gameplay.
; Two pre-scripted unbranched vines use a SHARED 16x12 x 1 bit field.
; F2 (console reset) restarts. Actual game F6 source remains untouched.
        processor 6502
VSYNC   = $00
VBLANK  = $01
WSYNC   = $02
COLUPF  = $08
COLUBK  = $09
CTRLPF  = $0A
PF0     = $0D
PF1     = $0E
PF2     = $0F
INTIM   = $0284
TIM64T  = $0296
Grid    = $80
Frames  = $98
TopIdx  = $99
BotIdx  = $9A
Cell    = $9B
RowOff  = $9C
Tmp     = $9D
LeftShadow = $9E
PF0Shadow = $9F
PF1Shadow = $A0

        org $F000
Reset
        sei
        cld
        ldx #$FF
        txs
        lda #0
        tax
ClearRam
        sta $80,x
        inx
        cpx #30
        bne ClearRam
        lda #0
        sta VSYNC
        sta VBLANK
        sta CTRLPF
        sta PF0
        sta PF1
        sta PF2
Frame
        lda #2
        sta VSYNC
        sta VBLANK
        ldx #3
SyncLoop
        sta WSYNC
        dex
        bne SyncLoop
        lda #0
        sta VSYNC
        sta WSYNC
        lda #43
        sta TIM64T
        jsr AdvanceVines
WaitVblank
        lda INTIM
        bne WaitVblank
        sta WSYNC
        lda #$24
        sta COLUBK
        lda #$C6
        sta COLUPF
        lda #0
        sta VBLANK
        ldx #0
RenderRow
        lda Grid,x
        sta LeftShadow
        txa
        clc
        adc #1
        tay
        lda Grid,y
        sta Tmp
        and #$0F
        tay
        lda PF0Lookup,y
        sta PF0Shadow
        lda Tmp
        lsr
        lsr
        lsr
        lsr
        tay
        lda PF1Lookup,y
        sta PF1Shadow
        ldy #16
RenderLine
        ; Display left half, switch PF0/PF1 for right; clear to avoid repeats.
        lda #0
        sta PF0
        sta PF1
        lda LeftShadow
        sta PF2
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
        nop
        lda PF0Shadow
        sta PF0
        lda PF1Shadow
        sta PF1
        lda #0
        sta PF2
        nop
        nop
        nop
        sta PF0
        sta PF1
        sta WSYNC
        dey
        bne RenderLine
        inx
        inx
        cpx #24
        bne RenderRow
        lda #0
        sta PF0
        sta PF1
        sta PF2
        lda #2
        sta VBLANK
        ldx #30
Overscan
        sta WSYNC
        dex
        bne Overscan
        jmp Frame

AdvanceVines
        inc Frames
        lda Frames
        and #31
        bne AdvanceDone
        ldx TopIdx
        lda TopPath,x
        cmp #$FF
        beq AdvanceBottom
        inc TopIdx
        jsr PlotCell
AdvanceBottom
        ldx BotIdx
        lda BottomPath,x
        cmp #$FF
        beq AdvanceDone
        inc BotIdx
        jsr PlotCell
AdvanceDone
        rts

PlotCell
        ; packed A = row<<4 | col; row*2+col/8 indexes Grid.
        sta Cell
        and #$F0
        lsr
        lsr
        lsr
        sta RowOff
        lda Cell
        and #$0F
        lsr
        lsr
        lsr
        clc
        adc RowOff
        tax
        lda Cell
        and #7
        tay
        lda CellBit,y
        ora Grid,x
        sta Grid,x
        rts

PF0Lookup
        byte $00,$10,$20,$30,$40,$50,$60,$70
        byte $80,$90,$A0,$B0,$C0,$D0,$E0,$F0
PF1Lookup
        byte $00,$80,$40,$C0,$20,$A0,$60,$E0
        byte $10,$90,$50,$D0,$30,$B0,$70,$F0
CellBit
        byte 1,2,4,8,16,32,64,128
TopPath
        byte $08,$18,$28,$38,$39,$3A,$4A,$5A,$6A,$6B,$6C,$7C,$8C,$8B,$8A,$89,$FF
BottomPath
        byte $B8,$A8,$98,$97,$96,$86,$76,$66,$65,$64,$54,$44,$45,$46,$FF

        org $FFFC
        word Reset
        word Reset
