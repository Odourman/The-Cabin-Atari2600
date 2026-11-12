# THE CABIN – MAIN XI / T2S: bygg om endast den träffade rankans prefix

12 november 2026. Samma 192 snitt på 49+18, 62+0 och 28+35 som i T2R. DASM och py65. Ägaren är given. Två separata ägarbitkartor och T2K:s oförändrade kollisionscache används i båda varianterna. Prefixrutinen tömmer bara den träffade rankans bitmap och målar det kvarvarande prefixet från förberedda raka segment. Suffixrutinen använder samma segmentsnitt från spetsen och rensar den distala delen. Alla 384 körningar matchade bitkartorna och kollisionscachen, och den orörda rankans karta kontrollerades byte för byte.

| Fixtur | Prefix inom 1 984 | Suffix inom 1 984 | Efterhandsval inom 1 984 | Efterhandsval, högsta tid |
|---|---:|---:|---:|---:|
| 49+18 | 32/67 | 35/67 | 55/67 | 2 348 |
| 62+0 | 9/62 | 14/62 | 23/62 | 3 333 |
| 28+35 | 13/63 | 29/63 | 42/63 | 2 487 |

Rotkapning av den långa rankan på 62+0 tog 1 152 cykler med prefix och 4 761 med suffix, inklusive cache. Kort bevarad väg är alltså en användbar snabbväg även med komplett utrensning av den träffade kartan. Efterhandsvalet är däremot en optimistisk jämförelse mellan två mätta implementationer. 72 av 192 snitt överskrider redan referensen även där. En billig tänkbar väljare baserad på Manhattanavstånd till rot och spets valde varianter som tillsammans klarade 112 av 192 före väljarens CPU-kostnad. Den var som mest 4 107 cykler på 62+0-fixturen.

Rutinernas CPU-mätning börjar efter ägarval och val av arbetsbitmap. Provet använder förberedda segmentposter, plan emulatorminneslayout och har ingen kod för att byta verkliga ägarpekare, uppdatera spets-/längdmetadata, trimma segmenten eller hantera tillväxt och faktisk rastertid. 1 984 cykler är den historiska referensen.

Nästa prov bör mäta ett representativt mittsnitt med sektionsvisa färdiga masker och räkna på om sådana maskdata kan ersätta någon annan representation. T2L:s enkla extra masklista var för stor för fyra fria byte. Prefix/suffix-val i T2S fungerar som jämförelsetak för nyttan av att enbart välja traverseringsriktning inom just dessa två implementationer.

## Reproduktion

Bygg tidigare fragment enligt T2R och dess källor. Använd DASM 2.20.14.1 och py65 1.2.0.

```sh
sh build.sh /tmp/t2-build
python3 bench.py /path/to/t2r /path/to/t2q /path/to/t2o /path/to/t2n /path/to/t2e /path/to/t2f /path/to/t2g /path/to/t2h /path/to/t2i /path/to/t2m /tmp/t2-build > /tmp/t2s.json
cmp results.json /tmp/t2s.json
sha256sum -c SHA256SUMS
```
