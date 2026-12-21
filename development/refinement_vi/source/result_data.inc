MenuL0
        byte 128,128,128,128,128,0,0,0,0,0,0,0,0,0,0
MenuL1
        byte 201,21,93,85,213,0,0,0,0,0,206,168,206,168,206
MenuL2
        byte 116,23,119,20,116,174,164,164,164,164,119,33,39,36,39
MenuR0
        byte 224,160,160,160,224,64,112,112,64,64,224,64,64,64,64
MenuR1
        byte 87,84,87,84,39,224,128,224,128,224,82,94,94,82,82
MenuR2
        byte 6,10,6,10,10,0,0,0,0,0,7,1,7,1,7
; RR3: strictly cyclic eligible-object selection, render-only MonDir.
; Mask bit 0/1 = monster (or corpse when not swinging), bit 2 = axe.
; No extra permanent or scratch allocation: ObjectType is still dead here.
GfxSelect
        jmp DrawTail
        nop
DrawEligible
        lda #1
        ldx #2
GfxLiveLoop
        ldy HP,x
        cpy #1
        rol
        dex
        bpl GfxLiveLoop
        jmp GfxSetMask
GfxBodies
        lda #0
        ldx #2
GfxBodyLoop
        tay
        lda HP,x
        ora Stun,x
        cmp #1
        tya
        rol
        dex
        bpl GfxBodyLoop
GfxSetMask
        sta ObjectType
        tax
        beq GfxEmpty
        ldx MonDir
GfxNext
        inx
        txa
        and #3
        tax
        lda GfxBits,x
        bit ObjectType
        beq GfxNext
        stx MonDir
        cpx #3
        beq GfxAxe
        lda HP,x
        bne GfxMonster
        jmp ToPair
GfxMonster
        jmp ShowMonster
GfxAxe
        jmp ShowAxe
GfxEmpty
        jmp AxeScheduled
GfxBits
        byte 1,2,4,8
; Edge: if the selected axe is entirely clipped, it cannot convey feedback.
; Reuse that frame for the next eligible live monster, never a corpse.
GfxAxeMaskDone
        lda ObjectMask
        beq GfxAxeEmpty
        ldx SwingAim
        lda AxeType,x
        jmp SetObject
GfxAxeEmpty
        ldx #0
GfxEdgeLoop
        lda HP,x
        bne GfxEdgeMonster
        inx
        cpx #3
        bcc GfxEdgeLoop
        jmp AxeScheduled
GfxEdgeMonster
        stx MonDir
        lda ObjectFlip
        and #64
        sta ObjectFlip
        lda #255
        sta ObjectMask
        jmp ShowMonster
; Only the renderer consumes RunMode bits 0..3. InitGame clears these.
; The press frame and eleven following frames are eligible for P1.
; Never extend hit processing, motion inhibit or the FIRE counter.
DrawTail
        lda Dead
        bne DrawNormal
        lda PrevFire
        cmp #25
        bne DrawTick
        lda RunMode
        and #$C0
        ora #11
        sta RunMode
        jmp DrawEligible
DrawTick
        lda RunMode
        and #15
        beq DrawNormal
        ldx GirlPose
        bne DrawCancel
        dec RunMode
        jmp DrawEligible
DrawCancel
        eor RunMode ; A contains exactly the existing low nibble
        sta RunMode ; cancel once locomotion resumes; cannot reappear at a different location
DrawNormal
        jmp GfxBodies
        if * > $FB00
        err
        endif
        align 256
MenuNibbles
        byte 87,85,39,35,114,71,23,119,116,116,85,71,116,113,116,23,87,119,68,68,87,87,119,117,116
MenuNibblesRight
        byte 174,170,78,76,228,46,142,238,226,226,170,46,226,232,226,142,174,238,34,34,174,174,238,234,226
MenuColon
        byte 0,32,0,32,0,0,32,0,32,0
; Two digit rows packed from IV's one canonical nibble table.
ResultOffsetRight
        txa
        clc
        adc #50
        sta MenuD2
        tya
        adc #50
        sta MenuD3
        rts
ResultPackPair
        txa
        lsr
        tax
        lda MenuNibbles,x
        bcs ResultPackHigh
        asl
        asl
        asl
        asl
ResultPackHigh
        and #$F0
        sta MenuTmp
        tya
        lsr
        tay
        lda MenuNibbles,y
        bcc ResultPackLow
        lsr
        lsr
        lsr
        lsr
ResultPackLow
        and #$0F
        ora MenuTmp
        rts
TitleCold
        lda #$80
        sta InitFlag
        lda #255
        sta Dead
MenuLatch
        jsr ReadMenu
        sta PrevFire
        jmp GRDeadWait
ReadMenu
        lda $0282
        eor #2
        and #2
        bit $0C
        bmi MenuReadDone
        ora #$80
MenuReadDone
        rts
ResultOffsetLeft
        stx MenuD0
        sty MenuD1
        rts
ResultDivideFast
        ldx #0
        cmp #50
        bcc ResultDivideSmall
        sbc #50
        ldx #25
ResultDivideSmall
        jmp ResultDivideLoop
TitleBankEnter
        lda #>(BANK2_TITLE_START-1)
        pha
        lda #<(BANK2_TITLE_START-1)
        pha
        jmp H5Return2
        echo "M result-local free bytes",($FBDC-*)
; Auto: 25..2 held pulse counter, 1 held-at-round-start inhibit,
; $80 released without physical neutral, 0 completely rearmed.
FireSampled
        bit Input
        bmi FireReleased
        jmp AutoDispatch
FireReleased
        jmp AutoRelease

AutoDispatch
        lda PrevFire
        cmp #1
        beq AutoContact
        asl                     ; Zero for the two armed values $00 and $80.
        beq AutoStart
        dec PrevFire
        lda PrevFire
        cmp #1
        beq AutoStart
        cmp #20                 ; Preserve six live swing frames.
        bcc AutoContact
        lda #1
        sta Swing
        jmp HeldContact
AutoStart
        jmp Attack
AutoContact
        jmp QueueContact
AutoRelease
        lda #0
        sta Swing
        ldx JoyIndex
        cpx #15
        beq AutoStore
        lda PrevFire
        beq AutoStore
        lda #$80
AutoStore
        sta PrevFire
        rts
        echo "BEFORE FBDC",*
        ds $FBE2-*,$EA
