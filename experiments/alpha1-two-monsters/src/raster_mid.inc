        ldx #1
Row21
        sta $02
        lda #$00
        sta $0D ; c5
        lda #$FF
        sta $0E ; c10
        lda #$22
        sta $08 ; c15
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$FF
        sta $0F ; c28
        lda #$F0
        sta $0D ; c33
        bit $80
        lda #$FF
        sta $0E ; c41
        bit $80
        nop
        lda #$0F
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row21
        ldx #7
Row22
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$FF
        sta $0E ; c13
        lda #$22
        sta $08 ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$FF
        sta $0F ; c31
        lda #$F0
        sta $0D ; c36
        lda #$FF
        sta $0E ; c41
        bit $80
        nop
        lda #$0F
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row22
        ldx #1
Row23
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$00
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row23
        ldx #9
Row24
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$C0
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1C
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row24
        ldx #1
Row25
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$00
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row25
        ldx #9
Row26
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$E0
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1E
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row26
        ldx #1
Row27
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$00
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row27
        ldx #9
Row28
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$C0
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1C
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row28
        ldx #1
Row29
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$00
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row29
        ldx #9
Row30
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$E0
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1E
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row30
        ldx #1
Row31
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$00
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row31
        ldx #1
Row32
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$24
        sta $08 ; c13
        lda #$00
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row32
        ldx #4
Row33
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda.w $00B3
        sta $0E ; c15
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$00
        sta $0F ; c28
        lda #$00
        sta $0D ; c33
        nop
        lda.w $00B4
        sta $0E ; c42
        nop
        lda.w $00B5
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row33
        ldx #10
Row34
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda.w $00B6
        sta $0E ; c15
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$00
        sta $0F ; c28
        lda #$00
        sta $0D ; c33
        nop
        lda.w $00B7
        sta $0E ; c42
        nop
        lda.w $00B8
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row34
        ldx #4
Row35
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda.w $00B9
        sta $0E ; c15
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$00
        sta $0F ; c28
        lda #$00
        sta $0D ; c33
        nop
        lda.w $00BA
        sta $0E ; c42
        nop
        lda.w $00BB
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row35
        ldx #1
Row36
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$00
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row36
        ldx #9
Row37
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$C0
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1C
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row37
        ldx #1
Row38
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$00
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row38
        ldx #9
Row39
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$E0
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1E
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row39
        ldx #1
Row40
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$00
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row40
        ldx #9
Row41
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$C0
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1C
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row41
        ldx #1
Row42
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$00
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row42
        ldx #9
Row43
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$E0
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1E
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row43
        ldx #1
Row44
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$22
        sta $08 ; c13
        lda #$00
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row44
        ldx #8
Row45
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$FF
        sta $0E ; c13
        lda #$22
        sta $08 ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$FF
        sta $0F ; c31
        lda #$F0
        sta $0D ; c36
        lda #$FF
        sta $0E ; c41
        bit $80
        nop
        lda #$0F
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row45
        ldx #1
Row46
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$FF
        sta $0E ; c13
        lda #$22
        sta $08 ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$FF
        sta $0F ; c31
        lda #$F0
        sta $0D ; c36
        lda #$FF
        sta $0E ; c41
        bit $80
        nop
        lda #$0F
        sta $0F ; c51
        iny
        dex
        bne Row46
        jmp ToB2Bottom
