        ldx #1
Row0
        sta $02
        lda #$00
        sta $0D ; c5
        lda #$00
        sta $01 ; c10
        lda #$22
        sta $08 ; c15
        lda #$00
        sta $0E ; c20
        lda #$00
        sta $0F ; c25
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
        bne Row0
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin0,x
        sta $0F ; c24
        lda #$00
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec0,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin0,x
        sta $0F ; c24
        lda #$00
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec0,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin0,x
        sta $0F ; c24
        lda #$00
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec0,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin1,x
        sta $0F ; c24
        lda #$20
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec1,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin1,x
        sta $0F ; c24
        lda #$20
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec1,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin1,x
        sta $0F ; c24
        lda #$20
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec1,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin2,x
        sta $0F ; c24
        lda #$00
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec2,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin2,x
        sta $0F ; c24
        lda #$00
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec2,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin2,x
        sta $0F ; c24
        lda #$00
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec2,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin3,x
        sta $0F ; c24
        lda #$20
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec3,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin3,x
        sta $0F ; c24
        lda #$20
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec3,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin3,x
        sta $0F ; c24
        lda #$20
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec3,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin4,x
        sta $0F ; c24
        lda #$00
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec4,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin4,x
        sta $0F ; c24
        lda #$00
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec4,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda HudColor
        sta $08
        ldx MinBin
        lda HudMin4,x
        sta $0F ; c24
        lda #$00
        nop
        sta $0D ; c31
        ldx SecBin
        lda HudSec4,x
        nop
        nop
        sta $0E ; c45
        lda #0
        nop
        nop
        sta $0F ; c54
        iny
        ldx #9
Row16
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
        bne Row16
        ldx #1
Row17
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
        lda #$02
        sta $1E ; c56
        iny
        dex
        bne Row17
        ldx #9
Row18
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
        bne Row18
        ldx #1
Row19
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
        bne Row19
        ldx #1
Row20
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
        bne Row20
        jmp (KernelVec)
