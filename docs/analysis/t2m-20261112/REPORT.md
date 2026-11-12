# THE CABIN – MAIN XI / T2M: ordnad rankdata i kompakt bitström

12 november 2026. Hostprov på T2D:s preliminära hybrid4x8 och G1. T2L visade att förberedda byteändringar kan skrivas billigt, medan separata checkpoints och blockmasker belastar RIOT-budgeten. Här provas en bitström som skulle kunna ersätta den andra ägarbitkartan, tillsammans med en 23-byte unionbitmap för kollision.

Första stegets riktning följer fönstrets tvingade riktning. Varje senare sväng tar en bit för vänster/höger. En raksidas längd kodas med Elias gamma, som använder en bit för längd ett och tre för längd två eller tre. Rot utan tillväxt kräver noll bitar. Hosttestet kodar om efter varje händelse, avkodar båda rankorna och jämför hela den ordnade vägen. Inkrementell packning, 6502-maskgenerering, bildrutetid och ROM-layout återstår.

| Tillväxtordning | Försök | Godkända tillägg | Kapningar | Högsta kombinerade antal bitar |
|---|---:|---:|---:|---:|
| Slumpad | 64 000 | 58 707 | 4 842 | 104 |
| Prioriterad sväng | 64 000 | 58 406 | 5 561 | 102 |
| Prioriterat rakt steg | 64 000 | 58 853 | 4 547 | 74 |

Alla 192 000 tillstånd gav korrekt avkodning. Största observerade kombinationen var 28+35 celler och 104 bitar, 13 payloadbyte, före gränsmetadata. Delkalkylen 128−66−8−23−4 ger 27 byte före extra metadata och arbetsminne. Samtliga testfall låg inom delkalkylen. Den uppmätta storleken är ett vittne. En enkel övre gräns på två bitar per steg, härledd från gammakostnaden plus svängbit, ger upp till 366 bitar om 183 steg antas över båda rankorna. Det räcker inte för ett kapacitetsbevis. Testet ska därför följas av en korrekt reservväg för eventuell översvämning eller ett strikt G1-tak, samt en 6502-mätning av maskframtagning och tillväxt.

Reproduktion med Python och de oförändrade filerna ur T2E-arkivet:

```sh
python3 bench.py /path/to/t2e > /tmp/t2m.json
cmp results.json /tmp/t2m.json
sha256sum -c SHA256SUMS
```
