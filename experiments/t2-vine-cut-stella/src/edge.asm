        processor 6502
; Bank 2: rows 0..36 with the MM:SS clock, rows 155..191, clock font, vine logic.
        include "diag_ram.inc"
        org $F000
TopKernel
        include "raster_top.inc"
BottomKernel
        include "raster_bot.inc"
        include "vines.inc"
        include "hud.inc"
CodeEnd
        if * > $FF80
        err
        endif
        include "stubs.inc"
