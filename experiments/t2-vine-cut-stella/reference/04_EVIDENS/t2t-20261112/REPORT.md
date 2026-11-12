# THE CABIN – MAIN XI / T2T: förberedda sektormasker

12 november 2026. Samma 192 snitt som T2S. DASM/py65, två ägarbitkartor och oförändrad T2K-cache. En ranka delas i fasta block om 8, 16, 24 eller 32 ordnade celler. Rutinen tar en redan maskerad första del från snittcellen och hela senare block. Den glesa kodningen använder index och mask per påverkat byte. Den alternativa kodningen väljer minsta payload per block mellan glesa par och tre närvarobyte följda av masker. Bitkartor och cache jämfördes för alla körningar. Ägaren och arbetskartans läge är förberedda, och delblockets mask skapas utanför mätt CPU-kod.

| Fixtur | Minsta lagring för testad blockkodning, båda rankorna | Glesa 32-cellsblock: högsta tid / inom 1 984 | En förhandsammanslagen lista: högsta tid / inom 1 984 |
|---|---:|---:|---:|
| 49+18 | 42 byte | 1 756 / 67 av 67 | 1 643 / 67 av 67 |
| 62+0 | 39 byte | 2 047 / 57 av 62 | 1 902 / 62 av 62 |
| 28+35 | 45 byte | 1 762 / 63 av 63 | 1 745 / 63 av 63 |

Siffrorna för lagring inkluderar två slutmarkörer och utesluter checkpoints, offsetdata och exakt ordning inom blocken. Lagringsminimum gäller minsta av de provade kodningarna, inte den snabbare glesa varianten, och är inget allmänt minimibevis. En ensam unionkarta skulle lämna 27 byte i tidigare delkalkyl. De här blocklistorna ryms därför inte ens om de ersätter den andra ägarbitkartan, medan provets kollisionscache fortfarande förutsätter två kartor. De behöver också kompletteras med ordning för att kunna härleda exakt snitt inom ett block. Den kompaktare kodningen blev långsammare eftersom den går över 23 närvarobitar per tät sektor.

En förhandsammanslagen lista demonstrerar tidsvinsten av en skrivning per påverkat byte. Den lämnar bara 82 cykler mot referensen i det längsta uppmätta fallet, före framtagning av listan, ägaruppslag, styrkod, spets/längd och övrigt arbete. 83 byte maskapplikationskod användes i plan emulatorminneslayout. Sektordata, delmasker, listslagning och underhåll vid tillväxt mättes inte på CPU. Det finns inget F6- eller NTSC-klartecken.

Fortsatt prov bör undvika att hålla både full bitmap och permanenta sektormasker. Undersök om rangordning eller segment kan avkodas direkt till en bytevis ström utan hel mellanbuffert. Sök kostnaden för framtagning av delmasken och för att hålla ordningen vid tillväxt. T2T ger en mätt jämförelsepunkt för detta och motiverar att avföra just de provade permanenta sektorlistorna i nuvarande RAM-layout.

## Reproduktion

Bygg beroenden enligt T2S. Använd DASM 2.20.14.1 och py65 1.2.0.

```sh
sh build.sh /tmp/t2-build
python3 bench.py /path/to/t2s /path/to/t2r /path/to/t2q /path/to/t2o /path/to/t2n /path/to/t2e /path/to/t2f /path/to/t2g /path/to/t2h /path/to/t2i /path/to/t2m /tmp/t2-build > /tmp/t2t.json
cmp results.json /tmp/t2t.json
sha256sum -c SHA256SUMS
```
