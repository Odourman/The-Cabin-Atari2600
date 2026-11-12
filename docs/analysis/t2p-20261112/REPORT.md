# THE CABIN – MAIN XI / T2P: direkt ägaruppslag och sökning från spetsen

12 november 2026. T2O:s 192 träffar och tre missar, med DASM 2.20.14.1 och py65 1.2.0. Provet använder samma förberedda segmentposter och unionbitmap som T2O samt en 23-byte medlemskapsbitmap för ranka 1. Ägarsökningen kostar verkliga 6502-cykler. Båda bitmaparna uppdateras vid kapning och jämförs med referensen. Blockeringsmaskerna verifieras med T2G:s rutin. Båda varianterna gav rätt slutläge på alla testade indata.

| Fixtur | T2O inom 1 984 | Direkt ägare, rot först | Direkt ägare, spets först | Spets först, högsta cykeltid |
|---|---:|---:|---:|---:|
| 49+18 | 0/67 | 12/67 | 30/67 | 3 998 |
| 62+0 | 0/62 | 0/62 | 13/62 | 5 875 |
| 28+35 | 4/63 | 3/63 | 22/63 | 4 118 |

Spetsgång uppdaterar distala segment direkt och slutar vid träffcellen. Den klarade 65 av 192 snitt, varav 61 låg över referensen i T2O. Rotgång klarade 15 av 192, varav 12 låg över referensen i T2O. Jämförelsen med T2O inkluderar både ägaruppslag och det extra arbetet med att underhålla medlemskapsbitkartan. Jämförelsen mellan T2P-varianterna isolerar traverseringsordningen. Den största cykeltiden ökar med spetsgång, så det förbättrade utfallet för korta suffix stänger inte worst-case-frågan.

Vardera rutinen är 264 kodbyte. Beräknad plats för kartorna, historiskt variabelblock och stack är 120 byte redan före spets-/längdpar, scratch och segmentdata. De förberedda posterna tar ytterligare 77–98 byte. Plan emulatorminneslayout och färdiga poster är förutsättningar för mätningen. Ändring av spets-/längdmetadata, komprimerad lagring, tillväxt, yxans träffval och rasterintegration ingår ännu inte.

Nästa T2-prov bör ta bort behovet av en full extra ägarbitmap. Börja med att pröva om små, konservativa områdessammanfattningar per ranka kan ge ett säkert direktval i tillräckligt många fall. Överlappande sammanfattningar måste ha en exakt reservväg. Mät träffandel, lagringskostnad, uppdateringskostnad och verkliga 6502-cykler innan ett val görs.

## Reproduktion

Bygg tidigare fragment enligt [T2O](https://github.com/Odourman/The-Cabin-Atari2600/blob/ac9330668b70383ee41b9b6206ed798bdba96d49/docs/analysis/t2o-20261112/REPORT.md).

```sh
sh build.sh /tmp/t2-build
python3 bench.py /path/to/t2o /path/to/t2n /path/to/t2e /path/to/t2f /path/to/t2g /path/to/t2h /path/to/t2i /path/to/t2m /tmp/t2-build > /tmp/t2p.json
cmp results.json /tmp/t2p.json
sha256sum -c SHA256SUMS
```
