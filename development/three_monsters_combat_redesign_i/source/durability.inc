; Revision II: fixed ordinal 3/2/1 damage; all existing sections; Y = rootward hit index, X = owner.
; Return Y = retained prefix length, or $FF for non-lethal hit.
; Outer/middle counters use nibbles, inner separate. Retain inner/middle
; damage when outer disappears (clear middle if resulting N < 3).
; No extra RAM, original Cut timer/RNG/cache only on completed cut.
DurabilityService
        sty Probe
        ldy Length,x
        cpy #3
        bcc DurableShort
        tya
        sec
        sbc DurableThird,y
        cmp Probe
        bcc DurableOuter
        beq DurableOuter
        iny
        iny
        lda DurableThird,y
        cmp Probe
        bcc DurableMiddle
        beq DurableMiddle
DurableInner
        inc InnerDamage,x
        lda InnerDamage,x
        ldy Length,x
        cmp InnerThreshold,y
        bcc DurableNoCut
        lda #0
        sta InnerDamage,x
        sta SectionDamage,x
        tay
        jmp DurabilityBankReturn
DurableShort
        lda Probe
        beq DurableInner
DurableOuter
        sta Probe
        ldy Length,x
        lda SectionDamage,x
        and #$0F
        cmp OuterThreshold,y
        bcs DurableOuterCut
        inc SectionDamage,x
        bne DurableNoCut
DurableOuterCut
        ldy Probe
        cpy #3
        bcc DurableClearSection
        lda SectionDamage,x
        and #$F0
        bcs DurableSaveSection
DurableMiddle
        sta Probe
        ldy Length,x
        lda SectionDamage,x
        cmp MiddleThreshold,y
        bcs DurableMiddleCut
        clc
        adc #$10
        sta SectionDamage,x
        jmp DurableNoCut
DurableMiddleCut
        ldy Probe
DurableClearSection
        lda #0
DurableSaveSection
        sta SectionDamage,x
        jmp DurabilityBankReturn
DurableNoCut
        ldy #$FF
        jmp DurabilityBankReturn
DurableThird
        byte 0,0,0,1,1,1,2,2,2,3,3,3,4,4,4,5,5,5,6,6,6,7,7,7,8,8,8,9,9,9,10,10,10,11,11,11,12,12,12,13,13,13,14,14,14,15,15,15,16,16,16,17,17
InnerThreshold
        byte 3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3
MiddleThreshold
        byte 16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16
OuterThreshold
        byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        if * > $FBA3
        err
        endif
