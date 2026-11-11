THE CABIN — MAIN X, T1B, 2026-11-11

**Resultat: ett villkorligt allhistoriebevis för geometrimodellen G1, två reproducerbara felvarianter och fortsatt INCONCLUSIVE för överföring till faktiskt fullspel.** Med T1:s hybrid4x8, H=12/V=16 och den angivna smala rotkolumnen kan global fyrvägsframkomlighet bevaras genom godkänd tillväxt, godtycklig suffixkapning och rotåterväxt. Det kräver att även rötter passerar clearance och att varje accepterad förändring valideras mot det redan uppdaterade logiska tillståndet. Beviset är inte en ny spelregel, en implementation eller Verification-PASS.

**Källor och mandat.** Fullständiga arbetsordern och T1-rapporten lästes vid `9523f98e2daec6708194f5776cb866d84db1ead1`; arbetsorderns egen commit är `debc8b4ebfdc7781d870de8800c23c245279360f`. Den oförändrade T1-leveransens COMPLETE_EVIDENCE.zip har SHA-256 `07e50f992421b4aa61d638cf146484dd2c425df6acf33cccd7909c9783b75aef` och medföljer som referens. Dess samtliga inre filhashar har kontrollerats. Teknisk F6-källa är `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`; matchande befintlig original-ROM är SHA-256 `23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5`, 16 384 byte. Inga nya spel-ROM:ar byggdes.

MAIN X:s senaste uttryckliga regler har företräde framför äldre motsägande canon. De fullständiga Git-källkopiorna i T1 bevaras oförändrade. H=12/V=16, kartindelning och rotundantag förblir PRELIMINÄRA ANALYSPARAMETRAR. Ingen ny längdgräns, svänggräns, regionuppdelning, odödlig rot eller begränsning till en enda tillväxt per bildruta införs.

**Det som bevisas.** Golvramen är [28,132)×[46,146); en logisk kropp är 8×12. De 8 633 heltalsankarna X=28…124, Y=46…134 får kanter vid fria kardinala enpixelsteg. Detta är samma terräng-/kroppsgraf som i T1. Framkomlighet betyder här att alla fria kroppslägen är sammanhängande och att båda inträdena och stängningszonerna förblir åtkomliga. Det lovar inte att en fångad/död flicka kan röra sig eller att levande monster aldrig kan döda henne.

G1 består av:

- De båda rankorna är tomma eller enkla, ordnade vägar från sina fasta rötter på den gemensamma kartan. Ingen gammal övre/nedre ägarhalva används.
- Ett tillägg ligger vid aktuell spets, följer tillåten kartdomän och passerar den fysiska riktade H/V-clearancen mot BÅDA rankorna.
- Även första rotplacering och återväxt passerar denna kontroll, i riktning inåt golvet. Undantaget mot den egna väggen undantar inte andra rankor.
- Varje godkänt tillägg ser tidigare godkända tillägg. Två tillägg får båda ske samma uppdatering om den andra kontrollen fortfarande går igenom.
- Kapning tar bort träffcell och hela det distala suffixet och lämnar ett prefix, eventuellt tomt. Paus, blockerade försök och återhämtning ändrar inte den fysiska rankterrängen.

Den lokala modellen använder ingen global BFS som godkännandefilter. Topologikontroll är en efterföljande analysobservation. Rotkontroll och aktuellt tillstånd är tekniska villkor för beviset; ingen ändring har införts i cartridge-koden. Den gamla ROM:en har varken denna fullgolvskarta eller den kontrollerade rotgrenen.

**Bevisets mekanism.** Ett tillägg av en cell blockerar bara en ny, rektangulär ankarskiva S utanför förälderns redan blockerade område. Fysisk clearance säkerställer en fri tre-sidig omväg U runt S. Alla gamla fria vägar som passerade S kan ledas runt på U. Samtidigt förblir de två rankornas förbjudna kroppsregioner 8-separerade. Det senare är en härledd invariant, inte en extra runtime-regel.

Vid borttagning av sista cellen var dess rotprefix redan närvarande när den lades till och har inte ändrats. U är därför fortfarande fritt från prefixet. Den andra rankan kan inte ha lagt sig i U eftersom 8-separationen förhindrar det. S, som nu blir fritt, ansluter till det redan fria U. Därmed är även NYTILLKOMNA fria lägen anslutna efter kapning; argumentet är starkare än enbart att gamla vägar inte kan förstöras av hinderborttagning.

Ett helt suffix behandlas matematiskt som upprepade terminalborttagningar. Detta är ett bevisknep för slutresultatet, INTE tillstånd till flerbildruteretraktion. Kontrollerad rotåterväxt använder samma omvägsargument från golvgränsen. Induktion ger säkerhet för varje ändlig händelsehistoria, utan testhorizon eller maxlängd som bevisantagande. Hela argumentet och samtliga mängdinklusioner finns i `PROOF.md`.

För att vara tydlig: en matematiskt säker övermodell behöver inte återskapa exakt LFSR eller timers. Vilka som helst av dess säkra terrängövergångar kan väljas eller fördröjas utan att invarianten går sönder. För att överföra slutsatsen till ett spel måste däremot alla accepterade verkliga terrängändringar följa just modellkontraktet. Detta är inte bevisat för befintlig eller framtida ROM här.

**Verifiering av de lokala premisserna.** Exakt kollisionsmängd för samtliga 988 cellpositioner i de två kartorna kontrollerades mot direkt AABB-överlapp för samtliga 8 633 ankare. Därefter verifierades följande utan slump:

| Karta, H=12/V=16 | Kontrollerade rotplaceringar | Kontrollerade spetsutvidgningar |
|---|---:|---:|
| hybrid4x8 | 2 | 1 328 |
| uniform4x4 | 2 | 2 580 |
| Totalt | 4 | 3 908 |

Samtliga lokala inklusioner gick igenom, inklusive fyrscanlinesraden i hybridkartan. Tolv utåtriktade ingångskanter kan inte vara accepterade steg: en enkel rotväg har redan dessa celler i sitt prefix. Detta visas av den kontrollerade ingångskedjans gradstruktur, inte av godtycklig beskärning av sökningen. Ingen tillåten ny svängregel har lagts till.

Detta är full täckning av de lokala geometrifall som induktionsbeviset kräver, INTE full tillståndsenumerering av spelet. Beviset är ett granskningsbart matematiskt argument med exekverbara kontroller, inte en maskinverifiering i en formell bevisassistent eller oberoende Verification.

**Kompletterande spårkontroller.** Alla 256 kombinationer av kvarvarande prefix av T1:s positiva två-ranksfixtur kontrollerades, inklusive tomkapning av båda. Dessutom kördes 16 deterministiska hosthistorier, åtta per karta, med 256 schemalagda händelser vardera. Sammanlagt 4 096 händelser gav 246 godkända rotplaceringar, tre avvisade rotförsök, 1 147 godkända och 2 242 avvisade tillväxtförsök samt 458 suffixkapningar. I dessa historier kontrollerades 1 285 terminalborttagningar mot det förutsagda frigjorda området och den fria omvägen.

Invarianterna bestod i alla dessa spår. Simulatorn skulle stanna med ett fel om en invariant bröts; den väljer inte bort sådana tillstånd med en global säkerhetsoracle. Sökningen tillåter fler riktningsval än den gamla minsta-raksträckan/LFSR-policyn. Dessa ändliga spår är corroboration, inte grunden för allhistoriepåståendet.

**Motbevisat: okontrollerad rotåterväxt.** T1:s tidigare motexempel reproducerades. I hybrid4x8 finns båda rötterna; övre vägen går rakt `(13,0)…(13,9)`. Nedre roten kapas; övre avancerar till `(13,10)`. En återkomst av nedre roten `(13,12)` genom den gamla clearance-fria grenen lämnar bara åtta pixlar mellan Y 130 och 138. Kroppsgrafen delas i 4 005 och 3 649 ankare, med dörrarna i olika komponenter.

G1:s rotkontroll avvisar exakt denna återkomst utan att ändra terrängen. Efter att övre sista cellen kapas bort godkänns nedre rot igen, och grafen är sammanhängande. Fixturen har fulla delstater. Den är inte en normal reset-replay och bevisar inte det exakta återhämtnings-/LFSR-tidsförloppet. Den motbevisar säkerhet för den specificerade direkta rotbypass-portningen, inte canon eller hela standard-F6.

**Nytt motbevis: två godkännanden från samma gamla snapshot kan vara osäkra tillsammans.** Före tillväxt finns övre vägen `(13,0)…(13,8)` och nedre roten `(13,12)`. Gapet är Y 114–137, 24 pixlar. Övre kandidat `(13,9)` nedåt och nedre kandidat `(13,11)` uppåt passerar VAR FÖR SIG H=12/V=16 mot samma före-bild. Vardera enskild ändring lämnar ett 16-pixelsgap.

Om båda därefter införs utan ny kontroll återstår åtta pixlar mellan Y 122 och 130. Grafen delas åter i 4 005 och 3 649 ankare. Valideras de däremot i någon av de två ordningarna mot uppdaterad terräng godkänns det första och avvisas det andra; i båda fallen kvarstår en sammanhängande graf med 7 709 fria ankare.

Detta motbevisar den angivna stale-snapshot-varianten G2. Det är INTE ett påstående att den gamla tvåregions-ROM:en redan har just detta fullgolvstillstånd eller denna batchbugg. Den befintliga `VineLoop` kör rankorna sekventiellt och läser den gemensamma bitmapen efter föregående placering. Den logiska egenskapen är värd att bevara. Ingen scheduler-, cache- eller atomikimplementation har gjorts i T1B.

**Varför befintlig monsterstyrning kan missa en fri väg.** Den bevarade ursprungliga F6-kodens `Combat` och `DirStrip` kördes på samma syntetiska terräng som i T1, utökat till 1 536 uppdateringar. Övre gamla rankvägen är `(8,0)…(8,4)` och den andra rankan har bara sin gamla rot `(8,9)`. Monstret startar vid `(64,62)`, flickans fasta mål är `(96,62)`, Speed=127 och HP=5. Den andra dörrens timer startar vid 100 och ingen ny fiende föds under fixturen. Källor och ROM är oförändrade; Rand styrs bara under terränguppsättningen, inte under jaktuppdateringarna.

En vanlig AABB/BFS-kontroll visar en sammanhängande graf med 8 105 ankare och en 80 enpixelsteg lång väg. Ett komprimerat referensspår är `(64,62)→(72,62)→(72,86)→(96,86)→(96,62)`. Det är en geometrisk referensväg, inte en ny implementerad monster-AI.

Den faktiska styrningen når inte målet. Den stannar inom X 64–72, Y 56–69. Var sextonde Tick väljer den i huvudsak den axel som har störst avstånd till flickan. Vid barriären dominerar det horisontella målavståndet, så riktningen mot väggen återväljs. När rörelsen blockeras väljer den andra axeln MOT flickans Y, inte en ihållande omväg bort till rankänden Y 86. Någon kvarvarande navigationsavsikt runt hindret lagras inte.

Masken beräknas för föregående riktning; koden använder därför den gamla riktningen på uppdateringsrutan för att inte använda fel rörelsemask. Detta förklarar en del av bytefördröjningen, men löser inte den myopiska vägvalsprincipen. Fixturen visar följande upprepning i styrdelsystemet:

| Uppdatering | X/Y | ChaseDir | SpeedAcc | Tick mod 16 | MonsterBlock | Rand | Andra dörrtimern |
|---|---|---:|---:|---:|---:|---:|---:|
| 272 | 72/62 | 0 | 240 | 0 | 0 | 108 | 83 |
| 784 | 72/62 | 0 | 240 | 0 | 0 | 27 | 51 |
| 1296 | 72/62 | 0 | 240 | 0 | 0 | 232 | 19 |

Perioden är 512 uppdateringar; 753 parvisa styrtillstånd med denna förskjutning jämfördes och matchade. Rand och dörrtimern matchar uttryckligen INTE. Det är alltså ingen full världscykel eller bevisning av en hel spelomgång. CPU-fixturen kör isolerade semantiska rutiner och syntetiskt uppsatt terräng, inte full normal reset, native TIA/RIOT-timing eller ett Stella-bildruteprov. Uppdateringarna får inte kallas uppmätta normala bildrutor.

En sammanhängande terränggraf är därmed inte tillräckligt bevis för att den befintliga styrningen använder vägen. Att flickan rör sig, en annan fiende anländer eller terrängen kapas kan bryta de fasta villkoren; fixturen är inte ett påstående om en permanent säker zon i varje verklig omgång. Någon ny jaktregel eller navigationsimplementation har inte valts.

**Vad som nu är fastställt respektive öppet.**

| Fråga och exakt scope | T1B-resultat |
|---|---|
| G1: alla ändliga geometriska historier bevarar kroppsgrafens sammanhang | BEVISAT VILLKORLIGT genom induktionsargument + full lokal kontroll |
| G1: alla nya fria lägen efter suffixkapning ansluter | BEVISAT VILLKORLIGT; inte bara monoton fri yta |
| G1: båda dörrinträdena/stängningszonerna förblir åtkomliga | BEVISAT VILLKORLIGT för angivna gränser och 8×12-kropp |
| G0: återanvändning av clearance-fri rotplacering är generellt säker | MOTBEVISAT av reproducerad hostfixtur |
| G2: var för sig godkända stale-snapshot-tillägg kan alltid kombineras | MOTBEVISAT av nytt hostmotexempel |
| Befintlig greedy-styrning utnyttjar alltid en geometriskt fri väg | MOTBEVISAT för angiven isolerad CPU-fixtur |
| Befintlig/framtida ROM uppfyller G1-kontraktet på full karta | INCONCLUSIVE / inte verifierat |
| Canonens slutliga numeriska karta/avstånd/rotfotavtryck är låsta | NEJ; fortfarande preliminära analysparametrar |
| Full spelbarhet med rörliga monster, fångst, subpixelrörelse och korrekt rendering/timing | INCONCLUSIVE / inte prövat här |
| T2–T5 | EJ STARTADE |

I modellen betyder ofarlig/farlig spets ändrad fångstförmåga, inte ändrat fysiskt cellfotavtryck. En framtida regel där aktivering återinför ett tidigare genomträngligt kroppshinder kräver en motsvarande tilläggskontroll och ligger utanför detta bevis. Inga synliga/hörbara aktiveringssignaler införs.

**Rekommendation.** Behåll G1 som ett granskningsbart geometriskt säkerhetskontrakt för den fortsatta bedömningen, utan att anta att preliminära mått därmed är canon. Rotundantaget ska särskiljas från andra rankans clearance; accepterade förändringar får inte bygga på inaktuellt terrängunderlag. Då finns ett allhistorieargument som inte kräver en global BFS vid varje tillväxt. Att en faktisk F6-implementation ryms och följer kontraktet måste senare visas separat. För monster måste geometrisk tillgänglighet och styrningens framsteg/liveness bedömas var för sig. T1B väljer inte någon ny algoritm eller datalayout och påbörjar inte T2–T5.

En separat uppackning och återkörning av alla fem hostskript gav byteidentiska fem centrala resultatfiler (referensidentitet, lokalcertifikat, övergångsspår, CPU-spår och omvägsdiagram). Fullständiga kommandon, stdout/stderr och hashjämförelsen finns i paketet.

Fullständigt bevis, lokalcertifikat, övergångsspår, CPU-spår, referensväg, oförändrad T1-källa och reproduktionskod medföljer. Detta är utvecklarens analys, inte oberoende verifiering. Ingen spelkod, officiell ROM, main, regel eller hårdvarutyp ändrades. Ingen merge eller promotion.

STOPP → MAIN X efter T1B.
