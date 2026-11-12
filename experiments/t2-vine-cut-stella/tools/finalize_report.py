#!/usr/bin/env python3
from pathlib import Path
import json,re,hashlib
R=Path(__file__).resolve().parents[1];native=json.loads((R/'evidence/stella/summary.json').read_text());cpu=json.loads((R/'evidence/cpu-results.json').read_text())
banks=[]
for n in range(4):
 syms={m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-f]+)',(R/f'build/bank{n}.sym').read_text(),re.M)}
 banks.append({'bank':n,'code_end':syms['CodeEnd'],'tail_bytes_before_FF80':0xff80-syms['CodeEnd']})
(R/'evidence/rom-budget.json').write_text(json.dumps(banks,indent=2)+'\n')
table=[]
for row in native['runs']:
 for e in row['input_events']:
  if 'rom_loop_period_containing_cut' not in e:continue
  lines=e['rom_loop_period_containing_cut']['line_equivalent_from_cycles']
  table.append(f"| {row['name']} | {e['transaction_plus_return_bridge_cycles']} | {e['work_cycles_to_render_descriptors_ready']} | {lines:g} | {'262 i provet' if lines==262 else 'TIMING FAIL'} |")
report='''# THE CABIN — separat F6/NTSC-experiment för rankkapning

12 november 2026, Europe/Stockholm. **BUILD + EMULATORTESTAD DIAGNOSTISK DELLEVERANS. Full spelintegration och full timing är INTE kvalificerade.** Ingen oberoende Verification-PASS.

## Utfall och mandat

Användaren har uttryckligen aktiverat hela `01_START/CODEX_PROMPT.md` i den bifogade ZIP:en. Detta är det tillåtna diagnostiska alternativet: faktisk joystick/FIRE/SELECT/RESET till en ROM-transaktion, hela suffixet borta, uppdaterad ändcell/längd och färska flick-/monsterblockerare före nästa konsument. Korta prov är stabila, längre kapningar har dokumenterade överdrag. Ingen ny officiell ROM, regel, mapper, main-ändring, merge eller promotion. Officiell T3–T5 har inte startats.

Ingen komplett fullspelskandidat påstås byggd. Den direkta tvåkartorsplanen kräver enligt återkontrollerat T2V 138 byte inklusive historiskt övrigt tillstånd och stack, 134 endast med T2W:s ännu obevisade överlagringar. Union är en relevant RAM-baslinje, men T2V:s CPU-motexempel består. Diagnosen ersätter oanvända spelfunktioners RAM och låter oss mäta en verklig F6-kedja utan att gömma ett minnesöverdrag eller en längdgräns.

## Källidentitet och faktisk åtkomst

- Båda bifogade ZIP-filerna är 17 828 710 byte, SHA-256 `6f717442850483be8c81392f3d5751f5cc81cf4d348b09867ebf5c1588b80d52`. CRC och samtliga **180** rader i `SHA256SUMS.txt` verifierades. Originalpaketet ändrades inte.
- Samtliga åtta numrerade projektkällkopior i `02_AUKTORITET` gick att läsa, inklusive vägvisaren `05-00_LAS_MIG_FORST_OCH_AUKTORITET.md`. **Deras originaldatum är 4 november**, med senare uttryckliga MAIN X-beslut daterade 11 november. Dateringen har inte uppgraderats till 12 november.
- Live Project Sources och en separat `00_LAS_FORST.md` från 12 november exponeras inte i denna Codex-session. Det är en kvarvarande källåtkomstbegränsning; ingen påstår att dessa live-original lästes eller jämfördes. Det isolerade diagnostiska mandatet följer användarens senaste chattinstruktion och den uttryckligen aktiverade paketprompten. Ingen ny spelregel har härletts ur äldre kopior. Vid en senare originalkonflikt måste det gällande originalbeslutet tillämpas före spelintegration.
- T2V, T2W, T2U, T2S och relevant tidigare evidens lästes. T2V:s båda kompletta CPU-resultat återskapades byteidentiskt, inklusive alla 327 snitt per variant och återväxtkedjor. Det är isolerade py65-prov, inte en full ROM.
- GitHub-åtkomst verifierades med Git. Aktuell main vid kontroll: `d960f90e19856afa6fabea21fd90f397ac63194d`; analysgren `analysis/mainx-t2-handoff-20261111`: `acab1c3fab7bb0a83baa579a31a02be866c62210`. Aktuell AGENTS och README lästes utan att byta utvecklingsbas. Äldre uppdrag i dessa dokument utökar inte detta experimentmandat.
- Ingen Google Drive-connector finns bland tillgängliga verktyg; inga Drive-uppladdningar eller länkar påstås. GitHub används för leveransen; MAIN kan arkivera byteverifierat på Drive.

## Bas och byggkedja

Fryst F6-ankare `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`. Originalets oförändrade `build.sh` kördes i en separat kopia av `03_F6_ORIGINAL/alpha1-two-monsters`. ROM: **16 384 byte**, SHA-256 `23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5`. Äldre incheckad ROM används inte som oracle. En körbar, oförändrad historisk jämförelse medföljer. Genererade includes skapas av originalbyggskriptet som avsett.

Verktyg: DASM 2.20.14.1; Python 3.12.14; Pillow 12.3.0; py65 1.2.0; Stella 6.7.1 från `bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94`. Lokal befintlig installation återanvändes; ingen installation behövdes. Stella fick en medföljande read-only observerpatch och explicita controller-/konsolindata. Ingen ROM- eller RAM-injektion görs av emulatorn. Fixturerna laddas av diagnostikens egen assembler efter reset/SELECT, och är därför uttryckligen syntetiska.

Bygg: `sh build.sh` från denna katalog med DASM, Python och Pillow i PATH. En separat färsk källkopia utan tidigare build-resultat gav en **byteidentisk** experiment-ROM.

**Experiment-ROM:** `build/TheCabin_VineCut_Diagnostic_NTSC_F6.bin`, 16 384 byte, SHA-256 `ROMHASH`.

## Representation och avgränsad värld

Huvudrepresentationen är **en gemensam occupancybitmap**, som i T2V:s RAM-baslinje, här i den befintliga rasterns **30-byte PF-format**. Detta är inte en dold 23-byte fullgolvskarta. Gamla kartan har 14 kolumner, x=48…103, tio 8-radsband: y=46…85 och 106…145. Två historiska ägarregioner och rotkolumn 8 används endast i de injicerade diagnostiska fixturerna. Kapningens ägarval är explicit den träffade cellens övre/nedre region. Det löser inte fullgolvsägarskap. Inget ägarfilter används och inga tvetydiga filterfall påstås provade.

Spets och aktuell längd lagras individuellt; ordningen rekonstrueras ur den inducerade cellkedjan när suffixet tas bort. Hela suffixet tas bort innan kod för ny input/raster får köra. Kostnaden är fortfarande linjär i borttagen kedja. Ingen gradvis flerbildrutekapning används. Ingen spelmässig maxlängd införs; de fasta fixturerna är uttryckliga testdata, inte en ny tillväxtregel.

Fixtur 00: 4+4 raka celler. 01: 11+10 med böjar. 02: 39+39 injicerad, avsiktligt **inte clearance-laglig**, stress. 03: tomma rankor som återspelar 00. 04: en rot per ranka. Allt är exakt angivet i `tools/fixtures.json` och `src/fixtures.inc`.

T2V:s 49+18, 62+0, 66+0, 66+1 och 33+32 är på preliminär hybrid4x8/G1 med 26 kolumner och 13 band. Ingen av deras kompletta vägar kan återspelas oförändrad i det gamla rasterformatets 14 kolumner, tio band och två regioner. De används därför **enbart som separat återproducerad CPU-/modellstress**, aldrig som Stella-bevis på fullgolvsväxt. H12/V16 och hybrid är fortsatt provgeometri. F6/128 RIOT ändras inte.

## Faktisk uppdateringsordning och konsumenter

1. Aktuell synlig bild färdigställs. VBLANK slås på i AfterRender och overscan-timern startas.
2. Combat är i detta bygge en diagnostisk inputläsare: verklig SELECT/FIRE kantdetekteras. FIRE väljer cellen under P0:s centrum, inte yxans fulla AABB. RESET läses via ordinarie SWCHB.
3. Bank 2 kör fixturåterväxt, därefter eventuellt snitt, och räknar **sedan** om GirlBlock och båda MonsterBlock. Karta, spets, längd och timer publiceras tillsammans för följande konsumenter.
4. Bankreturen förbereder P1-probernas renderdata under samma overscan. Nästa InputLine ser färsk GirlBlock; nästa raster läser den uppdaterade VineMap. Spetsarna är här stabila gröna PF-ändceller, inte gamla P1-knoppar som lämnats kvar på föregående position.
5. Nästa vblank gör rörelse, 8.8-klampning, pose och objektpositionering; nästa synliga bild visar det redan avslutade snittet.

Inmatning under overscan till nästa synliga bild är den avsiktliga pipeline-latensen. Observatören numrerar **slutförda** TIA-buffertar vid VSYNC: i f0-v0-middle läses FIRE vid räknare 48, färdig värld finns i snapshot 49 och första färdiga nya bilden i buffert 50. Det är nästa synliga bild efter snittet, inte en tvåuppdateringsvis utrensning. Renderingsräknare och buffertnummer korreleras med faktiska pixelbytes, inte genom att anta lika nummer.

En rankas snitt sätter bara dess återspelningspaus till 150 ROM-uppdateringar, ungefär 2,5 sekunder vid 262 rader. Andra timern går vidare. Därefter läggs nästa förberedda fixturcell till, sedan 180 uppdateringar mellan tilläggen. **Ingen slumpad tillväxt, farlig aktivering eller fångst implementeras av denna replay.** Påståenden om individuell grace gäller pausens separata lagring, inte en verifierad fångstregel.

## RAM, stack, ROM och timer

Se `RAM_PLAN.md` för samtliga fysiska adresser och livstider. 108-byte datakuvert `$80..$EB`, inklusive oanvänt utrymme; 20 stackbyte `$EC..$FF`. Max observerat stackdjup är 10 byte i Stella, 8 i direktanropad py65 plus den utelämnade tvåbytes Combat-anroparen. Statiskt djup för de exekverade anropskedjorna är högst 10, utan rekursion. CPU-harnessen avvisar data/stack-överlapp. Ingen överlagring av samtidigt levande monster-/stridstillstånd påstås: dessa spelfunktioner saknas uttryckligen i diagnosen.

GirlPtr återbrukas som fixturpekare endast när raster är avslutat och skrivs på alla vägar före nästa raster. V3-logikscratch är död innan PrepareRaster ger den en ny färg. Indexerade kartåtkomster och stack speglas fysiskt i CPU-provet. Detta bevisar inte T2W:s överlagringar för fullspel.

| Bank | CodeEnd, första lediga efter innehåll | Sammanhängande svans före $FF80 |
BANKTABLE

Alla banker är 4 096 byte; totalt 16 KB. Stubbar är gemensamt adresserade vid $FF80…$FFBD och använder standard-F6-läsningar $FFF6…$FFF9, med resetvektorer vid $FFFA…$FFFF. Ny logik ligger i bank 0/2; historisk mid-rasterstruktur i bank 1/3 återanvänds med diagnostikens RAM-symboler. Banklokala luckor summeras inte som ett fritt gemensamt kodblock.

Historiska timerreferensen **31×64=1 984** ligger kvar i jämförelsen och de gamla T2V-motexemplen. Experimentet använder **10×64=640** efter pose i vblank och **55×64=3 520** i overscan. Utrymme har flyttats mellan blankfaserna, utan att rastern byggts om till en ny fullspelskernel. 3 520 är inte en gratis kapningsbudget: input, bankretur, cache och renderförberedelser ingår i arbetslasten.

## Egna CPU-prov och faktiskt Stella-prov

py65 kör verklig assembler ur det producerade bank-2-ROM:et, med RIOT-speglad stack och separat rektangeloracle. **109 snitt** över alla celler i laddade fixturer, fem missar, två snitt i följd, separata timers, tom rot och full replay kontrollerades. Resultatet är rätt bitmap, spets, längd och samtliga sex cacheprov i alla provade slutlägen. Högsta uppmätta transaktion: **19 454 cykler**. Detta är ett uppmätt maximum bland dessa fall, inte en bevisad global CPU-gräns. py65 emulerar inte TIA/RIOT-timer och används inte som NTSC-bevis.

Stella: **26 kompletta inputspår**, alla från reset, plus ett separat SDL-bildspår. 2 790 världssnapshots kontrollerades mot oberoende geometrireferens: bitmap, båda spetsarna, flickans fyra bitar och två probers riktade blockerare. Ingen live RAM/RNG/timer injiceras av emulatorn. Det extra SDL-spåret har längre neutrala inputintervall för fångst av presenterade ytor. Samma ROM-hash används överallt.

Tabellen visar native CPU-cykler från transaktionsstart till bankretur (inklusive returstubben) och hela arbetsintervallet från overscan-timerskrivning till färdiga renderdeskriptorer. Sista talet är den aktuella ROM-loopens **uppmätta CPU-period / 76**; råa Stella-scanlineräknare finns separat i summary/logg. Vid stort överdrag delar Stellas frame manager upp en lång period: t.ex. 477-radersperioden syns som 310+167. Detta får inte förväxlas med två giltiga NTSC-bildrutor.

| Native fall | Transaktion + retur, cykler | Timerstart→renderdata klara, cykler | ROM-loopens radekvivalent | Timing |
|---|---:|---:|---:|---|
CASETABLE

Den första 25-radersfragmentbilden efter power-on redovisas och exkluderas från normaldrift. Första ROM-loopens osynkroniserade startintervall är separat från de senare, heltalsmultipla perioderna. Kortfixturens spår har därefter 262 scanlines, även snitt och replay. Byten till fixtur 01 kostar en 271-raders laddningsperiod. Laddning av stress kan ge 361-radersperiod, uppdelad av frame manager. Fixtur 03/04 nås med SELECT via dessa tidigare fixturer; deras hela spår är därför inte timingrena bara för att ett senare enskilt snitt är 262.

Högsta uppmätta native arbetsintervall är 19 836 cykler. Det är en konkret missad budget, inte F6-omöjlighetsbevis. Korta rotfall lämnar endast ungefär hundra cykler mellan färdiga deskriptorer och 3 520-kvantumet, före återstående retur/väntinstruktioner. Ingen marginal för full strid tillskrivs detta. Pixel-/registerdeadlines i samtliga framtida fullgolvslägen är inte bevisade av de återanvända kernelplanerna.

## Funktionstäckning och faktiska begränsningar

| Funktion | Egen utvecklarstatus |
|---|---|
| Verklig FIRE-kant till full suffixkapning och ny logisk spets | Visat i båda rankorna; diagnostisk centrumträff |
| Miss, rot/mitt/spets, orörd andra ranka | CPU och utvalda Stella-spår matchar referens |
| Två snitt i följd och oberoende pauser | CPU och Stella; första timern återställs inte av andra snittet |
| Tom ranka, ny rot och återväxt | Visat med förberedda fixturevägar, inte canonens slumpväg |
| Färsk GirlBlock och två MonsterBlock | Alla kontrollerade snapshots matchar aktuell karta |
| Faktisk rörelse stoppas före/fri efter kapning | `collision`: X=72 under 20 blockerade högerrörelser, därefter genom borttagen del till X=92 |
| Hållen FIRE i diagnosen | Exakt ett snitt i hold-fire-spåret; ingen upprepad diagnostisk kapning |
| Normalt GAME RESET | F2/SWCHB återställer 00, mittposition, karta och metadata; nästa loader publicerar coherent värld |
| Två stabila gröna rankändar | PF:s terminalceller är stabila, inga separata formade knoppar; deras faktiska färg är kroppens gröna |
| Full yxa/monsterprioritet/fångst/tre frigörelsetryck/farlig recoveryövergång | NOT IMPLEMENTED i diagnosen |
| Levande monsterjakt, kontakt/död, spawn och dörrspel | NOT IMPLEMENTED; två statiska växelritade prober i stället |
| Slumpad fullgolvstillväxt och G1-clearance på CPU | NOT IMPLEMENTED; gamla regionfixturer är inte den slutliga spelkartan |
| Långa snitt och fixturladdning inom NTSC | FAIL i specificerade fall |
| PAL/fysisk konsol/oberoende Verification | Ej utfört |

Samma gröna nyans används för kropp och terminaler; ingen aktiveringssignal införs. De historiska gröna fönsterbryggorna är statisk grafik utanför kartan och finns även vid tom ranka. Att få bort dessa och visa separata knoppar är inte löst som fullspelsgrafik här. Probe-flimmer och P0-överlapp innebär att en cell kan skymmas av en figur; ingen allpositionssynlighet påstås.

## Bilder, reproduktion och nästa steg

`evidence/SDL-surface-before.png` och `SDL-surface-after.png` är kopior av den verkliga SDL-software-yta som Stella lämnade till render(), körd med dummy-videobackend. Varje bilds indexkälla är byteidentisk med en namngiven slutförd TIA-buffert; korrelation, kommando och hashar ligger i `evidence/stella-sdl-normal/commands-and-correlation.json`. Detta är inte ett OS-fönsterfoto, debuggerdelframe eller hårdvarubevis. Övriga PNG:er är tydligt härledda från råa TIA-index med Stellas NTSC-palett. Fulla råbuffertar och inputfiler finns i ZIP-arkiven under evidensen.

`REPRODUCE.md` ger bygg- och provkommandon. `PLAYTEST.md` kan användas direkt för egen Stella-provning. `SHA256SUMS.txt` täcker leveransens filer; kompletta källor, includes, tillgångar, lst/sym, reference-byggkälla, rapporter, patch och rådata medföljer.

**Nästa konkreta steg för MAIN:** prova 00 i Stella och granska gränsen mellan rätt logisk transaktion och missad tidsbudget. Innan spelintegration behövs en representation/kapningsmekanism som klarar hela långa kedjan samt en verklig fullspels-RAM-plan. Den här leveransen kvalificerar inte linjär rensning för fullgolvet och väljer ingen ny regel eller ny mapper. Ytterligare implementeringssteg och oberoende Verification tilldelas separat.

**STOPP — återrapportera till MAIN efter denna isolerade experimentleverans.**
'''
report=report.replace('ROMHASH',cpu['rom_sha256']).replace('BANKTABLE','\n'.join(f"| {b['bank']} | `${b['code_end']:04X}` | {b['tail_bytes_before_FF80']} byte |" for b in banks)).replace('CASETABLE','\n'.join(table));(R/'REPORT.md').write_text(report)
print('REPORT.md',len(report.encode()),'bytes')
