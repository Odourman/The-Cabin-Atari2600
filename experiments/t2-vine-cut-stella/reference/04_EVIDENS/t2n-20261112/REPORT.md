# THE CABIN – MAIN XI / T2N: gammaavkodning och suffix på 6502

12 november 2026. Isolerat DASM/py65-prov på T2M:s gammaformat. Två bytejusterade strömmar ligger efter unionbitkartan. En rutinkörning får rankans startoffset, kantantal och en träffcell. Den avkodar från roten och uppdaterar bitkartan från träffen genom suffixet. Testharnessen provar rankorna i ordning och summerar deras 6502-cykler. Slutlig bitkarta, kvarvarande längd/spets och T2G:s blockeringscache jämförs med referensen. Rutinen använder 186 byte kod vid en plan emulatoradress. Formell RAM-/banklayout och spelintegration är öppna.

| Fixtur | Snitt | Avkodning, uppdatering och kollisionscache |
|---|---:|---:|
| 49+18 | 67 | 7 924–11 360 |
| 62+0 | 62 | 11 119–11 703 |
| 28+35 (T2M:s största observerade payload) | 63 | 5 604–12 202 |

Alla 192 snitt och tre missar matchade referensen. Missarna kördes genom strömmarna som funktionsprov. En snabb unionbitmapkontroll kan filtrera dem före avkodning i ett framtida prov. Ingen av de 192 träffarna klarade 1 984-cykelreferensen. CPU-kostnaden för att slå upp ägare i strömmarna och besöka varje cell är för hög trots kompakt payload.

Harnessen räknar rutin- och cachecykler, före anroparens dispatch/metadata, yxans pixel-till-cell-sökning och övrig bildrutearbete. Provet behåller den ursprungliga bitströmmen efter kapning för jämförelse. Att trimma strömmen och underhålla den vid tillväxt ingår ännu inte. Inget hårdvaru- eller TIA/rasterbevis följer av mätningen.

Nästa prov bör arbeta direkt med hela raka segment. Räkna ut om träffcellen ligger inom segmentets rad eller kolumn och bygg borttagningsmask per berört byte, med T2L:s förberedda uppdatering som referens. Ett hostprov kan först jämföra antalet segment och byteändringar på samma fixturer. Mät både maskframtagning och cache på 6502 före slutsats om tidsbudget.

## Reproduktion

Bygg T2F, T2G och T2H–T2K enligt [tidigare bygginstruktion](https://github.com/Odourman/The-Cabin-Atari2600/blob/10752d57e938ce4e4a0e54529ad66d8a00b04aa2/docs/analysis/t2-cut-followup-20261112/REPORT.md). Använd DASM 2.20.14.1, py65 1.2.0 och [T2M](https://github.com/Odourman/The-Cabin-Atari2600/tree/45e77e4296eb581aaf63a0e91bdf5313068816e1/docs/analysis/t2m-20261112).

```sh
sh build.sh /tmp/t2-build
python3 bench.py /path/to/t2e /path/to/t2f /path/to/t2g /path/to/t2h /path/to/t2i /path/to/t2m /tmp/t2-build > /tmp/t2n.json
cmp results.json /tmp/t2n.json
sha256sum -c SHA256SUMS
```
