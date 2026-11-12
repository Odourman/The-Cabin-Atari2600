# THE CABIN – MAIN XI / T2W: första RIOT-livstidsgranskningen

12 november 2026. Underlag är T2V:s byteidentiskt återskapade historiska F6-bygge, källankare `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`. Skriptet listar symboliska referenser i assembler och genererade includes.

PrevX, PrevXFrac, PrevY och PrevYFrac skrivs i InputLine-området och läses vid gångposesvalet före PoseReady. Inga andra symboliska referenser hittades. V0–V2 används i vines.inc. V3 används dessutom som färg mellan AfterVines och rasterkoden i raster_mid.inc. Dessa användningsområden pekar på fyra möjliga överlagringar mellan rörelsefasen och senare rank-/rasterarbete.

| Direkt ersättningskalkyl | Utan överlagring | Om fyra byte kan överlagras |
|---|---:|---:|
| Två ägarbitkartor | 138 | 134 |
| Gemensam bitmap | 115 | 111 |
| Gemensam bitmap med fyrabytes ägarfilter | 119 | 115 |

Kalkylen behåller åtta stackbyte och fyra spets-/längdbyte. Vid en fungerande överlagring blir det preliminära restutrymmet 13 byte för gemensam bitmap med ägarfilter, före ytterligare arbetsminne och metadata. Två fulla ägarbitkartor överskrider fortfarande RIOT med sex byte i denna kalkyl. Symbolinventeringen bevisar inte frånvaro av indexerade alias eller läsning före skrivning på alla grenar. Någon sammanslagen RAM-layout eller modifierad ROM har inte byggts.

Nästa T2-prov ska kontrollera skrivning före läsning för tilltänkta överlagringar och utvärdera ordnad gruppinvalidering under en explicit 128-byte-plan. T2V:s gemensamma karta förblir RAM-baslinje. T2V:s cellvisa kapning behöver ersättas innan den blir en integrationskandidat.

```sh
python3 audit.py /path/to/historical-f6/src > /tmp/t2w.json
cmp results.json /tmp/t2w.json
sha256sum -c SHA256SUMS
```
