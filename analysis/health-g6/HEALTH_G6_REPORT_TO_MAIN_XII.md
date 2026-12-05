# THE CABIN · HEALTH till MAIN XII
## G6 · Timing, kodhälsa och CPU-marginal
2026-12-05

**Beslutunderlag för MAIN XII.** HEALTH reproducerade 2 153 overscan-cykler i två emulatorer, tre över budget. Det exakta RAM-vittnet kan inte uppstå via normal spelning. När den bevisat ogiltiga dörrtimerkombinationen rättades lokalt kvarstod 2 153 cykler, så den dyra kodvägen bör optimeras. Betydligt större marginal kan komma från rektangelsökningen än från att justera gränsen. G6:s HUMAN PLAYTEST HOLD gäller fortsatt.

Evidensnivå **HEALTH_DIAGNOSTIC_BUDGET_FAIL** i ett injicerat tillstånd. Global worst-case för naturligt spel är fortfarande öppen. Ingen produktändring genomfördes.

## 1. Objekt och beviskedja

| Objekt | Låsning |
|---|---|
| G6, NTSC, F6, 16 384 byte | Implementationscommit `6c766688a329cbb8d4e8fab336b9905ebe129135` |
| ROM SHA-256 | `e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796` |
| Auktoritativt genererat källarkiv SHA-256 | `fe7de3ee5f084e41db3a314b2c8e545c6ef17fd0b7bdad06e85378f09e309386` |
| Pachinko-arkiv SHA-256 | `02d960923aed8f5f323c00f14da1c6034f365c88c6d06db593a5514f04939d3c` |
| Gemensam ATARI2600 TOOLCHAIN V1, yttre ZIP SHA-256 | `b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b` |

Livekontroll av PR46 bekräftade MAIN XII:s hold och mottagen Pachinko-slutleverans. PR46:s Z7-head `5902dab5410c95fee889c3b1d5330c2fea30b20b` är bas för den isolerade analysgrenen. Den frysta G6-byggkällan kommer från det hashverifierade genererade arkivet. Två rena native DASM 2.20.14.1-byggen matchade varandra och Drive-ROM bytevis. Toolchainens SHA-manifest, DASM-test och Gopher2600 v0.55.0 i 1 800 bildrutor passerade. Stock Stella 6.7.1 startade med SDL dummy. Den projektspecifika observatören byggdes separat från Stella 6.7.1 `bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94` med Pachinkos arkiverade patch. Den läser timerbuss, faktisk input, register, ljud och bilddata. Endast testfallen med uttrycklig fixture skriver en gång i RIOT RAM. Lokal Xvfb-smoke stannade vid saknad `xvfb-run`. Actions byggde observatören med Xvfb och xdotool tillgängliga. Slutliga Stella-mätningar använder SDL dummy och samma faktiska TIA-kärna.

Källor: [MAIN XII:s hold](https://github.com/Odourman/The-Cabin-Atari2600/pull/46#issuecomment-7427449535), [Pachinkos slutrapport](https://github.com/Odourman/The-Cabin-Atari2600/blob/3a817dccba82b9a8bbcab851458b8176a3ee518b/verification/pachinko_g6/FINAL_CLOSURE_TO_MAIN_XII.md), [G6:s utvecklingsrapport](https://github.com/Odourman/The-Cabin-Atari2600/blob/62fc6b17612e0d251192662ec454586f3694da2a/development/gr1/REPORT_TO_MAIN_XII.md), [fryst källarkiv](https://drive.google.com/file/d/16CdbvLPmwGxtTa8iJv_bBqUpSnHprT2v/view) och [gemensam verktygskedja](https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F).

## 2. P0 · Native reproduktion

| Injicerat startfall | FIRE | Gopher VB/OS | Stella VB/OS | Stella följande VB/OS |
|---|---|---:|---:|---:|
| Ursprungligt Cool 0, Swing 0 | Släppt | 1727 / 2145 | 1727 / 2145 | 2026 / 1911 |
| Cool 1, Swing 0 | Släppt | 1727 / 2149 | Äldre arkiv 1727 / 2149 | – |
| Cool 0, Swing 1 | Släppt | 1804 / 2149 | Äldre arkiv 1804 / 2149 | – |
| Cool 1, Swing 1 | Släppt | 1804 / 2153 | Äldre arkiv 1804 / 2153 | – |
| Cool 9, Swing 1 | Släppt | 1804 / 2153 | 1804 / 2153 | 2026 / 1915 |
| Samma 9/1, FIRE nedtryckt i första uppdateringen | Tryckt | – | 1804 / 1340 | 1191 / 125 |
| 9/1 med båda levande slots dörrtimer satt till noll | Släppt | 1804 / 2153 | 1804 / 2153 | 2026 / 1915 |

Samtliga mätta fulla målbildrutor har 262 rasterlinjer. Stella första overscan-poll vid 2 153 är `[200930,2153,64,0]`, där tredje värdet är TIM64T-intervallet och sista är TIMINT. Timer startar vid emulatorcykel 198777. Motsvarande FIRE-tryck ger poll 200117 med samma start, en skillnad på **813 cykler**. Budget 2 150 överskrids med 3 cykler. Till TIM64T:s nominella 35 × 64 = 2 240 återstår 87 cykler. Bit 7 (timeout) var noll. VBLANK startas med 43 × 64 och har projektgräns 2 600. Gophers bit 6 kan vara satt vid VBLANK-poll och representerar PA7.

I bank 3 läser `$F11D: LDA $0C` TIA **INPT4**, sparar värdet i `Input` och testar det i `$F127: BMI GirlMayMove` efter Swing-kontrollen. Bit 7 hög betyder släppt. Gopher exponerar även låga open-bus-bitar, vilket ger samma förgreningsbeslut. Skrivning på TIA `$0C` adresserar **REFP1**. Flat RAM för båda adresserna återinför Pachinkos tidigare modellfel. I släppt 9/1-fallet har båda räknarna just dekrementerats och Swing är noll. Spelaren rör sig och går in i både rank- och midpointkontroll. Uppdaterad spelarposition förändrar dessutom de efterföljande sökvägarna. 813 är hela fasens skillnad, uppmätt med exakt samma ursprungliga RAM. Gophers CLI avvisade FIRE-kommandot i denna version. Den loggen ligger separat som verktygsavvikelse. Kontrasten använder Stellas faktiska controllerläsning.

## 3. P0 · Nåbarhet och närmaste verkliga vittnen

**Det exakta vittnet är onåbart utan tillståndsinjektion eller korruption.** Vid start har `HP=0` innan dörrtimers initieras. `MonsterStep` dekrementerar dörrtimern endast för en död slot och grenar till `EnterMonster` exakt när den blir noll. `EnterMonster` sätter positiv HP och lämnar timern noll. `DoorTouch` kan öka timern enbart när HP är noll. `SetDoorWait` kan ge positiv timer först efter att `DEC HP,x` faktiskt dödat monstret. Källans samtliga skrivställen följer invarianten `HP[x] > 0 ⇒ DoorTimer[x] = 0`. Vittnet har `HP=5,5` och `DoorTimer=1,1`. Motprovet med båda timers noll etablerar att just den motsägelsen inte behövs för timingtoppen. Övriga fält i motprovet är fortfarande syntetiska i sin kombination.

- Klockan är 99:59 och delräknaren 59. `ClockTick` går igenom takgrenen och förbrukar 38 cykler mot 19 i nästa uppdatering. Tick 15 går till 16, vilket utlöser omstyrning för slot 0. Takvärden i isolation är förenliga med källan. De arkiverade naturliga banorna nådde högst 0:57 och bildrutans Tick kan rulla oberoende av klockan.
- Flickan börjar vid (48,42) med båda fraktioner 255 och rör sig nedåt. Midpointkontrollen aktiveras av heltalssteg ±2. Båda monsterhastigheter är 249 och båda ackumulatorer 255. Båda tar rörelsesteget. Stun och ljudräknare börjar på noll. Expert kan generera 249 efter tidsbias, men samtidig högsta hastighet, ackumulatorer, monsterpositioner och rankgeometri är inte härlett från legitim start.
- Båda rankorna har maximal längd för de aktuella vägarna 2 och 8, 39 respektive 43. Två av rektanglarna besöker kakelraderna 5–6, slot 0 besöker 4–6. Samtliga tre är missar trots dyr sökning. Väglängd, överlapp och ägarprioritet måste fortsätta bedömas separat. Inget krav på att rankorna aldrig får överlappa.
- Lokal invariant för levande spelare med Swing > 0 är `Cool=Swing+8`. I arkiven matchade 5 250 observerade fall. 9/1 reparerar den lokala invarianten, medan 1/1 och 0/1 bryter den. Speluppdateringen publicerar pending i `GRFlags` efter båda monsterstegen. Följande VBLANK konsumerar dörr, kontakt och FIRE i den ordningen, sedan rankarbete och rendering. Vittnets första overscan och den efterföljande VBLANK-toppen 2 026 hör till olika faser av samma förlopp.
- 24 000 utvalda naturliga bildrutor ur 14 bevarade Stella-banor lästes om från råtelemetri. Bland 48 000 monsterslotprov fanns noll positiva dörrtimers på levande slot. 2 104 bildrutor hade två levande rankor och två levande monster. Max VB 2 302 och OS 1 912. Ingen av de utvalda bildrutorna överskred 2 150. B referensbildruta 3634 hade VB 1 319 och OS 1 912, båda monster levande, ranklängd 16/24, spelaren (48,31) och tid 0:56 + 16 bildrutor. B bildruta 2311 var närmare målbelastningen i ranklängd, 43/24, med VB 1 757 och OS 1 698. Rapportens naturliga toppar kommer från olika verkliga bildrutor.
- Två nya kallstartsbanor med kontrollerad joystick och FIRE utan RAM-skrivning kördes med 300 fångade bildrutor vardera. Efter uppstart har båda 295 kompletta dubbelpoll-bildrutor med exakt 262 linjer och bit 7 klar. Normal period 14 gav VB/OS 1 420/1 360. Expert period 7 gav 1 574/1 360. Båda innehåller faktiska tryck, släpp och ställningsförändringar. Försök att spela upp en äldre rå kontrolltape i den senare observatören gav callback-ordningsfel vid en extra SWCHB-läsning. Den avbrutna banan räknas inte. Den arkiverade referensen och de två nya kallstartsbanorna hålls åtskilda i evidensen.

Hela den motsvarande 2 153-vägen med naturligt uppbyggt RAM förblir obevisad. Arkivets närmaste profiler räcker för åtgärdsprioritering, men inte som global nåbarhetsgräns.

## 4. P1 · Instruktionsprofil och fasfördelning

Tiderna nedan kommer från samma släppta 9/1-fall på fryst binär. Native Gopher TV/CPU-stegning mäter mellan timerstart och första poll, med fysisk linje- och bankväxlingstrace. Inkluderade delanrop får inte summeras ovanpå överordnade rutiner.

| Fas / rutin | Bank | Cykler | Inkluderade delanrop |
|---|---:|---:|---|
| Första VBLANK | 0/3/1 | 1 804 | 657/260/887 per bank |
| Första overscan | 2/3/1 | 2 153 | 7/910/1 236 per bank |
| UpdateSound + ClockTick | 3 | 28 + 38 | Tysta kanaler, passerar 99:59-grenen |
| MoveGirl | 3/1 | 883 | RectService 302 och GRSweep 296, varav CLService 237 |
| MonsterStep, slot 0 | 3/1 | 629 | Chase 612, MonsterAdvance 506, RectService 407 |
| MonsterStep, slot 1 | 3/1 | 449 | Chase 432, MonsterAdvance 401, RectService 302 |
| Övrig fas och yttre anropskostnad | 2/3/1 | 126 | Timerfas, spelkontroll och anropsövergångar |
| Följande VBLANK | 0/3/1 | 2 026 | CLDoorFast 17, Contact 280 (CLService 253), FireSampled 19, Grow 853 (SyncTip 394) |
| Följande overscan | 2/3/1 | 1 915 | MoveGirl 668, MonsterStep 554 + 524 |

Tre RectService-anrop tog 1 011 cykler, **47 %** av första overscan. Bankstubben gör en absolut hotspotload och JMP vid inträde och retur. Det är 14 CPU-cykler per rundtur via F6-stubbarna, med yttre JSR/RTS ytterligare 12. Det finns ingen vinst i att byta ut den beprövade returordningen bara för färre bytes. Både midpoint och nästkommande Contact måste fortsätta kontrollera levande slots även när P1 inte visar dem. Flytt av midpoint till nästa VBLANK ändrar när monstrens position observeras och kan ändra kontaktprioritet. Tidig dörravvisning vid X 3–93 fungerar redan, med långsam DoorTouch för kanterna. Cut, tillväxt och SyncTip ska behålla nuvarande ordning och ägarskap. G5:s `Edges`/$92-konflikt är en praktisk spärr mot nya fasöverskridande alias.

## 5. P1 · ROM, RAM och stack

| Fysisk bank | Första adress efter innehåll | Sammanhängande byte före $FF70 | Intern kapacitet |
|---|---:|---:|---|
| 0 | $FF1C | 84 | Synlig kernel, tabeller och sidjusteringar. Räkna inga extra utan ny beamkontroll. |
| 1 | $FF59 | 23 | 15 NOP-byte $F0C9–$F0D7 skyddar adresser från CutService $F0D8. |
| 2 | $FEEF | 129 | **2 944 byte $F023–$FBA2** upptagna av oanvända PairLo/PairHi/PairData. |
| 3 | $FF6E | 2 | Adressbundna kodblock. Varje lokal förkortning kan kräva att efterföljande adresser hålls med fill. |

Tailbytes är verifierade som $FF i de fyra faktiska 4 KiB-bankerna. F6-stubbar och avgränsningar finns i $FF70–$FFEF, hotspots $FFF6–$FFF9, vektorer $FFFA–$FFFF. Pair-tabellernas enda assemblerreferenser går mellan de tre tabellerna och deras generator. `pair.inc` $F000–$F022 är däremot levande kod och tar emot `GRCorpseJump` via `ToPair`. Behåll corpse-vägen, `TopBand` på $FBA3 och aktuella synliga adresser. `CheckPair` och `PairReturn` ser föräldralösa ut efter källreferenskontroll. De ingår inte i den första förändringen. Ingen CPU-vinst kommer av att reservera tabellutrymmet.

| RIOT-intervall / alias | Livslängd och skydd |
|---|---|
| $80–$89 | Två rankprefix med Base/Length/Limit/Partial/Timer. Lever över bildrutor och banker. |
| $8A–$A1 | Speldelta och persistenta fält bland faslokala slotar. $91–$92 är MonsterDrag, $92 får inte användas som Edges. $9B/$9C återanvänds efter logik som GirlPtr, $9D JoyIndex→RenderInk, $9E QY→ObjectFlip. Ingen körande läsning av QY hittades, ObjectSelect skriver ObjectFlip inför kernel. |
| $A2–$BF | Logik i overscan/VBLANK, därefter Mix0–2 och andra renderingsvärden. $B8 är GRFlags från Game till konsumtion i SelectRender, sedan del av Mix2 eller separat resultatskärms `MenuD2`. Attackens lågbitar måste överleva mellan monster-/kontaktbearbetning. |
| $C0–$DF | Både monster, dörr, spelartillstånd, klocka, attack och ljud. Persistenta genom fasgräns. |
| $E0–$EF | Positionering och stackfria rektangelscratch; klippta attackrutor har explicit tomsentinel. $EE Input måste vara det latched värde som används även i VBLANK. |
| $F0–$F4 | Rekord och RunMode. Rekord överlever rundreset. |
| $F5–$FF | 11 byte reserverad stack, inom 128 byte RIOT. Native uppmätt 5 byte OS och 6 byte VB, min SP $F9 i VB, 5 reservbyte kvar. |

Behåll CL1-B v3b:s Y-baserade radsökning, bankretur, och dess förenklade kontaktkontext. HEALTH v2:s fysiska 265-linjeskada är skild från G6:s 262-linjers budgetrisk. Z7-gången, RC1-B:s rasterankare och RC2:s klippta yxprep är relevanta baslinjer. G6 flyttar redan kontakt efter monsterstegen och måste bevara denna fasrelation. Historik är återanvänd bevisning, medan värdena för G6 ovan kommer från färska instruktioner eller de uttryckligen identifierade G6-arkiven.

## 6. Rangordnad implementationsplan
Alla besparingar i denna del är **uppskattningar**. Ingen produktkod ändrades.

| Prio | Fil/rutin och nuvarande kostnad | Förändring och förväntad effekt | Risk och beviskrav |
|---|---|---|---|
| 1 | Bank 1 `logic.inc: RectService`, 302 + 407 + 302 i vittnet | Efter kvantisering, före `RectRow`, avvisa rektanglar helt inom rader 4–6 när vänsterkolumn ligger strikt höger om **båda** rankvägarnas största möjliga X i bandet. En 16-byte fullvägstabell, inga nya RAM-byte, ingen extra stack. För de tre missarna utförs ingen radsökning. Bruttovinst på dessa anrop väntas vara väsentligt över 103 cykler för hela fasen. | Kostnad läggs till när gaten faller igenom. Mät både hit/miss-kataloger, vanligt kallt spel och värsta fallback. Bevisa carry, oförändrad HitOwner vid miss och prioritetsordning. Godkänn endast med native ≤2 050 i det riktade fallet och ≤2 150 över relevant utökad fallbackmatris. |
| 2 | Bank 1 `logic.inc: RectRow` och bank 3 `game.inc: MoveGirl/GirlMayMove` | Stryk död `STY QY`, 3 cykler × 7 rader = 21 i vittnet och 2 instruktionsbyte; `sta GRFlags` i MoveGirl duplicerar Game-reset, 3 cykler och 2 byte; byt fyra hastighetstabelläsningar mot ett AimTable-uppslag före hastighetskorrigeringen, 12 cykler nominellt (kontrollera sidkorsning), 9 instruktionsbyte. Sammanlagt runt **36 cykler** i vittnet. Noll RAM/stack. | QY är gammalt diagnostikutdata, inte spel-ABI. Ändra sådan oracle explicit. Joysticktabellens samtliga 16 index är kontrollerade mot ROM. A/carry på utgång får bara ändras om nästa anrop säkert skriver om dem. |
| 3 | Bank 1 `logic.inc: RectService`, två valideringar à 5 cykler på normal väg | Specialisera spel-entry för de tre validerade anroparna, behåll generisk diagnos-entry om det behövs. Upp till **30 cykler** i vittnet, cirka 10–14 instruktionsbyte beroende på hur entry delas. Noll RAM/stack. | Behåll clip av RectBottom, inklusiva gränser och tomt yxfall. Testa spelare/monster vid kanter, 8 yxriktningar, varje sentinel samt y=99. Validitet gäller kända anrop, inte godtyckliga diagnos-POKE. |
| 4 | Bank 2 `pair.inc/pair_data.inc`, Bank 1 `collision_lab.inc: CLService` | Återvinn Pair-tabellen med fast `TopBand`. Om bank 1 fortfarande är för trång kan kod och tabeller $F9B8–$FF58, 1 441 byte, flyttas samlat till bank 2 från t.ex. $F0B8. Ändra bara `ToCollision`-målet FFF7→FFF8 och destinations-JMP, behåll retur FFF9. Noll RAM/stack, ingen kalkylerad CPU-vinst. | Flytten är en separat möjliggörare. Kontrollera alla relativa grenar, absoluta tabellreferenser, page-crossing och stubbytes i varje bank. Kör pixlar och timing innan någon ytterligare omdisponering. |

Förslag 1 avvisar med säker övermängd. Tabellens 16 värden är `22,22,8,16,4,22,21,13,7,23,14,3,23,13,22,15`. HEALTH kontrollerade samtliga 244 berörda genererade del- och helspansvärden mot den frysta binären. I vittnet är maxima 8 och 7. Alla tre rektanglar har vänsterkant ≥12 och ligger helt inom kandidatraderna. Gaten kan hållas kring 45–60 cykler på komplett tvåägarjämförelse, exklusive befintlig kvantisering, och under cirka 20 cykler på en tidig väg som faller utanför bandet. Exakt storlek och kostnad avgörs via ny listning och faktisk execution. Kolla indexering direkt med Base:s mul-16-form utan att lägga värden över fasgränser. Placera tabellen i bank 1:s nuvarande 23 fria slutbytes om full layout tillåter. Kodgrinden får cirka 27 byte genom intern pad och två mindre borttagningar. Om den inte ryms utan att flytta tidskänslig kod, använd kapacitetsarbetet ovan eller avbryt grinden efter uppmätt fallback. Lämna samtliga andra rader på originalets radvis nedre-ägare-först-väg.

## 7. P3 · Rendering och ljud

- **Sju bildrutors gap bekräftat i arkiverad target A period 7.** Slot 1 visades senast i bildruta 42 och var fortfarande levande under 43–49. Inget av gapets val var ett likpass. Oberoende omräkning följde `SelectRender` och dess P1-val mot faktiska TIA-masker. I 480 markerade bildrutor fick P1 noll avvikande eller utanförliggande pixlar och noll saknade schemalagda monster. 474 motsvarande P0-bilder matchade, inklusive flickans spegling och gång. Falltypen är korrekt val av fysisk P1 med en spelmässig synlighetslucka. Det fastställer ingen global övre gräns för luckan.
- **PF och latchar.** Gopher kör faktiskt bank 0 `LeftHingeSeam`, inklusive `STX PF1` vid $F320 med Y=56. I Stellas separata PF-fångst av samma öppna dörr skrev den vänstra seamen byte $3E vid färgklocka 75 respektive 78 på synlig relativ rad 120. `render.inc` anger sample vid 84 och 2 klockors latens, vilket ger 7 respektive 4 färgklockors marginal för just de skrivningarna. De färska controllerkörningarnas bredare registerspår innehåller också PF1-skrivningar vid färgklocka 81. De är inte tillskrivna hinge-seamen här. RC1-B:s tidigare smalaste marginal är ett konservativt regressionskrav. Bevara bland annat P1:s `VDELP1`-överföring vid nästa GRP0 och HUD:s GRP1→GRP0-ordning. Här kontrollerades valda skrivlägen och P0/P1-masker. Ingen ny fullständig HUD-glyph-oracle eller genomgång av alla PF-deadlines kördes.
- **Ljud.** Den arkiverade 480-bildrutors delen innehåller 251 520 verkliga TIA-PCM-prover, noll fullskaleklippta sampel och topp 18 724. FFprobe bekräftar H.264/AAC och 640×480. `UpdateSound` sätter volym efter räknarna, `PlaySfx` ersätter kanalens kontroll, frekvens och räknare om två händelser delar kanal. Dörr och Contact konsumeras före FireSampled samt före Logic, död skippar FIRE. Förprioriterad död och omedelbart fatal spawn behöver därför fas- och ljudskrivordningsdiff. En ändrad startcykel kan ge PCM-fasskillnad även vid samma registervärden och händelseordning. Inget nytt mänskligt lyssningsbeslut eller allmän ljudkvalificering.

## 8. Beslut och leverans

Frys G6 som referens och ge ROM DEVELOPMENT den separata arbetsordern om en avgränsad förbättring ska införas. Använd 2 050 som stretchmål och 2 150/2 600 som hårda säkerhetsgränser. Ingen timerförlängning, ingen ändrad FIRE-kadens, ingen ändrad yxa, kollision, prioritet, dörr-/rankmekanik, rörelse, grafik, ljud, Normal/Expert, rekord eller omstart. Om geometri-gaten flyttar värsta belastningen till fallback är den olämplig även om den reparerar vittnet.

Analysgrenen innehåller endast HEALTH-diagnostik, Actions och dokument. Första Actions-körningen verifierade native build och producerade observatören, men det äldre wrappersteget föll ut efter verklig trace. Råmåtten ovan togs därefter fram med den nya direkta observatörsstarten. Den uppföljande Actions-körningen 47515411712 passerade alla steg. Dess hämtade artefakt 15931320187 matchade SHA-256 `d8c6ee1218735ff51de1fda58a067de9b8344885eca539108c35a1e98cc0e987`. Resultaten för samtliga fyra native fall matchar de lokala råspåren. Kompletta kommandon, begränsningar och kontrollsummor finns i paketet. [Analysgrenen](https://github.com/Odourman/The-Cabin-Atari2600/tree/analysis/health-g6-timing-20261205) · [Första Actions-körningen](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47514660426) · [Direkt native P0 i Actions](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47515411712)

Tidigare arbeten: [Z7:s native read-only recovery](https://github.com/Odourman/The-Cabin-Atari2600/tree/analysis/health-z7-readonly-20261203/analysis/health-z7-recovery), [HEALTH CL1 v2](https://github.com/Odourman/The-Cabin-Atari2600/blob/54c105badf11f352d754337216baa44f7e35d3c3/analysis/health-cl1/HEALTH_TO_MAIN_XII.md), [HEALTH CL1-B v3b](https://github.com/Odourman/The-Cabin-Atari2600/blob/6e7b2a34046e1e2ca304848ebae087285c65e2a2/analysis/health-cl1-v3b/HEALTH_REAUDIT_TO_MAIN_XII.md), [HEALTH RC1-B](https://github.com/Odourman/The-Cabin-Atari2600/blob/e5fa943bc22c3380fb0fc495179d8672cb4d7d7c/analysis/health-rc1b/HEALTH_REAUDIT_TO_MAIN_XII.md), [RC2:s tekniska deltarapport](https://github.com/Odourman/The-Cabin-Atari2600/blob/1d90e4c305057d1311a35fc87543a2c9f0cd56cc/development/rc2_final/REPORT_TO_MAIN_XII.md). RC2:s utvecklarrapport och RC1-B:s HEALTH-revision återfanns. En separat RC2-HEALTH-rapport lokaliserades inte.
