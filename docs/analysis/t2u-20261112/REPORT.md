# THE CABIN – MAIN XI / T2U: kompakta segment till direkta bitmapmasker

12 november 2026. T2S:s 192 snitt med given ägare, given träffcell och separat bitmap för varje ranka. Ett byte per rakt segment (två riktningsbitar, sex längdbitar). Rutinen läser segment från spetsen och räknar själv ut ändpunkterna. Horisontella intervall skrivs bytevis och vertikala per berörd rad. Ingen full mellanbuffert för masker. 331 byte DASM-kod i plan py65-mätlayout. Alla 192 bitmap- och cachefall verifierades, inklusive den andra rankans orörda bitmap.

| Fixtur | Segmentdata för båda rankorna | Sökning, skrivning och T2K-cache | Inom 1 984 |
|---|---:|---:|---:|
| 49+18 | 27 byte | 1 302–4 707 cykler | 17/67 |
| 62+0 | 33 byte | 1 098–7 468 cykler | 11/62 |
| 28+35 | 34 byte | 1 088–5 004 cykler | 13/63 |

Denna kodning minskar lagring från T2O:s 77–98 byte, men överstiger den optimistiska 27-byte-kalkylen i två fall redan före metadata, och mätningen använder dessutom två bitmapar. Ändpunktsräkning på CPU gör rutinen dyrare än T2S:s förberedda tresbytessegment. 151 av 192 fall överskrider timerreferensen. Ägaruppslag, byte av arbetsbitmap, uppdatering av spets/längd och komprimerad ström, tillväxt och rastertid tillkommer. De 27–34 byten är testade värden och saknar global övre gräns.

Slutsats: denna konkreta direktavkodning bör avföras för worst-case inom nuvarande layout. Jämför alternativa representationer mot hela kedjans uppmätta kostnad och en explicit fysisk F6-layout innan fler isolerade optimeringar prioriteras.

## Reproduktion

Bygg tidigare fragment enligt [T2S](https://github.com/Odourman/The-Cabin-Atari2600/blob/0f6390975c58f4390ba383dd0bd616646cba6598/docs/analysis/t2s-20261112/REPORT.md). Använd DASM 2.20.14.1 och py65 1.2.0.

```sh
sh build.sh /tmp/t2-build
python3 bench.py /path/to/t2s /path/to/t2r /path/to/t2q /path/to/t2o /path/to/t2n /path/to/t2e /path/to/t2f /path/to/t2g /path/to/t2h /path/to/t2i /path/to/t2m /tmp/t2-build > /tmp/t2u.json
cmp results.json /tmp/t2u.json
sha256sum -c SHA256SUMS
```
