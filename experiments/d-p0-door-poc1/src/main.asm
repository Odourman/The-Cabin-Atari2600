        processor 6502
        org $F000
PadByte = $80
XFrac = $81
PlayerX = $82
YFrac = $83
PlayerY = $84
Facing = $85
Direction = $86
GirlPtr = $87
WalkTick = $89
PrevXFrac = $8A
PrevX = $8B
PrevYFrac = $8C
PrevY = $8D
DoorTick = $8E
DoorState = $8F
WalkPoseFrames = 8
Reset
        sei
        cld
        ldx #$FF
        txs
        lda #2
        sta $01
        lda #0
        sta $00
        sta $04
        sta $05
        sta $07
        sta $08
        sta $0A
        sta $0B
        sta $0C
        sta $0D
        sta $0E
        sta $0F
        sta $1B
        sta $1C
        sta $1D
        sta $1E
        sta $1F
        sta $20
        sta $21
        sta $22
        sta $23
        sta $24
        sta $25
        sta $26
        sta $27
        sta $28
        sta $29
        sta $2B
        sta $80
        lda #$2A
        sta $09
        lda #$1E
        sta $06
        lda #0
        sta XFrac
        sta YFrac
        sta Facing
        sta WalkTick
        sta GirlPtr
        sta DoorTick
        sta DoorState
        lda #224
        sta $90
        lda #0
        sta $91
        lda #30
        sta $92
        lda #224
        sta $93
        lda #0
        sta $94
        lda #30
        sta $95
        lda #224
        sta $96
        lda #0
        sta $97
        lda #30
        sta $98
        lda #76
        sta PlayerX
        lda #90
        sta PlayerY
Frame
        lda #2
        sta $02
SyncOn
        sta $00
        sta $02
        sta $02
        lda #0
        sta $02
SyncOff
        sta $00
        sta $02
InputLine
        lda $0282
        and #1
        beq Center
        lda $0280
        lsr
        lsr
        lsr
        lsr
        tax
        stx Direction
        lda FaceTable,x
        bmi UpdateXLine
        sta Facing
        jmp UpdateXLine
Center
        lda #0
        sta XFrac
        sta YFrac
        sta Facing
        sta WalkTick
        sta GirlPtr
        lda #76
        sta PlayerX
        lda #90
        sta PlayerY
        ldx #15
        stx Direction
UpdateXLine
        sta $02
        lda XFrac
        sta PrevXFrac
        lda PlayerX
        sta PrevX
        lda YFrac
        sta PrevYFrac
        lda PlayerY
        sta PrevY
        sta $02
        clc
        lda XFrac
        adc DXLow,x
        sta XFrac
        lda PlayerX
        adc DXHigh,x
        cmp #28
        bcc XMin
        cmp #124
        bcc XStore
        lda #124
        bne XClamp
XMin
        lda #28
XClamp
        ldy #0
        sty XFrac
XStore
        sta PlayerX
        sta $02
UpdateY
        clc
        lda YFrac
        adc DYLow,x
        sta YFrac
        lda PlayerY
        adc DYHigh,x
        cmp #46
        bcc YMin
        cmp #134
        bcc YStore
        lda #134
        bne YClamp
YMin
        lda #46
YClamp
        ldy #0
        sty YFrac
YStore
        sta PlayerY
        lda PlayerX
        clc
        adc #3
        sta $02
PositionP0
        sec
Coarse
        sbc #15
        bcs Coarse
        eor #7
        asl
        asl
        asl
        asl
        sta $20
        sta $10
        sta $02
ApplyMotion
        sta $2A
        lda Facing
        sta $0B
        lda #0
        sec
        sbc PlayerY
        tay
        sta $02
SelectPose
        ; Compare accepted 8.8 coordinates after both clamps.
        lda PlayerX
        cmp PrevX
        bne Walking
        lda PlayerY
        cmp PrevY
        bne Walking
        lda XFrac
        cmp PrevXFrac
        bne Walking
        lda YFrac
        cmp PrevYFrac
        bne Walking
        lda #0
        sta WalkTick
        lda #>GirlIdle
        bne PoseReady
Walking
        ; Tick advances only on accepted movement. First moving frame is StepA.
        ldx WalkTick
        inx
        cpx #2*WalkPoseFrames
        bcc SaveTick
        ldx #0
SaveTick
        stx WalkTick
        cpx #WalkPoseFrames+1
        lda #>GirlStepA
        bcc CheckWrap
        lda #>GirlStepB
        bne PoseReady
CheckWrap
        cpx #0
        bne PoseReady
        lda #>GirlStepB
PoseReady
        sta GirlPtr+1
        ldx #29
Blank
        sta $02
        dex
        bne Blank
        include "raster.inc"
        sta $02
        lda #2
        sta $01
        lda #0
        sta $0D
        sta $0E
        sta $0F
        ldx #25
Overscan
        sta $02
        dex
        bne Overscan
FrameComplete
        sta $02
        inc DoorTick
        lda DoorTick
        and #63
        bne DoorKeep
        inc DoorState
        lda DoorState
        and #3
        sta DoorState
DoorKeep
        ldx DoorState
        sta $02
        lda DoorTable0,x
        sta $90
        lda DoorTable1,x
        sta $91
        lda DoorTable2,x
        sta $92
        sta $02
        lda DoorTable3,x
        sta $93
        lda DoorTable4,x
        sta $94
        lda DoorTable5,x
        sta $95
        sta $02
        lda DoorTable6,x
        sta $96
        lda DoorTable7,x
        sta $97
        lda DoorTable8,x
        sta $98
        jmp Frame
        include "data.inc"
CodeEnd
        if * > $FFFA
        err
        endif
        org $FFFA
        word Reset,Reset,Reset
