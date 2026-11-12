# THE CABIN – MAIN XI / T2G: kollisionsremsor direkt från bitkartan

12 november 2026. Isolerat T2-prov i preliminär hybrid4x8/G1. **Kollisionsdelen är snabbare i alla kapningsfall. Kapning plus kollision överskrider fortfarande den tidigare 1 984-cykelreferensen i långfallen.**

## Vad som mättes

Samma anropsgränssnitt, rankdata, kapningskod och fixturer som [T2F](https://github.com/Odourman/The-Cabin-Atari2600/tree/124a6c924510069b7383765c3855386fad7f0215/docs/analysis/t2f-20261111). En stående 12-pixelsremsa går genom berörda kartband och läser cellens bit en gång per band. En liggande 8-pixelsremsa läser högst två bitmapbyte med förberäknade masker. Fönsterrader med en enda tillåten cell har egen gren. Förändringen går från samma uppdaterade bitmap till samma fyra GirlBlock-bitar och de två MonsterBlock-värdena.

DASM 2.20.14.1 assemblerade kodfragmenten. Bytes kontrollerades mot py65-assembleringen och kördes i py65 1.2.0 (NMOS 6502). Samtliga 163 T2F-tider efter kapning reproducerades exakt innan jämförelsen. Mot T2F och en separat rektangelreferens kontrollerades samtliga 159 enkla kapningsfall, fyra dubbelkapningsfall och 51 798 remsfrågor på 49+18-vittnet. Dessutom kontrollerades 38 800 enskilda remsor (fyra riktningar för x=28..124, y=46..145) genom att observera de faktiska AND-maskerna vid bitkarteläsning på tom karta och jämföra hela bitmängden med rektangelöverlapp. Inga dubbellästa bitar förekom. Max tre läsningar per stående remsa och två per liggande remsa.

| Fixtur | Fall | T2F cache, max | T2G cache, max | T2G kapning + cache, intervall | Över 1 984 med T2G |
|---|---:|---:|---:|---:|---:|
| 15+15 celler | 30 | 2 589 | 1 071 | 930–2 261 | 9 |
| 49+18 celler | 67 | 2 491 | 1 071 | 1 031–5 492 | 45 |
| 62+0 celler | 62 | 2 535 | 1 073 | 928–6 722 | 49 |
| Två rotkapningar | 4 | 2 190 | 728 | 3 534–7 061 | 4 |

På den separata 8 633-ankarkörningen med 49+18 celler sjönk högsta cachetiden från 2 599 till 1 265 cykler. Det är högsta observerade värdet för den körningens aktörspositioner och monsterriktningar, utan bevis för global worst-case. Enkla kapningar som klarade referensen ökade från 1 till 56 av 159. Referensen är ett historiskt timerkvantum före andra speluppgifter. Raster, TIA/RIOT, fångst, grace och faktisk NTSC-bildruta ligger utanför provet.

## Minneskostnad

273 byte cachekod (+79 mot T2F) och 806 extra ROM-tabellbyte i mätbilden, totalt +885 byte. De extra tabellerna består av 522 byte för liggande remsor, 100 byte för stående remsors slutrad och 184 byte för positiva cellmasker. Samma namngivna RIOT-arbetsytor som T2F. Cacheanropets interna stackdjup sjunker från fyra till två byte i kodfragmentet. Den packade rankrepresentationens tidigare 147-byte minneskalkyl gäller fortfarande med historiskt variabelblock och stackreserv. Provets tabellplacering är en isolerad mätlayout. Bankintegration och faktisk tillgänglig ROM/RAM är öppna.

## Reproduktion

Använd T2F vid ovanstående commit och oförändrade Pythonfiler ur [T2E-arkivet](https://drive.google.com/file/d/1EUfH7YgwoMJJHR6edhYU3q1mvvDYsKSh/view). Kör i katalogen för T2G.

```sh
python3 -m pip install py65==1.2.0
sh build.sh /path/to/t2f /tmp/cabin-t2g
python3 bench.py /path/to/extracted-t2e /path/to/t2f /tmp/cabin-t2g > /tmp/cabin-t2g-results.json
cmp results.json /tmp/cabin-t2g-results.json
sha256sum -c SHA256SUMS
```

**Nästa T2-prov:** Mät kapning nära roten med återbyggnad av den kvarvarande bitkartan från de båda bevarade rankprefixen. Börja med 62+0 och 49+18, jämför mot baklänges rensning och ta med kostnaden för att hitta rätt ranka och snittdjup. T2 som helhet är fortsatt öppen.
