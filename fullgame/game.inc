        org $F000
Game
        jsr UpdateSound
        lda InitFlag
        beq StartGame
        lda $0282
        and #1
        bne GameReady
StartGame
        jsr InitGame
        jmp WaitOver
GameReady
        lda Dead
        beq GameLive
        cmp #255
        beq DeadHold
        inc Dead
        lda Dead
        cmp #72
        bne DeadHold
        jsr SaveBest
DeadHold
        inc FrameCnt
        jmp WaitOver
GameLive
        lda $0282
        eor RunMode
        and #$40
        beq ModeStable
        lda $0282
        and #$40
        ora #$80
        sta RunMode
ModeStable
        inc Tick
        jsr ClockTick
        lda Cool
        beq GameCool
        dec Cool
GameCool
        lda Swing
        beq GameSwing
        dec Swing
GameSwing
        jsr MoveGirl
        ; One monster movement service each frame; both contact tests every frame.
        lda Tick
        and #1
        sta Actor
        jsr MonsterStep
        jsr DoorTouch
        jsr Contact
        lda Dead
        bne GameEnd
        jsr FireSampled
GameEnd
        jmp WaitOver
InitGame
        lda Rand
        pha
        lda #0
        ldx #BestNormalMin-$80-1
InitLoop
        sta $80,x
        dex
        bpl InitLoop
        lda #1
        sta InitFlag
        lda $0282
        and #$40
        sta RunMode
        pla
        eor $0284
        eor #$A7
        bne Seed
        lda #$A7
Seed
        sta Rand
        jsr NextRand
        lda #48
        sta GirlX
        lda #44
        sta GirlY
        lda #1
        sta Aim
        lda #0
        sta $19
        sta $1A
        jsr NextRand
        and #7
        asl
        asl
        asl
        asl
        sta Base
        sta Limit
        jsr NextRand
        and #7
        ora #8
        asl
        asl
        asl
        asl
        sta Base+1
        ora #12
        sta Limit+1
        lda #20
        sta Timer
        lda #24
        sta Timer+1
        lda Rand
        and #1
        tax
        txa
        clc
        adc #2
        sta DoorTimer,x
        txa
        eor #1
        tax
        jsr NextRand
        and #7
        clc
        adc #11
        sta DoorTimer,x
        rts
; 8.8 fixed point: full axial step 1px/frame, diagonal 181/256 per axis.
MoveGirl
        lda #0
        sta Walk
        lda $0280
        lsr
        lsr
        lsr
        lsr
        tax
        stx JoyIndex
        lda AimTable,x
        bmi NoNewAim
        sta Aim
NoNewAim
        lda FaceTable,x
        bmi NoNewFace
        sta Facing
NoNewFace
        ; Sample FIRE once; lock and attack use the same latched input.
        lda $0C
        sta Input
        lda Swing
        bne GirlAttackLock
        lda Input
        bmi GirlMayMove
        ; Latched FIRE down: never move during the autorepeat gap.
        bpl GirlAttackLock
        ds 6,$EA ; preserve all following addresses, unreachable padding
GirlAttackLock
        rts
GirlMayMove
        lda DXHigh,x
        ora DXLow,x
        ora DYHigh,x
        ora DYLow,x
        bne GirlMoving
        rts
GirlMoving
        lda GirlX
        sta RectX
        lda GirlY
        sta RectY
        lda #7
        sta RectW
        lda #11
        sta RectH
        lda DXHigh,x
        bmi ProbeLeft
        ora DXLow,x
        beq ProbeY
        inc RectW
        jmp ProbeY
ProbeLeft
        lda RectX
        beq ProbeY
        dec RectX
        inc RectW
ProbeY
        lda DYHigh,x
        bmi ProbeUp
        ora DYLow,x
        beq GirlProbe
        inc RectH
        jmp GirlProbe
ProbeUp
        lda RectY
        beq GirlProbe
        dec RectY
        inc RectH
GirlProbe
        jsr ToRect
        ldx JoyIndex
        bcc GirlVelocity
        txa
        ora #16
        tax
GirlVelocity
        lda XFrac
        clc
        adc DXLow,x
        sta XFrac
        lda GirlX
        adc DXHigh,x
        cmp #97
        bcs GirlYVelocity
        sta GirlX
GirlYVelocity
        lda YFrac
        clc
        adc DYLow,x
        sta YFrac
        lda GirlY
        adc DYHigh,x
        cmp #89
        bcs GirlWalk
        sta GirlY
GirlWalk
        lda #1
        sta Walk
MoveDone
        rts

; Door timers use 32-frame ticks: alternate monster services at tick parity.
MonsterStep
        ldx Actor
        lda HP,x
        bne MonsterAlive
        lda Tick
        and #31
        cmp Actor
        beq Long201
        jmp MonsterDone
Long201
        dec DoorTimer,x
        beq Long203
        jmp MonsterDone
Long203
        jmp EnterMonster
MonsterAlive
        lda Stun,x
        beq Chase
        dec Stun,x
        lda Stun,x
        cmp #7
        bcs Long211
        jmp MonsterDone
Long211
        ldy Knock,x
        cpy #4
        bcc KnockAdvance
        lda Stun,x
        cmp #7
        bne KnockAdvance
        rts
KnockAdvance
        jmp MonsterAdvance
Chase
        lda Tick
        and #15
        cmp Actor
        bne ChaseSpeed
        lda MonsterX,x
        clc
        adc #MON_CENTER_X
        sta NewX
        lda MonsterY,x
        clc
        adc #MON_CENTER_Y
        sta NewY
        lda GirlX
        sec
        sbc NewX
        bcs ChaseAbsX
        eor #255
        clc
        adc #1
ChaseAbsX
        sta Tmp
        lda GirlY
        sec
        sbc NewY
        bcs ChaseAbsY
        eor #255
        clc
        adc #1
ChaseAbsY
        cmp Tmp
        bcs ChaseV
        lda GirlX
        cmp NewX
        lda #0
        bcs ChaseSet
        lda #1
        bne ChaseSet
ChaseV
        lda GirlY
        cmp NewY
        lda #2
        bcs ChaseSet
        lda #3
ChaseSet
        sta ChaseDir,x
ChaseSpeed
        lda SpeedAcc,x
        clc
        adc Speed,x
        sta SpeedAcc,x
        bcc MonsterDone
        ldy ChaseDir,x
MonsterAdvance
        lda MonsterX,x
        clc
        adc DX,y
        cmp #MON_MAX_X+1
        bcs MonsterBlocked
        sta NewX
        clc
        adc #MON_LEFT
        sta RectX
        lda MonsterY,x
        clc
        adc DY,y
        cmp #MON_MAX_Y+1
        bcs MonsterBlocked
        sta NewY
        sta RectY
        lda Stun,x
        bne MonsterAccept
        lda #MON_RIGHT-MON_LEFT
        sta RectW
        lda #MON_HEIGHT-1
        sta RectH
        jsr ToRect
        ldx Actor
        bcc MonsterAccept
        inc MonsterDrag,x
        lda MonsterDrag,x
        and #3
        beq MonsterDone
MonsterAccept
        lda NewX
        sta MonsterX,x
        lda NewY
        sta MonsterY,x
MonsterDone
        rts
MonsterBlocked
        ldx Actor
        lda Stun,x
        bne MonsterDone
        lda ChaseDir,x
        cmp #2
        bcs BlockH
        lda MonsterY,x
        clc
        adc #MON_CENTER_Y
        sta Tmp
        lda GirlY
        cmp Tmp
        lda #2
        bcs BlockSet
        lda #3
        bne BlockSet
BlockH
        lda MonsterX,x
        clc
        adc #MON_CENTER_X
        sta Tmp
        lda GirlX
        cmp Tmp
        lda #0
        bcs BlockSet
        lda #1
BlockSet
        sta ChaseDir,x
        rts
EnterMonster
        jsr NextRand
        and #63
        tay
        lda HpTable,y
        sta HP,x
        lda MinBin
        cmp #12
        bcc EnterBias
        lda #12
EnterBias
        asl
        asl
        asl
        sta Tmp
        jsr NextRand
        cmp Tmp
        bcs HpReady
        lda HP,x
        cmp #5
        bcs HpReady
        inc HP,x
HpReady
        lda HP,x
        sta MonX,x
        jsr NextRand
        and #63
        clc
        adc #90
        adc Tmp
        sta Speed,x
        lda #0
        sta Stun,x
        sta SpeedAcc,x
        lda #1
        sta DoorOpen,x
        lda MonsterDoorX,x
        sta MonsterX,x
        lda #MON_SPAWN_Y
        cpx #0
        beq SpawnYReady
        clc
        adc #1
SpawnYReady
        sta MonsterY,x
        txa
        sta ChaseDir,x
        lda #3
        jsr PlaySfx
        rts
Contact
        ldx #1
ContactLoop
        lda HP,x
        beq ContactNext
        ; Signed modular interval: overlap girl 8x12 and the shared opaque envelope.
        lda MonsterX,x
        sec
        sbc GirlX
        clc
        adc #MON_RIGHT
        cmp #MON_RIGHT+8-MON_LEFT
        bcs ContactNext
        lda MonsterY,x
        sec
        sbc GirlY
        clc
        adc #MON_HEIGHT-1
        cmp #MON_HEIGHT+11
        bcs ContactNext
        lda #1
        sta Dead
        lda #0
        sta Swing
        lda #5
        jsr PlaySfx
        rts
ContactNext
        dex
        bpl ContactLoop
        rts
DoorTouch
        ldx #1
DoorTouchLoop
        lda DoorOpen,x
        beq DoorNext
        lda GirlY
        cmp #32
        bcc DoorNext
        cmp #57
        bcs DoorNext
        lda GirlX
        sec
        sbc DoorX,x
        bcs DoorAbs
        eor #255
        clc
        adc #1
DoorAbs
        cmp #3
        bcs DoorNext
        lda #0
        sta DoorOpen,x
        lda #4
        jsr PlaySfx
        lda HP,x
        bne DoorNext
        lda DoorTimer,x
        clc
        adc #10
        bcc BonusOK
        lda #255
BonusOK
        sta DoorTimer,x
DoorNext
        dex
        bpl DoorTouchLoop
        rts
Fire
        lda $0C
        sta Input
FireSampled
        lda Input
        bpl Long422
        jmp FireReleased
Long422
        lda PrevFire
        beq Attack
        lda Cool
        beq Long428
        jmp FireDone
Long428
Attack
        lda #1
        sta PrevFire
        lda #14
        sta Cool
        lda #6
        sta Swing
        lda Aim
        sta SwingAim
        jsr AxeRect
        lda RectX
        cmp #255
        bne AxeHasArea
        jmp AttackNoMonster
AxeHasArea
        ldx #1
AttackMonster
        lda HP,x
        beq AttackNext
        lda RectX
        clc
        adc RectW
        sec
        sbc MonsterX,x
        bcc AttackNext
        cmp #MON_LEFT
        bcc AttackNext
        lda MonsterX,x
        clc
        adc #MON_RIGHT+1
        cmp RectX
        bcc AttackNext
        beq AttackNext
        lda RectY
        clc
        adc RectH
        cmp MonsterY,x
        bcc AttackNext
        lda MonsterY,x
        clc
        adc #MON_HEIGHT
        cmp RectY
        bcc AttackNext
        beq AttackNext
        inc MonsterHits
        dec HP,x
        beq AttackKill
        lda #10
        sta Stun,x
        lda Aim
        sta Knock,x
        lda #0
        jsr PlaySfx
        rts
AttackKill
        jsr SetDoorWait
        lda #0
        jsr PlaySfx
        rts
AttackNext
        dex
        bpl AttackMonster
AttackNoMonster
AttackVine
        lda RectX
        cmp #255
        beq FireDone
        jsr ToRect
        bcc FireDone
        lda #1
        sta SkipGrow
        lda #0
        jsr PlaySfx
        rts

FireReleased
        lda #0
        sta PrevFire
FireDone
        rts
; 8x8 outside the body. Clip at floor edges, never wrap into far side.
AxeRect
        ldx Aim
AxeRectX
        lda #7
        sta RectW
        sta RectH
        lda GirlX
        clc
        adc AxeDX,x
        cmp #248
        bcc AxeXPositive
        ; Negative x from leftward swing: reduce width instead of shifting hitbox.
        clc
        adc #8
        beq AxeEmpty
        sec
        sbc #1
        sta RectW
        lda #0
        beq AxeXOK
AxeXPositive
        cmp #104
        bcs AxeEmpty
        cmp #97
        bcc AxeXOK
        pha
        eor #255
        clc
        adc #104
        sta RectW
        pla
AxeXOK
        sta RectX
        lda GirlY
        clc
        adc AxeDY,x
        cmp #248
        bcc AxeYPositive
        clc
        adc #8
        beq AxeEmpty
        sec
        sbc #1
        sta RectH
        lda #0
        beq AxeYOK
AxeYPositive
        cmp #100
        bcs AxeEmpty
        cmp #93
        bcc AxeYOK
        pha
        eor #255
        clc
        adc #100
        sta RectH
        pla
AxeYOK
        sta RectY
        rts
AxeEmpty
        lda #255
        sta RectX
        sta RectY
        rts
SetDoorWait
        jsr NextRand
        bit $0282
        bvs ExpertWait
        lda DoorOpen,x
        beq LongWait
        lda Rand
        and #7
        clc
        adc #6
        sta DoorTimer,x
        rts
LongWait
        lda Rand
        and #15
        clc
        adc #14
        sta DoorTimer,x
        rts
ExpertWait
        lda DoorOpen,x
        beq ExpertLong
        lda Rand
        and #7
        clc
        adc #4
        sta DoorTimer,x
        rts
ExpertLong
        lda Rand
        and #15
        clc
        adc #12
        sta DoorTimer,x
        rts
; Reused TIA effects from G4.
PlaySfx
        ; A = effect. Preserves X.
        tay
        lda SfxChan,y
        bne SfxChannel1
        lda SfxCtrl,y
        sta $15
        lda SfxFreq,y
        sta $17
        lda SfxLen,y
        sta SndA
        rts
SfxChannel1
        lda SfxCtrl,y
        sta $16
        lda SfxFreq,y
        sta $18
        lda SfxLen,y
        sta SndB
        rts
UpdateSound
        ldy #0
        lda SndA
        beq SetVolume0
        dec SndA
        ldy #6
SetVolume0
        sty $19
        ldy #0
        lda SndB
        beq SetVolume1
        dec SndB
        ldy #6
        lda Dead
        beq SetVolume1
        ; Death sound falls in pitch.
        lsr
        clc
        adc #4
        sta $18
SetVolume1
        sty $1A
        rts
NextRand
        lda Rand
        lsr
        bcc RandStore
        eor #$B4
RandStore
        sta Rand
        rts
ClockTick
        ; Survival time MM:SS, frozen at 99:59.
        inc FrameCnt
        lda FrameCnt
        cmp #60
        bcc ClockDone
        lda #0
        sta FrameCnt
        lda SecBin
        cmp #59
        bcc NextSecond
        lda MinBin
        cmp #99
        bcs ClockDone
        inc MinBin
        lda #0
        sta SecBin
        rts
NextSecond
        inc SecBin
ClockDone
        rts
SelectRender
        lda Dead
        cmp #72
        bcc SelectCabin
        jmp ResultScreen
SelectCabin
        lda #0
        sta GirlPose
        sta HudInk
        lda Dead
        beq LivePose
        lda #3
        sta GirlPose
        lda Dead
        cmp #12
        bcc ObjectSelect
        inc GirlPose
        cmp #24
        bcc ObjectSelect
        lda FrameCnt
        and #16
        beq ObjectSelect
        lda #$2A
        sta HudInk
        jmp ObjectSelect
LivePose
        lda Walk
        beq ObjectSelect
        lda Tick
        and #8
        lsr
        lsr
        lsr
        clc
        adc #1
        sta GirlPose
ObjectSelect
        lda $0282
        and #64
        sta ObjectFlip
        lda #$66
        sta ObjectTint
        lda #255
        sta ObjectMask
        inc MonDir
        lda Swing
        beq MonstersOnly
        lda MonDir
        and #1
        bne AxeScheduled
        lda MonDir
        lsr
        bpl MonsterPick
MonstersOnly
        lda MonDir
MonsterPick
        and #1
        tax
        lda HP,x
        bne ShowMonster
        txa
        eor #1
        tax
        lda HP,x
        bne ShowMonster
AxeScheduled
        lda Swing
        bne ShowAxe
        lda #255
        sta ObjectType
        lda #0
        sta ObjectY
        sta ObjectX
        jmp ToLogic
ShowMonster
        lda MonsterX,x
        sta ObjectX
        lda MonsterY,x
        sta ObjectY
        lda ChaseDir,x
        cmp #1
        bne MonsterFacingOK
        lda ObjectFlip
        ora #8
        sta ObjectFlip
MonsterFacingOK
        ldy MonX,x
        lda MonsterTints,y
        sta ObjectTint
        lda Tick
        and #31
        tay
        lda MonsterGait,y
        nop
        nop
        bne SetObject
MonsterTints
        byte $00,$00,$00,$00,$00,$00

SetObject
        sta ObjectType
        jmp ToLogic
ShowAxe
        ldx SwingAim
        jsr AxeRectX
        lda RectX
        cmp #255
        bne ShowAxeValid
        sta ObjectType
        lda #0
        sta ObjectY
        sta ObjectX
        jmp ToLogic
ShowAxeValid
        ldx SwingAim
        lda GirlX
        clc
        adc AxeDX,x
        sta ObjectX
        lda AxeFlip,x
        ora ObjectFlip
        sta ObjectFlip
        lda GirlY
        clc
        adc AxeDY,x
        cpx #4
        bcc AxeStoreY
        pha
        txa
        and #1
        bne AxeUpPose
        pla
        ora #1
        bne AxeStoreY
AxeUpPose
        pla
        and #$FE
AxeStoreY
        sta ObjectY
        ; Clip physical pixels at the floor edge before REFP1 reflection.
        lda ObjectX
        bmi MaskLeftEdge
        lda ObjectFlip
        and #8
        bne MaskLow
        beq MaskHigh
MaskLeftEdge
        lda ObjectFlip
        and #8
        bne MaskHigh
MaskLow
        ldx RectW
        lda AxeMaskLow,x
        jmp MaskReady
MaskHigh
        ldx RectW
        lda AxeMask,x
MaskReady
        sta ObjectMask
        ldx SwingAim
        lda AxeType,x
        jmp SetObject

WaitOver
        lda $0285
        bpl WaitOver
        jmp ToFrame
DoorX
        byte 0,96
MonsterDoorX
        byte 0,MON_MAX_X
DX
        byte 1,255,0,0,1,1,255,255
DY
        byte 0,0,1,255,1,255,1,255
AxeDX
        byte 8,248,0,0,6,6,250,250
AxeDY
        byte 2,2,12,248,10,250,10,250
AxeFlip
        byte 0,8,0,0,0,0,8,8
AxeType
        byte 8,8,9,10,7,7,7,7
HpTable
        byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
        byte 2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2
        byte 3,3,3,3,3,3,3,3,3,3,3,3
        byte 4,4,5
SfxChan
        byte 0,0,0,1,1,1,0,1
SfxCtrl
        byte 8,4,12,3,2,12,8,4
SfxFreq
        byte 2,12,18,28,6,4,10,20
SfxLen
        byte 4,6,12,18,4,48,6,10
DXLow
        byte 0,0,0,0,0,181,181,0,0,75,75,0,0,0,0,0,0,0,0,0,102,72,72,102,154,184,184,154,0,0,0,0
DXHigh
        byte 0,0,0,0,1,0,0,1,255,255,255,255,0,0,0,0,0,0,0,0,0,0,0,0,255,255,255,255,0,0,0,0
DYLow
        byte 0,0,0,0,0,181,75,0,0,181,75,0,0,0,0,0,0,102,154,0,0,72,184,0,0,72,184,0,0,102,154,0
DYHigh
        byte 0,1,255,0,0,0,255,0,0,0,255,0,0,1,255,0,0,0,255,0,0,0,255,0,0,0,255,0,0,0,255,0
FaceTable
        byte 255,255,255,255,0,0,0,0,8,8,8,8,255,255,255,255
AimTable
        byte 255,2,3,255,0,4,5,0,1,6,7,1,255,2,3,255
AxeMask
        byte 128,192,224,240,248,252,254,255
AxeMaskLow
        byte 1,3,7,15,31,63,127,255
GameBankEnd

        include "result.inc"

; Four phases, eight game ticks each. Three unique P1 images.
MonsterGait
        byte 5,5,5,5,5,5,5,5,6,6,6,6,6,6,6,6
        byte 12,12,12,12,12,12,12,12,6,6,6,6,6,6,6,6
