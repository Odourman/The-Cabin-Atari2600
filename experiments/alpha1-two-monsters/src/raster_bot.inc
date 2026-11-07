        ldx #1
Row47
        sta $02
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda #$00
        sta $0F ; c20
        bit $80
        nop
        lda #$00
        sta $0D ; c30
        nop
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        dex
        bne Row47
        ldx #9
Row48
        sta $02
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$FF
        sta $0E ; c15
        lda #$3F
        sta $0F ; c20
        nop
        nop
        nop
        lda #$00
        sta $09 ; c31
        lda #$C0
        sta $0D ; c36
        lda #$FF
        sta $0E ; c41
        bit $80
        nop
        lda #$1F
        sta $0F ; c51
        lda #$2A
        sta $09 ; c56
        iny
        dex
        bne Row48
        ldx #1
Row49
        sta $02
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda #$00
        sta $0F ; c20
        bit $80
        nop
        lda #$00
        sta $0D ; c30
        nop
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        dex
        bne Row49
        ldx #9
Row50
        sta $02
        lda #$00
        sta $0D ; c5
        lda #$FF
        sta $0E ; c10
        lda #$22
        sta $08 ; c15
        lda #$FF
        sta $0F ; c20
        bit $80
        nop
        lda #$F0
        sta $0D ; c30
        nop
        nop
        nop
        lda #$FF
        sta $0E ; c41
        bit $80
        nop
        lda #$0F
        sta $0F ; c51
        iny
        dex
        bne Row50
        ldx #17
Row51
        sta $02
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda #$00
        sta $0F ; c20
        bit $80
        nop
        lda #$00
        sta $0D ; c30
        nop
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        dex
        bne Row51
        jmp ToB0Overscan
