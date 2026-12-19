; New gate only in former CommitCut/tail region, bank 1.
        if * != $FF59
        err
        endif
DurabilityCall
        lda $FFF8
        ds $FF65-*,$EA
DurabilityReturn
        rts
