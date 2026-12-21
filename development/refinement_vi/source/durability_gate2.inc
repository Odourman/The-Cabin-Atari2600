KBRadial
        lda Tmp2
        asl
        cmp Tmp
        bcc KBHorizontal
        beq KBHorizontal
        lda Tmp
        asl
        cmp Tmp2
        bcc KBVertical
        beq KBVertical
        ldy Ptr
        lda KBDiag,y
        tay
        bne KBKeep
KBHorizontal
        lda Ptr
        and #1
        tay
        jmp KBKeep
KBVertical
        lda Ptr
        lsr
        and #1
        ora #2
        tay
KBKeep
        jmp KBPushDelta
KBSign
        byte 0,1,0,2,0,2,1,3
KBMask
        byte 1,1,2,2,3,3,3,3
KBDiag
        byte 4,6,5,7
; Bank 2: matching new gate entry and return. Existing F6 ABI untouched.
        if * > $FF5C
        err
        endif
        ds $FF3E-*,$FF
TitleModeDraw
        ldx #5
        lda #12
        bit RunMode
        bvc TitleModeReady
        ldx #12
        lda #19
TitleModeReady
        jsr TitleRows
        jmp TitleFinishGuide
        ds $FF52-*,$FF
        jmp KBPush
        ds $FF5C-*,$FF
        jmp DurabilityService
        ds $FF62-*,$FF
DurabilityBankReturn
        lda $FFF7
