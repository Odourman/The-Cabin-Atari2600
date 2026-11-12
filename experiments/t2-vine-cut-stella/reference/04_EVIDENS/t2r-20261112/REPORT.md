# THE CABIN – MAIN XI / T2R: ägarfilter och exakt reservsökning

12 november 2026. Samma 192 träffar och förberedda raka segment som T2O–T2P. T2Q:s fyrabytesfilter körs i py65 med DASM-assemblerad kod. Om ägaren är unik körs kapning från spetsen på den rankan. Vid tvetydighet används T2O:s exakta rotsökning. Bitkarta och blockeringsmasker jämförs med referensen. Reservvägen körs även för varje träff med avsiktligt överlappande konservativa bitar.

| Fixtur | Direkt ägare vid exakt sammanfattning | Inom 1 984 cykler | Högsta cykeltid | Högsta tid med tvingad reservväg |
|---|---:|---:|---:|---:|
| 49+18 | 67/67 | 37/67 | 3 196 | 3 128 |
| 62+0 | 62/62 | 15/62 | 4 744 | 4 527 |
| 28+35 | 58/63 | 32/63 | 3 813 | 4 037 |

84 av 192 träffar ryms i referensfönstret med exakt initierade sammanfattningar. Det är en optimistisk jämförelse. T2Q:s tillväxthistorier visade att kvarhållna bitar ökar tvetydigheten. Rutinerna mäts var för sig och summeras. Dispatch, beräkning av nya segment- och spets-/längdmetadata, uppdatering av sammanfattning efter snitt och faktisk bildruta tillkommer. Segmentposterna ligger i plan emulatorminneslayout. Att ge två kandidater väljer en säker reservväg även vid gamla sammanfattningsbitar. Den största cykeltiden kvarstår även när ägaren redan är entydig.

Nästa tekniska prov bör därför angripa kostnaden för långa suffix direkt. Jämför en representation som kan uppdatera hela bytegrupper mot en representation som kan återskapa korta bevarade prefix utan att läsa den andra rankan. Ta med RAM, tillväxt, bytejustering och det förra snittets effekt på nästa.

## Reproduktion

Bygg tidigare fragment enligt T2O och T2Q. Använd DASM 2.20.14.1 och py65 1.2.0.

```sh
sh build.sh /path/to/t2q /tmp/t2-build
python3 bench.py /path/to/t2q /path/to/t2o /path/to/t2n /path/to/t2e /path/to/t2f /path/to/t2g /path/to/t2h /path/to/t2i /path/to/t2m /tmp/t2-build > /tmp/t2r.json
cmp results.json /tmp/t2r.json
sha256sum -c SHA256SUMS
```
