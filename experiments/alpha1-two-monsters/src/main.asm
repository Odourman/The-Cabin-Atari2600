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
Dead = $91
Tick = $92
AttackDir = $94
Cooldown = $95
Swing = $96
PreviousFire = $97
ObjectPtr = $98
ObjectX = $9A
ObjectY = $9B
Temp = $9C
Temp2 = $9D
AxeX = $9E
AxeY = $9F
BankTick = $A0
WalkPoseFrames = 8
RenderMode = $A1
MonsterX = $A2
MonsterY = $A4
Alive = $A6
ChaseDir = $A8
DoorTimer = $AA
RenderPhase = $AC
DoorOpen = $AD
Rand = $AF
DoorPF = $B0
MonsterCount = 2
; Door waits in 16-frame units (sandbox values from spec section 7, Normal).
OpenWait = 22
ClosedWait = 67
CloseBonus = 45
        include "renderlabels.inc"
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
        lda #76
        sta PlayerX
        lda #90
        sta PlayerY
        jsr InitCombat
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
        bne ReadJoy
        jmp Reset
ReadJoy
        lda $0280
        ldx Dead
        beq JoyAlive
        lda #$FF
JoyAlive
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
        lda ObjectX
        clc
        adc #3
        sta $02
        sec
OtherCoarse
        sbc #15
        bcs OtherCoarse
        eor #7
        asl
        asl
        asl
        asl
        sta $21
        sta $11
        lda ObjectX
        clc
        adc #3
        sta $02
        sec
MissileCoarse
        sbc #15
        bcs MissileCoarse
        eor #7
        asl
        asl
        asl
        asl
        sta $22
        sta $12
        sta $02
ApplyMotion
        sta $2A
        lda Facing
        sta $0B
        lda #0
        sec
        sbc PlayerY
        tay
        lda PlayerY
        sec
        sbc ObjectY
        sta ObjectPtr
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
        ldx #27
Blank
        sta $02
        dex
        bne Blank
        jmp $FF80
        org $F800
AfterRender
        sta $02
        lda #34
        sta $0296
        lda #2
        sta $01
        lda #0
        sta $0D
        sta $0E
        sta $0F
        sta $1C
        sta $1D
        jsr Combat
Overscan
        lda $0285
        bpl Overscan
        sta $02
FrameComplete
        inc BankTick
        jmp Frame
        include "combat.inc"
        align 256
        include "tables.inc"
CodeEnd
        if * > $FF80
        err
        endif
        org $FF80
        lda $FFF9
        jmp $F000
        org $FF90
        lda $FFF8
        jmp AfterRender
        org $FFA0
        lda $FFF8
        jmp $F000
        org $FFFA
        word Reset,Reset,Reset
