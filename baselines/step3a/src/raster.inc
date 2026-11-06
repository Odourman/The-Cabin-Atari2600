        ldx #1
Row0
        sta $02
Pixels0
        lda #$00
        sta $0D ; c5
        lda #$00
        sta $01 ; c10
        lda #$22
        sta $08 ; c15
        lda #$00
        sta $0E ; c20
        lda Girl,y
        sta $1B ; c27
        lda #$00
        sta $0F ; c32
        lda #$00
        sta $0D ; c37
        lda #$00
        sta $0E ; c42
        nop
        nop
        lda #$00
        sta $0F ; c51
        iny
        dex
        bne Row0
        ldx #15
Row1
        sta $02
Pixels1
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row1
        ldx #9
Row2
        sta $02
Pixels2
        lda #$00
        sta $0D ; c5
        lda #$FF
        sta $0E ; c10
        lda #$22
        sta $08 ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$FF
        sta $0F ; c27
        lda #$F0
        sta $0D ; c32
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
        bne Row2
        ldx #1
Row3
        sta $02
Pixels3
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row3
        ldx #9
Row4
        sta $02
Pixels4
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$FF
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$3F
        sta $0F ; c27
        lda #$00
        sta $09 ; c32
        lda #$C0
        sta $0D ; c37
        lda #$FF
        sta $0E ; c42
        nop
        nop
        lda #$1F
        sta $0F ; c51
        lda #$2A
        sta $09 ; c56
        iny
        dex
        bne Row4
        ldx #1
Row5
        sta $02
Pixels5
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row5
        ldx #9
Row6
        sta $02
Pixels6
        lda #$00
        sta $0D ; c5
        lda #$FF
        sta $0E ; c10
        lda #$22
        sta $08 ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$FF
        sta $0F ; c27
        lda #$F0
        sta $0D ; c32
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
        bne Row6
        ldx #1
Row7
        sta $02
Pixels7
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row7
        ldx #9
Row8
        sta $02
Pixels8
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$C0
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1C
        sta $0F ; c51
        iny
        dex
        bne Row8
        ldx #1
Row9
        sta $02
Pixels9
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row9
        ldx #9
Row10
        sta $02
Pixels10
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$E0
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1E
        sta $0F ; c51
        iny
        dex
        bne Row10
        ldx #1
Row11
        sta $02
Pixels11
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row11
        ldx #9
Row12
        sta $02
Pixels12
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$C0
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1C
        sta $0F ; c51
        iny
        dex
        bne Row12
        ldx #1
Row13
        sta $02
Pixels13
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row13
        ldx #9
Row14
        sta $02
Pixels14
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$E0
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1E
        sta $0F ; c51
        iny
        dex
        bne Row14
        ldx #2
Row15
        sta $02
Pixels15
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row15
        ldx #18
Row16
        sta $02
Pixels16
        lda #$80
        sta $0D ; c5
        lda #$24
        sta $08 ; c10
        lda #$E0
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1E
        sta $0F ; c51
        iny
        dex
        bne Row16
        ldx #1
Row17
        sta $02
Pixels17
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row17
        ldx #9
Row18
        sta $02
Pixels18
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$C0
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1C
        sta $0F ; c51
        iny
        dex
        bne Row18
        ldx #1
Row19
        sta $02
Pixels19
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row19
        ldx #9
Row20
        sta $02
Pixels20
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$E0
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1E
        sta $0F ; c51
        iny
        dex
        bne Row20
        ldx #1
Row21
        sta $02
Pixels21
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row21
        ldx #9
Row22
        sta $02
Pixels22
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$C0
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1C
        sta $0F ; c51
        iny
        dex
        bne Row22
        ldx #1
Row23
        sta $02
Pixels23
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row23
        ldx #9
Row24
        sta $02
Pixels24
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$E0
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
        nop
        nop
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$1E
        sta $0F ; c51
        iny
        dex
        bne Row24
        ldx #1
Row25
        sta $02
Pixels25
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row25
        ldx #9
Row26
        sta $02
Pixels26
        lda #$00
        sta $0D ; c5
        lda #$FF
        sta $0E ; c10
        lda #$22
        sta $08 ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$FF
        sta $0F ; c27
        lda #$F0
        sta $0D ; c32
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
        bne Row26
        ldx #1
Row27
        sta $02
Pixels27
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row27
        ldx #9
Row28
        sta $02
Pixels28
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$FF
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$3F
        sta $0F ; c27
        lda #$00
        sta $09 ; c32
        lda #$C0
        sta $0D ; c37
        lda #$FF
        sta $0E ; c42
        nop
        nop
        lda #$1F
        sta $0F ; c51
        lda #$2A
        sta $09 ; c56
        iny
        dex
        bne Row28
        ldx #1
Row29
        sta $02
Pixels29
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row29
        ldx #9
Row30
        sta $02
Pixels30
        lda #$00
        sta $0D ; c5
        lda #$FF
        sta $0E ; c10
        lda #$22
        sta $08 ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$FF
        sta $0F ; c27
        lda #$F0
        sta $0D ; c32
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
        bne Row30
        ldx #17
Row31
        sta $02
Pixels31
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda Girl,y
        sta $1B ; c22
        lda #$00
        sta $0F ; c27
        lda #$00
        sta $0D ; c32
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
        bne Row31
