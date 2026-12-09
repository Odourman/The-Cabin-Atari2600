; Diagnostic only. Default retained row 39, select row 41 only for exact eight positive geometries.
        if * != $FB96
        err
        endif
DiagonalSeamPrepare
        ldy #39
        lda RenderInk
        cmp #$0C
        bne DiagonalSeamExit
        lda GirlY
        and #$FE
        cmp #40
        beq SeamUp
        cmp #30
        bne DiagonalSeamExit
        lda SwingAim
        cmp #4
        bne DiagonalSeamExit
        lda GirlX
        cmp #94
        bne DiagonalSeamExit
        beq DiagonalSeamNew
SeamUp
        lda SwingAim
        cmp #7
        beq SeamLeft
        cmp #5
        bne DiagonalSeamExit
        lda GirlX
        cmp #93
        bcc DiagonalSeamExit
        cmp #95
        bcs DiagonalSeamExit
        bcc DiagonalSeamNew
SeamLeft
        lda GirlX
        bne DiagonalSeamExit
DiagonalSeamNew
        ldy #41
DiagonalSeamExit
        lda (MonsterPtr),y
        and RenderMask
        sta ObjectFlip
        jmp RC1PreHud
DiagonalSeamClosed
        lda #$1E
        sta RightWallNow
        lda #48
        sta RowEnd
        iny
        lda ObjectFlip
        sta $1C
        jmp MidOdd
DiagonalSeamEnd
        if * > $FC00
        err
        endif
