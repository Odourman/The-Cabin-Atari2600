# THE CABIN – MAIN XI / T2H–T2K

12 november 2026. DASM 2.20.14.1 och py65 1.2.0 NMOS 6502. Isolerad mätning på T2G:s preliminära hybrid4x8/G1. Ingången är en utpekad träffcell eller en miss. Pixel-till-träffcell och yxans fulla geometri ingår ännu inte.

## Utfall och motiv

- **T2H, återbyggnad från packade rankprefix.** Mäter ägar-/djupsökning på CPU före både återbyggnad och den gamla baklängesrensningen. Återbyggnad är bra nära roten om andra rankan är tom. Exempel 62+0, snittdjup 1: 1 386 cykler med återbyggnad mot 6 883 med rensning, inklusive sökning och cache. Samma djup vid den långa rankan i 49+18 tar 3 414 cykler med återbyggnad. Att återrita den orörda rankan och söka igenom rankor i ordning gör metoden olämplig som generell lösning. Bästa metod vald i efterhand klarar 4 av 159.
- **T2I, två ägarbitkartor.** En 23-byte bitmap per ranka ger direkt ägarsökning. Kollisionsrutinen OR:ar dem vid läsning. En rotkapning tömmer bara den berörda kartan. Övriga snitt går från spetsen, där varje kvarvarande föregångare är entydig enligt G1:s inducerade kardinalkedja. Två rotkapningar följda av cacheuppdatering tog 1 425 cykler. Utanför roten blev per-cellssökningen dyr.
- **T2J, direkt kapning vid fönstret.** De två första stegen från varje rot är tvingade av kartans kardinalgrannskap. Ett upptaget tredje steg från samma ägare, bland tre möjliga grannar, måste direkt följa den tvingade cellen för att G1-kedjan ska förbli inducerad. Kodfragmentet återskapar exakt det prefixet utan att läsa resten. Alla 20 snitt på djup 0–3 i de tre lång-/referensfixturerna höll sig inom 1 490 cykler. Ytterligare sex fall täcker varje tredje steg från båda fönstren. Djupare snitt använder T2I:s baklängesgång. T2J ligger på plan emulatoradress $8000 i detta jämförelseprov.
- **T2K, kompaktare ROM-tabeller.** Samma kapningsprincip som T2J. Byter ut 522 horisontella tabellbyte mot 174 kolumnbyte och 48 maskbyte. Återanvänder den befintliga inverterade cellmasken och frigör ytterligare 184 byte. Tabellen för stående remsors slutrad ligger kvar. Sparar totalt 484 tabellbyte. Sammanlagd kod växer en byte, så nettobesparingen är 483 byte. Lägger kapningskoden i $FE00–$FF4F före det historiska stubområdet vid $FF80, i en isolerad layout med cache vid $FA00. Bankintegrationen med resten av spelet är fortfarande öppen.

| Variant | Enkla snitt inom 1 984, av 159 | Högsta tid, enkelt snitt | Högsta tid, dubbel rotkapning |
|---|---:|---:|---:|
| T2H, återbyggnad | 4 | 15 172 | Ej mätt |
| T2I, två bitkartor | 36 | 9 018 | 1 425 |
| T2J, även nära fönster | 49 | 8 722 | 1 466 |
| T2K, kompakta tabeller | 48 | 9 009 | 1 480 |

T2K:s högsta tid för djup 0–3 var 1 541 cykler. T2I–K upprepade 865 missfall vardera och fyra dubbla rotkapningar. Alla jämförda bitkartor, längder, spetsar och blockeringsvärden stämde med referensen. T2K jämförde dessutom 51 798 kollisionsremsor med rektangelreferensen. Mätningarna inkluderar ägarsökning, snitt och cache. Spetsarnas raster, faktisk bildruta, fångst och grace ingår fortfarande inte. Djup 0 är rotcellen. 62 celler är en testad konstruktion och ingen bevisad maxlängd.

## Minnesbedömning och beslut inom T2

Två bitkartor plus spetsar och längder kräver 50 beständiga byte, en besparing om 23 mot den packade varianten. Med det gamla sammanhängande blocket på 66 byte och stackreserven på åtta blir delkalkylen 124 av 128 byte, före eventuell ny metadata och ytterligare scratch som inte kan överlagras. Det visar varför tvåkartorsrepresentationen förtjänar fortsatt mätning och varför en komplett RIOT-layout fortfarande krävs.

Behåll T2K som jämförelsebas för ägaruppslag, rotkapning och cache. T2J är jämförelsebas där cykler väger mer än ROM-plats. Varken T2H:s generella återbyggnad eller T2K:s linjära rensning bör ligga till grund för integration med ett bevarat 1 984-cykelfönster. Nästa tekniska hypotes bör begränsa antalet besökta celler vid långa snitt och samtidigt räkna in kostnaden för index vid tillväxt. En ny spelregel, mapper eller spel-ROM följer först efter separat uttryckligt beslut.

## Reproduktion

Kör från denna katalog med sökvägar till T2E:s extraherade Pythonfiler samt GitHub-katalogerna för T2F och T2G. T2F är vid `124a6c924510069b7383765c3855386fad7f0215` och T2G vid `fa6b6feecadd55914f2d3a4d1fd839ceec33ccba`. Sätt DASM vid behov.

```sh
python3 -m pip install py65==1.2.0
sh /path/to/t2g/build.sh /path/to/t2f /tmp/t2-followup
for variant in h i j k; do sh "t2$variant/build.sh" /tmp/t2-followup; done
python3 t2h/bench.py /path/to/t2e /path/to/t2f /path/to/t2g /tmp/t2-followup > /tmp/t2h.json
cmp t2h/results.json /tmp/t2h.json
for variant in i j k; do
    python3 t2i/bench.py /path/to/t2e /path/to/t2f /path/to/t2g t2h /tmp/t2-followup "$variant" > "/tmp/t2$variant.json"
    cmp "t2$variant/results.json" "/tmp/t2$variant.json" || exit
done
sha256sum -c SHA256SUMS
```
