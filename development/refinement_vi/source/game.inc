        org $F000
Game
        lda #0
        sta GRFlags
        sta Swing
        jsr UpdateSound
        lda InitFlag
        bne MHasState
        jmp TitleCold
MHasState
        lda $0282
        and #1
        beq StartGame
        bit InitFlag
        bmi MenuTick
        lda Dead
        beq GameLive
        cmp #255
        beq DeadHold
        inc Dead
        lda Dead
        cmp #72
        bne DeadHold
        jsr SaveBest
        jmp MenuLatch
DeadHold
        lda Dead
        cmp #72
        bcc GRDeadWait
MenuTick
        jsr ReadMenu
        sta Tmp
        lda PrevFire
        eor #255
        and Tmp
        ldx Tmp
        stx PrevFire
        tax
        and #2
        beq MenuFire
        lda RunMode
        eor #$40
        sta RunMode
        lda #$80
        sta InitFlag
        lda #255
        sta Dead
MenuFire
        txa
        bmi StartGame
GRDeadWait
        inc FrameCnt
        jmp WaitOver
StartGame
        jsr InitGame
        jmp WaitOver
GameLive
        inc Tick
        jsr ClockTick
        jmp H5Gate
; Actual spawn only; clear the corresponding monster's hit right.
SpawnRearm
        lda HitMask
        and SpawnMask,x
        sta HitMask
        jmp EnterMonster
SpawnMask
        byte $FE,$FD,$FB
        ds $F07E-*,$EA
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
        ; A held button across SELECT/RESET is not a new live press.
        lda $0C
        bmi InitFireReleased
        inc PrevFire
        bne InitFireReleased
PlantMask
        byte $40,$80
InitFireReleased
        lda.w RunMode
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
        lda #26
        sta Timer
        lda #32
        sta Timer+1
        lda Rand
        and #1
        tax
        ldy #0
        bit RunMode
        bvc InitClassic
        iny
InitClassic
        clc
        adc PFirst,y
        sta DoorTimer,x
        txa
        eor #1
        tax
        jsr NextRand
        and PMask,y
        clc
        adc PSecond,y
        sta DoorTimer,x
        lda PThirdInitial,y ; counts only with two live monsters and both doors open
        sta DoorTimer+2
        rts
; 8.8 fixed point: full axial step 1px/frame, diagonal 181/256 per axis.
MoveGirl
        lda #0
        sta QY ; ordinary single rectangle queries are unmasked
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
        txa
        and #12
        beq NoNewFace
        cmp #12
        beq NoNewFace
        and #8
        sta Facing
NoNewFace
        ; Aim updates immediately. Only physically held FIRE locks walking.
        lda $0C
        sta Input
        bpl GirlInputLocked
        bit Input ; sampled FIRE is released; leave the swing counter alone
        bmi GirlMayMove
GirlInputLocked
        rts

GirlMayMove
        lda AimTable,x
        bpl GirlMoving
        rts
GirlMoving
        ; P0 base x31 vs floor x28. Idle body covers P0 columns 1..6.
        ; Test current 6x12 core. A free step is at most 2 pixels
        ; against a minimum 4x8 vine cell. Monster sweep remains separate.
        lda GirlX
        sta OldLen
        clc
        adc #4
        sta RectX
        lda GirlY
        sta OldLen+1
        sta RectY
        lda #5
        sta RectW
        lda #11
        sta RectH
        jmp GirlProbe
; Only the third already-live actor may cross the blanking boundary.
; No FIRE and never a spawn. If needed, service the door in this same
; overscan before deferring the already-live third mover. Its chase does
; not consult doors, and the original OS sound write stays in this phase.
ThirdBudget
        lda HP+2
        beq ThirdBudgetNow
        bit Input
        bpl ThirdBudgetNow
        ldy $0284
        cpy #15
        bcs ThirdBudgetNow
        lda GirlY
        cmp #32
        bcc ThirdBudgetDefer
        cmp #57
        bcs ThirdBudgetDefer
        ldx #0
        lda GirlX
        cmp #3
        bcc ThirdBudgetDoor
        cmp #94
        bcc ThirdBudgetDefer
        inx
ThirdBudgetDoor
        lda DoorOpen,x
        beq ThirdBudgetDefer
        jsr CLDoorFast
ThirdBudgetDefer
        lda GRFlags
        ora #$A0
        sta GRFlags
        jmp WaitOver
ThirdBudgetNow
        jsr ThirdStep
        jmp LiveInteractions
        ds $F19C-*,$EA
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
        bcc GRXStore
        lda DXHigh,x
        bmi GRXZero
        lda #96
        bne GRXStore
GRXZero
        lda #0
GRXStore
        sta GirlX
GirlYVelocity
        lda YFrac
        clc
        adc DYLow,x
        sta YFrac
        lda GirlY
        adc DYHigh,x
        cmp #89
        bcc GRYStore
        lda DYHigh,x
        bmi GRYZero
        lda #88
        bne GRYStore
GRYZero
        lda #0
GRYStore
        sta GirlY
GirlWalk
        lda GirlX
        cmp OldLen
        bne GRMoving
        lda GirlY
        cmp OldLen+1
        beq MoveDone
GRMoving
        inc Walk
        ldx #0
        lda GirlX
        sec
        sbc OldLen
        bne GRDelta
        inx
        lda GirlY
        sec
        sbc OldLen+1
GRDelta
        cmp #2
        beq GRDoSweep
        cmp #254
        bne MoveDone
GRDoSweep
        jmp GRSweep
MoveDone
        rts

; Door timers use 32-frame ticks: alternate monster services at tick parity.
MonsterStep
        ldx Actor
        lda HP,x
        bne MonsterAlive
MonsterEmpty
        lda Stun,x
        beq GRNoCorpseTick
        dec Stun,x
GRNoCorpseTick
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
        jmp AntiSyncEnter
MonsterAlive
        lda Stun,x
        beq Chase
        lda Tick
        eor Actor
        lsr
        bcc GRStunService
        rts
GRStunService
        dec Stun,x
        rts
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
        ldy #1
        cmp #34
        bcc GRHp
        iny
        cmp #54
        bcc GRHp
        iny
        cmp #62
        bcc GRHp
        iny
        cmp #63
        bcc GRHp
        iny
GRHp
        jmp C1EnterBias ; H5B-C1: cycle-balanced effective HP clamp, same speed and RNG.
PressureTable
        byte $fc,$fa,$79,$78,$77,$76,$75
        byte $36,$35,$34,$33,$23,$22,$12
        byte $34,$33,$23,$22,$12,$11,$01
        byte $7a,$79,$78,$37,$36,$35,$34
        byte $35,$34,$33,$23,$22,$12,$11
        byte $33,$23,$22,$12,$11,$01,$01
PRowOffset
        byte 0,7,14,21,28,35
        ds $F361-*,$EA
C1SpeedMode
        ; Both live modes use the prior Expert speed path, including cycles.
        bit.w PlantMask
        bvc GRSpeedReady
        ; Carry already clear: 148 + (0..56) + (0..31) <= 235.
        adc #16
GRSpeedReady
        sta Speed,x
        lda #0
        sta Stun,x
        sta SpeedAcc,x
        cpx #2
        beq PickThirdDoor
        lda #1
        sta DoorOpen,x
        txa
        bpl SpawnAtDoor
PickThirdDoor
        lda Rand
        and #1
        sta DoorTimer,x
SpawnAtDoor
        tay
        lda MonsterDoorX,y
        sta MonsterX,x
        tya
        sta ChaseDir,x
        clc
        adc #MON_SPAWN_Y
        sta MonsterY,x
        lda #3
        jmp PlaySfx
Contact
        jsr ToCollision
        bcs GRLethal
        lda GRFlags
        and #$1F
        beq CLContactDone
GRLethal
        lda #1
        sta Dead
        lda #0
        sta Swing
        lda #5
        jsr PlaySfx
        rts
CLContactDone
        rts

DoorTouch
        ; CLDoorFast proves this is the only door that can close.
        ; C is clear after CMP #3 on the left, set after CMP #94 on the right.
        ldx #0
        bcc DoorTouchSide
        inx
DoorTouchSide
        lda DoorOpen,x
        beq FireWaitDone
        lda GirlY
        cmp #32
        bcc FireWaitDone
        cmp #57
        bcs FireWaitDone
        lda #0
        sta DoorOpen,x
        lda #4
        jsr PlaySfx
        lda HP,x
        bne FireWaitDone
        lda DoorTimer,x
        jsr PBonus
PBonusReturn
        bcc BonusOK
        lda #255
BonusOK
        sta DoorTimer,x
FireWaitDone
        rts
SelectBudgetDispatch
        bit Input
        bmi SelectBudgetNoFire
        jmp AutoDispatch
SelectBudgetNoFire
        jsr ThirdStep
        jmp AutoRelease
        ds $F3EF-*,$EA
AttackNoMonster
        lda #$C0
        bne QueueSet
QueueContact
        lda #$80
QueueSet
        ora GRFlags
        sta GRFlags
        rts
        ds $F3FC-*,$EA
Long428
Attack
        lda #0
        sta HitMask
        lda #25
        sta PrevFire
        lda #1
        sta Swing
        lda Aim
        sta SwingAim
HeldContact
        jsr CLAttackRect
        lda RectX
        bmi AttackNoMonster
AxeHasArea
        jsr CLAxePrepared
        bcc AttackNoMonster
        dec HP,x
        beq AttackKill
        lda #6
        sta Stun,x
        jsr KnockPush
        lda #0
        jsr PlaySfx
        jmp QueueContact
AttackKill
        lda #18
        sta Stun,x
        jsr SetDoorWait
        lda #8
        jsr PlaySfx
        jmp PAfterSound
AttackVine
        lda RectX
        bmi FireDone
        lda HitMask
        sta QY
        jsr ToRect
        bcc FireDone
        lda HitMask
        ora PlantMask,x
        inc SkipGrow
        sta HitMask
        ds $F452-*,$EA
FireDone
        rts
; 8x8 outside the body. Clip at floor edges, never wrap into far side.
AxeRect = CLAttackRect
AxeRectX = CLAttackRectX

SetDoorWait
        jsr NextRand
        ldy #0
        bit RunMode
        bvc PhaseMode
        ldy #3
PhaseMode
        sty Tmp
        txa
        cmp #2
        bcc PhaseDoor
        lda DoorTimer+2
PhaseDoor
        tay
        lda DoorOpen,y
        beq PhaseHeld
        lda DoorOpen
        and DoorOpen+1
        clc
        adc #1
        adc Tmp
        sta Tmp
PhaseHeld
        rts
        ds $F47C-*,$EA
; Reused TIA effects from G4.
PlaySfx
        ; A = effect. Preserves X.
        tay
        lda SfxVol,y
        bmi SfxChannel1
        lda SndA
        cmp SfxLen,y
        bcs SoundAReject
        lda SfxCtrl,y
        sta $15
        lda SfxFreq,y
        sta $17
        lda SfxLen,y
        sta SndA
        lda SfxVol,y
        sta $19
SoundAReject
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
        lda SndA
        and #15
        beq SoundAExpired
        dec SndA
        lda SndA
        lsr
        lsr
        lsr
        lsr
        and #7
        bne SetVolume0
SoundAExpired
        sta SndA
SetVolume0
        sta $19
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
LiveInteractions
        jsr CLDoorFast
        lda GRFlags
        bne GRContactFirst
        ldx Input
        bmi GRContactFirst
        ldy $0284
        cpy #18
        bcs GRFire
        lda #$20
        sta GRFlags
        jmp WaitOver

        ds $F520-*,$EA
GRContactFirst
        jsr QueueContact
        lda Input
        bpl GRFinishLive
GRFire
        jsr FireSampled
GRFinishLive
        jmp WaitOver
SelectRender
        lda GRFlags
        and #$20
        beq SelectCheck
        jsr SelectBudgetDispatch
SelectCheck
        bit GRFlags
        bpl SelectReady
        jsr Contact
        bit GRFlags
        bvc SelectReady
        lda Dead
        bne SelectReady
        jsr AttackVine
SelectReady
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
        lda.w RunMode
        and #64
        sta ObjectFlip
        lda #$66
        sta ObjectTint
        lda #255
        sta ObjectMask
        jmp GfxSelect
ThirdTick
        lda Tick
        and #31
        cmp #2
        bne ThirdDone
        lda DoorOpen
        and DoorOpen+1
        beq ThirdDone
        lda HP
        beq ThirdDone
        lda HP+1
        beq ThirdDone
        ldx #2
        dec DoorTimer+2
        beq ThirdArrive
        bpl ThirdDone
        lda #2
        sta DoorTimer+2

ThirdDone
        rts
ThirdArrive
        jmp SpawnRearm

AxeScheduled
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
        lda #0
        sta ObjectTint
        lda Tick
        and #24
        lsr
        lsr
        lsr
        tay
        lda MonsterGait,y

SetObject
        sta ObjectType
        jmp ToLogic
ShowAxe
        ldx SwingAim
        jsr AxeRectX
        lda RectX
        cmp #255
        bne ShowAxeValid
EmptyTop
        jmp GfxAxeEmpty
ShowAxeValid
        lda Tmp2
        cmp #249
        beq EmptyTop
        nop
        lda Tmp
        sta ObjectX
        lda AxeFlip,x
        ora ObjectFlip
        sta ObjectFlip
        lda Tmp2                ; raw signed axe Y from AxeRectX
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
        jmp RC2ClipAxe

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
SfxVol
        byte 4,6,6,128,128,128,6,128,6
SfxCtrl
        byte 15,4,12,3,2,12,8,4,15
SfxFreq
        byte 20,12,18,28,5,4,10,20,23
SfxLen
        byte $43,$66,$6C,18,4,48,$66,10,$EC
DXLow
        byte 0,0,0,0,64,226,226,64,192,30,30,192,0,0,0,0
        byte 0,0,0,0,2,1,1,2,254,255,255,254,0,0,0,0
DXHigh
        byte 0,0,0,0,1,0,0,1,254,255,255,254,0,0,0,0
        byte 0,0,0,0,0,0,0,0,255,255,255,255,0,0,0,0
DYLow
        byte 0,64,192,0,0,226,30,0,0,226,30,0,0,64,192,0
        byte 0,2,254,0,0,1,255,0,0,1,255,0,0,2,254,0
DYHigh
        byte 0,1,254,0,0,0,255,0,0,0,255,0,0,1,254,0
        byte 0,0,255,0,0,0,255,0,0,0,255,0,0,0,255,0
AimTable
        byte 255,2,3,255,0,4,5,0,1,6,7,1,255,2,3,255
AxeMask
        byte 128,192,224,240,248,252,254,255
AxeMaskLow
        byte 1,3,7,15,31,63,127,255
        echo "BEFORE F734",*
        ds $F74F-*,$EA
GameBankEnd

        include "result.inc"

; Four phases, eight game ticks each. Three unique P1 images.
MonsterGait
        byte 5,6,12,6

ThirdStep
        lda HP+2
        beq ThirdMaybeSpawn
        lda #0
        sta QY
        ldx #2
        stx Actor
        jmp MonsterAlive
ThirdMaybeSpawn
        lda Stun+2
        bne ThirdCorpse
        jmp ThirdTick
ThirdCorpse
        dec Stun+2
        jmp ThirdTick

CL_YBIAS = 18
CL_BODY_RANGE = 30
CL_AXE_RANGE = 26

CLAxeGroup
        jsr CLAttackRect
CLAxePrepared
        lda Tick
        and #24
        lsr
        lsr
        lsr
        tay
        lda CLAPhase,y
        sta Candidate
        ldx #2
CLAxeLoop
        lda HitMask
        and LivingHitBits,x
        bne CLANext
        lda HP,x
        beq CLANext
        lda MonsterX,x
        sec
        sbc Tmp
        clc
        adc #12
        cmp #15
        bcs CLANext
        sta Ptr
        lda MonsterY,x
        sec
        sbc Tmp2
        clc
        adc #CL_YBIAS
        cmp #CL_AXE_RANGE
        bcs CLANext
        sta Ptr+1
        lda ChaseDir,x
        cmp #1
        bne CLARun
        lda #14
        sec
        sbc Ptr
        sta Ptr
CLARun
        txa
        pha
        ldy Ptr+1
        cpy #11
        bcs CLATail
        ldy MonsterY,x
        lda CLAYClass,y
        clc
        adc Candidate
        tay
        lda CLAOffset,y
        clc
        adc Ptr+1
        tax
        lda CLAPrefix,x
        jmp CLAMask
CLATail
        lda CLASuffix-11,y
CLAMask
        tax
        lda CLAUpper,x
        cmp Ptr
        bcc CLARestore
        lda Ptr
        cmp CLALower,x
CLARestore
        pla
        tax
        bcs CLAHit
CLANext
        dex
        bpl CLAxeLoop
CLAMiss
        clc
        rts
CLAHit
        lda HitMask
        ora LivingHitBits,x
        sta HitMask
        sec
        rts
LivingHitBits
        byte 1,2,4
CLAPhase
        byte 0,1,2,1
CLAYClass
        byte $00,$03,$00,$03,$00,$03,$00,$03,$00,$03,$00,$03,$00,$03,$00,$03
        byte $00,$03,$00,$03,$00,$03,$00,$03,$06,$09,$0c,$03,$00,$03,$0f,$12
        byte $15,$18,$1b,$03,$00,$03,$00,$03,$00,$03,$00,$03,$00,$03,$00,$03
        byte $00,$03,$00,$03,$00,$03,$00,$03,$00,$03,$00,$03,$00,$03,$00,$03
        byte $00,$03,$00,$03,$00,$03,$00,$03,$00,$03,$00,$03,$00,$03,$00,$03
        byte $00,$03,$00,$03
CLAOffset
        byte $46,$54,$46,$45,$53,$45,$48,$3a,$48,$47,$39,$47,$46,$2e,$23,$46
        byte $18,$46,$45,$17,$45,$46,$0c,$46,$45,$0b,$45,$46,$00,$46
        echo "BEFORE FD00",*
        ds $FD00-*,$EA
CLAPrefix
        byte $00,$00,$03,$03,$03,$03,$03,$03,$05,$05,$05,$00,$00,$00,$03,$03
        byte $03,$03,$03,$03,$06,$06,$06,$00,$00,$00,$03,$03,$03,$03,$05,$05
        byte $05,$05,$06,$00,$00,$05,$06,$06,$06,$06,$06,$06,$06,$06,$00,$00
        byte $02,$03,$03,$03,$03,$03,$05,$05,$06,$00,$03,$03,$03,$03,$03,$03
        byte $03,$03,$05,$05,$06,$00,$00,$00,$06,$06,$06,$06,$06,$06,$06,$06
        byte $06,$06,$06,$00,$00,$00,$03,$03,$03,$03,$03,$03,$05,$05,$06
CLASuffix
        byte $06,$06,$06,$06,$06,$06,$06,$06,$06,$04,$04,$01,$01,$01,$01
CLALower
        byte $ff,$00,$04,$02,$00,$02,$00
CLAUpper
        byte $00,$0a,$0c,$0c,$0c,$0e,$0e

; Both doors have |dx|<3. At x=3..93 no door may close.
; Outside that exact interval enter the original untouched routine.
CLAReserveStart
        ds $FEA5-*,$EA
CLDoorFast
        lda GirlX
        cmp #3
        bcc CLDoorSlow
        cmp #94
        bcs CLDoorSlow
        rts
CLDoorSlow
        jmp DoorTouch

; Same AxeRect outputs, but common fully-in-bounds case first.
; Tmp/Tmp2 retain unclipped origin until CLAxePrepared; existing scratch.
CLAttackRect
        ldx SwingAim
CLAttackRectX
        lda #7
        sta RectW
        sta RectH
        lda GirlX
        clc
        adc AxeDX,x
        sta Tmp
        cmp #97
        bcc CLAXOK
        cmp #248
        bcs CLAXNeg
        cmp #104
        bcs CLAEmpty
        pha
        eor #255
        clc
        adc #104
        sta RectW
        pla
        jmp CLAXOK
CLAXNeg
        clc
        adc #8
        beq CLAEmpty
        sec
        sbc #1
        sta RectW
        lda #0
CLAXOK
        sta RectX
        lda GirlY
        clc
        adc AxeDY,x
        sta Tmp2
        cmp #93
        bcc CLAYOK
        cmp #248
        bcs CLAYNeg
        cmp #100
        bcs CLAEmpty
        pha
        eor #255
        clc
        adc #100
        sta RectH
        pla
        jmp CLAYOK
CLAYNeg
        clc
        adc #8
        beq CLAEmpty
        sec
        sbc #1
        sta RectH
        lda #0
CLAYOK
        sta RectY
        rts
CLAEmpty
        lda #255
        sta RectX
        sta RectY
        rts

; RC2: nonvisible axe-only preparation. RC1-B P1 anchor is ObjectX+31,
; physical floor x28..131 inclusive. Original mask already keeps all
; left-clipped pixels at x31 or greater. For positive origins >=94,
; retain first max(0,101-ObjectX) displayed columns, intersect old mask.
; REFP1 reflection is applied by TIA after the mask. No logical rect edits.
RC2ClipAxe
        php
        ldx ObjectX
        bmi RC2MaskDone
        cpx #94
        bcc RC2MaskDone
        lda #100
        sec
        sbc ObjectX
        bcc RC2MaskEmpty
        tax
        lda ObjectFlip
        and #8
        bne RC2MaskLow
        lda AxeMask,x
        bne RC2MaskAnd
RC2MaskLow
        lda AxeMaskLow,x
RC2MaskAnd
        and ObjectMask
        sta ObjectMask
        jmp RC2MaskDone
RC2MaskEmpty
        lda #0
        sta ObjectMask
RC2MaskDone
        plp
        jmp GfxAxeMaskDone
        ds $FF4F-*,$EA
KnockPush
        lda $FFF8
        ds $FF52-*,$EA
RC2End

; For a two-pixel axial move, test the actual intermediate position
; against both pre-move monsters, using the same body oracle. Store only
; the resulting lethal flag; restore destination before MonsterStep.
GRSweep
        lda GirlX,x
        sta NewX
        clc
        adc OldLen,x
        lsr
        sta GirlX,x
        txa
        pha
        jsr ToCollision
        bcc GRNoSweepHit
        inc GRFlags
        inc GRFlags
GRNoSweepHit
        pla
        tax
        lda NewX
        sta GirlX,x
        rts
