; py65 assembly fragment at F000. X/Y/A clobbered.
; Caller provides owner (80) and occupied hit cell (81).
; 82/83: tips (FF = absent); 84/85: active cell counts.
; Shared packed slots: rank 0 starts at slot 0, rank 1 at 183.
; The two-bit code at a cell's depth points back to its predecessor.
; 90..A6 occupancy, A7..D4 packed slots. 86..89 scratch.
; 88 is zero (low byte of page-aligned predecessor table pointer).
; Return at Done with authoritative occupancy, tip and count updated.
Start:
    ldx $80
    ldy $82,x
    lda $84,x
    sta $86
Walk:
    lda $f100,y
    tax
    lda $f200,y
    and $90,x
    sta $90,x
    dec $86
    beq Empty
    ; Find the packed slot of the cell being erased.
    lda $80
    bne HighEnd
    lda $86
    jmp Decode
HighEnd:
    lda #$b7
    sec
    sbc $86
Decode:
    tax
    and #$03
    sta $87
    txa
    lsr a
    lsr a
    tax
    lda $a7,x
    ldx $87
    beq HaveDirection
Shift:
    lsr a
    lsr a
    dex
    bne Shift
HaveDirection:
    and #$03
    ora #$f4
    sta $89
    lda ($88),y
    cpy $81
    beq Found
    tay
    jmp Walk
Empty:
    lda #$ff
Found:
    tay
Publish:
    ldx $80
    tya
    sta $82,x
    lda $86
    sta $84,x
Done:
