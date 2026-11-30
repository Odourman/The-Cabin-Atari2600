        processor 6502
; Bank 0: frame structure, input, movement, positioning and game logic.
        include "ram.inc"
        include "renderlabels.inc"
WalkPoseFrames = 8
MonsterCount = 2
; Door waits in 16-frame units (sandbox values from spec section 7, Normal).
OpenWait = 22
ClosedWait = 67
CloseBonus = 45
        org $F000
Reset
        sei
        cld
        ldx #$FF
        txs
        lda #2
        sta $01
        lda #0
        sta $00
        ldx #ClearTiaEnd-ClearTiaList-1
ClearTia
        ldy ClearTiaList,x
        sta $00,y
        dex
        bpl ClearTia
        lda #$2A
        sta $09
        lda #$1E
        sta $06
        lda #0
        sta XFrac
        sta YFrac
        sta Facing
        sta WalkTick
        lda #76
        sta PlayerX
        lda #90
        sta PlayerY
        jsr InitCombat
        ; M1 static x near 80: green roots start inside both black windows.
        ; The missile is enabled only in the two window-to-vine bands.
        lda #$20
        sta $05                 ; NUSIZ1: width 4 missile; P1 copies unchanged
        sta $02                 ; WSYNC, position M1 under VBLANK
        ldx #8
        nop                    ; place M1 3 color clocks left, centered on VineRoot col 8
        nop
RootM1Delay
        dex
        bne RootM1Delay
        sta $13                 ; RESM1 remains fixed while game objects move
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
        ; GAME RESET is handled during overscan to keep VSYNC frame length.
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
        ; Movement ignores directions blocked by vines (aim still uses the raw joystick).
        txa
        ora GirlBlock
        tax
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
        clc
        adc ObjectOfs
        sta ObjectPtr
        sta $02
SelectPose
        lda Dead
        beq AlivePose
        ; Collapse: Death1 for the first frames, then lying Death2.
        ldx #3
        cmp #12
        bcc PoseReady
        inx
        bne PoseReady
AlivePose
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
        tax
        beq PoseReady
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
        bcc CheckWrap
        ldx #2
        bne PoseReady
CheckWrap
        cpx #0
        beq WrapStepB
        ldx #1
        bne PoseReady
WrapStepB
        ldx #2
PoseReady
        lda PoseLo,x
        sta PosePhase
        eor ObjectPtr
        sta ObjectPtr
        lda #0
        sta GirlPtr
        lda PoseHi,x
        sta GirlPtr+1
        ; Rest of vblank: vine logic in bank 2 under a fixed timer.
        sta $02
        lda #VBlankTimer
        sta $0296
        jmp ToB2Vines
AfterVines
        jsr PrepareDoors
        ; Vine logic clobbers Y; the kernel needs Y = -PlayerY at row 0.
        lda #0
        sec
        sbc PlayerY
        eor PosePhase
        tay
        ; Vine logic has finished using V3; save the active P1 object color.
        lda RenderPhase
        cmp #4
        beq SaveAxeInk
        cmp #2
        bcs SaveTipInk
        lda #$66
        bne SaveP1Ink
SaveTipInk
        lda #$C6
        bne SaveP1Ink
SaveAxeInk
        lda #$0C
SaveP1Ink
        sta V3
        lda #$C6
        sta $07                 ; green root through the top black window
WaitVBlank
        lda $0285
        bpl WaitVBlank
        sta $02
        jmp ToB2Top
VBlankTimer = 31
        if * > $F200
        err
        endif
        org $F200
        include "fastcut.inc"
        if * > $F800
        err
        endif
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
        sta $1B
        sta $1C
        lda $0282
        and #1
        bne OverscanPlay
        ; Reset game state while the overscan timer is still running.
        ; Do not jump to the power-on Reset label: doing so truncates
        ; the current frame (31 scanlines while holding GAME RESET).
        lda #0
        sta XFrac
        sta YFrac
        sta Facing
        sta WalkTick
        lda #76
        sta PlayerX
        lda #90
        sta PlayerY
        jsr InitCombat
        ; InitCombat clears NUSIZ1 ($05); restore 4px M1 roots after F2.
        lda #$20
        sta $05
        jmp Overscan
OverscanPlay
        jsr Combat
Overscan
        lda $0285
        bpl Overscan
        sta $02
        jmp Frame
        include "combat.inc"
ClearTiaList
        byte $04,$05,$07,$08,$0A,$0B,$0C,$0D,$0E,$0F,$15,$16,$17,$18,$19,$1A,$1B,$1C,$1D,$1E,$1F
        byte $20,$21,$22,$23,$24,$25,$26,$27,$28,$29,$2B
ClearTiaEnd
        align 256
        include "tables.inc"
CodeEnd
        if * > $FF80
        err
        endif
        include "stubs.inc"
