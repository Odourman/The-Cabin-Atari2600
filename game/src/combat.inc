; Combat, doors, clock and per-frame render selection (bank 0, overscan).
; Monster 0 belongs to the left door, monster 1 to the right door.
HudInk = $00
SfxSwing = 0
SfxHit = 1
SfxKill = 2
SfxDoorBreak = 3
SfxDoorClose = 4
SfxDeath = 5
SfxVineCut = 6
SfxCapture = 7
AxeColour = $0C
MonsterColour = $66
TipColour = $C6
InitCombat
        ; Clear all game state after the girl's position block, keep Rand.
        lda #0
        ldx #Rand-Dead-1
InitState
        sta Dead,x
        dex
        bpl InitState
        ldx #RamEnd-Temp3-1
InitState2
        sta Temp3,x
        dex
        bpl InitState2
        lda #16
        sta ObjectOfs
        jsr UseMonsterKernel
        lda #1
        sta AttackDir
        lda Rand
        bne SeedReady
        lda #1
        sta Rand
SeedReady
        ldx #MonsterCount-1
InitDoors
        jsr SetDoorWait
        dex
        bpl InitDoors
        ; MAIN VI startup-only decision: first monster after 4x16 NTSC frames
        ; (~1.07s), second after 19..37x16 frames (~5.07..9.87s).
        ; Pick the first door randomly; preserve all regular respawn waits.
        ; Reuse the existing RNG byte: no extra draws or changed vine RNG.
        lda Rand
        and #1
        tax
        lda #4
        sta DoorTimer,x
        txa
        eor #1
        tax
        lda Rand
        lsr
        and #31
        cmp #19
        bcc StartupSecondReady
        sbc #19                 ; carry is set by CMP above
StartupSecondReady
        clc
        adc #19
        sta DoorTimer,x
        jsr PrepareDoors
        ; Vines start empty and begin growing from their windows within 1-2 s.
        lda #$FF
        sta TipRow
        sta TipRow+1
        sta CutCell
        sta CutCell+1
        lda #2
        sta VineDir
        lda #3
        sta VineDir+1
        ldx #1
InitVines
        jsr NextRand
        and #63
        adc #60
        sta GrowTimer,x
        dex
        bpl InitVines
        lda #>MonsterPair
        sta ObjectPtr+1
        lda #MonsterColour
        sta $07
        lda #HudInk
        sta HudColor
        lda #0
        sta $04
        sta $05
        sta $0C
        rts
Combat
        sta $02
        jsr NextRand
        jsr UpdateSound
        lda Dead
        beq CombatLive
        jmp CombatDead
CombatLive
        lda #0
        sta Temp2
        jsr ClockTick
        inc Tick
        ldx Direction
        lda AimTable,x
        bmi AimDone
        sta AttackDir
AimDone
        lda Cooldown
        beq CoolReady
        dec Cooldown
CoolReady
        lda Swing
        beq SwingDone
        dec Swing
SwingDone
        lda $0C
        and #$80
        bne FireReleased
        lda PreviousFire
        beq PressEdge
        lda Captured
        bne FireDone
        lda Cooldown
        bne FireDone
        beq StartSwing
PressEdge
        ; Temp2 marks a fresh press (counts towards a vine escape), not an auto-repeat.
        inc Temp2
StartSwing
        lda #16
        sta Cooldown
        lda #6
        sta Swing
        lda #1
        sta PreviousFire
        lda #0
        sta SwingHit
        lda #SfxSwing
        jsr PlaySfx
        jmp FireDone
FireReleased
        lda #0
        sta PreviousFire
FireDone
        ldx AttackDir
        lda PlayerX
        clc
        adc AxeDX,x
        sta AxeX
        lda PlayerY
        clc
        adc AxeDY,x
        sta AxeY
        ldx #MonsterCount-1
MonsterLoop
        lda HP,x
        bne MonsterLive
        ; Door timer runs only while this door's monster is gone.
        lda Tick
        and #15
        bne MonsterNext
        dec DoorTimer,x
        bne MonsterNext
        jsr EnterMonster
MonsterNext
        dex
        bpl MonsterLoop
        jmp DoorTouch
MonsterLive
        lda Tick
        and #15
        bne ChaseReady
        lda PlayerX
        sec
        sbc MonsterX,x
        bcs ChasePositive
        eor #$FF
        clc
        adc #1
ChasePositive
        sta Temp
        lda PlayerY
        sec
        sbc MonsterY,x
        bcs ChaseYPositive
        eor #$FF
        clc
        adc #1
ChaseYPositive
        cmp Temp
        bcs ChaseVertical
        lda PlayerX
        cmp MonsterX,x
        lda #0
        bcs ChaseSet
        lda #1
        bne ChaseSet
ChaseVertical
        lda PlayerY
        cmp MonsterY,x
        lda #2
        bcs ChaseSet
        lda #3
ChaseSet
        ; Mask was computed in VBlank for the prior direction.
        ; Save it and delay new-direction movement by one frame.
        tay
        lda ChaseDir,x
        sta Temp
        tya
        sta ChaseDir,x
ChaseReady
        ; Brief stun after a hit; otherwise advance by the monster's own speed (x/256 px per frame).
        lda Stun,x
        beq NotStunned
        dec Stun,x
        lda Stun,x
        cmp #5
        bcc StunHold
        ; Knockback: one pixel per frame for the first three stun frames.
        ldy KnockM,x
        jsr MoveMonster
StunHold
        jmp MonsterMoved
NotStunned
        lda SpeedAcc,x
        clc
        adc Speed,x
        sta SpeedAcc,x
        bcc MonsterMoved
        ; On direction-refresh frames use the mask-tested previous direction;
        ; next VBlank recomputes MonsterBlock for the new ChaseDir.
        lda Tick
        and #15
        bne MoveCurrentChase
        ldy Temp
        jmp MoveWithChase
MoveCurrentChase
        ldy ChaseDir,x
MoveWithChase
        jsr MoveMonster
        bcc MonsterMoved
        ; Blocked by a vine or wall: go along the other axis towards the girl until the next decision.
        lda ChaseDir,x
        cmp #2
        bcs SideStepHorizontal
        lda PlayerY
        cmp MonsterY,x
        lda #2
        bcs SideStepSet
        lda #3
        bne SideStepSet
SideStepHorizontal
        lda PlayerX
        cmp MonsterX,x
        lda #0
        bcs SideStepSet
        lda #1
SideStepSet
        sta ChaseDir,x
MonsterMoved
        lda MonsterX,x
        sec
        sbc PlayerX
        bcs BodyX
        eor #$FF
        clc
        adc #1
BodyX
        cmp #8
        bcs ContactDone
        lda MonsterY,x
        sec
        sbc PlayerY
        bcs BodyY
        eor #$FF
        clc
        adc #1
BodyY
        cmp #12
        bcs ContactDone
        lda #1
        sta Dead
        lda #0
        sta Swing
        lda #SfxDeath
        jsr PlaySfx
ContactDone
        lda Swing
        beq HitDone
        lda SwingHit
        bne HitDone
        lda Dead
        bne HitDone
        ; Half-open AABB: axe 8x8 at [x,x+8),[y,y+8), monster 8x12.
        lda AxeX
        clc
        adc #8
        cmp MonsterX,x
        bcc HitDone
        beq HitDone
        lda MonsterX,x
        clc
        adc #8
        cmp AxeX
        bcc HitDone
        beq HitDone
        lda AxeY
        clc
        adc #8
        cmp MonsterY,x
        bcc HitDone
        beq HitDone
        lda MonsterY,x
        clc
        adc #12
        cmp AxeY
        bcc HitDone
        beq HitDone
        ; One target per swing.
        lda #1
        sta SwingHit
        dec HP,x
        beq Killed
        ; Survived: small push away from the girl and a brief stun.
        lda #8
        sta Stun,x
        ldy AttackDir
        lda KnockDir,y
        sta KnockM,x
        lda #SfxHit
        jsr PlaySfx
        jmp HitDone
Killed
        jsr SetDoorWait
        lda #SfxKill
        jsr PlaySfx
HitDone
        jmp MonsterNext
DoorTouch
        ; Vine capture: three separate presses that did not go to a monster free the girl.
        lda Captured
        beq NoEscape
        lda Temp2
        beq NoEscape
        lda SwingHit
        bne NoEscape
        lda #1
        sta SwingHit
        inc EscapeCount
        lda EscapeCount
        cmp #3
        bcc NoEscape
        ldx Captured
        dex
        lda TipRow,x
        asl
        asl
        asl
        asl
        ora TipCol,x
        sta CutCell,x
        lda #0
        sta Captured
        lda #SfxVineCut
        jsr PlaySfx
NoEscape
        ; Touching an open door closes it; a running timer gets extra wait.
        ldx #MonsterCount-1
DoorTouchLoop
        lda DoorOpen,x
        beq NoTouch
        lda PlayerY
        cmp #76
        bcc NoTouch
        cmp #105
        bcs NoTouch
        lda PlayerX
        sec
        sbc DoorX,x
        bcs DoorDistance
        eor #$FF
        adc #1
DoorDistance
        cmp #2
        bcs NoTouch
        lda #0
        sta DoorOpen,x
        lda #SfxDoorClose
        jsr PlaySfx
        lda HP,x
        bne NoTouch
        lda DoorTimer,x
        clc
        adc #CloseBonus
        bcc BonusStore
        lda #255
BonusStore
        sta DoorTimer,x
NoTouch
        dex
        bpl DoorTouchLoop
        jmp RenderStart
EnterMonster
        ; Toughness 1-5 (4-5 rare early) and speed are drawn independently;
        ; both drift up very slowly with survival minutes.
        jsr NextRand
        and #63
        tay
        lda HpTable,y
        sta HP,x
        lda MinBin
        cmp #10
        bcc HpBias
        lda #10
HpBias
        asl
        asl
        asl
        asl
        sta Temp
        jsr NextRand
        cmp Temp
        bcs HpDone
        lda HP,x
        cmp #5
        bcs HpDone
        inc HP,x
HpDone
        lda MinBin
        cmp #12
        bcc SpeedBias
        lda #12
SpeedBias
        asl
        asl
        asl
        sta Temp
        jsr NextRand
        and #63
        clc
        adc #64
        adc Temp
        sta Speed,x
        lda #0
        sta Stun,x
        sta SpeedAcc,x
        lda #SfxDoorBreak
        jsr PlaySfx
        lda #1
        sta DoorOpen,x
        lda #90
        sta MonsterY,x
        lda DoorX,x
        sta MonsterX,x
        txa
        sta ChaseDir,x
        rts
SetDoorWait
        ; Normal (left difficulty B): open OpenWait+0..15, closed ClosedWait+0..46 units.
        ; Expert (A): open 15+0..10, closed 52+0..31 units.
        jsr NextRand
        bit $0282
        bvs ExpertWait
        lda DoorOpen,x
        beq LongWait
        lda Rand
        and #15
        clc
        adc #OpenWait
        sta DoorTimer,x
        rts
LongWait
        lda Rand
        and #31
        sta Temp
        jsr NextRand
        lda Rand
        and #15
        clc
        adc Temp
        adc #ClosedWait
        sta DoorTimer,x
        rts
ExpertWait
        lda DoorOpen,x
        beq ExpertLong
        lda Rand
        and #7
        sta Temp
        jsr NextRand
        and #3
        clc
        adc Temp
        adc #15
        sta DoorTimer,x
        rts
ExpertLong
        lda Rand
        and #31
        clc
        adc #52
        sta DoorTimer,x
        rts
MoveMonster
        ; One pixel in direction Y if room and vines allow it; X = monster. Carry set if blocked.
        ; MonsterBlock was computed in vblank for this monster's current move direction.
        lda MonsterBlock,x
        bne MoveBlocked
        lda MonsterX,x
        clc
        adc MonsterDX,y
        cmp #28
        bcc MoveBlocked
        cmp #125
        bcs MoveBlocked
        sta Temp3
        lda MonsterY,x
        clc
        adc MonsterDY,y
        cmp #46
        bcc MoveBlocked
        cmp #135
        bcs MoveBlocked
        sta MonsterY,x
        lda Temp3
        sta MonsterX,x
        clc
        rts
MoveBlocked
        sec
        rts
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
PrepareDoors
        ; Door state 0..3 = left open + 2 * right open, matching D00_CC..D03_OO.
        lda DoorOpen+1
        asl
        ora DoorOpen
        tay
        lda DoorTable0,y
        sta DoorPF
        lda DoorTable1,y
        sta DoorPF+1
        lda DoorTable2,y
        sta DoorPF+2
        lda DoorTable3,y
        sta DoorPF+3
        lda DoorTable4,y
        sta DoorPF+4
        lda DoorTable5,y
        sta DoorPF+5
        lda DoorTable6,y
        sta DoorPF+6
        lda DoorTable7,y
        sta DoorPF+7
        lda DoorTable8,y
        sta DoorPF+8
        rts
CombatDead
        ; Frozen world: collapse pose, then the final time blinks.
        lda Dead
        cmp #255
        beq DeadCounted
        inc Dead
DeadCounted
        inc FrameCnt
        ldx #HudInk
        lda Dead
        cmp #24
        bcc DeadInk
        lda FrameCnt
        and #16
        beq DeadInk
        ldx #$2A
DeadInk
        stx HudColor
        lda #0
        sta Swing
RenderStart
        jsr PrepareDoors
        ; Rotate P1 between visible objects: 0/1 monsters, 2/3 vine tips, 4 axe.
        ldy #5
NextPhase
        ldx RenderPhase
        inx
        cpx #5
        bcc PhaseInRange
        ldx #0
PhaseInRange
        stx RenderPhase
        jsr PhaseVisible
        bne PhaseChosen
        dey
        bne NextPhase
        ; Nothing to show: use the single-sprite axe pair, offset so no row reaches it.
        ; (Never happens after death: the monster that touched the girl is still drawn.)
        lda #<ToB3Mid
        sta KernelVec
        lda #>ToB3Mid
        sta KernelVec+1
        lda #0
        sta $0C
        lda #>AxePair2
        sta ObjectPtr+1
        lda #16
        sta ObjectOfs
        sta $02
        rts
PhaseChosen
        cpx #4
        beq ShowAxe
        cpx #2
        bcs ShowTip
        jsr UseMonsterKernel
        lda #0
        sta $0C
        lda #MonsterColour
        sta $07
        lda #>MonsterPair
        sta ObjectPtr+1
        lda MonsterX,x
        sta ObjectX
        lda #0
        sec
        sbc MonsterY,x
        sta ObjectOfs
        sta $02
        rts
ShowTip
        ; Light-green bud centred on the vine tip cell.
        jsr UseMonsterKernel
        lda #TipColour
        sta $07
        lda #0
        sta $0C
        lda #>MonsterPair
        sta ObjectPtr+1
        lda TipCol-2,x
        asl
        asl
        clc
        adc #46
        sta ObjectX
        ldy TipRow-2,x
        lda #128
        sec
        sbc RowTop,y
        sta ObjectOfs
        sta $02
        rts
ShowAxe
        lda #<ToB3Mid
        sta KernelVec
        lda #>ToB3Mid
        sta KernelVec+1
        lda #AxeColour
        sta $07
        ldx AttackDir
        lda AxeReflect,x
        sta $0C
        lda AxePage,x
        sta ObjectPtr+1
        lda AxeBase,x
        sec
        sbc AxeY
        sta ObjectOfs
        lda AxeX
        sta ObjectX
        sta $02
        rts
UseMonsterKernel
        lda #<ToB1Mid
        sta KernelVec
        lda #>ToB1Mid
        sta KernelVec+1
        rts
PhaseVisible
        ; X = phase. Returns Z clear when that object should be drawn.
        cpx #2
        bcs PhaseNotMonster
        lda HP,x
        rts
PhaseNotMonster
        cpx #4
        bcc PhaseTip
        lda Dead
        bne PhaseHidden
        lda Swing
        rts
PhaseTip
        lda TipRow-2,x
        eor #$FF
        rts
PhaseHidden
        lda #0
        rts
DoorX
        byte 28,124
MonsterDX
        byte 1,255,0,0
MonsterDY
        byte 0,0,1,255
AxeDX
        byte 248,8,2,2
AxeDY
        byte 4,4,248,12
AxeReflect
        byte 8,0,0,0
AxePage
        byte >AxePair1,>AxePair1,>AxePair1,>AxePair2
AxeBase
        byte 0,0,128,0
KnockDir
        byte 1,0,3,2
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
AimTable
        byte 1,1,1,1,1,1,1,1,0,0,0,0,2,3,2,255
