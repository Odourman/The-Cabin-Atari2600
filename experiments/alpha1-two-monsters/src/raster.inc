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
        lda (GirlPtr),y
        sta $1B ; c28
        lda #$00
        sta $0F ; c33
        lda #$00
        sta $0D ; c38
        lda #$00
        sta $0E ; c43
        bit $80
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
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$00
        sta $0F ; c28
        lda #$00
        sta $0D ; c33
        bit $80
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
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$00
        sta $0F ; c28
        lda #$00
        sta $0D ; c33
        bit $80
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
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$3F
        sta $0F ; c28
        lda #$00
        sta $09 ; c33
        lda #$C0
        sta $0D ; c38
        lda #$FF
        sta $0E ; c43
        bit $80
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
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$00
        sta $0F ; c28
        lda #$00
        sta $0D ; c33
        bit $80
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        dex
        bne Row5
        ldx #1
Row6
        sta $02
Pixels6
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
        dex
        bne Row6
        ldx #1
Row7
        sta $02
Pixels7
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
        bne Row7
        ldx #7
Row8
        bit RenderMode
        bmi AxeLine8
        sta $02
        sta $1C
        jmp Pixels8
AxeLine8
        sta $02
        sta $1D
        jmp Pixels8
Pixels8
        lda #$00
        sta $0D ; c11
        lda #$FF
        sta $0E ; c16
        lda #$22
        sta $08 ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$FF
        sta $0F ; c34
        lda #$F0
        sta $0D ; c39
        lda #$FF
        sta $0E ; c44
        nop
        lda #$0F
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row8
        ldx #1
Row9
        bit RenderMode
        bmi AxeLine9
        sta $02
        sta $1C
        jmp Pixels9
AxeLine9
        sta $02
        sta $1D
        jmp Pixels9
Pixels9
        lda #$00
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$00
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row9
        ldx #9
Row10
        bit RenderMode
        bmi AxeLine10
        sta $02
        sta $1C
        jmp Pixels10
AxeLine10
        sta $02
        sta $1D
        jmp Pixels10
Pixels10
        lda #$80
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$C0
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$1C
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row10
        ldx #1
Row11
        bit RenderMode
        bmi AxeLine11
        sta $02
        sta $1C
        jmp Pixels11
AxeLine11
        sta $02
        sta $1D
        jmp Pixels11
Pixels11
        lda #$00
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$00
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row11
        ldx #9
Row12
        bit RenderMode
        bmi AxeLine12
        sta $02
        sta $1C
        jmp Pixels12
AxeLine12
        sta $02
        sta $1D
        jmp Pixels12
Pixels12
        lda #$80
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$E0
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$1E
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row12
        ldx #1
Row13
        bit RenderMode
        bmi AxeLine13
        sta $02
        sta $1C
        jmp Pixels13
AxeLine13
        sta $02
        sta $1D
        jmp Pixels13
Pixels13
        lda #$00
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$00
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row13
        ldx #9
Row14
        bit RenderMode
        bmi AxeLine14
        sta $02
        sta $1C
        jmp Pixels14
AxeLine14
        sta $02
        sta $1D
        jmp Pixels14
Pixels14
        lda #$80
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$C0
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$1C
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row14
        ldx #1
Row15
        bit RenderMode
        bmi AxeLine15
        sta $02
        sta $1C
        jmp Pixels15
AxeLine15
        sta $02
        sta $1D
        jmp Pixels15
Pixels15
        lda #$00
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$00
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row15
        ldx #9
Row16
        bit RenderMode
        bmi AxeLine16
        sta $02
        sta $1C
        jmp Pixels16
AxeLine16
        sta $02
        sta $1D
        jmp Pixels16
Pixels16
        lda #$80
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$E0
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$1E
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row16
        ldx #2
Row17
        bit RenderMode
        bmi AxeLine17
        sta $02
        sta $1C
        jmp Pixels17
AxeLine17
        sta $02
        sta $1D
        jmp Pixels17
Pixels17
        lda #$00
        sta $0D ; c11
        lda #$24
        sta $08 ; c16
        lda #$00
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row17
        ldx #4
Row18
        bit RenderMode
        bmi AxeLine18
        sta $02
        sta $1C
        jmp Pixels18
AxeLine18
        sta $02
        sta $1D
        jmp Pixels18
Pixels18
        lda #$80
        sta $0D ; c11
        lda.w $00B0
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda.w $00B1
        sta $0E ; c43
        nop
        lda.w $00B2
        sta $0F ; c52
        iny
        lda (ObjectPtr),y
        dex
        bne Row18
        ldx #10
Row19
        bit RenderMode
        bmi AxeLine19
        sta $02
        sta $1C
        jmp Pixels19
AxeLine19
        sta $02
        sta $1D
        jmp Pixels19
Pixels19
        lda #$80
        sta $0D ; c11
        lda.w $00B3
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda.w $00B4
        sta $0E ; c43
        nop
        lda.w $00B5
        sta $0F ; c52
        iny
        lda (ObjectPtr),y
        dex
        bne Row19
        ldx #4
Row20
        bit RenderMode
        bmi AxeLine20
        sta $02
        sta $1C
        jmp Pixels20
AxeLine20
        sta $02
        sta $1D
        jmp Pixels20
Pixels20
        lda #$80
        sta $0D ; c11
        lda.w $00B6
        sta $0E ; c18
        lda (GirlPtr),y
        sta $1B ; c26
        lda #$00
        sta $0F ; c31
        lda #$00
        sta $0D ; c36
        lda.w $00B7
        sta $0E ; c43
        nop
        lda.w $00B8
        sta $0F ; c52
        iny
        lda (ObjectPtr),y
        dex
        bne Row20
        ldx #1
Row21
        bit RenderMode
        bmi AxeLine21
        sta $02
        sta $1C
        jmp Pixels21
AxeLine21
        sta $02
        sta $1D
        jmp Pixels21
Pixels21
        lda #$00
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$00
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row21
        ldx #9
Row22
        bit RenderMode
        bmi AxeLine22
        sta $02
        sta $1C
        jmp Pixels22
AxeLine22
        sta $02
        sta $1D
        jmp Pixels22
Pixels22
        lda #$80
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$C0
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$1C
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row22
        ldx #1
Row23
        bit RenderMode
        bmi AxeLine23
        sta $02
        sta $1C
        jmp Pixels23
AxeLine23
        sta $02
        sta $1D
        jmp Pixels23
Pixels23
        lda #$00
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$00
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row23
        ldx #9
Row24
        bit RenderMode
        bmi AxeLine24
        sta $02
        sta $1C
        jmp Pixels24
AxeLine24
        sta $02
        sta $1D
        jmp Pixels24
Pixels24
        lda #$80
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$E0
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$1E
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row24
        ldx #1
Row25
        bit RenderMode
        bmi AxeLine25
        sta $02
        sta $1C
        jmp Pixels25
AxeLine25
        sta $02
        sta $1D
        jmp Pixels25
Pixels25
        lda #$00
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$00
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row25
        ldx #9
Row26
        bit RenderMode
        bmi AxeLine26
        sta $02
        sta $1C
        jmp Pixels26
AxeLine26
        sta $02
        sta $1D
        jmp Pixels26
Pixels26
        lda #$80
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$C0
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$1C
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row26
        ldx #1
Row27
        bit RenderMode
        bmi AxeLine27
        sta $02
        sta $1C
        jmp Pixels27
AxeLine27
        sta $02
        sta $1D
        jmp Pixels27
Pixels27
        lda #$00
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$00
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row27
        ldx #9
Row28
        bit RenderMode
        bmi AxeLine28
        sta $02
        sta $1C
        jmp Pixels28
AxeLine28
        sta $02
        sta $1D
        jmp Pixels28
Pixels28
        lda #$80
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$E0
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$1E
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row28
        ldx #1
Row29
        bit RenderMode
        bmi AxeLine29
        sta $02
        sta $1C
        jmp Pixels29
AxeLine29
        sta $02
        sta $1D
        jmp Pixels29
Pixels29
        lda #$00
        sta $0D ; c11
        lda #$22
        sta $08 ; c16
        lda #$00
        sta $0E ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$00
        sta $0F ; c34
        lda #$00
        sta $0D ; c39
        lda #$00
        sta $0E ; c44
        nop
        lda #$00
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row29
        ldx #8
Row30
        bit RenderMode
        bmi AxeLine30
        sta $02
        sta $1C
        jmp Pixels30
AxeLine30
        sta $02
        sta $1D
        jmp Pixels30
Pixels30
        lda #$00
        sta $0D ; c11
        lda #$FF
        sta $0E ; c16
        lda #$22
        sta $08 ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$FF
        sta $0F ; c34
        lda #$F0
        sta $0D ; c39
        lda #$FF
        sta $0E ; c44
        nop
        lda #$0F
        sta $0F ; c51
        iny
        lda (ObjectPtr),y
        dex
        bne Row30
        ldx #1
Row31
        bit RenderMode
        bmi AxeLine31
        sta $02
        sta $1C
        jmp Pixels31
AxeLine31
        sta $02
        sta $1D
        jmp Pixels31
Pixels31
        lda #$00
        sta $0D ; c11
        lda #$FF
        sta $0E ; c16
        lda #$22
        sta $08 ; c21
        lda (GirlPtr),y
        sta $1B ; c29
        lda #$FF
        sta $0F ; c34
        lda #$F0
        sta $0D ; c39
        lda #$FF
        sta $0E ; c44
        nop
        lda #$0F
        sta $0F ; c51
        iny
        dex
        bne Row31
        ldx #1
Row32
        sta $02
Pixels32
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$00
        sta $0F ; c28
        lda #$00
        sta $0D ; c33
        bit $80
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        dex
        bne Row32
        ldx #9
Row33
        sta $02
Pixels33
        lda #$80
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$FF
        sta $0E ; c15
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$3F
        sta $0F ; c28
        lda #$00
        sta $09 ; c33
        lda #$C0
        sta $0D ; c38
        lda #$FF
        sta $0E ; c43
        bit $80
        lda #$1F
        sta $0F ; c51
        lda #$2A
        sta $09 ; c56
        iny
        dex
        bne Row33
        ldx #1
Row34
        sta $02
Pixels34
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$00
        sta $0F ; c28
        lda #$00
        sta $0D ; c33
        bit $80
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        dex
        bne Row34
        ldx #9
Row35
        sta $02
Pixels35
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
        dex
        bne Row35
        ldx #17
Row36
        sta $02
Pixels36
        lda #$00
        sta $0D ; c5
        lda #$22
        sta $08 ; c10
        lda #$00
        sta $0E ; c15
        lda (GirlPtr),y
        sta $1B ; c23
        lda #$00
        sta $0F ; c28
        lda #$00
        sta $0D ; c33
        bit $80
        lda #$00
        sta $0E ; c41
        bit $80
        nop
        lda #$00
        sta $0F ; c51
        iny
        dex
        bne Row36
