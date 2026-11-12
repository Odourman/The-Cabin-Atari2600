; Input $81 = hit cell, or any cell for a miss.
; Entry points Find and Rebuild. Find publishes owner (FF on miss) and
; zero-based depth. Rebuild walks both retained paths, clearing the old bitmap.
; ABI retains the T2F packed paths and tip/length pairs.
; Scratch: $80/$86..89 as before; $8e for depth.
    processor 6502
    org $fb20
Find:
    lda $81
    cmp #184
    bcs NotFound
    tay
    lda $f100,y
    tax
    lda $fe00,y
    and $90,x
    beq NotFound
    ; Prioritize root hits on either rank, even if the other rank is long.
    ldx #0
RootCheck:
    lda $84,x
    beq NextRoot
    lda Roots,x
    cmp $81
    beq AtRoot
NextRoot:
    inx
    cpx #2
    bne RootCheck
    ldx #0
SearchRank:
    stx $80
    lda $84,x
    cmp #2
    bcc AdvanceRank
    lda #1
    sta $8e
    ldy Roots,x
SearchCell:
    jsr Forward
    cpy $81
    beq Found
    inc $8e
    ldx $80
    lda $8e
    cmp $84,x
    bcc SearchCell
AdvanceRank:
    ldx $80
    inx
    cpx #2
    bne SearchRank
NotFound:
    lda #$ff
    sta $80
    jmp FindDone
AtRoot:
    stx $80
    lda #0
    sta $8e
Found:
FindDone:
    nop
Rebuild:
    ldx $80
    lda $8e
    sta $84,x
    lda #0
    ldx #22
ClearMap:
    sta $90,x
    dex
    bpl ClearMap
    ldx #0
PaintRank:
    stx $80
    ldy #$ff
    lda $84,x
    beq StoreTip
    ldy Roots,x
    lda #0
    sta $8e
PaintCell:
    lda $f100,y
    tax
    lda $fe00,y
    ora $90,x
    sta $90,x
    inc $8e
    ldx $80
    lda $8e
    cmp $84,x
    bcs StoreTip
    jsr Forward
    jmp PaintCell
StoreTip:
    ldx $80
    tya
    sta $82,x
    inx
    cpx #2
    bne PaintRank
RebuildDone:
    nop
Forward:
    ; Packed predecessor direction at depth d is the reverse of the
    ; move from depth d-1. Keep Y as the previous cell while decoding.
    lda $80
    bne FromHigh
    lda $8e
    jmp Decode
FromHigh:
    lda #183
    sec
    sbc $8e
Decode:
    tax
    and #3
    sta $87
    txa
    lsr
    lsr
    tax
    lda $a7,x
    ldx $87
    beq Direction
Shift:
    lsr
    lsr
    dex
    bne Shift
Direction:
    and #3
    eor #1
    ora #$f4
    sta $89
    lda ($88),y
    tay
    rts
Roots:
    dc.b 0,183
End:
