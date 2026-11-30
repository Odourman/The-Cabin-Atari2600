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
        ldx #8
Row24
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$C0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00CE
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00CF
        sta $0D ; c42
        lda.w $00D0
        sta $0E ; c49
        lda #$1C
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row24
        ldx #1
Row25
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$C0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00D1
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00D2
        sta $0D ; c42
        lda.w $00D3
        sta $0E ; c49
        lda #$1C
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row25
        ldx #1
Row26
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$00
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00D1
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00D2
        sta $0D ; c42
        lda.w $00D3
        sta $0E ; c49
        lda #$00
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row26
        ldx #6
Row27
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$E0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00D1
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00D2
        sta $0D ; c42
        lda.w $00D3
        sta $0E ; c49
        lda #$1E
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row27
        ldx #3
Row28
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$E0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00D4
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00D5
        sta $0D ; c42
        lda.w $00D6
        sta $0E ; c49
        lda #$1E
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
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
        lda #$00
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00D4
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00D5
        sta $0D ; c42
        lda.w $00D6
        sta $0E ; c49
        lda #$00
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row29
        ldx #4
Row30
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$C0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00D4
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00D5
        sta $0D ; c42
        lda.w $00D6
        sta $0E ; c49
        lda #$1C
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row30
        ldx #5
Row31
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$C0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00D7
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00D8
        sta $0D ; c42
        lda.w $00D9
        sta $0E ; c49
        lda #$1C
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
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
        lda #$00
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00D7
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00D8
        sta $0D ; c42
        lda.w $00D9
        sta $0E ; c49
        lda #$00
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row32
        ldx #2
Row33
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$E0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00D7
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00D8
        sta $0D ; c42
        lda.w $00D9
        sta $0E ; c49
        lda #$1E
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row33
        ldx #7
Row34
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$E0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00DA
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00DB
        sta $0D ; c42
        lda.w $00DC
        sta $0E ; c49
        lda #$1E
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row34
        ldx #1
Row35
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$00
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00DA
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00DB
        sta $0D ; c42
        lda.w $00DC
        sta $0E ; c49
        lda #$00
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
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
        bne Row36
        ldx #4
Row37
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
        bne Row37
        ldx #10
Row38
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
        bne Row38
        ldx #4
Row39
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
        ldx #8
Row41
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$C0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00DD
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00DE
        sta $0D ; c42
        lda.w $00DF
        sta $0E ; c49
        lda #$1C
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row41
        ldx #1
Row42
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$C0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00E0
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00E1
        sta $0D ; c42
        lda.w $00E2
        sta $0E ; c49
        lda #$1C
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row42
        ldx #1
Row43
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$00
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00E0
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00E1
        sta $0D ; c42
        lda.w $00E2
        sta $0E ; c49
        lda #$00
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row43
        ldx #6
Row44
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$E0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00E0
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00E1
        sta $0D ; c42
        lda.w $00E2
        sta $0E ; c49
        lda #$1E
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row44
        ldx #3
Row45
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$E0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00E3
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00E4
        sta $0D ; c42
        lda.w $00E5
        sta $0E ; c49
        lda #$1E
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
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
        lda #$00
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00E3
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00E4
        sta $0D ; c42
        lda.w $00E5
        sta $0E ; c49
        lda #$00
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row46
        ldx #4
Row47
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$C0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00E3
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00E4
        sta $0D ; c42
        lda.w $00E5
        sta $0E ; c49
        lda #$1C
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row47
        ldx #5
Row48
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$C0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00E6
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00E7
        sta $0D ; c42
        lda.w $00E8
        sta $0E ; c49
        lda #$1C
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row48
        ldx #1
Row49
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$00
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00E6
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00E7
        sta $0D ; c42
        lda.w $00E8
        sta $0E ; c49
        lda #$00
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row49
        ldx #2
Row50
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$E0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00E6
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00E7
        sta $0D ; c42
        lda.w $00E8
        sta $0E ; c49
        lda #$1E
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row50
        ldx #7
Row51
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        lda #$E0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00E9
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00EA
        sta $0D ; c42
        lda.w $00EB
        sta $0E ; c49
        lda #$1E
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row51
        ldx #1
Row52
        sta $02
        sta $1C
        lda #$00
        sta $0D ; c8
        lda #$00
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda.w $00E9
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda.w $00EA
        sta $0D ; c42
        lda.w $00EB
        sta $0E ; c49
        lda #$00
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        dex
        bne Row52
        ldx #8
Row53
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
        bne Row53
        ldx #1
Row54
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
        bne Row54
        jmp ToB2Bottom
