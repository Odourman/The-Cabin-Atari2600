THE CABIN — MAIN X, genomförbarhetsanalys T1, 2026-11-11

**Slutsats: T1 är genomförd som källmätning och reproducerbar geometrisk analys. Samlad garanti för alla framtida tillåtna ranktillstånd är INCONCLUSIVE.** En gemensam golvmodell går att formulera utan de gamla två ägarbanden. Båda rankorna kan i ett explicit hostexempel växa till motsatt del av rummet och lämna båda dörrarna förbundna. Det bevisar inte alla tillstånd. Exakta framtida celler, säkerhetsavstånd, fönsterundantag och vad som räknas som en tillräckligt generös passage är ännu inte bindande specificerade. Ingen slutlig maximal ranklängd eller 13-postskapacitet fastställs här.

**Mandat och identitet.** Hela arbetsordern lästes från Git-commit `debc8b4ebfdc7781d870de8800c23c245279360f`, `docs/analysis/MAIN_X_INTEGRERAD_GENOMFORBARHET_2026-11-11.md`. Senaste användarinstruktionen begränsar utförandet till T1. Teknisk källa är `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`; PoC/evidensreferens `54a5f090a50b8eab7adfb1261380c18e5ea0cc0d`. Befintlig original-ROM är 16 384 byte med SHA-256 `23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5`.

Master Spec v1.1, audit 1–50, öppna detaljfrågor samt dörr-/gångjärnstilläggen lästes som fullständiga Git-kopior från arbetsordergrenen. MAIN X:s uttryckliga förenklingar har företräde framför äldre spetsfärg-, flimmer- och dörrbladskrav. Drive-originalen har inte återhämtats i denna session; Drive-verktyg saknas. 9-novemberstilläggets krav används i den utsträckning de uttryckligen återges i den nya arbetsordern. Ingen ytterligare numerisk regel tillskrivs det olästa originalet. Alla använda kopior och inputhashar medföljer.

Originalets historiskt incheckade byggfiler och fem genererade include-filer är delvis äldre än den bevarade byggleveransen. Därför används den redan befintliga matchande original-snapshoten i PoC #12. Icke-genererade källor/generatorer/tillgångar matchar det tekniska Git-ankaret; skillnaderna redovisas i `inputs/source_versions.json`. Samtliga genererade källor kontrollerades mot oförändrade generatorer med skrivningarna infångade i minnet; renderlabels matchar banksymbolerna. De 58 paketerade inputfilernas hashvärden verifierades. Ingen assemblerfil eller spel-ROM genererades på disk eller byggdes.

**Den uppmätta stugan.** Alla rektanglar nedan är halvöppna: vänster/övre gräns ingår, höger/nedre ingår inte. X mäts i TIA-färgpixlar och Y i scanlines; det är inte ett påstående om kvadratiska TV-pixlar.

| Storhet | Verifierad koordinat eller storlek | Underlag |
|---|---|---|
| Bildkälla | 160×192 | Befintliga fyra dörr-PNG |
| Övre/undre väggs omslutningsrektangel | `[12,148) × [16,45)` respektive `[12,148) × [146,175)` | PNG; fönster och plankskarvar är hål i respektive omslutning |
| Sidoväggarnas omslutning | Vänster `[12,28) × [46,145)`, höger `[132,148) × [46,145)` | PNG inklusive dörrband; inte fulla fyllda kollisionsmasker |
| Konservativ golvram för befintlig rörelse | `[28,132) × [46,146)` = 104×100 = 10 400 pixlar | `main.asm`, `MoveMonster`, bildpixlar |
| Flickans toppvänstra heltalsposition | X 28–124, Y 46–134, inklusive ändpunkter | Rörelseklampar i `main.asm` |
| Monstrets positionsgränser | Samma intervall | `MoveMonster` i `combat.inc` |
| Logisk kropp | 8×12 | `DirStrip`, spritehöjd och kontaktlogik |
| Heltalsankare i tomt rum | 97×89 = 8 633 | Ovanstående gränser |
| Svarta fönster | `[72,88) × [26,35)` och `[72,88) × [156,165)` | Exakt PNG-avkodning |
| Befintliga rankrötter i golvbitmap | `[80,84) × [46,54)` och `[80,84) × [138,146)` | `VineRoot`, `RootRow`, generator |
| Dörrband | Y `[87,105)` | PNG och generator |
| Monsterinträden | Toppvänster `(28,90)` och `(124,90)` | `DoorX`, `EnterMonster` |
| Befintlig dörrberöring | Vänster X 28/29, höger X 123/124, Y 76–104 | `DoorTouch` |

D00_CC är pixelidentisk med den frysta Steg 3A-bilden vid `85c6bad9bc3545c87a955f89a5cfeb85bda9d96c`. Hela golvramen ovan har golvfärg i den stängda källbilden. Dekorativa plankskarvar och ljusbruna pixlar utanför huset får inte användas som genomgångar genom väggarna. Koden använder den fasta rektangeln, inte flood fill av bakgrundsfärgen. Utbuktande golvfärg mellan vissa planksegment utanför X 28–131 är inte automatiskt tillåten rörelseyta. En utökning av rörelsegränserna ingår inte i T1.

Dörrbladets öppna del går in över golvet; MAIN X anger uttryckligen att detta blad saknar egen golvkollision. Därför är det inte ett hinder i den logiska analysen. Kodens gränser hindrar fortfarande flickan från att gå ut genom öppningen. Stängningskontakten är en separat beröringszon, inte en vägg. De nuvarande v0.2-gångjärnens pixelkandidater är historiska indata, inte nya låsta koordinater för den förenklade dörrlinjen. T3:s raster-/linjeprov har inte utförts.

**Var den gamla kartan brister.** Den gamla kartan har 14 kolumner, X `[48,104)`, och tio åttaradersceller: övre Y 46,54,62,70,78 och nedre Y 106,114,122,130,138. Bitmapdomänen täcker 4 480 av golvramens 10 400 pixlar; 5 920 saknas redan före clearance. Det 20 scanlines höga glappet Y `[86,106)` innehåller dörrbandet. Dessutom finns sidoytor utanför de gamla 14 kolumnerna. `GrowMin/GrowEnd` och ägarregionerna delar rankorna i två separata femradsband. Befintlig kod uppfyller alltså inte hela den gemensamma golvytan.

Det går inte att fylla 20 scanlines med enbart hela åttaradersceller och samtidigt behålla båda befintliga cellfaserna: 20 mod 8 = 4 och de två radursprungen skiljer fyra scanlines modulo åtta. Detta är en mätt raster-/geometrifråga, inte ett skäl att behålla en dold förbjuden mittzon.

**Två transparenta testkartor.** Dessa är analysparametrar, inte nya spelregler eller ett beslut om framtida representation.

| Testkarta | Indelning | Antal cellpositioner | Vad den bevarar/ändrar |
|---|---|---:|---|
| H, `hybrid4x8` | 26 kolumner à 4 pixlar; 13 rader med toppar 46,54,62,70,78,86,94,102,106,114,122,130,138 | 338 | Bevarar alla gamla tio radrektanglar och båda 4×8-rötterna; lägger till mittområdet och sidorna. Raden 102–105 är fyra scanlines hög. |
| Q, `uniform4x4` | 26×25 celler, alla 4×4 | 650 | Täcker samma golvram med jämn delning. Tidigare 4×8-celler och rötter får inte låtsas vara oförändrade; detta är en alternativ testupplösning. |

Båda rankorna använder samma normaldomän i respektive modell. Det finns ingen övre/nedre ägarhalva. Varje ranka har egen ordnad hostväg och egen rot; kollisionen använder unionen av båda vägarna även om en framtida renderare låter kropparna flimra. Inga celler blir genomträngliga för att de är osynliga i en renderfas.

**Avstånd som faktiskt prövades.** H är horisontell pixelmarginal, V vertikal pixelmarginal. Sökningen jämför H=8/12 och V=12/16. Befintliga tre kolumners respektive två åttaraderscellers marginal motsvarar H=12 och V=16. H=8/V=12 är en strikt passformsnivå för en ensam 8×12-kropp, inte ett styrkt mått på generös spelbarhet. H=12/V=16 ger fyra pixlars rörelseslack för en ensam kropp i en rak korridor med dessa gap. Det bevisar inte att flicka och monster kan mötas sida vid sida utan dödlig kontakt.

För en kandidatcell B=`[l,r)×[t,b)` prövas vid höger tillväxt `[l,r+H)×[t−V,b+V)`, vid vänster `[l−H,r)×[t−V,b+V)`, vid nedåt `[l−H,r+H)×[t,b+V)` och vid uppåt `[l−H,r+H)×[t−V,b)`. Den bakomvarande sammanhängande rankdelen undantas därmed på samma sätt som i den gamla riktade clearancen. Alla andra upptagna rankrektanglar, oavsett ägare, ingår i provet. Numeriken är uttryckligen en testmodell; varken den eller den gamla implementationen upphöjs till canon.

Normalceller hålls H från sidogränserna och V från golvramens över-/underkant. Ett explicit testundantag tillåter en rankas egen startkolumn X 80–83 fram till första normalrad som uppfyller V. Det undantaget gäller inte godtyckliga väggnära svängar eller den andra rankans fönster. Den exakta framtida fönsteranslutningen måste bekräftas av MAIN; denna smala startkorridor är inte ett nytt dolt område eller en längdgräns.

Avstånd måste kontrolleras i pixlar. Två rader på en fyrpixelskarta betyder åtta pixlar, inte sexton. Nära den fyrscanlineshöga hybridraden kan samma indexradie också ge ett annat fysiskt gap. Att bara återanvända `±2` radindex efter kartbytet bevarar därför inte det gamla avståndet.

**Framkomlighetskriteriet.** För varje upptagen terrängbild byggs mängden fria toppvänstra 8×12-positioner inom de befintliga rörelsegränserna. Positioner länkas med ett pixelsteg upp/ned/vänster/höger om båda kropparna ligger fritt. Det ger monstrets geometriska fyrvägsgraf. Om hela denna graf är sammanhängande och båda inträdena samt stängningszonerna är åtkomliga finns geometriska kardinalvägar; flickan kan också använda sådana vägar trots att hon dessutom får gå diagonalt.

Detta är en analysoracle, inte en ny dynamisk tillväxtregel. Sökningen AVVISAR INTE steg för att en global BFS säger nej; lokalt accepterade steg kontrolleras efteråt. Annars hade en påstådd garanti varit cirkulär. I ett tomt rum är alla 8 633 ankare i en komponent. En separat vanlig AABB/BFS-implementation kontrollerar bitradalgoritmen på tomt rum, båda huvudfixturerna och valda söktillstånd.

Graferna beskriver terrängpassager för levande, ofångade aktörer. De lovar inte en dödsfri eller fångstfri väg mot rörliga fiender och aktiva spetsar. Fångst blockerar flickan enligt reglerna; kroppskontakt kan döda henne även i ett geometriskt öppet rum. Fraktionsrörelse, färskhet hos `GirlBlock`, aktiv spets-fångstzon och verklig bildruteordning är inte fullständigt verifierade av en statisk heltalsgraf.

**Konstruktiva resultat.** I H med H=12/V=16 finns 180 vanliga testceller plus sammanlagt fyra startkorridorceller. För varje ranka finns en explicit väg till samtliga 180 normalceller när den andra saknas. Med den andra roten närvarande hittas 173 målceller per ranka. Sju målceller nära det motsatta fästet saknar vittne i det använda tvåbendsbiblioteket; det är inte ett bevis för att de aldrig kan nås. Fullständiga vägar finns i `constructive_coverage.json`. Detta är lokal geometrisk nåbarhet, inte en reset-replay med verkligt LFSR och timers.

Ett samtidigt exempel med båda rankorna:

- Övre: `(13,0) → (13,2) → (9,2) → (9,10)`.
- Nedre: `(13,12) → (13,10) → (17,10) → (17,2)`.

Alla mellanliggande enhetsceller ingår. De fyra rakt ändpunktsgivna sträckorna betyder tre segment per ranka, totalt 30 celler och sex segment. Alla tillväxtsteg passerar lokal pixelclearance och minsta raksträcka före de valda 90-graderssvängarna. Övre vägen når Y 122–129 och nedre Y 62–69; båda korsar det gamla glappet. Den fria kroppsgrafen har en enda komponent med 6 177 ankare, båda dörrinträdena, startcentrum och båda stängningszonerna. Det är ett positivt geometritest, inte en ny ROM eller ett all-state-bevis.

**Ett reproducerbart negativt kontrollfall.** På Q, med oförändrat två-radersavstånd tolkat som H=12/V=8, växer övre rankan från `(13,0)` ned två celler, vänster fyra och ned tjugo till `(9,22)`. Den andra roten finns vid `(13,24)`. Alla steg passerar denna lokala testmodell. Den långa rankan slutar vid Y 138, så endast åtta pixlar återstår till golvramens nederkant 146. En tolv pixlar hög kropp kan inte passera under spetsänden. Den fria fyrvägsgrafen delas i komponenter med 2 581 och 4 837 ankare; dörrarnas inträden ligger i olika komponenter.

Detta falsifierar hypotesen att den gamla indexradien kan porteras oförändrad till en fyrpixelskarta och ändå säkra passage. Det är INTE ett canon-legalt 13A-4-motexempel, inte ett påstående att nya canon föreskriver V=8 och inte ett felbevis mot en ännu oimplementerad fullgolvs-ROM.

**Ytterligare hinder: rotåterväxt får inte ärva en total clearance-frisedel.** Befintlig `TryGrow` går vid tom `TipRow=$FF` direkt till `GrowPlace`, före grenen `GrowFromTip`. Där kontrolleras monster, men inte `TestCell/Clearance` mot rankbitmapen. Den gamla områdesuppdelningen dolde risken att en annan ranka närmar sig just det fästet.

I H, med de större testmarginalerna H=12/V=16, finns följande reproducerbara hostsekvens: båda rötter finns; övre rankan växer rakt från `(13,0)` till `(13,9)`; nedre bitmaproten kapas bort; övre växer ett ytterligare steg till `(13,10)` medan den andra saknas; därefter återkommer nedre roten `(13,12)` genom det gamla undantaget. Före återkomsten är kroppsgrafen sammanhängande. Efteråt slutar övre kroppen vid Y 130 och nedre börjar vid Y 138. Åttapixelsgapet kan inte passeras av en tolv pixlar hög kropp. Grafen delas i 4 005 och 3 649 ankare, med dörrarna på var sin sida. Samma vanliga clearancekontroll som för övrig tillväxt skulle ha avvisat just rotplaceringen.

Detta är ett exakt motexempel mot en direkt återanvändning av den gamla rotplaceringsgrenen på den gemensamma kartan. Fönsterundantaget från VÄGG-avstånd får inte antas vara ett undantag från ANDRA RANKANS avstånd. Fixturen antar, som befintlig kod tillåter, att bitmaproten kan vara bortkapad och återväxa. Den bevisar inte LFSR-/timer-nåbarhet från reset eller hela tidsförloppet genom återhämtningen. Om framtida canon avser en okapbar permanent bitmaprot måste det preciseras av MAIN, inte införas tyst för att avfärda testet. Inget nytt runtimefilter har implementerats. Fulla delstater och oberoende AABB/BFS-kontroll finns i `root_regrowth_probe.json`.

**Avgränsad parameterprövning.** Två kartor × fyra H/V-par × åtta externa hostfrön gav 64 fall med 120 schemalagda händelser vardera: 7 680 händelser, 4 677 topologikontroller efter tillståndsförändring och 248 suffixkapningar. Ingen frånkoppling hittades i denna sökning. Den separat konstruerade rotåterväxtfixturen ovan visar varför den ändliga sökningen ändå inte är ett garantiargument. Hostslumpen är Python-testindata, inte spelets LFSR; verkliga timers, levande monsters hinder, fångst och 2–3 sekunders återhämtning är inte en komplett tidsmodell här. 120 är ett teststopp, inte en maxlängdsregel. Alla tillstånds-/händelsespår och maxvittnen är arkiverade.

| Karta | H/V pixlar | Fall | Flest observerade celler | Flest observerade segment | Frånkopplade fall |
|---|---|---:|---:|---:|---:|
| H | 8/12 | 8 | 41 | 13 | 0 |
| H | 8/16 | 8 | 41 | 13 | 0 |
| H | 12/12 | 8 | 61 | 17 | 0 |
| H | 12/16 | 8 | 59 | 15 | 0 |
| Q | 8/12 | 8 | 71 | 17 | 0 |
| Q | 8/16 | 8 | 58 | 14 | 0 |
| Q | 12/12 | 8 | 77 | 17 | 0 |
| Q | 12/16 | 8 | 70 | 16 | 0 |

Dessa värden är varken slutliga maxima eller bevis för alla canon-tillåtna tillstånd. De avgör inte Issue #13/13A-4 på den gamla tvåregionskartan. Tabellen visar att en framtida fullgolvsbudget inte får anta att tidigare 13-, 22- eller 30-gränser automatiskt gäller.

Kapning modelleras matematiskt som borttagning av träffcell och hela det distala suffixet från rätt ordnade väg. Alla kapningsfall kontrollerade att tidigare fria kroppslägen fortfarande är fria. Att ta bort hinder kan inte förstöra en tidigare fri väg: C_free(före) är en delmängd av C_free(efter). Det bevisar inte hela uppdateringens timing, cachekorrekthet eller att alla nytillkomna fria lägen alltid ligger i samma komponent. T2:s representation och atomik är inte lösta av hostlistorna.

**En fri väg är inte samma sak som fungerande befintlig jakt.** En CPU-fixtur körde den verkliga bevarade `Combat`-rutinen och `DirStrip` på en syntetiskt uppsatt gammal terräng: övre rankan `(8,0)..(8,4)`, nedre roten `(8,9)`, monster vid `(64,62)` och fast spelarposition `(96,62)`. Terrängen byggdes med faktiska `TryGrow`-anrop med styrt Rand vid fixturuppsättningen. Under jaktprovet injicerades inte nya koordinater, Rand, HP eller timers; endast normal scratch-indata och det faktiska DirStrip-resultatet till monstrets mask matades mellan de isolerade rutinanropen.

Terränggrafen är sammanhängande med 8 105 fria ankare. En kardinalväg runt rankänden är 80 enpixelsteg. Trots det når monstret inte målet på 1 024 uppdateringar. X stannar inom 64–72, Y inom 56–69. Styrdelsystemets tillstånd upprepas vid uppdatering 272 och 784, period 512, medan spelarens mål och terrängen är fasta. Detta stämmer med att den största-axel-baserade jakten åter väljer riktning mot hindret i stället för att följa omvägen.

Detta är ett semantiskt CPU-motexempel mot att den befintliga styrningen i sig skulle garantera utnyttjande av alla fria vägar. Det är INTE en full världscykel: Rand, klocka och den andra dörrens timer ingår inte i cykellikheten. Inte heller är det en reset-nåbarhetsbevisning, ett TIA-/RIOT-timingprov eller ett nytt speltest i Stella. Den andra dörrens timer startar vid 100 och inget nytt monster föds i fixturen. Full källkod, versionsankare och hela spåret medföljer.

**Utbredning och framtida minnesbehov.** En slutlig största samtidig rankutbredning kan inte fastställas före låst framtida karta, numeriska avstånd och fönsterundantag. Det som kan redovisas är säkra rumsliga ramar för de uttryckliga modellerna och observerade, lägre hostexempel. 338 respektive 650 är cellpositioner i hela golvramen, inte ett påstående att så många celler kan vara upptagna samtidigt. Vid test H=12/V=16 ger endast de valda väggmarginalerna och startundantagen ramar på 184 respektive 348 tillåtna cellpositioner tillsammans. Dessa villkorade ramar är inte nya spelmaxima.

| Lagringsberäkning | H, full ram 338 positioner | Q, full ram 650 positioner |
|---|---:|---:|
| En tät union-bitmap, en bit per position | 43 byte | 82 byte |
| Två ägarskapsbitar per position | 85 byte | 163 byte |
| Radpackad union, fyra byte per rad | 52 byte | 100 byte |
| Fem PF-bytefragment per rad, full ram | 65 byte | 125 byte |
| Naivt bytebyte av gamla 30-byte-kartan till tät union, inkl. övriga 90 variabelbyte och 8 stackbyte | 141 byte | 180 byte |

Detta är kostnader för enkla kodningar, inte informationsteoretiska undre gränser för lagliga sammanhängande rankor. Metadata, ordning/ägarskap, spetsar, återhämtning, cache, köer och stack tillkommer där de inte redan ingår i den gamla layouten. Basen använder 120 byte variabler och åtta reserverade stackbyte; de åtta är inte fria variabler. Den naiva 43-byte-unionen överskrider redan 128 med 13 byte om övrigt lämnas som i basen. Det bevisar inte att standard-F6 är omöjligt: en annan kodning eller övrig RAM-omfördelning kan ändra budgeten, men hör till T2/T4.

Att packa endast modell H:s 184 parametriskt tillåtna positioner skulle ge 23 bitmapsbyte, men får inte användas som bindande budget innan just dessa testvärden, deras fullständighet och nödvändig adressöversättning har bedömts. Den gamla 13-postslayouten är inte därmed godkänd för den nya kartan. F6 ger mer ROM, inte extra RIOT RAM; inget F6SC har valts.

Host-oraclets fulla konfigurationsgraf har högst 8 633 hörn och 17 080 odirigerade kardinalkanter i tomt rum. En enkel visited-bitmängd kräver 1 080 byte före kölagring. Att oraclet används i analys betyder därför inte att en full BFS kan flyttas rakt in i 128-byte-runtime. Ingen sådan ny runtime-regel eller implementation föreslås som redan beslutad. Inga nya 6502-worst-case-cykeltal eller rastermarginaler hävdas i T1.

**Grindar och kvarstående hinder.**

| Del och exakt scope | Utfall |
|---|---|
| T1, mätning av befintlig grafik/logiska kroppar och reproduktion | PASS inom utvecklarens statiska/host-scope |
| T1, explicit gemensam karta med två samtidiga korsande rankor | PASS för angiven 30-cellsfixtur |
| T1, oförändrad två-radersradie på fyrpixelskarta | FAIL för den specificerade naiva portningshypotesen |
| T1, gammal clearance-fri rotplacering återanvänd på gemensam karta | FAIL för angiven rotåterväxtfixtur |
| T1, befintlig greedy-jakt garanterar att fria omvägar används | FAIL för den specificerade isolerade CPU-fixturen |
| T1, alla tillåtna framtida tillstånd bevarar spelbara passager | INCONCLUSIVE |
| T1, slutlig maximal samtidig utbredning/minneskapacitet | INCONCLUSIVE; villkorade ramar redovisade |
| T2 representation/atomik | NOT IMPLEMENTED / ej utfört i detta uppdrag |
| T3 full grafikprövning | NOT IMPLEMENTED / ej utfört i detta uppdrag |
| T4 integrerad CPU/TIA/RAM-budget | NOT IMPLEMENTED / ej utfört i detta uppdrag |
| T5 ROM-PoC-plan | NOT IMPLEMENTED / ej utfört i detta uppdrag |

PASS i tabellen är inte oberoende Verification-PASS, inte fullspelsgodkännande och inte ett generellt påstående om F6-genomförbarhet.

**Rekommendation till MAIN.** Använd den uppmätta golvramen och kroppsstorleken som tekniskt ankare. Välj inte en ny maxlängd. Precisera i stället explicit vilken framtida cellindelning, vilka fysiska marginaler, vilket smalt fönsterundantag och vilken passagekomfort som ska bedömas. Hybridkartan är en konkret första analyskandidat eftersom den bevarar gamla pixelrektanglar; den är inte beslutad implementation. Säkerställ att avståndskriteriet omfattar även första rotplacering och återväxt; fönsterundantaget gäller väggen, inte andra rankor. Begär därefter ett all-state-argument eller ett korrekt motexempel för fyrvägsframkomlighet i just den modellen. Bedöm dessutom en monsterstyrning som faktiskt kan ta en befintlig omväg; att terrängen är sammanhängande räcker inte. Dessa är rekommendationer, inte nya spelregler eller start av T2–T5.

En fristående uppackning och återkörning av samtliga fem hostskript gav byteidentiska tio centrala JSON-/SVG-resultat; kontrollhashar och stdout/stderr finns i `fresh_reproduction_check.json` och tillhörande loggar.

Kod, samtliga råresultat, tre geometriplotter, fullständiga källkopior, inputhashar och reproduktionsinstruktioner medföljer i COMPLETE_EVIDENCE.zip. De centrala analysfilerna exponeras också direkt på leveransgrenen. Python 3.12.14, Pillow 12.3.0 och py65 1.2.0 användes. Ingen ny ROM, ändring av spelregler, ändring av officiell main, merge, promotion eller oberoende Verification-PASS gjordes. Issue #13/13A-4 har inte duplicerats.

STOPP efter T1 → MAIN X.
