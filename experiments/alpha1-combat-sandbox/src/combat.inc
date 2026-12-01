; ALFA sandbox: 1/4 px/frame monster, 16-frame turn latency.
InitCombat
        lda #0
        ldx #18
InitVars
        sta MonsterX,x
        dex
        bpl InitVars
        sta RenderMode
        lda #32
        sta MonsterX
        sta ObjectX
        lda #90
        sta MonsterY
        sta ObjectY
        lda #1
        sta Alive
        sta AttackDir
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
        lda Tick
        and #15
        bne ChaseReady
        lda PlayerX
        sec
        sbc MonsterX
        bcs ChasePositive
        eor #$FF
        clc
        adc #1
ChasePositive
        sta Temp
        lda PlayerY
        sec
        sbc MonsterY
        bcs ChaseYPositive
        eor #$FF
        clc
        adc #1
ChaseYPositive
        cmp Temp
        bcs ChaseVertical
        lda PlayerX
        cmp MonsterX
        lda #0
        bcs ChaseSet
        lda #1
        bne ChaseSet
ChaseVertical
        lda PlayerY
        cmp MonsterY
        lda #2
        bcs ChaseSet
        lda #3
ChaseSet
        sta ChaseDir
ChaseReady
        sta $02
        lda Tick
        and #3
        bne MonsterMoved
        lda Alive
        beq MonsterMoved
        ldx ChaseDir
        lda MonsterX
        clc
        adc MonsterDX,x
        cmp #28
        bcc MonsterMoved
        cmp #125
        bcs MonsterMoved
        sta MonsterX
        lda MonsterY
        clc
        adc MonsterDY,x
        cmp #46
        bcc MonsterMoved
        cmp #135
        bcs MonsterMoved
        sta MonsterY
MonsterMoved
        sta $02
        lda PlayerX
        clc
        adc #2
        sta AxeX
        lda PlayerY
        clc
        adc #4
        sta AxeY
        ldx AttackDir
        lda PlayerX
        clc
        adc AxeDX,x
        sta AxeX
        lda PlayerY
        clc
        adc AxeDY,x
        sta AxeY
        sta $02
        lda MonsterX
        sec
        sbc PlayerX
        bcs BodyX
        eor #$FF
        clc
        adc #1
BodyX
        sta Temp
        lda MonsterY
        sec
        sbc PlayerY
        bcs BodyY
        eor #$FF
        clc
        adc #1
BodyY
        sta Temp2
        sta $02
        lda Alive
        beq ContactDone
        lda Temp
        cmp #8
        bcs ContactDone
        lda Temp2
        cmp #12
        bcs ContactDone
        lda #1
        sta Dead
        lda #0
        sta Swing
ContactDone
        sta $02
        lda Swing
        beq HitDone
        lda Dead
        bne HitDone
        lda Alive
        beq HitDone
        lda AttackDir
        cmp #2
        bcs VerticalHit
        lda #8
        sta Temp
        lda #8
        sta Temp2
        bne HitSizeReady
VerticalHit
        lda #8
        sta Temp
        lda #8
        sta Temp2
HitSizeReady
        sta $02
        ; Half-open AABB: axe [x,x+w),[y,y+h), monster 8x12.
        lda AxeX
        clc
        adc Temp
        cmp MonsterX
        bcc HitDone
        beq HitDone
        lda MonsterX
        clc
        adc #8
        cmp AxeX
        bcc HitDone
        beq HitDone
        lda AxeY
        clc
        adc Temp2
        cmp MonsterY
        bcc HitDone
        beq HitDone
        lda MonsterY
        clc
        adc #12
        cmp AxeY
        bcc HitDone
        beq HitDone
        lda #0
        sta Alive
HitDone
        jmp RenderStart
CombatRender
        ; Keep a fixed number of lines while frozen.
        ldx #8
DeadWait
        sta $02
        dex
        bne DeadWait
RenderStart
        sta $02
        ; Choose next frame's object bank; P0 remains visible every frame.
        lda BankTick
        and #1
        beq NextAxe
        lda #0
        sta RenderMode
        lda #>MonsterData
        sta ObjectPtr+1
        lda MonsterX
        sta ObjectX
        lda MonsterY
        sta ObjectY
        lda Alive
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
