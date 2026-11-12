# THE CABIN – MAIN XI / T2V: F6-budget och sammanhängande kapningsprov

12 november 2026. Uppföljning av T2L–T2U. Historisk F6-prototyp och isolerade DASM/py65-rutiner redovisas på skilda evidensnivåer.

## Den befintliga F6-budgeten

Det oförändrade originalpaketet i MAIN IX/13A3 byggdes om i en tillfällig arbetskatalog med DASM 2.20.14.1. Före och efter matchade den 16 384 byte stora ROM-bilden SHA-256 `23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5`. Det är den bevarade reproducerbara byggleveransen knuten till `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`. Den äldre incheckade ROM-filen har en annan hash. GitHub-versionerna av ram.inc vid detta källankare och PoC #12 `54a5f090a50b8eab7adfb1261380c18e5ea0cc0d` har samma blob `a4f4120701de0dc6c95bfaedcaf41950c854ebf0`.

- Originalets allocator använder 120 namngivna RIOT-byte och reserverar åtta stackbyte. Tar man bort originalets karta, spetskoordinater, riktnings-/runmetadata och köade snitt frigörs 40 byte. Att behålla alla andra variabler ger 80 byte före stack och nya rankdata.
- Två ägarbitkartor om totalt 46 byte plus fyra byte för spetsar/längder kräver då **138 byte** med stack. Det tidigare talet 124 räknade bara det tidiga 66-byteblocket. 138 är en specificerad direktersättningskalkyl. Minst tio byte måste återanvändas eller tas bort från den layouten före eventuell ny scratch. Ingen aliasning har verifierats.
- En unionbitmap och spets/längd tar **115 byte** i samma kalkyl med stack, eller **119** med fyrabytes ägarfilter. Tillgängligt restutrymme är 13 respektive nio byte, före ytterligare metadata och arbetsminne. De är kandidatkalkyler, utan bevisad komplett livstidsplan. PrevX/PrevY med fraktioner har sista kända läsning före PoseReady. De är kandidater för fasöverlagring efter kontroll av vilka temporärer som lever över fasgränsen.
- Återskapade banksymboler ger 248, 128, 72 och 128 byte i sammanhängande svansutrymme före bankstubbarna i bank 0–3. Det är svansutrymme, utan att räkna eventuella andra hål. Utrymmena är banklokala och kan inte direkt läggas ihop för en rutin i bank 2.

### Konsumenter och tidsgränser i källan

InputLine läser redan sparat GirlBlock före den aktuella bildrutans VineLogic. VBlankTimer=31 skrivs till TIM64T efter PoseReady. Därefter kommer bank 2:s VineLogic, bankretur, förberedelser i AfterVines och väntan på timerflaggan innan raster. 1 984 är timerkvantum för det fönstret. Hela kvantumet står inte till förfogande för en isolerad kapningsrutin.

I VineLogic skrivs GirlBlock och MonsterBlock före AxeCutCheck/CaptureCheck och originalets successiva RetractStep. Rastergeneratorn läser delar av VineMap direkt till playfield. Spetsens ObjectX/ObjectOfs tas däremot fram vid ShowTip under föregående overscan. Uppdaterad karta räcker därför inte för samtidig visuell uppdatering av spetsen. Ny kod måste fånga kartförändringen, blockering och vald spetsposition före respektive konsument, med hänsyn till när spelarens rörelse och monster använder cachevärdena.

## Reproducerbart 6502-prov

Jämförde T2K:s två ägarbitkartor med en unionbitmap som först hittar rätt ägare genom G1-kedjan. Provets enskilda snitt går från given träffpunkt via cellval och ägarsökning till kapning, uppdaterade längder/spetsar och cache. Rutinerna anropas med verklig JSR/RTS i py65. Den isolerade 81-byte wrappern för två kartor är inte en spel-ROM. Tillväxtens G1-godkännande sker i Python. För en godkänd cell skriver 6502 bit och spets/längd och räknar om cache. Samma RAM-instans används för upprepad tillväxt och kapning. Alla 65 536 möjliga bytepar för träffpunkt jämfördes per kandidat med oberoende rektanglar, inklusive fönsterrader och punkter utanför kartan.

Avgränsning: indata är en punkt. Yxans fulla träffyta och prioritet, fångst, individuell grace, full tillväxtlegalitet på CPU, riktig Atari-minnesmappning och rasterfas ingår inte. Inga nya TIA/Stella- eller hårdvarumätningar. Modellens växtlegalitet är preliminär hybrid4x8/G1.

| G1-fixtur | Snitt | Två kartor, inom 1 984 | Två kartor, högsta cykler | Union, inom 1 984 | Union, högsta cykler |
|---|---:|---:|---:|---:|---:|
| 49+18 | 67 | 21 | 7 308 | 4 | 12 287 |
| 62+0 | 62 | 10 | 9 071 | 5 | 15 544 |
| 66+0 | 66 | 13 | 9 067 | 1 | 15 601 |
| 66+1 | 67 | 9 | 9 517 | 5 | 16 210 |
| 33+32 | 65 | 21 | 5 462 | 7 | 9 002 |

Samtliga 327 snitt per kandidat gav rätt världstillstånd och blockeringsmasker. Varje snitt följdes av återväxt till originalvägen, totalt 8 861 tillägg per kandidat. Fyra två-ranksfixturer körde även dubbla rotkapningar i båda ordningarna med cache efter varje kapning. Ytterligare 16 fasta sekvenser gav 601 snitt och 7 352 tillägg per kandidat. Tvåkartorslösningen klarade 301 av de 601 snitten inom referensen. Union klarade 120. Längsta tillväxtanrop i sekvenserna var 1 248 respektive 1 079 cykler, inklusive cache och utan CPU-legalitetsprov. Beam-sökningen producerade upp till 66 celler på en ranka och exakta återspelbara tillväxtkommandon. Det är nya belastningsvittnen utan maximilängdsbevis.

## T2-bedömning

Båda kandidaterna ger korrekta logiska resultat i de provade kedjorna. **Båda överskrider det historiska timerfönstret i konkreta fall.** Tvåkartorslösningen kräver också en annan RIOT-layout. Unionvarianten är en relevant RAM-baslinje, men den provade ägarsökningen och cellvisa rensningen kan inte tas vidare till spelintegration med denna timing. De två resultaten är specifika algoritmmotexempel, utan allmänt F6-omöjlighetsbevis.

Fortsatt T2-arbete bör testa en layout och en annan mekanism samtidigt. Börja med en explicit livstidskarta och en representation som kan invalidisera hela distala grupper utan att rekonstruera ägare från en lång cellkedja. Ta med konkreta kostnader för tillväxt, aktuell och nästa bildrutas konsumenter samt bägge ägare. Godkänn inte en kandidat på isolerad skrivtid eller om bara genomsnittet ryms. Stegen för grafikkernel, integrerad NTSC och spel-ROM kräver först ett kvalificerat tekniskt underlag och sina separata auktorisationer.

## Reproduktion

Använd den bevarade originalmappen från MAIN IX/13A3 i migrationspaketet, tidigare T2-fragment och samma DASM/py65 som T2K. Bygg tidigare fragment enligt [T2H–T2K](https://github.com/Odourman/The-Cabin-Atari2600/blob/10752d57e938ce4e4a0e54529ad66d8a00b04aa2/docs/analysis/t2-cut-followup-20261112/REPORT.md).

```sh
DASM=dasm sh /path/to/original/build.sh
python3 budget.py /path/to/original > /tmp/t2v-budget.json
cmp budget.json /tmp/t2v-budget.json
python3 search.py /path/to/t2e > /tmp/t2v-search.json
cmp search-results.json /tmp/t2v-search.json
sh build.sh /tmp/t2-build
python3 bench.py /path/to/t2e /path/to/t2f /path/to/t2g /path/to/t2h /path/to/t2i /tmp/t2-build > /tmp/t2v.json
python3 bench.py /path/to/t2e /path/to/t2f /path/to/t2g /path/to/t2h /path/to/t2i /tmp/t2-build union > /tmp/t2v-union.json
cmp results.json /tmp/t2v.json
cmp union-results.json /tmp/t2v-union.json
sha256sum -c SHA256SUMS
```
