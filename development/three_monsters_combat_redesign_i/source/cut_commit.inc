; VCL-I: existing tail budget, pin all original downstream tables.
CommitCut
        sta Length,x
        lda #0
        sta VineDamage,x
        jsr ChooseAlternate
        jsr SyncTip
        jmp RegrowSelect
