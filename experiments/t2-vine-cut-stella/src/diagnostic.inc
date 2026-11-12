; Isolated diagnostic, not gameplay: no live combat/capture/door timers.
InitCombat
        lda #0
        ldx #RamEnd-Dead-1
DiagClear
        sta Dead,x
        dex
        bpl DiagClear
        lda #1
        sta DiagCommand
        sta HP
        sta HP+1
        lda #0
        sta FixtureIndex
        sta PreviousFire
        sta PreviousSelect
        jsr PrepareDoors
        jsr UseMonsterKernel
        lda #>MonsterPair
        sta ObjectPtr+1
        lda #16
        sta ObjectOfs
        rts
Combat
        ; Read actual console SELECT and joystick FIRE. Commands resolved by ROM.
        lda $0282
        and #2
        bne DiagSelectReleased
        lda PreviousSelect
        bne DiagReadFire
        lda #1
        sta PreviousSelect
        sta DiagCommand
        inc FixtureIndex
        lda FixtureIndex
        cmp #5
        bcc DiagReadFire
        lda #0
        sta FixtureIndex
        beq DiagReadFire
DiagSelectReleased
        lda #0
        sta PreviousSelect
DiagReadFire
        lda $0C
        and #$80
        bne DiagFireReleased
        lda PreviousFire
        bne DiagDispatch
        lda #1
        sta PreviousFire
        lda DiagCommand
        bne DiagDispatch
        lda #2
        sta DiagCommand
        bne DiagDispatch
DiagFireReleased
        lda #0
        sta PreviousFire
DiagDispatch
        jmp ToB2Vines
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
RenderStart
        jsr PrepareDoors
        ; Alternate two static P1 probes. Vine endpoints are stable PF terminal cells.
        ldy #2
NextPhase
        ldx RenderPhase
        inx
        cpx #2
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
        jsr UseMonsterKernel
        lda #0
        sta $0C
        lda #$66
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
UseMonsterKernel
        lda #<ToB1Mid
        sta KernelVec
        lda #>ToB1Mid
        sta KernelVec+1
        rts
PhaseVisible
        lda HP,x
        rts
