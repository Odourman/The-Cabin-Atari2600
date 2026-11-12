# THE CABIN – MAIN XI / T2F: kapning och kollisionscache på 6502

11 november 2026. T2-analys på preliminär hybrid4x8, H12/V16. **FAIL för den provade kombinationen vid 1 984-cykelreferensen. T2 är INCONCLUSIVE.**

## Källor och reproduktion

- T1B:s [villkorliga geometribevis](https://github.com/Odourman/The-Cabin-Atari2600/blob/06efcce65f5f665b5c4df3ce37ee93f6fa6a195b/docs/analysis/t1b-20261111/PROOF.md).
- T2E:s [rapport och ingångsdata](https://github.com/Odourman/The-Cabin-Atari2600/tree/c9cb90a3499dc2aed586c6627cdc53b8bb4ae976/docs/analysis/t2-20261111), [evidens-ZIP](https://drive.google.com/file/d/1EUfH7YgwoMJJHR6edhYU3q1mvvDYsKSh/view).
- Det migrerade T2E-arkivets interna SHA256SUMS verifierades. Använd de två oförändrade Pythonfilerna därifrån. Befintlig F6-minneslayout och 488-byte bankmarginal kommer från T2C/T2E och den historiska F6-basen `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`.

```sh
python3 -m pip install py65==1.2.0
sh build.sh /tmp/cabin-t2f-opcodes
python3 bench.py /path/to/extracted-t2e /tmp/cabin-t2f-opcodes > /tmp/cabin-t2f-results.json
cmp results.json /tmp/cabin-t2f-results.json
sha256sum -c SHA256SUMS
```

DASM 2.20.14.1 och py65 1.2.0. DASM:s bytes jämfördes med py65-assembleringen och kördes sedan i py65:s NMOS 6502-emulator. Cykler räknas från rutinstart till slutetikett. T2E:s egen kod kördes byteidentiskt i samma CPU, inklusive BRK:s sju cykler för historisk jämförbarhet. Det inkluderade 97-snittstestet reproducerade samtliga extrema intervall i T2E. CPU-provet använder plana minnesadresser. TIA, RIOT-timer, kassettbankning, Atari-raster och hårdvara saknar mätning.

## Representation och uppdatering

En 23-byte unionbitmap och en gemensam pool om 46 byte med två bits föregångarriktning per cell. Rankorna växer i poolen från var sin ände. Kapning börjar på känd spets för känd ägare, rensar till och med träffcellen och publicerar ny spets och längd. Kapning av roten ger tom ranka med spets FF. De gamla riktningsbitarna utanför den logiska längden behöver aldrig läsas. Vid återväxt måste de berörda två bitarna skrivas över utan att ändra andra rankans eventuella bitar i samma byte. Växtrutinen är en framtida del av analysen.

Logisk bildkälla efter kapning är bitmap + de nya spetsarna. Båda jämfördes med en ordnad referens efter varje kapning. En konsument får läsa dem först när transaktionen slutförts. En separat CPU-rutin räknar sedan om GirlBlock (fyra riktningsbitar) och MonsterBlock (en per monster) från aktuella pixelkoordinater och bitmap. Den mäter tre horisontella respektive fyra vertikala sampelpunkter per remsa, inklusive ändpunkten, så varje överlappande cellband täcks även i 4-pixelraden. 51 798 remsfrågor över samtliga 8 633 aktörsankare i 49+18-vittnet jämfördes med oberoende rektangelöverlapp. Fångst, stun-logik, hälsa/aktivering och grace är ännu utanför den mätta rutinen. Det här provet använder de riktningar som anroparen lämnar.

## CPU-resultat

| Test | Snitt | Kapning + blockeringscache | Över 1 984 |
|---|---:|---:|---:|
| T1-vittne, 15 + 15 | 30 | 2 400–3 792 | 30 |
| T2E-vittne, 49 + 18 | 67 | 2 133–7 023 | 67 |
| Längre G1-vittne, 62 + 0 | 62 | 1 961–8 253 | 61 |
| Två rotkapningar före cache, båda ordningarna för 15+15 och 49+18 | 4 | 4 996–8 523 | 4 |

På 49+18-vittnet gav T2E 2 620–8 361 CPU-cykler; ny kapning ensam 111–4 620. I 62+0-fallet kostar kapning vid djup 1 5 818 cykler och cache 2 435. Rotkapningen ensam kostar 5 850 i samma vittne. Vid 140 av 159 enskilda snitt skulle en oförändrad cache ha gett minst en gammal blockeringsbit. En kort kapning med cache kan gå under referensen men lämnar liten tid åt övriga arbetsuppgifter. 62 celler är en laglig konstruktion från G1-tillväxt i seed-sökning, utan global maximalitetsgaranti. 184 tillåtna cellpositioner begränsar den gemensamma poolen utan godtycklig spelgräns.

## F6-budget och återstående integration

- 73 byte beständigt för bitmap, riktningspool, två spetsar och två längder. Provets totala namngivna arbetsytor är 96 byte inklusive dessa 73, med möjlighet att återanvända befintliga aktörsparametrar och scratch. Cacheanrop använder upp till 4 stackbyte i testet, före anroparens egen stack.
- Om det historiska sammanhängande blocket `$80..$C1` på 66 byte och den historiska 8-byte stackreserven behålls, blir redan 73 + 66 + 8 = **147 byte** före ytterligare rankmetadata, grace och scratch. Detta utesluter en direkt inpassning i den layouten. En alternativ F6-layout är ännu oprövad.
- 85 + 194 byte kod, 1 104 byte kapningstabeller, 512 byte pixelindex och 42 byte täta småtabeller. Totalt 1 937 byte men de valda sidjusterade adresserna spänner 3 120 byte från F000 till FC2F inklusive. Detta förbrukar mer än den historiska bankmarginalen före integration. Bankplacering och tabellåteranvändning återstår.
- Yxans sökning/ägarval, verklig frameordning, raster-/kernelkonsumtion, fångst/frigörelse och per-ranka grace, tillväxt och full worst-case saknar integrerat bevis. TV-standard, mapper och spelregler följer gällande beslut. Två avsiktliga rotkapningar är en belastningsfixtur och visar kostnad för två terrängmutationer före samma cacheläsning.

**Nästa T2-prov:** Behåll unionbitmap som gemensam bild- och kollisionskälla. Benchmarka först en billigare remsrutin som går direkt från pixelkoordinater till bitkartans byte och mask, med varje berört band läst en gång. Nuvarande dynamisk cache kostar ensam upp till 2 589 cykler i kapningsfallen, så förbättrad kapning kan annars inte rädda timerbudgeten. Återanvänd 51 798 remsfrågor och de två långvittnena som regressionsunderlag.

Utvecklarens reproducerbara isolerade analys. Oberoende Verification och godkännande av full F6/NTSC förblir öppna.
