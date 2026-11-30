# THE CABIN — KONTROLL AV ALLA NUMRERADE FRÅGOR 1–50

**Revision:** 2026-11-04, efter hela tillgängliga designkonversationen. **Syfte:** säkerställa att ROM-chatten får varje svar och, framför allt, respekterar när senare beslut ersatte tidigare. Detta är en spårbar beslutslogg, **inte** en ordagrann chattutskrift. `B` = användaren beslutade, `E` = ersatt senare, `Ö` = inte separat avgjort / utgick, `P` = enbart föreslagna siffror.

| Fråga | Vad frågan gällde | Användarens svar och slutlig tolkning | Status |
|---|---|---|---|
| 1 | Vad händer om dörren lämnas öppen efter monster? | Nytt monster från samma dörr kommer **mycket tidigare** än vid stängd dörr, men inte direkt: det ska finnas tid att stänga. Samma dörr har högst ett levande monster. | B |
| 2 | Hur stängs dörrar? | Flickan **nuddar** den öppna dörren. Ingen knapp behövs. Eldknapp används för yxa. | B |
| 3 | Spelarens rörelser och huggriktningar | Spelaren går även **diagonalt**; kroppen vänds bara vänster/höger. Först beslutades bara sidledes hugg, men detta **ersattes med fyra attackriktningar** (upp/ned/vänster/höger). | E → B vid 21/22 |
| 4 | Ett slag per knapptryck eller automatik? | Först **ett slag per knapptryck** (mer känsla). Senare valde användaren H.E.R.O.-liknande upprepad vanlig attack med hållen knapp. **Tre separata tryck vid fångst kvarstår.** | E, undantag kvar |
| 5 | Hur rör sig monster? | **C**: jagar flickan med viss reaktionsfördröjning. Bara fyra kardinalriktningar, aldrig diagonalt. Monsterkroppen vänder bara vänster/höger. | B |
| 6 | Reaktion på yxträff | **B**: kort stopp. Senare kompletterades detta uttryckligen med **liten knockback på varje träff**. | E → B vid 39/40 |
| 7 | Hur tar man sig loss från vinrankespets? | **A**: hugg med yxan, flera knapptryck. Bara spetsen fångar; rankkroppen är ett hinder. | B |
| 8 | Vad försvinner vid kapning? | **B**: endast delen **bortom huggpunkten** försvinner. Delen vid fönstret blir kvar och kan växa igen. | B |
| 9 | Hur många träffar för fri ranka? | **A**: ett giltigt hugg kapar den. Fångad spelare kräver fler tryck. | B |
| 10 | Rankornas växtsätt | **B**: de slingrar sig och kan svänga, men jagar inte spelaren. Senare valdes längre raka partier med enstaka svängar. | B, preciserad 50 |
| 11 | Påverkar rankor monster? | **B**: rankor är väggar även för monster. Monster måste gå runt och fastnar inte. | B |
| 12 | Hur startar man om? | **Endast GAME RESET**. Joystickens eldknapp får inte starta om och av misstag radera sluttiden. | B |
| 13 | Får dörr stängas medan monster lever? | **A**: ja, genom beröring, utan att besegra monstret först. Dörrens monsterplats förblir upptagen. | B |
| 14 | När börjar dörrtimer? | Användaren avvisade att räkna under monsterliv: **en timer per dörr, inaktiv så länge den dörrens monster lever**; timer startar först när monstret dör. | B, vidareutvecklad |
| 15a | Timer går ut medan monster lever / vad händer? | Blev irrelevant efter beslutet att dörrtimer är **inaktiv** medan dörrens monster lever. När en öppen dörr stängs under aktiv timer **adderas extra tid** (B), inte full reset. | Ö/E |
| 15b | Kan båda dörrarna öppnas samtidigt? | **Ja**, ibland av ren slump: helt oberoende timers, ingen synkronisering eller respit mellan dörrarna. | B |
| 16 | När börjar rankor växa? | **C**: direkt vid omgångens start, **mycket långsamt**, inte efter en fördröjd aktivering. | B |
| 17 | Hur många rankor? | **A**: exakt en från övre fönstret och en från nedre, högst två, inga förgreningar. | B |
| 18 | Maxlängd? | Först **B: obegränsat**; användaren påpekade blockeringsrisk och övervägde en maxlängd; den slutliga valda principen blev **ingen fast maxlängd, men generösa avstånd** till väggar, dörrar, andra rankan och egna segment. | E → B (avståndsregler) |
| 19 | Vad gör rankor vid hinder? | Den ursprungliga A/B-frågan avbröts för att korrigera fråga 18. Dess sakfråga avgjordes sedan vid **fråga 20: rankan försöker svänga**. | Ö → B vid 20 |
| 20 | Vad gör spets vid blockerad tillväxt? | **A**: försök hitta annan fri riktning; stanna endast om ingen väg finns. | B |
| 21 | Hur väljs yxans riktning? | **B**: joystickens aktuella riktning avgör. Med neutralt styrspaksläge används senast valda attackriktning. Figuren har fortsatt endast sidovända kroppssprites. | B |
| 22 | Yxslag vid diagonal rörelse | **A**: horisontell prioritet: upp-/ned-höger slår höger, upp-/ned-vänster slår vänster. | B |
| 23 | Får flickan röra sig medan hon hugger? | **A, redan fastställt**: rörelse fortsätter under hugg; hon får också stå stilla och hugga. Ingen attackorsakad stoppanimation ska införas utan nytt beslut. | B |
| 24 | Kan ett slag träffa två objekt? | **A**: ett mål per hugg. Första regeln "närmast" **ändrades** senare till **monster före ranka** när båda kan träffas. | E → B |
| 25 | När man sitter fast, monster eller frigörelse? | **B**: hugget går först till träffbart monster; sådant hugg räknas **inte** mot frigörelse. Annars arbetar slaget på rankan. | B |
| 26 | Hur många separata tryck för frigörelse? | **A**: alltid exakt **tre** giltiga separata tryck, inga slumpade antal. | B |
| 27 | Flickans rörelsehastighet | **A**: konstant och direkt från första styrutslag; ingen acceleration eller tröghet. | B |
| 28 | Är diagonal rörelse snabbare? | **A**: **samma totala hastighet** diagonalt som rakt, ingen 41-procentig diagonal bonus. | B |
| 29 | Vad ger poäng? | **A**: enbart överlevnadstid. Inga poäng för monster eller rankor. | B |
| 30 | Hur snabbt ökar poäng? | **A**: verklig överlevnadstid, en gång per sekund (inte rullande 10 poäng/s). Senare valdes `MM:SS`. | B, visning vid 31 |
| 31 | Timerformat | Användaren accepterade **`MM:SS`** (minuter/sekunder) efter jämförelse med hundradelar/millis. Inte enbart `MM`. | B |
| 32 | Är monsterkontakt dödlig även under attack? | **A**: ja, omedelbart vid kroppskontakt; ingen osårbarhet under sving. | B |
| 33 | Dödsanimation eller försvinnande? | **B**: kort fall-ihop-animation följd av frusen spelplan och blinkande sluttid. Ca 0,4 s och 2–3 poser endast testmål. | B med P värden |
| 34 | Nästa hugg direkt eller efter kort animation? | Först lutade samtalet åt kort animation/cooldown, men sedan valdes **H.E.R.O.-liknande hållen automatattack**. Exakt intervall är öppet. | E → 36 |
| 35 | Frigörelse när normala hugg auto-upprepas? | **Tre separata tryck för att bli fri**, inte auto-frigörelse via hållen knapp. | B |
| 36 | Hur snabbt auto-hugg? | Användaren valde **känsla som H.E.R.O.**. Ingen exakt frekvens i slag/s beslutades, trots tidigare alternativ 2/s och 4/s. | B princip, Ö frekvens |
| 37 | Hur startar ny omgång? | **A**: flickan mitt i stugan, båda dörrarna stängda med varsin slumpmässiga starttimer. Vinrankorna börjar långsamt växa direkt. | B |
| 38 | Monsterfartens högsta nivå | **A**: alla monster förblir **något långsammare** än flickan; ingen fart över spelarens. | B |
| 39 | Max monsterhälsa | **B**: högst **fem träffar**. Användaren begärde samtidigt liten knockback och mycket kort stun. | B |
| 40 | Knockback vid varje träff? | **A**: varje lyckat hugg ger liten knuff bakåt och kort stun. Pixelantal/duration är preliminära. | B |
| 41 | Dörrtimer blir kortare över tid? | **A**: nej, tidsintervallen förblir oförändrade även när monster utvecklas. | B |
| 42 | Ljud | **A**: endast ljudeffekter, **ingen bakgrundsmusik**. Exakta effekter ännu inte separata beslut. | B |
| 43 | Yxans räckvidd | Användaren accepterade ungefär **en figurbredd utanför spelarens kropp**, lite kortare än upplevd H.E.R.O.-laser; exakta pixlar öppna. | B mål, P pixlar |
| 44 | Öppna/stängda dörrintervall A eller B | Användaren frågade i stället om **två svårighetsgrader**, så ingen av de föreslagna intervalluppsättningarna låstes som exakta sluttider. Lättare B och svårare A via vänstra DIFFICULTY blev senare vald design. | Ö/P för siffror, B för 2 lägen |
| 45 | Kan rankspets växa genom monster? | **A**, uttryckligen bekräftat (användaren ansåg frågan redan fastställd): monster är temporärt hinder för växande spets; rankan försöker växa runt, inte igenom. | B |
| 46 | Förvarning innan monster inträder? | Först **B: kort förvarning**, sedan uttrycklig återkallelse till **A: direkt dörröppning och omedelbart monsterinträde**, för att ge känslan av att monster bryter sig in. | E → senaste A |
| 47 | Kan öppnad dörr stängas under förvarning? | Frågan blev **irrelevant** när förvarning avskaffades. Dörröppning och monsterankomst sker samtidigt. | Utgår |
| 48 | Kan flickan gå ut genom öppen dörr? | **A: nej**, stugan är den enda spelplanen. | B |
| 49 | Kan femträffsmonster dyka upp från början? | **A: ja**, men extremt sällsynt tidigt. Styrka och hastighet slumpas separat och båda stiger långsamt i genomsnitt; svaga monster möjliga sent. | B |
| 50 | Hur växer rankorna? | **A**: ganska långa raka, kantiga sträckor med enstaka slumpade 90-graderssvängar. Föredrar rakt; svänger om hinder kräver. | B |

## Viktiga **onumrerade** användarbeslut och preciseringar

- **Samma dörr, samma monsterplats:** Vänster och höger dörr får högst ett **eget** aktivt monster; inte bara en generell tvåfiendegräns. Ingen svärm. Ett monster kan leva trots att dess dörr har stängts.
- **Fångstregler:** Bara rankans spets fångar flickan; resten av rankan är vägg. Tre separata giltiga tryck oavsett huggriktning. Fångande ranka slutar växa; den andra fortsätter. Efter frigörelse kapas rankan vid flickans läge; resterande del växer från ny spets i ny slumpad riktning.
- **Vinrankornas start:** Ett fönster upptill och ett nedtill är rankornas enda källor. Avståndsreglerna till väggarna har ett självklart undantag **vid eget fönsterfäste**.
- **Vinrankornas avstånd:** Gott om plats till **väggar, dörröppningar, andra rankan och egna gamla segment**. Dörrarnas fria passager ska kunna användas av monster. Undvik instängda hörn/säkra zoner.
- **Vinrankornas hastighet:** Mycket långsam, små oberoende slumpvariationer mellan rankorna, **aldrig** progressivt snabbare/starkare.
- **Grafik:** Fast plankstuga utifrån de faktiska videorna; senare ändring till mörkbruna väggar och **ljusbrun övrig rumsbakgrund/golv** (användaren sade "allt annat i bakgrunden", utom fönstren). Mörka fönster; två sidodörrar. Ingen slumpgenerering av själva stugan.
- **Grafikfigurer:** Flickan liten och ljusgul med kjol. Monster lila med videons typiska oregelbundna huvud och gångposer. Grön figur i gammal film är en **prototypvariant**. Enfärgade sprites accepteras.
- **Styrkemarkering:** Föreslagna och accepterade **tre** silhuettvarianter för tålighetsnivåer 1–2, 3, 4–5; hastighet behöver inte ha eget utseende.
- **Yxa:** Grafiskt verklig liten pixelyxa (skaft + huvud), **inte enbart ett streck**; fyra huggriktningar trots endast två kroppsvändningar.
- **Rankfärger:** Grön kropp och **ljusgrön fångande spets**, gärna avvikande form; målbild måste genomgå TIA-test.
- **Visningsprioritet:** Flickan stabil och tydlig; monstren får flimra när det är nödvändigt, helst minimalt. Rankor bör vara tydligt synliga utan flimmer.
- **Spelupplägg:** Ingen titelskärm, ingen separat Game Over-skärm; döden följs av kort fallanimation, fryst scen, blinkande `MM:SS`, endast GAME RESET.
- **Svårighetsgrad:** Enspelarläge med Normal (B) och Expert (A), via vänstra DIFFICULTY-reglaget. **Tvåspelarläge diskuterades men avvisades tills vidare.**
- **Dörrinbrytning:** Omedelbar öppning och monsterankomst; **ingen särskild öppningsanimation eller förvarning**.
- **Tekniskt:** Målet är riktig Atari 2600, inte modern retrobild; högst två monster, två rankor och begränsat RAM. Inga krav på extra grafikhårdvara.

## Äldre idéer som uttryckligen INTE får återinföras av ROM-chatten

- Tvåspelardueller, två mänskliga figurer, alternativt monsterfri duell.
- Bara två huggriktningar eller ett yxhugg per knapptryckning under vanliga förhållanden.
- Att auto-upprepad hållknapp frigör en fångad flicka.
- Att ett yxhugg skadar både monster och ranka.
- Att en dörr släpper in en andra fiende medan dess tidigare lever.
- Att dörrtimer löper medan monster lever eller att den återställs helt när en redan aktiv kort timer får extra tid av stängning.
- Att dörrarna har artificiellt tidsmässigt avstånd mellan öppningarna.
- Att dörrar ger förvarning innan monsterinträde.
- Att rankan får gå ända till dörrar och skapa helt blockerade rumsdelar.
- Att rankorna har en hårdkodad kort maxlängd som beslutad *spelregel*; faktisk RAM-begränsning är däremot en verklig teknisk risk.
- Att rankorna aktivt söker spelaren.
- Att bara en attack mot rankan i rätt riktning räknas för att komma loss.
- Att bara sekunder, `MM` eller millisekunder är det valda slutliga tidsformatet.
- Att spelet startar om vid eldknapp efter död.
