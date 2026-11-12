# THE CABIN – MAIN XI / T2Q: fyrabytes ägarsammanfattning

12 november 2026. Provisorisk hybrid4x8/G1. En bit för varje område som en ranka kan uppta. Tillväxt sätter biten. Partiella snitt behåller överskottet och tomkapning nollställer rankans sammanfattning. För en faktiskt upptagen träffcell är en enda kandidat en säker ägare. Två kandidater kräver exakt reservsökning. Invarianten gäller om tillväxt uppdaterar sammanfattningen före nästa läsning.

128 deterministiska tillväxthistorier med 128 000 händelser, varav 9 912 snitt. Avlästa fördelningar är arbetslastberoende.

| Indelning | RIOT-byte, båda rankorna | Unik med kvarhållna bitar | Unik med exakt sammanfattning |
|---|---:|---:|---:|
| Rader | 4 | 2 376 | 5 421 |
| Kolumner | 6 | 3 691 | 6 456 |
| 4×4 | 4 | 6 132 | 9 557 |
| 3×5 | 4 | 7 253 | 9 739 |
| 5×3 | 4 | 7 142 | 9 674 |

Vald kandidat är 3×5, 73,2 procent direkta ägarval med kvarhållna bitar. Exakt omräkning är bara jämförelsedata. DASM/py65-provet för 3×5 mätte uppslag 32–34 cykler och tillväxtuppdatering 22 cykler inklusive RTS, före JSR. Alla 736 uppslagsfall och 368 tillväxtfall verifierades. Koden är 58 byte med två ROM-tabeller om 184 byte vardera. Provet omfattar uppslag och bitsättning, före unionens träffkontroll och en eventuell reservsökning. De 2 659 tvetydiga snitten i hostprovet visar varför reservvägen och dess worst-case måste ingå i ett beslut. CPU-kostnaden för att upprätthålla exakta områdesbitar efter partiell kapning har inte mätts.

Nästa prov bör ersätta T2P:s medlemskapsbitmap med denna sammanfattning och köra både unik och tvetydig träff från samma fixtur. Behåll rankordningen som korrekt reservsökning och mät total kostnad inklusive val och uppdatering. Separat behöver segmentdata bli kompakta nog för RIOT.

## Reproduktion

Använd T2E:s extraherade Pythonfiler, DASM 2.20.14.1 och py65 1.2.0.

```sh
python3 bench.py /path/to/t2e > /tmp/t2q-host.json
dasm summary.asm -f3 -o/tmp/summary.bin -s/tmp/summary.sym
python3 cpu.py /path/to/t2e /tmp > /tmp/t2q-cpu.json
cmp results.json /tmp/t2q-host.json
cmp cpu-results.json /tmp/t2q-cpu.json
sha256sum -c SHA256SUMS
```
