# THE CABIN – MAIN XI / T2O: kapning per rakt ranksegment

12 november 2026. DASM och py65 på T2N:s tre fixturer. Provet söker träffcell genom intervall per segment, rensar horisontella suffixdelar per bitmapbyte och vertikala delar per rad. Vertikalt krävs också kolumnmatch. Segmenten är förberedda trebyteposter (lägsta cell, högsta cell, riktning) med terminator per ranka. Båda strömmarna provas i ordning tills ägaren identifieras. Den uppdaterade unionbitkartan och T2G:s kollisionscache jämförs med referensen. Alla 192 träffar och tre missar gav rätt resultat.

| Fixtur | Förberedda segmentdata, byte | Sökning, bitkarta och cache, cykler | Inom 1 984 |
|---|---:|---:|---:|
| 49+18 | 77 | 2 046–3 095 | 0/67 |
| 62+0 | 95 | 2 850–4 494 | 0/62 |
| 28+35 | 98 | 1 745–4 004 | 4/63 |

T2N:s motsvarande intervall var 7 924–11 360, 11 119–11 703 och 5 604–12 202. Segmentvis arbete är tydligt billigare, men även färdiga segment missar referensen i 188 fall. Den 220 byte stora provrutinen använder plan emulatorminneslayout och större arbetsbuffert än delkalkylens 27 byte. Gammaavkodning till segment, metadata för ny spets/längd, underhåll vid tillväxt, anropskostnad och rasterintegration tillkommer. Detta är en optimistisk CPU-mätning av den konkreta strategin, utan hårdvarutiming eller F6-kapacitetsbevis.

Nästa tekniska fråga är om en kompakt segmentrepresentation med snabb åtkomst kan undvika att skanna segment på den andra rankan eller på den sida av snittet som inte ska skrivas. Börja med att mäta hur mycket direkt ägaruppslag eller sökning från båda ändar sparar på de 188 överdragna fallen. Betala för representation, tillväxt och komplett bildruta i nästa CPU-kalkyl.

## Reproduktion

Bygg tidigare fragment enligt [T2N](https://github.com/Odourman/The-Cabin-Atari2600/blob/d23fefc0b19651299faf72350d3b237ca67f94e1/docs/analysis/t2n-20261112/REPORT.md). Använd DASM 2.20.14.1 och py65 1.2.0.

```sh
sh build.sh /tmp/t2-build
python3 bench.py /path/to/t2n /path/to/t2e /path/to/t2f /path/to/t2g /path/to/t2h /path/to/t2i /path/to/t2m /tmp/t2-build > /tmp/t2o.json
cmp results.json /tmp/t2o.json
sha256sum -c SHA256SUMS
```
