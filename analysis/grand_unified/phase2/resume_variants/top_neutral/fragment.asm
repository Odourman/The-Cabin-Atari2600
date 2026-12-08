        processor 6502
        org $F5D7
        bne NewValid
        jmp $FAD6
EmptyTop
        jmp $FAD6
        ds $F5E3-*,$EA
NewValid
        lda $A3
        cmp #249
        beq EmptyTop
        nop
        lda $A2
        if * != $F5EC
        err
        endif
