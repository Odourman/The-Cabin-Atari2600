# THE CABIN – MAIN XI / T2L: vad bitkarteskrivningen kostar

12 november 2026. Samma 159 snitt, positioner och kollisionsriktningar som T2K. T2K:s kollisionskod byggd med DASM 2.20.14.1. Testet exekverar för varje snitt ett separat, py65-assemblerat fragment på py65 1.2.0 (NMOS 6502).

## Förberedd uppdatering

Pythonreferensen levererar ägare, ny spets, ny längd och byteändringar i förväg. CPU-fragmentet nollställer helt borttagna byte och maskar byte där några celler ska ligga kvar. Det uppdaterar ägare, spets och längd, och T2K:s oförändrade kollisionskod körs efteråt. Båda kartorna, spetsarna, längderna och kollisionsresultaten kontrolleras. Det här är ett mätprov av förberedd uppdatering. Sökning, framtagning av maskerna, loop-/tabellkostnader för en generell uppdaterare och övrig bildrutearbete tillkommer.

| Fixtur | Ändrade bitmapbyte, max | Skrivning + metadata, max | Skrivning + T2K-cache, max | Minsta kvar till 1 984 |
|---|---:|---:|---:|---:|
| 15+15 | 10 | 57 | 1 265 | 719 |
| 49+18 | 18 | 81 | 1 286 | 698 |
| 62+0 | 22 | 111 | 1 324 | 660 |

Alla 159 slutlägen matchade referensen. Resultatet avgränsar varför långa snitt är dyra i T2K. En enskild bitmapbyte kan hålla flera av cellerna som försvinner och skrivs bara en gång i detta prov. Den generella algoritmens arbete för att hitta och samla rätt bitar dominerar. Den minsta kvarvarande tiden på 660 cykler är en referens före andra arbetsuppgifter, med färdiga maskdata.

## Checkpoints och blockmasker

- En byte per checkpoint (cellnummer), implicit rot, och block om åtta celler kräver åtta byte på 49+18 och sju på 62+0. Båda överstiger den preliminära fyrabytesmarginalen från T2K. En checkpoint anger ett läge längs vägen och ger ingen färdig mask.
- Block om 16 celler behöver fyra respektive tre checkpointbyte på dessa två fixturer. De observerade blocken kan spänna upp till tio bitmapbyte. Att sätta samman rätt borttagningsmask för ett block återstår.
- En rak gles kodning med ett bytepar (byteindex, mask) per block och berört byte kräver 58 respektive 60 maskbyte för 16-cellsblock, före checkpoints och blockpekare. Den kodningen är inte en rimlig komplettering till T2K:s kalkyl. Det här är lagringsmått för testvägarna och en viss kodning, utan allmänt minimibevis.

Välj bort en fristående tät checkpointlista som huvudspår. Behåll mätningen som mål för en representation som kan leverera maskerna direkt. Utvärdera en ordnad representation som kan ersätta befintliga kartbyte, med kostnad för tillväxt och för raster-/kollisionsläsning. F6/NTSC förblir öppet.

## Reproduktion

Bygg T2F, T2G och T2H–T2K enligt [föregående rapport](https://github.com/Odourman/The-Cabin-Atari2600/blob/10752d57e938ce4e4a0e54529ad66d8a00b04aa2/docs/analysis/t2-cut-followup-20261112/REPORT.md). Med py65 1.2.0 installerat:

```sh
python3 bench.py /path/to/t2e /path/to/t2f /path/to/t2g /path/to/t2h /path/to/t2i /path/to/t2k /path/to/binaries > /tmp/t2l.json
cmp results.json /tmp/t2l.json
sha256sum -c SHA256SUMS
```
