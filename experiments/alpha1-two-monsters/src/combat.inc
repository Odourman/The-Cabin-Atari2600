; Door sandbox: monster 0 belongs to the left door, monster 1 to the right door.
; Monsters move 1/4 px/frame with 16-frame turn latency.
InitCombat
        lda #0
        ldx #18
InitVars
        sta $8E,x
        dex
        bpl InitVars
        ldx #DoorOpen+1-MonsterX
InitMonsterVars
        sta MonsterX,x
        dex
        bpl InitMonsterVars
        sta RenderMode
        lda #32
        sta ObjectX
        lda #240
        sta ObjectY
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
        jsr PrepareDoors
        lda #>MonsterData
        sta ObjectPtr+1
        lda #$66
        sta $07
        lda #0
        sta $04
        sta $05
        sta $28
        lda #$30
        sta $04
        rts
Combat
        sta $02
        jsr NextRand
        lda Dead
        beq CombatLive
        jmp CombatRender
CombatLive
        inc Tick
        ldx Direction
        lda AimTable,x
        bmi AimDone
        sta AttackDir
AimDone
        sta $02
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
        beq StartSwing
        lda Cooldown
        bne FireDone
StartSwing
        lda #16
        sta Cooldown
        lda #6
        sta Swing
        lda #1
        sta PreviousFire
        bne FireDone
FireReleased
        lda #0
        sta PreviousFire
FireDone
        sta $02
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
        lda Alive,x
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
        sta ChaseDir,x
ChaseReady
        lda Tick
        and #3
        bne MonsterMoved
        ldy ChaseDir,x
        lda MonsterX,x
        clc
        adc MonsterDX,y
        cmp #28
        bcc MonsterMoved
        cmp #125
        bcs MonsterMoved
        sta MonsterX,x
        lda MonsterY,x
        clc
        adc MonsterDY,y
        cmp #46
        bcc MonsterMoved
        cmp #135
        bcs MonsterMoved
        sta MonsterY,x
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
ContactDone
        lda Swing
        beq HitDone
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
        lda #0
        sta Alive,x
        jsr SetDoorWait
HitDone
        jmp MonsterNext
DoorTouch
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
        lda Alive,x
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
        lda #1
        sta Alive,x
        sta DoorOpen,x
        lda #90
        sta MonsterY,x
        lda DoorX,x
        sta MonsterX,x
        txa
        sta ChaseDir,x
        rts
SetDoorWait
        ; Open door: OpenWait+0..15 units. Closed: ClosedWait+0..46 units.
        jsr NextRand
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
NextRand
        lda Rand
        lsr
        bcc RandStore
        eor #$B4
RandStore
        sta Rand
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
CombatRender
        ; Keep a fixed number of lines while frozen.
        ldx #8
DeadWait
        sta $02
        dex
        bne DeadWait
RenderStart
        sta $02
        jsr PrepareDoors
        ; Next frame's object: phase 0/1 = monster 0/1, phase 2 = axe while swinging.
        ldy RenderPhase
        iny
        cpy #2
        bcc PhaseSet
        lda Swing
        beq PhaseWrap
        cpy #3
        bcc PhaseSet
PhaseWrap
        ldy #0
PhaseSet
        sty RenderPhase
        cpy #2
        beq NextAxe
        lda #0
        sta RenderMode
        lda #>MonsterData
        sta ObjectPtr+1
        lda MonsterColor,y
        sta $07
        lda MonsterX,y
        sta ObjectX
        lda MonsterY,y
        sta ObjectY
        lda Alive,y
        bne ObjectReady
        beq HideObject
NextAxe
        lda #$80
        sta RenderMode
        lda #>AxeData
        sta ObjectPtr+1
        lda AxeX
        sta ObjectX
        lda AxeY
        sta ObjectY
        lda Swing
        beq HideObject
        ldx AttackDir
        lda AxeWidth,x
        sta $04
        bne ObjectReady
HideObject
        lda #240
        sta ObjectY
ObjectReady
        sta $02
        rts
DoorX
        byte 28,124
MonsterColor
        byte $66,$46
MonsterDX
        byte 1,255,0,0
MonsterDY
        byte 0,0,1,255
AxeDX
        byte 248,8,2,2
AxeDY
        byte 4,4,248,12
AxeWidth
        byte $30,$30,$30,$30

AimTable
        byte 1,1,1,1,1,1,1,1,0,0,0,0,2,3,2,255
