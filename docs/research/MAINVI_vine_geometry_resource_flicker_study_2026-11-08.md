# THE CABIN - MAIN VI | Teknisk förstudie: sammanhängande vinrankor, rendering och resursbudget

**Datum:** 2026-11-08  
**Status:** RESEARCH / STATISK GRANSKNING / ARKITEKTURREKOMMENDATION. **Ingen implementation, ny ROM, emulatoromkörning eller oberoende verifiering utförd inom denna förstudie.**  
**Projektroll:** MAIN VI, teknisk prioritering och beredning.  
**Rekommendation:** Bevara den verifierbart identifierade F6-experimentkandidaten och undersök först en *kompakt, sammanhängande spelkarta med bevisad entydig rankväg*. Inga nya spelregler eller cartridgekrav införs.

## 1. Uppdrag, metod och auktoritet

Användaren gav mandat att självständigt genomföra den tidigare rekommenderade **tekniska förstudien**: granska befintlig implementation och källkod, ROM/RAM-gränser, TIA/grafikflimmer, alternativ och test-/utvecklingsplan; redovisa varför. Den tidigare uttryckliga arbetsgränsen var att **inte** ändra spelkod eller starta ett nytt implementationssteg under förstudien. Jag har därför avgränsat arbetet till läsning, oberoende statiska beräkningar, existerande bevisarkiv och rapportering.

Källhierarki: senare explicita MAIN-/användarbeslut > svensk Master Spec v1.1 och beslutsaudit > identifierad byggd ROM och oberoende tester för *det de faktiskt testade* > utvecklartester > rådgivande research. README, migrationsdokument och tidigare assistant-svar är inte nya spelregler.

Genomfört:

1. Läst de åtta monterade Project Sources 00-07, särskilt originalets avsnitt 8, öppna fråga C21-28 och 04/05/06 om risker och testkrav.
2. Kontroll av privat GitHub live: branch-HEAD, senaste Actions och öppna PR. Ingen ny merge eller nyare spel-ROM-kandidat upptäckt.
3. Läsning av senaste F6-kodens `vines.inc`, `combat.inc`, `main.asm`, `generate.py`, `ram.inc`, `vinetables.inc` samt kodtesterna. Alla GitHub-kodreferenser nedan är **pinnade** till `cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede`.
4. Hämtat MAIN V:s ursprungliga leverans-ZIP från Drive, packat upp byteinnehållet *lokalt* och beräknat SHA-256 för original- och CI-ROM. Läst de färskbyggda `.sym`-filerna från den inbäddade CI-artefakten, inte bara äldre `.sym` som råkar vara incheckade i repositoryt.
5. Kontrollerat MAIN VI:s tidigare Stella PASS för yxhugg/fångst, med den nivåavgränsning som rapporterades. Granskat en redan levererad Stella-skärmbild visuellt; inte kört en ny ROM.
6. Jämfört rena minnesmatematiska alternativ. Beräkningarna och arkivkontrollen finns i separat reproducerbart skrivskyddat Python-skript/JSON.
7. Kontrollerat hårdvaruregler mot historiska Stella Programmer's Guide och Stellas dokumentation. Externa hårdvarureferenser används för tekniska fakta, inte för canon.

## 2. Aktuellt förgreningsläge och exakt ROM-identitet

| Resurs | Aktuell kontrollerad identitet |
|---|---|
| Privat repo | `Odourman/The-Cabin-Atari2600` |
| `main` | `d960f90e19856afa6fabea21fd90f397ac63194d` |
| `experimental-the-cabin` | `bd702a3df828bff3ac3b16b5be7082e71a3ac0c2` |
| Senaste spelkandidat | `experiment/mainv-captured-vblank-budget-20261108`, HEAD `cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede` |
| Senaste isolerade testsystem | `ci/mainvi-free-axe-cut-stella-20261108`, HEAD `56341bcfa35b4fa96f5dc27e46568e99bcfa6350` |
| ROM-typ | 16 384 byte, NTSC F6, **experiment**, inte promoted |
| Ombyggd ROM SHA-256 | `cd96d4f3bc8f229ac7fadfaaee96f08431d6f7ca00fbc122c30f80f36d43cc4d` |
| MAIN VI Stella-test | [Actions 42494097296](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42494097296), utvecklar-PASS inom artificiella scenarier |
| Öppna PR | #9 och #11, båda draft, inte mergade |

**Egen bytekontroll:** `TheCabin_MAINV_FANGST_OCH_VBLANK_LEVERANS_2026-11-08.zip`, intern `ROM/TheCabin_MAINV_F6_Fangst_VBlank_NTSC.bin` samt intern CI-artefakts `build/TheCabin_NTSC_F6.bin` är alla 16 384 byte / matchar exakt SHA-värdet ovan. Det är **filidentitet, inte ny emulerad funktionalitet**. Jag har inte byggt om ROM:en med DASM i detta uppdrag.

**Källfälla:** Den äldre, incheckade `build/bank2.sym` som hämtats direkt från GitHub angav `CodeEnd=$FD98`. I **det färskbyggda symbolunderlaget för exakt ombyggd ROM** anges däremot `CodeEnd=$FF38`. Den senare siffran är korrekt budgetankare i denna analys. Om man förlitar sig på incheckad genererad `.sym` kan man felaktigt överskatta ledigt utrymme med **416 byte**. Jämför alltid symbolfil, binär och SHA från samma bygge.

## 3. Beslutad vinrankecanon som inte får ändras av en teknisk genväg

Enligt svensk Master Spec v1.1 avsnitt 8 och audit C21-28 gäller:

- Exakt **två** rankor. De börjar i varsitt **svart fönster**, ett övre och ett nedre. Inga förgreningar.
- Växer **mycket långsamt**, oberoende och med små slumpvariationer. Segmenten är kantiga och huvudsakligen raka, med enstaka 90-graderssvängar. Spetsen söker ett annat håll vid hinder.
- Rankkroppen är hinder för flickan och monstren. Endast **ljusgröna spetsen** fångar flickan; monster fångas inte och rankan får inte växa genom dem.
- Generösa passager ska eftersträvas mellan rankor, vägg, dörrar, tidigare rankväg och monster. Dörrar får inte permanent blockeras, och ingen säker zon skapas av rankorna. Ingen generell pathfinding-regel är beslutad.
- Fri ranka kapas av **ett giltigt yxhugg**, endast vägen *bortom* snittet försvinner och rotsegmentet kan växa om via ny väg. Monster prioriteras alltid vid samtidigt hugg.
- Fångad flicka står stilla; fångande ranka stannar men **andra rankan växer vidare**. Exakt tre separata giltiga tryck frigör; hållen knapp får inte automatiskt ge tre tryck.
- **Ingen på förhand bestämd maxlängd som spelregel.** Teknisk ändlig lagringskapacitet är oundviklig men får inte döljas som ett godkänt gameplaytak.
- Grön kropp och ljusgrön fångande spets är visuell målbild, tekniskt beroende av TIA. Stugans bruna väggar och ljusbruna golv samt de två svarta fönstren ska bevaras.

Inga nya numeriska krav på avstånd, svängchans, maxlängd eller mapper fastställs i denna rapport.

## 4. Vad senaste koden faktiskt gör

### 4.1 Kartan är två separata band, inte en sammanhängande spelvärld

`src/generate.py` rader 31-36 och 71-86 skapar 14 cellkolumner med x=48..103 i 4-pixelssteg och totalt tio rankrader i 8-skanningsradssteg:

- Övre rankans rader 0-4 börjar y=46,54,62,70,78 (täcker y46..85).
- Nedre rankans rader 5-9 börjar y=106,114,122,130,138 (täcker y106..145).
- **Y=86..105 har ingen rankcell i `RowOfY`.** Det är ett 20-pixlars brett vertikalt mellanrum som kollisioner/kapningar i denna modell inte kan använda som rankkarta.
- `src/vines.inc` rader 303-309 plus `GrowMin={1,5}` och `GrowEnd={5,9}` hindrar fortsatt växt förbi varje bands inre gräns. `RegionLo/RegionEnd` används också i retraktionsrutinen. Banden kan inte förenas.
- Det visuella fönsterfästet görs separat med TIA:s M1-objekt. Rotens placeringskrav uppfylls i den visade experimentbilden, men det löser inte fri rankgeometri.

**Konsekvens:** Mer tid eller andra slumpfrön skapar aldrig en sammanhängande lång ranka genom hela rummet. Begränsningen sitter i kartans koordinat- och rasterrepresentation.

### 4.2 Tillväxt, avstånd, kapning

`vines.inc`:

- `GrowDelay=180`; efter ett framgångsrikt steg sätts timer till `180 + (Rand & 63)`, nominellt **180-243 NTSC-frames / cirka 3,0-4,05 sekunder per cell** vid 60 Hz. Den verkliga takten kan vara långsammare när VBlank inte medger arbete. Initial tillväxt har kortare väntan. Detta är en kodobservation, inte beslutad sluthastighet.
- `TryGrow` rader 240-366 gynnar rakt fram och gör sällsynta 90-gradersförsök. Blockerad riktning ger fördröjda försök till båda vinkelräta riktningarna; inga avsiktliga 180-gradersvändningar.
- `Clearance` rader 367-413 använder ROM-genererade bitmasker över cellernas omgivning. Det gör tillväxten snabbare än att fråga `TestCell` upprepade gånger, men är **inte** ett bevis för fri global gångväg.
- `CellHitsMonster` hindrar växt in i de två levande monsterboxarna.
- `AxeCutCheck` rader 539-659 använder sex samplepunkter för 8x8-yxområdet, snabb förfiltrering och den vanliga monster-före-ranka-ordningen via `SwingHit`.
- `RetractStep` rader 452-535 rensar spetsceller bakåt tills `CutCell` nåtts. `FindNeighbour` väljer ett kvarvarande grannfält fysiskt; rutinen saknar explicit föregångarpekare för varje cell.
- `CaptureCheck` sätter `GirlBlock=$0F` omedelbart och stödjer att den andra rankan fortsätter.

**Nyckelinvariant:** `FindNeighbour` är entydig bara när en rankas återstående celler bildar en väg utan förgreningar eller icke-intenderade sidokontakter, och när en annan ranka inte kan förväxlas med dess föregångare. Den nuvarande radseparationen hjälper till med detta. I en gemensam rutnätsyta måste man antingen **formellt skydda enskild sammanhängande väg plus separation**, eller lägga till ägar-/föregångardata. Annars kan en till synes enkel kartutvidgning göra kapning och återväxt felaktig. Detta är arkitekturrisk, inte bekräftad bugg i nuvarande femradsband.

### 4.3 Fler kodantaganden som en karta måste ersätta samtidigt

- `RowOfY`, `ColOfX`, `RowTopB2`, `Row3`, `ColByte` och `ColMask` i `vinetables.inc`.
- `GrowMin`, `GrowEnd`, `RegionLo`, `RegionEnd`, `RootRow` i `vines.inc`.
- `CutCell=(row<<4)|col`: **högst 16 rader och 16 kolumner** med nuvarande enbyteformat. 20/24 kolumner kräver ny kodning, inte bara fler PF-bitar.
- `generate.py` skiljer vinrader och dörrrader åt när den bygger den cykelstyrda rasterkärnan. En central sammanhängande rankkarta måste kunna ritas *också i dörrens skanningsradszon* utan att dörrar, väggar, ljusbrunt golv och fönster bryts.
- Spelar-/monsterkollisioner, yxprover, fångst och målspetsens pixelposition måste använda samma uppdaterade koordinatsystem. Annars kan osynliga hinder eller träffar uppstå.

**Rekommendation:** Betrakta all denna kod som en sammanhängande arkitekturkomponent. Byt inte endast två `GrowEnd`-konstanter.

## 5. Verifierad ROM-/RAM-budget för just det arkiverade bygget

Hämtat från de `.sym`-filer som ingår i exakt ROM-byggande CI-paket, inte från gammal GitHub-genererad `.sym`:

| Bank | `CodeEnd` | Utrymme före `$FF80` |
|---|---:|---:|
| Bank 0 (spelloop) | `$FE88` | 248 byte |
| Bank 1 (monster/rendering) | `$FF00` | 128 byte |
| **Bank 2 (ranklogik/raster)** | **`$FF38`** | **72 byte** |
| Bank 3 (yxa/rendering) | `$FF00` | 128 byte |

`ram.inc`: RIOT är `$80-$FF`, totalt 128 byte; `RamEnd=$F8`, dvs. **120 byte upptaget med variabler**. Endast **8 byte återstår som stackområde**; de är inte 8 tryggt fria spelvariabelbytes. Det verkliga stackdjupet i worst-case måste mätas, särskilt vid nästlade `JSR` och eventuella framtida rutiner.

`VineMap=$CE` till `Captured=$EC` (exklusive) ger exakt **30 byte** för kartan. Rankans övriga tillstånd (`TipCol`, `TipRow`, `VineDir`, `GrowTimer`, `VineRun`, `CutCell`) är separat allokerat och kan inte behandlas som ledig karta.

F6 = 16 KB ROM i fyra 4 KB-banker; ger **inte** fler bytes RIOT-RAM eller fler TIA-objekt. Separat cartridge-RAM i exempelvis F6SC skulle vara ett **nytt, auktorisationskrävande hårdvaruval**.

### Kandidater: matematiska golv, ingen implementation

| Modell | Celler | Ren bitpackad beläggningskarta | Radjusterad bitkarta | Nuvarande `CutCell`-format? |
|---|---:|---:|---:|---|
| Dagens 14x10 | 140 | 18 byte | 20 byte | Ja |
| **Hypotes A: 16x12** | **192** | **24 byte** | **24 byte** | **Ja** |
| A-utökning: 16x13 | 208 | 26 byte | 26 byte | Ja |
| A-utökning: 16x14 | 224 | 28 byte | 28 byte | Ja |
| Hypotes B: 20x12 | 240 | 30 byte | 36 byte | **Nej** |
| Hypotes C: 24x13 | 312 | 39 byte | 39 byte | **Nej** |

Dagens verkliga lagring är **30 byte**, inte det teoretiska golvet 18 eller 20, eftersom nuvarande 14 kolumner skrivs direkt till **tre PF-byte per rad** (8+4+2 effektiva celler) för TIA-ritningen. Ett nytt 16x12-format *kan* teoretiskt representera hela kartan med 24 byte, men det bevisar INTE att dess PF-rendering, rutnätshöjder, kollisioner eller kod ryms eller går i tid.

16x12 är endast en **första genomförbarhetskandidat** för att den ger en sammanhängande karta och håller row/col inom fyra bitar. En faktisk skärmgeometri måste härledas från fönstrens korrekta fysiska lägen, dörrbanden, väggarnas hinderboxar och den kvarvarande spelbara ytan; 12 eller 13 likhöga rader kan kräva annan anknytning till nedre fönstret. Jag låser därför inte 16x12 som slutdesign och lovar inte att den når all önskad fri yta.

Värden i tabellen gäller enbart *beläggningsinformation*. De inkluderar **inte** rankidentitet, föregångardata, scratch-buffert, PF-avkodning, ny kollisionslogik, tabellstorlekar eller trygga stackmarginaler. En naiv 2-bitars kod för tom/övre/nedre rankcell skulle exempelvis kräva 48 byte i 16x12, redan 18 byte mer än nuvarande kartminne.

### ROM-konsekvens även vid liten kartutvidgning

Dagens `generate.py` konstruerar tre riktnings-/breddstabeller för clearance på `3 x 4 x 14 = 168` ROM-byte. En oförändrad princip för 16 kolumner skulle kräva 192 byte (**+24**), innan man räknat fler rader, större yxmaskstabeller, ny kartkodning och raster. Samtidigt har bank 2 bara 72 dokumenterade bytes marginal. Det är därför osannolikt att full arkitekturutvidgning kan rymmas där genom att bara ändra konstanter. En annan bankfördelning, tabellkompression eller bättre kodstruktur måste utredas och byggas i ett separat PoC.

## 6. TIA-kernel, färg och objektflimmer: egen risk med hög prioritet

### Färg-/grafikbegränsning

Atari 2600:s TIA ritar en bildrad under **76 CPU-cykler**, utan framebuffer. Playfield består av PF0/PF1/PF2. `COLUP0` används av P0/M0, `COLUP1` av P1/M1, `COLUPF` av PF/BL. Samma register kan ändras mitt i bildraden, men endast med exakta tidpunkter. Hårdvaran tillhandahåller inte ett separat färgregister för en fritt placerad grön ranka plus brun vägg plus ljusgrön spets.

Nuvarande kod använder PF för grön rankkropp, P1 när spetsen är vald och M1 för grön fönsteranknytning. Stugan och dörrarna är bakade i genererade rasterrader. Vid utökad rankgeometri måste renderaren kunna kombinera **dynamisk PF, fasta väggar, dynamiska dörrar och säkra färgbyten på varje berörd rad**. Bara 262 linjer totalt ger inget bevis om korrekta skrivdeadlines eller att en spets syns.

### Konkreta blinkfrekvenser i nuvarande kandidat

I `combat.inc` rader 633-747 väljs **ett** aktivt P1-objekt per frame ur fem faser: monster 0, monster 1, spets 0, spets 1, yxa. `RenderPhase` stegar och hoppar över inaktiva objekt.

- Med **två levande monster och två rankspetsar** (fyra aktiva) visas vart och ett teoretiskt omkring **en gång per fyra frames = 15 Hz** vid 60 Hz NTSC.
- Med dessa fyra **plus en aktiv yxa** (fem aktiva) blir det omkring **12 Hz per objekt**.
- Färre aktiva objekt förbättrar frekvensen. Det här är en direkt följd av kodens schemaläggning, inte en uppmätt slutgiltig skärmkvalitet; det räcker dock för att flagga **hög risk för synligt flimmer och otydlig fångstspets**.

Målbild: spelares silhuett och farlig spets ska vara läsbara. Vissa monsterflimmerkompromisser kan behöva föreslås, men får inte smygas in som godkänd slutgrafik. En senare PoC kan undersöka **höjdseparerad P1-återanvändning samma bildperiod** där scanline-positionerna tillåter det, med tydlig fallback för två objekt på samma rader. Detta är endast tekniskt designspår, inte löst timingbevis.

## 7. Tidsbudget i VBlank och spelregler som inte får störas

`main.asm` använder `VBlankTimer=31` i `TIM64T` (31 intervall om 64 CPU-cykler nominellt). `vines.inc` gör först spelarens kollisionsmask, sedan levande monsters riktningsmask, sedan yxkapning och fångst, därefter kapningsretraktion eller tillväxt. Tillväxt körs bara om `INTIM` fortfarande når ett tröskelvärde (`cmp #19`). Koden har en egen TODO om att `TryGrow` kan överskrida återstående VBlank-tid.

Det tidigare fångstfelet visade redan att några överflödiga kollisionsskanningar kunde svälta den andra rankans tillväxt. Större kartstorlek eller ny koordinatkonvertering får alltså **inte** bara läggas ovanpå dagens tidskritiska framgångsfall.

Om ett framtida PoC provar uppskjutet tillväxtarbete måste det tydligt skilja på vad som kan schemaläggas (långsam ranktillväxt, visuell förberedelse) och vad som inte får fördröjas semantiskt (omedelbart fångststopp, kollisionsblock, korrekt monsterprioritet, död, tre separata tryckningar). Den andra rankan ska aldrig svälta när den första fångar spelaren.

## 8. Alternativ och rekommendation

| Alternativ | Fördel | Huvudrisk | Slutsats |
|---|---|---|---|
| **A. En sammanhängande 16-kolumners bitmap med kompakt lagring, strikt vägseparation** | Bibehåller 4-bitars row/col i `CutCell`; 16x12 tar teoretiskt 24 byte bitmap; återanvänder principen med långsam tillväxt/kapning | Dörrzoner, fönsterankare, ny PF-kernel, stack, unik föregångare och max längd inom faktiska rummet måste bevisas | **Bästa första genomförbarhets-PoC** |
| B. Bredare 20-24-kolumners bitmap med rankidentitet eller vägmetadata | Ökad användbar bredd och mindre behov av att hålla vägen extremt långt från väggar | `CutCell` bryts; ROM/RAM/CPU blir mycket trängre; färgproblemet kvar | Möjligt alternativ efter mätning, inte första försök |
| C. Komprimerade löpsträckor (RLE/direktionslista) med separat visningsbuffer | Få långa raka segment är komprimerbara | Kollision/kapning måste få exakta celler varje frame; worst-case många böjar; buffer och owner-problem | Researchspår för andra PoC, inte rekommenderad huvudplan ännu |
| D. F6SC / extra 128 byte cartridge-RAM | Reell lättnad för kart- och vägmetadata | Ändrar hårdvarukrav och kompatibilitet; löser inte TIA:s 76 cykler, färger eller flimmer | **Kräver uttryckligt nytt användarbeslut**, inte valt nu |
| E. Behåll två separata femradsband | Minsta tekniska risk och redan godtagbara utvecklartester | Strider mot gällande spelmål om verkligt sammanhängande långa rankor | Endast fryst experiment-baslinje |

### Varför A först?

1. **Minsta förändringsyta för den semantiska modellen:** ett enda byte för snittpunkten kan fortsatt bära row/col, och nuvarande algoritm för att backa längs en entydig väg kan vara återanvändbar efter bevisad separationsinvariant.
2. **Lagring ser matematiskt rimlig ut:** 16x12 kräver bara 24 bytes bitbeläggning. Detta påstår INTE att den genererade PF-kerneln går att få att rymmas, bara att en fullständig spelkarta inte är utesluten av bitmapgolvet ens utan extra RAM.
3. **Canon först:** två ursprungsfönster, ingen förgrening, långsam tillväxt och riktiga passager kan testas inom samma grundmodell. Vi behöver inte välja Superchip eller nya spelregler i förväg.
4. **Reversibel risk:** det mest kritiska beviset kan byggas som isolerat experiment från exakt låst F6-kandidat, med oförändrad ROM-baslinje att återgå till.

Om A misslyckas med passager eller pixelgeometri trots rimlig arbetsinsats ska nästa steg vara mätbar jämförelse med B, **inte** en tyst regelmässig inskränkning av hur långt rankorna får växa.

## 9. Föreslaget separat, framtida ROM DEVELOPMENT-uppdrag (inte igångsatt)

**Arbetsnamn:** `VINE-GEOMETRY-PoC1`, isolerad teknisk genomförbarhet för två sammanhängande rankor. **Inga nya spelregler eller fullspelets grafik.** Först efter ny uttrycklig MAIN-/användarauktorisation.

**Ingång:** den exakta ombyggda F6-kandidaten, commit/hash enligt avsnitt 2. Ändra inte `main`, originalexperiment, frysta Step 1/2, PR #9/#11 eller canon. Ny separat experimentgren och egna ROM-hashar.

**Fas 1 - minimalt, mätbart bevis:**

1. Ta fram *en faktisk kontinuerlig karta* med förankring inuti båda svarta fönstren, korrekt originalgeometri, vägghinder och dörrzon. Redovisa kandidat 16x12/13 eller varför den måste justeras. Skapa ingen godtycklig maxlängdsregel.
2. Bevisa en entydig path-invariant för båda rankorna och fri kapning i olika delar av vägen, även efter 90-graderssväng och återväxt; annars visa exakt behov av ägar-/föregångardata.
3. Mät faktisk `.sym`/`.lst` för bank 0-3 och stack-high-water. Håll F6/128 RIOT-RAM oförändrat i första försöket.
4. Mät lägsta VBlank-marginal med två rankor, två monster, yxa, fångst och snabb återväxt efter snitt. Native Stella 6.7.1: exakt 262 linjer efter uppstart i riktade och långa NTSC-fall; registrera cykel-/registerdeadlines, inte enbart framesummor.
5. Separata skärmbilder/framsekvenser för brun vägg, ljusbrunt golv, mörka fönster, gröna kroppar, ljusgröna spetsar, två monster och yxa; redovisa faktisk synlighetsandel och flimmerfrekvens. Inga osynliga hinder/spetsar.
6. Kör offlinescenarier över många bestämda seed med *mått för framkomlighet*, inte en ny spelregel: andel lägen där spelare eller fyrvägsmonster blockeras från relevant passage, antal återväxtfall, avstånd mellan rankor och vägg, sväng-/växtprofil och längder innan stagnation. Skilj beräknad framkomlighet från riktig spelfysik.
7. Egen utvecklartestrapport med `PASS/FAIL/NEEDS_REVIEW` per konkret assertion. Överlämna därefter ROM-artefakt till VERIFICATION II för **separat oberoende verifiering**, inte automatiskt godkännande.

**Stoppvillkor:** Överskriden bankgräns, mindre än bevisad stackmarginal, övertrasserad NTSC-timing, spelregelskillnad, oklar ägarrelation vid snitt, osynlig farlig spets, eller dokumenterad oframkomlighet i strid med målet. Inget automatiskt byte till F6SC, inga nya kartbegränsningar och ingen merge.

## 10. Oberoende verifiering och Work-spärr

Den pågående/pausade Work-uppgiften enligt användarens skärmbild hänvisar till **beslut 53**: ett riktat **ALFA-1 F8**-test på exakt commit `f7994201c3ec661e1e1a1efaf3aec87ac5f82f70`, ROM 8 192 byte, och **inte** den senare 16 KB F6-kandidaten `cf6e7ce...`. Det ursprungliga B53-beslutet är begränsat till denna äldre ALFA-1-leverans. Ändra inte dess målartefakt på eget initiativ. Om samma oberoende verifierare senare ska testa F6 behövs ett **nytt tydligt scope** med rätt SHA och egna prov.

Den aktuella MAIN VI-körningen `42494097296` har `success` för **artificiellt injicerad** fångst, frigörelse och yxkapning: 1 773 av 1 773 korrekta NTSC-frame efter uppstart, två observerade rankkapningar och retraktioner. Den är **utvecklarbevis**, inte oberoende normalspelspass eller PAL/fysisk Atari.

Att Work återställs onsdag 2026-11-11 är enligt användarens UI-meddelande en användningsgräns. Denna rapport lovar ingen automatisk återupptagning och startar inte Work i bakgrunden.

## 11. Resulterande beslut och exakt nästa prioritet

**Genomfört nu:** Research, källrevision, realtids-/branchkontroll, korrekt original-ROM-hash, faktisk bank/RAM-budget, mekanik-/grafikgranskning, alternativ, risker och färdigt underlag till eventuellt PoC. **Inga GitHub Actions startade, inga commits/brancher skapade, ingen ROM-kod ändrad och ingen promotion gjord under denna förstudie.**

**Min prioritering:**

1. **Behåll den aktuella F6-kandidaten oförändrad**. Ställ aldrig dess utvecklartest-PASS som oberoende PASS.
2. **När nytt implementationsscope uttryckligen ges:** beställ bara första isolerade `VINE-GEOMETRY-PoC1` för en sammanhängande karta, unik kapningsväg och tids-/renderingbevis. Utöka inte till full spelmotor.
3. **Håll B53-verifieringen separat** och återuppta den när Work är tillgängligt på dess faktiska äldre F8-commit. Skriv ett eget senare F6-verifieringsuppdrag om så beslutas.
4. Beslut om större mapper, accepterat monsterflimmer eller visuella kompromisser tas först när PoC-data ger skäl, inte på antaganden.

### Källspår och exakta länkar

**Primära kanonfiler (lokala lästa kopior):**
- `01_CANON_MASTER_SPEC_v1_1_ORIGINAL.md`, särskilt avsnitt 3/5/8/11.
- `02_BESLUTSAUDIT_FRAGA_01_50_ORIGINAL.md`, särskilt frågorna 7-10, 20-22, 50.
- `03_OPPNA_FRAGOR_OCH_TESTGRANSER_ORIGINAL.md`, särskilt C21-28/D29-36.
- `05_TEKNISKA_LARDOMAR_OCH_KODSPAR.md`, rådgivande H1-H5.
- `06_VERIFIERING_TESTKRAV_OCH_ROLLER.md`.

**Pinnad projektkod:**
- [Vinlogik `vines.inc`](https://github.com/Odourman/The-Cabin-Atari2600/blob/cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede/experiments/alpha1-two-monsters/src/vines.inc)
- [Raster-/tabellgenerator `generate.py`](https://github.com/Odourman/The-Cabin-Atari2600/blob/cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede/experiments/alpha1-two-monsters/src/generate.py)
- [Combat/objektval `combat.inc`](https://github.com/Odourman/The-Cabin-Atari2600/blob/cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede/experiments/alpha1-two-monsters/src/combat.inc)
- [RAM-layout `ram.inc`](https://github.com/Odourman/The-Cabin-Atari2600/blob/cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede/experiments/alpha1-two-monsters/src/ram.inc)
- [Frame/VBlank `main.asm`](https://github.com/Odourman/The-Cabin-Atari2600/blob/cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede/experiments/alpha1-two-monsters/src/main.asm)
- [Existerande tillväxt-/kapningsregression](https://github.com/Odourman/The-Cabin-Atari2600/tree/cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede/experiments/alpha1-two-monsters/evidence)

**Arkiv/aktuellt testbevis:**
- [MAIN V:s exakta ROM, färskbyggda symbolfiler och underlag](https://drive.google.com/file/d/1Ws_x17Xtt8OK2hpCrTses5ui2qoY3PDX/view)
- [MAIN VI:s senaste godkända utvecklartest](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42494097296)
- [MAIN VI:s testbevis på Drive](https://drive.google.com/file/d/1Y77gVDJOzDpm9ha6YW6vK3e0k_6W-JGJ/view)
- [MAIN IV beslut 53, äldre oberoende ALFA-1/F8-test](https://drive.google.com/file/d/1xHxifMmPotLStJPSNtHX9tQ3_oMu7LL0/view)
- [MAIN V till VI, gating/stopp](https://docs.google.com/document/d/1OLTFDuqaIbnQ7-jRvrJ75Oe7sbS5K3HMeYt6uv2iU-Q/edit)

**Hårdvarureferenser (research, inte canon):**
- [Stella Programmer's Guide, AtariAge HTML](https://www.atariage.com/2600/programming/2600_101/docs/stella.html): 76 cykler per rad, TIA-objekt, färger, playfield och 6532 RAM.
- [Stella Debugger](https://stella-emu.github.io/docs/debugger.html): kartläggning av mapper-typ och separat cartridge-RAM.
- [Stella dokumentation](https://stella-emu.github.io/docs/index.html): mapper-familjer och emulatorfunktion.

**Reproducerbar statisk resurskontroll:** `the_cabin_static_budget_audit.py` samt `THE_CABIN_MAINVI_STATISK_BUDGETAUDIT_2026-11-08.json`. Dessa bevisar arkivhash och symboltabellens resursmått, inte ROM-funktion.
