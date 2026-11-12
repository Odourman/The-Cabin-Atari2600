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
        lda V3
        sta $07 ; c57
        iny
        lda (ObjectPtr),y
        ldx #1
Row24
        sta $02
        sta $1C
        lda #$80
        sta $0D ; c8
        sta $1E ; M1 off, A & 2 = 0
        lda #$C0
        sta $0E ; c13
        lda (GirlPtr),y
        sta $1B ; c21
        lda $00CE
        sta $0F ; c28
        nop
        lda #$C6
        sta $08 ; c35
        lda $00CF
        sta $0D ; c42
        lda $00D0
        sta $0E ; c49
        lda #$1C
        sta $0F ; c54
        lda #$22
        sta $08 ; c59
        iny
        lda (ObjectPtr),y
        ldx #7
Row25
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
        bne Row25
        ldx #1
Row26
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
        bne Row26
        ldx #1
Row27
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
        bne Row27
        ldx #6
Row28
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
        bne Row28
        ldx #3
Row29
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
        bne Row29
        ldx #1
Row30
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
        bne Row30
        ldx #4
Row31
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
        bne Row31
        ldx #5
Row32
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
        bne Row32
        ldx #1
Row33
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
        bne Row33
        ldx #2
Row34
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
        bne Row34
        ldx #7
Row35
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
        bne Row35
        ldx #1
Row36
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
        bne Row36
        ldx #1
Row37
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
        bne Row37
        ldx #4
Row38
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
        bne Row38
        ldx #10
Row39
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
        bne Row39
        ldx #4
Row40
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
        bne Row40
        ldx #1
Row41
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
        bne Row41
        ldx #8
Row42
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
        bne Row42
        ldx #1
Row43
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
        bne Row43
        ldx #1
Row44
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
        bne Row44
        ldx #6
Row45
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
        bne Row45
        ldx #3
Row46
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
        bne Row46
        ldx #1
Row47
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
        bne Row47
        ldx #4
Row48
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
        bne Row48
        ldx #5
Row49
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
        bne Row49
        ldx #1
Row50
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
        bne Row50
        ldx #2
Row51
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
        bne Row51
        ldx #6
Row52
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
        bne Row52
        ldx #1
Row53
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
        lda.w $00EA
        sta $0D ; c35
        lda.w $00EB
        sta $0E ; c42
        nop
        nop
        lda #$1E
        sta $0F ; c51
        bit $80
        nop
        nop
        lda #$C6
        sta $07 ; c63
        iny
        lda (ObjectPtr),y
        ldx #1
Row54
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
        lda.w $00EA
        sta $0D ; c35
        lda.w $00EB
        sta $0E ; c42
        nop
        nop
        lda #$00
        sta $0F ; c51
        lda #$02
        sta $1E ; c56
        iny
        lda (ObjectPtr),y
        dex
        bne Row54
        ldx #8
Row55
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
        bne Row55
        ldx #1
Row56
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
        bne Row56
        jmp ToB2Bottom
