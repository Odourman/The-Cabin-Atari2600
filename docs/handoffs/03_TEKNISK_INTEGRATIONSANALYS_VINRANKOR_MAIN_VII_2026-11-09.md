# 03_TEKNISK_INTEGRATIONSANALYS_VINRANKOR_MAIN_VII_2026-11-09

THE CABIN — MAIN VII | TEKNISK INTEGRATIONSANALYS AV GEMENSAM VINRANKEKARTA
Datum: 2026-11-09
Status: RESEARCH / FÖRBEREDELSE. Ingen ROM-implementation, ny testkörning eller verifiering genomförd. Inga nya numeriska spelregler eller hårdvaruval beslutade.
1. UTGÅNGSPUNKTER OCH AUKTORITET
Canon: svenska Master Spec v1.1, beslutsaudit 01–50, senare explicita visualia 10/11/17–19 och senare uttryckliga beslut. MAIN VI:s tekniska förstudie 2026-11-08 ger analys, inte implementationstillstånd.
Nuvarande frysta integrerade F6-kodbas: experiment/mainv-captured-vblank-budget-20261108 @ cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede.
Senare isolerat, användarbeslutat monsterstarts-experiment: experiment/mainvi-monster-start-1s-5to10s-20261108 @ d6bfb7c40a8bd0d11a538ad31a6934a3c770da38. Det bygger 14 commits ovanpå cf6e7ce, ändrar combat.inc med 22 rader för de två första ankomsttiderna samt test/CI/dokumentation. Rekommenderad frysbar utvecklingsbas för nästa integration efter uttrycklig auktorisation är denna senare commit, så att det dokumenterade monsterstartsbeslutet inte av misstag försvinner. För studier av gammal F6-arkitektur gäller cf6e7ce som referens. Ingen av dem är officiellt main.
Separat visuell 4K-PoC: experiment/mainvi-vine-geometry-poc1-20261108 @ e38ad246ec34adfa57fadd954ba9bf9dc05ce3f3. 16x12 occupancy, 24 bytes, två SKRIPTADE rankvägar, ingen 6502-dynamisk växt/kapning/kollision och ingen full stuga. Hostmodellen i Python använder dessutom särskilda path-listor som INTE är inräknade i 24 bytes. Detta är inte integration eller ROM-prestandabevis.
2. KODGRANSKNING: VAD SOM MÅSTE ÄNDRAS TILLSAMMANS
- src/generate.py definierar VINE_COLS=14 och VINE_ROW_TOP=[46,54,62,70,78,106,114,122,130,138]. Rak rasteröversättning kring y=86–105 saknas i VineMap. DoorPF och genererad TIA-raster har särskilda skrivfönster i y=87–104.
- src/vines.inc: GrowMin/GrowEnd och RegionLo/RegionEnd avgränsar rankorna till två femradsregioner. En enkel ändring av deras konstanter är INTE en fungerande gemensam karta.
- CutCell är (row<<4)|col och förutsätter max 16 kolumner/rader. Vid större karta måste kodningen omprövas.
- AxeCutHit bestämmer i dag rankägare med radtest (row<5 => första rankan, annars andra). Den regeln är FEL när rankorna delar en sammanhängande kartregion och måste ersättas.
- FindNeighbour går efter närliggande belagd cell, utan lagrad föregångare/ägaretikett. Delad karta kräver bevis att de två 4-connected komponenterna aldrig berör varandra och att en ranka aldrig får sidokontakt/slinga som skapar tvetydighet; alternativt explicit väg/ägarinformation som bevisat ryms.
- Berörda databeroenden: ColOfX, RowOfY, RowTopB2, RowTop, Row3, ColByte, ColMask, clearancetabeller, AxePresence0/1/2, TestCell/SetCell/ClearCell, DirStrip, CellHitsMonster, AxeCutCheck, RetractStep, CaptureCheck, ShowTip, ljud och M1-fönsterrötter.
- TIA-kernel skiljer mellan fasta rumsrader, dörrband och befintliga rankrader. Gemensam karta måste ritas även över höjd som tidigare var reserverad för dörrar utan fel färg/ocklusion eller försenade PF-skrivningar.
3. MINNE OCH FORMAT – MATEMATIK, INTE LÖSNINGSBEVIS
Arkiverat exakt matchat F6-byggunderlag i MAIN VI:s förstudie: RIOT RAM $80–$F7 = 120 bytes spelvariabler, $F8–$FF = bara 8 bytes möjlig stackyta; bank 2 CodeEnd=$FF38, cirka 72 bytes marginal mot $FF80. Matcha alltid ombyggd ROM, .lst, .sym och SHA från SAMMA bygge; incheckade äldre bank2.sym kan ge 416 bytes felaktigt stor marginal.
Nuvarande VineMap är 10×3 PF-anpassade byte = 30 bytes. En rå 16×12 occupancy-bitmap behöver 24 bytes, men konvertering till PF0/PF1/PF2, rastertabeller, scratch-RAM, vägägare och CPU-tid räknas inte in. En 16×13-bitkarta tar 26 bytes. Exakt val 12/13 rader är ännu inte beslutat: visa i faktiskt stuggeometriskt koordinatkontrakt hur båda svarta fönsterankarna och hela dörrpassagen ryms. Kopiera inte PoC:ens helskärmsrader rakt av till F6.
Möjliga arkitekturvarianter att jämföra: A) kompakt bitkarta med härledd PF-rad och strikt enkelvägsinvariant; B) begränsad hjälpdatastruktur/ägarmarkör med faktiskt uppmätt RAM- och tidskostnad; C) omfördelade banktabeller/ROM utan cartridge-RAM. F6SC eller extra RAM kräver nytt separat användarbeslut. Inga dolda maxlängder, godtyckliga osynliga hinder eller godkända nya passageregler.
4. TEKNISKA INVARIANTER OCH GRÄNSER
Varje ranka ska komma från sitt svarta fönster; två oberoende sammanhängande, icke-grenade vägar. Ingen cell får tillhöra båda, nya celler får inte skapa sidokontakt med egen äldre väg eller med andra rankan. Varje snitt måste knytas till rätt ranka, bevara rotsegmentet och eliminera vägen bortom snittet; ingen annan rankas geometri får ändras.
Förflyttning och död/fångst måste fortsatt vara semantiskt korrekta oberoende av vilken sprite som syns. Spetsen ljusgrön och farlig; kroppen grön och hinder. Två monster får existera och jaga. Monster har huggprioritet före ranka; tre separata fire-kanter krävs vid fångst; andra rankan växer vidare. Dörrarnas visuella status följer faktisk öppen/stängd speltillstånd. Ingen osynlig vägg eller stängd passage får introduceras.
Utgå från befintlig kods VBlank TIM64T 31 och TryGrow-gate cmp #19. Den aktuella optimistiska marginalen är INTE ett grönt ljus; mät worst-case per faktisk ROM. Kontrollera 262 NTSC-rader i flera dynamiska lägen, kritiska 76-cykelrader, bankstubs, stack-high-water och överlapp med dörrbandet. Ett 262-radersgenomsnitt ensamt räcker inte.
P1 tidsdelas mellan två monster, två spetsar och yxa. Teoretisk 12–15 Hz/föremål under full samtidig belastning kan ge starkt flimmer. Beslut 18 säger minimera praktiskt flimmer men INTE nolltolerans; beslut 19 tillåter viss monsterflimmer och kort yxvisning. Flickan ska förbli tydlig och båda farliga spetsar läsbara. Inget numeriskt flimmer-PASS är godkänt.
5. FÖRESLAGEN METOD (INTE STARTAD)
Steg A: reproducera och hashankra ursprungsbygget från vald commit. Inventera faktisk .sym/.lst, stack/reserv och code ends för fyra banker. Skriv ett pixel-/gridkontrakt för båda fönster, rader 46–145, dörrband 87–104, väggar, två spelarkollisioner och sprites.
Steg B: bevisa delad geometrimodell och ägar-/väginvariant i en separat reproducerbar hostmodell som uttryckligen redovisar all extra RAM som krävs för 6502. Avgränsa fall: rot, rakt segment, 90-graderssväng, två rankor nära varandra, sidokontakt, snitt nära rot/spets, retraktion och återväxt.
Steg C: prova en minimal verklig F6-integrerad 6502-implementation som BÅDE ritar den gemensamma kartan i den ursprungliga stugan och hanterar naturlig dynamisk tillväxt/kapning. Ingen ny fristående 4KB-demo som slutresultat. Behåll oförändrade rumspixlar/dörrar och skärmschema så långt möjligt.
Steg D: rikta utvecklartester mot samma binär: färska builds, ROM/SHA och bankbudget; naturlig joystick/fire i faktisk Stella; scenarier som verkligen prövar rätt rankägare och fri kapning; långkörning och känd svår VBlank; videosekvenser, inte bara skärmbilder. Om input-harness misslyckas, flagga INCONCLUSIVE och använd separat metod, tillskriv inte spelkoden automatiskt felet.
Steg E: överlämna en enda sammanhållen leverans med exakta PASS/FAIL/INCONCLUSIVE/NOT IMPLEMENTED. Ingen merge eller slut-PASS utan oberoende verifiering.
6. RISKORDNING / STOPPVILLKOR
P0: Fel rankägare vid snitt eller tvetydig väg efter återväxt (semantiskt blockerande).
P0: VBlank/scanline överskrids, stack/ROM överlappar, eller ombyggd ROM inte matcher källor.
P0: Dörrpassager eller spelar-/monsterkollisioner blir falska/osynliga.
P1: Spetsen blir svårläst på grund av multiplex/färgsammanfall; aktuell risk kräver animation och användarbedömning.
P1: Slumpfördelningen/growth eller monsterstartsbeslutet ändras av oavsiktlig RNG-förbrukning.
Vid blockerande fall: rapportera minsta exakta felorsak, testad ROM, data och 2–3 konsekvensalternativ. Byt inte mapper eller regler automatiskt.
7. KÄLLOR
F6-bas: https://github.com/Odourman/The-Cabin-Atari2600/tree/cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede/experiments/alpha1-two-monsters
Senare monsterstart: https://github.com/Odourman/The-Cabin-Atari2600/blob/d6bfb7c40a8bd0d11a538ad31a6934a3c770da38/experiments/alpha1-two-monsters/MAINVI_MONSTER_START_2026-11-08.md
Gemensam 4KB-PoC: https://github.com/Odourman/The-Cabin-Atari2600/tree/e38ad246ec34adfa57fadd954ba9bf9dc05ce3f3/experiments/vine-geometry-poc1
MAIN VI fullständig förstudie: https://drive.google.com/file/d/1_Xu726ZSYLsqauy4JaKvFMKcpjm4BV9E/view
Master Spec original: https://drive.google.com/file/d/1ZIA4H784vfvYRlkN-x5nFxulKv--ANry/view
Audit 01–50: https://drive.google.com/file/d/16_plohQ03Vaouj-5VTSN1YQH_--d4scb/view
Visualia/Flimmer: https://github.com/Odourman/The-Cabin-Atari2600/blob/main/docs/canon/README.md
Beslut 53 begränsad ALFA/F8-verifiering: https://drive.google.com/file/d/1xHxifMmPotLStJPSNtHX9tQ3_oMu7LL0/view
