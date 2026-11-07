# THE CABIN — HUVUDSPECIFIKATION FÖR ROM-UTVECKLING

**Version:** 1.1 (reviderad efter full frågegranskning) — 2026-11-04  
**Status:** Designbeslut och tekniskt överlämningsunderlag. **Ingen byggd eller testad ROM har redovisats i projektunderlaget.**  
**Mottagare:** Dedikerad ROM-utvecklingschatt, med egen separat grafikchatt.  
**Viktig distinktion:** `BESLUTAT` är användarens spelregler. `MÅLBILD` är visuella krav som ska försökas uppfyllas. `PRELIMINÄRT` är exempelvärden, inte låsta. `FÖRSLAG` är arbetsmetoder och tekniska hypoteser, inte verifierade resultat. `ÖPPET` ska inte fyllas med påstådda användarbeslut.

## 0. Läsordning och prioritet

1. Denna huvudspecificering **v1.1**, tillsammans med `02_AUDIT/FRAGA_FOR_FRAGA_01_50.md` och `02_AUDIT/OPPNA_FRAGOR_OCH_TESTGRANSER.md`; eventuella senare direkta användarinstruktioner har företräde.
2. `The_Cabin_Grafikunderlag_2026-11-04.md` (visuell historik och den tidiga prototypens observationer).
3. `The_Cabin_Grafikanalys_2026-11-04.txt` (grafikchattens första tekniska analys, ännu ej validerad genom kompilering).
4. Åtta originalfilmer och referensbilder (belägg för hur tidig grafik faktiskt ser ut; de visar INTE färdiga spelregler).
5. Den här filens markerade tekniska förslag och antaganden ska i sin tur underordnas faktisk TIA-verifiering. Allt som inte går att visa i en faktisk ROM är fortsatt en hypotes.

**Känd rättelse av annan fil:** Grafikrapportens avsnitt 5 lämnar `MM`/`MM:SS` öppet. Det är fel som projektstatus: användaren valde uttryckligen **`MM:SS`**.  
**Känd rättelse av äldre chatt:** Eldknappen hade först ett hugg per tryck, men senare bytte användaren till **H.E.R.O.-liknande autoattack när knappen hålls inne**. Undantaget är tre separata tryckningar när flickan fastnat i en rankspets.  
**Känd återkallelse:** Planer på tvåspelarläge återkallades. **En spelare och två svårighetsgrader** är aktuellt scope.
**Spårbarhet:** Fråge-svar-registret omfattar samtliga numrerade frågor 1–50, inklusive de som avbröts eller ersattes. Hänvisa till registret om en äldre uppgift verkar motsäga ett senare beslut.

## 1. Spelets kärna — BESLUTAT

*The Cabin* är ett enskärmsbaserat **överlevnads-/arkadspel för riktig Atari 2600**. Spelaren styr en liten flicka med kjol och yxa, som från spelstart står mitt i en fast stuga. Monster tränger in genom två sidodörrar. Flickan bekämpar monster och stänger öppna dörrar genom att nudda dem, samtidigt som gröna vinrankor mycket långsamt växer in genom ett fönster upptill och ett nedtill. Målet är **att överleva så länge som möjligt**, utan poäng för dödade monster eller kapade rankor. Svårigheten ökar långsamt främst därför att genomsnittliga monster blir snabbare och kräver fler yxträffar. Spelaren ska **inte svärmas av många fiender**.

En enda fast spelplan. Ingen titelskärm, meny, nivåväxling eller separat Game Over-skärm. Även layout och väggform är samma varje spelomgång; endast speltillstånd, figurer, dörrar och rankornas tillväxt förändras. Ett besegrat monster **försvinner**; en eventuell separat monster-dödsanimation är inte beslutad.

## 2. Stuga och geometri — BESLUTAT

- **Exakt fyra väggar:** övre, nedre, vänstra och högra. Breda, plankliknande, mörkbruna bräd-/timmersegment i **samma grundlayout och proportioner som i de bifogade videorna**. Den bruna formen i prototypen **är väggarna**, inte inredning.
- **Dörrar:** exakt en i mitten av vänstra väggen och en i mitten av högra väggen. Visas öppna/stängda. De är monsterinträden och stängningsobjekt, inte en väg ut ur stugan. **Flickan kan aldrig lämna stugan**, inte ens genom en öppen dörr.
- **Fönster:** ett i övre väggen och ett i nedre, placerade ungefär mitt på respektive vägg, svarta eller mycket mörka.
- **Golv och rummets övriga bakgrund:** önskad slutlig färg är **ljusbrun** (användaren sade "allt annat i bakgrunden" förutom fönstren), vilket är en senare ändring jämfört med prototypens svarta interiör. Väggarna ska vara mörkbruna som plankorna i klippen, fönstren svarta/mycket mörka. Exakta färger och hanteringen av eventuell yta utanför väggarna är ännu inte TIA-verifierade.
- Väggar och dörrar blockerar rörelse där de är fysiska hinder. Rankorna måste ha generösa passager till väggar och dörröppningar, med undantag vid eget fönsterfäste.
- Ingen extra rumsgenerering eller varierande stuggeometri.

## 3. Start och slut — BESLUTAT

### Start av en omgång
- Ny omgång börjar direkt i spelplanen. Ingen titelskärm eller meny.
- Flickan börjar i mitten, båda dörrarna stängda, inget monster inne.
- Båda dörrarna får varsin **oberoende slumpmässiga, stängd-dörr-nedräkning**. Ingen förutbestämd första dörr och ingen särskild nästan-omedelbar förstafiende.
- Båda vinrankorna börjar växa mycket långsamt redan vid omgångens början, från sina respektive fönster.
- Överlevnadstid börjar på `00:00` och ökar en gång per sekund.

### Död och omstart
- **Ett enda liv i omgången** som spelbeskrivningen förutsätter: fysisk kontakt med levande monster dödar flickan omedelbart. Ingen osårbarhet under yxhugg.
- Då stoppas spelrörelse, fiender och ranktillväxt; flickan spelar upp en **kort fall-ihop-dödsanimation**, ungefär 0,4 sekunder / cirka 2–3 poser som arbetsvärden. Ingen fristående death-screen.
- Tiden fryser vid dödsögonblicket; **sluttiden blinkar på samma skärm** efter animationen och står kvar obestämt länge.
- **Endast konsolens GAME RESET-reglage** startar en ny omgång. Joystickens eldknapp får inte starta om (så att sluttiden inte kan råka raderas).
- Exakt kroppsställning och animeringshastighet vid död finjusteras i grafiktest.

## 4. Joystick, rörelse och vändning — BESLUTAT

- En spelare, en Atari-joystick med fyra riktningar plus diagonalkombinationer och en eldknapp.
- Flickan kan **gå i åtta riktningar** (upp, ner, vänster, höger samt fyra diagonaler).
- **Konstant omedelbar hastighet**, ingen acceleration eller tröghet, samma totala rörelsehastighet diagonalt som i kardinal riktning (dvs. diagonalhastigheten måste normaliseras).
- Hennes **kroppssprite behöver endast vänster-/högervändning**, inte separata upp-/nedåtvända varianter.
- Flickan får röra sig samtidigt som hon hugger och får även stå helt stilla och hugga.
- Joystickens aktuella riktning bestämmer attackriktningen. **Ren upp = upp, ren ner = ner, ren vänster = vänster, ren höger = höger.**
- Vid alla diagonaler prioriteras den **horisontella** attackriktningen (upp-höger/ner-höger = höger; upp-vänster/ner-vänster = vänster).
- Med neutral joystick används **senaste attackriktningen**. Det finns **ingen separat siktesknapp**: joystickens riktning påverkar också flickans rörelse. Första attackriktning omedelbart vid start, före någon rörelse, är ännu inte beslutad.
- Under spel är eldknappen reserverad för yxan. Öppna dörrar stängs **automatiskt vid beröring** (ingen knapp krävs), även om dörrens monster fortfarande är i livet.

## 5. Yxan och attacker — BESLUTAT / MÅLBILD

- En liten, visuellt läsbar **pixelyxa med skaft och bredare yxhuvud**, inte bara ett streck. Ska kunna representera **fyra attackriktningar**. Hennes kropp behöver inte roteras upp/ner.
- Arbetsmål för räckvidd: ungefär **flickans egen figurbredd utanför kroppen** (ca 8 TIA-färgpixlar endast som illustrativ startpunkt om grundsprite är 8 bred). **Samma praktiska räckvidd i alla fyra riktningar.** Synlig attackform och faktiskt träffområde måste överensstämma.
- **Senaste beslutet:** H.E.R.O.-liknande användning. **Ett första tryck ger hugg omedelbart; hållen knapp upprepar normala hugg automatiskt** med kort rytm, utan att stoppa flickans rörelse. Exakt hugghastighet, attackanimation och cooldown är *inte låsta*: de bestäms genom tester. Tidigare beslut om ett tryck per slag är supersederat utom i fångad-läget.
- Ett enskilt hugg kan **bara träffa ett mål**. **Monster prioriteras framför vinranka** när båda är träffbara, oavsett vilket som är närmast. Om inget monster är träffbart kan rankan träffas. Om ingenting är inom räckhåll är det ett sving i luften. När flera monster är träffbara är exakt tie-break-policy *öppen* (det är inte ett skäl att ändra monsterprioriteten mot rankor). Även samtidig kroppskollision och sista dödande yxträff inom en bildruta kräver rättvis uppdateringsordning utan att ge osårbarhet.
- Fångad av rankspets: **tre separata eldknappstryck** krävs, inte automatiskt upprepade hugg vid långvarigt knapphåll. Attackriktningen spelar ingen roll för själva frigörelsen. Om slaget träffar ett monster i attackriktningen går det **enbart** till monstret och **räknas inte** mot frigörelsens tre tryckningar. När inget monster är träffbart får ett separat knapptryck räknas mot rankan. Huruvida en *hållen* knapp kan ge upprepade **monsterträffar** under fångst (men aldrig automatisk frigörelse) är fortfarande öppet.
- Avstånd och kollisionsbedömningar för yxa måste ge spelaren en rättvis chans att träffa innan dödlig kroppskontakt.

## 6. Monster: antal, beteende, svårighetsökning — BESLUTAT

- **Max två levande monster totalt**, högst ett knutet till vänstra dörren och ett till högra. En dörr får inte släppa in nytt monster förrän dess föregående är besegrat, oavsett om dörren är öppen eller stängd.
- Monstren kommer omedelbart genom dörren när dess timer löpt ut. Dörren öppnas direkt samtidigt. **Ingen förvarning, ingen dörröppningsanimation**, för att ge intryck av att de bryter sig in. En dörr kan råka öppnas samtidigt som den andra enbart genom oberoende slump.
- Monstren jagar flickan men reagerar på riktningsändringar med **viss fördröjning**, så att de går att lura/undvika. De kan endast röra sig **upp, ner, vänster och höger**, inte diagonalt. Kroppssprite behöver bara visas vänd vänster/höger.
- Monster kan inte passera vanliga väggar eller rankans kropp. De fastnar inte i rankspetsen; rankspetsen försöker växa runt dem i stället för genom dem.
- Beröring mellan levande monster och flickan innebär **omedelbar spelardöd**, även under hennes attack.
- Varje monsters **tålighet och hastighet slumpas oberoende** av varandra. Snabbt/svagt och långsamt/starkt är båda möjliga.
- Tålighet är **1–5 lyckade yxträffar**. **Alla fem tåligheter är möjliga redan från första början**, men nivåerna 4–5 ska vara extremt sällsynta tidigt. Även mycket sent kan monster med 1 träff förekomma.
- Genomsnittlig hastighet och tålighet blir **mycket långsamt högre med överlevnadstiden**. Inga plötsliga nivåbyten är beslutade. Exakta sannolikheter och ökningskurvor är *öppna för balansering*.
- Monstren har en **övre hastighetsgräns lägre än flickans konstanta hastighet**. Svaga och långsamma monster ska fortfarande kunna förekomma sent i spelet.
- Varje lyckad yxträff ger **liten knockback bort från flickan och mycket kort stun**. Arbetsvärden i tidigare diskussion: ca **2–4 pixlar** bakåt och **0,1 sek** stillastående; båda *preliminära*. Kollisionsregler ska hindra knockback genom vägg/rankor. Stun och knockback ska inte förändras med svårighetsökningen.
- Autoattack får inte på trivialt vis göra det möjligt att låsa fast monster oändligt genom träffstun. Testa relation mellan huggintervall och stunklocka.
- Utseende enligt tidiga filmer: **lila, enfärgad, kantig silhuett, stort oregelbundet huvud och 2–3 enkla gångposer**. En grön variant syns i ett prototypklipp, men **lila är vald slutfärg**.
- Visuell inriktning: **tre varianter utifrån TÅLIGHET** (1–2, 3, 4–5 träffar), som små skillnader i basmonstrets silhuett. Ingen särskild form för hastighet. Denna bildmässiga ambition måste testas mot spritebredder och ROM-budget.

## 7. Dörrsystem: EN timer per dörr — BESLUTAT

### Oberoende grundregel
- Två dörrar, varsin **enda slumpmässig timer**, varsin monsterplats och eget öppet/stängt-tillstånd.
- **Timern har inget syfte och ska vara inaktiv medan just dörrens monster lever.** Nya monster kan inte komma genom den dörren under tiden.
- När monstret dör startar en ny slumpmässig nedräkning; dess längd beror på om dörren då är **öppen (kort)** eller **stängd (lång)**.
- Om flickan **stänger en öppen dörr medan dess timer redan räknar**, **lägg extra väntetid till den återstående tiden**. Timer ställs INTE om till ett helt nytt långt slumpvärde (användaren valde alternativ B). Extralängd gäller bara faktisk övergång öppen -> stängd, aldrig varje ny beröring av redan stängd dörr.
- Om hon stänger en dörr medan dess monster fortfarande lever, ska timern fortsatt vara inaktiv; efter monstrets död startar den med en **lång** stängd-dörr-väntetid.
- När timern tar slut öppnas dörren (om den var stängd) och dess monster bryter sig in omedelbart. Timern blir åter inaktiv under monsterlivstiden.
- Båda dörrars timers är **helt oberoende**; ingen synkroniseringsregel, ingen artificiell säkerhetsmarginal. De kan råka utlösa samtidigt.
- Att **nudda en öppen dörr stänger den automatiskt**, även när monstrets fortfarande lever; stängning är inte ett sätt att avbryta en redan påbörjad inbrytning eftersom öppning/inträde är omedelbara.
- Spelets svårighetsökning påverkar **inte dörrarnas tidsintervall**: ingen krympande timer senare i omgången.

### Svårighetsgrader och EXEMPELTIDER — PRELIMINÄRT

Atari-konsolens **vänstra DIFFICULTY-reglage** väljer `B = Normal/lättare`, `A = Expert/svårare`. Det andra reglaget används **inte** till tvåspelarläge i nuvarande scope. Ingen skärmmeny.

| Väntetid när dörrens monster inte lever | B / Normal | A / Expert |
|---|---:|---:|
| Öppen dörr | ca 6–10 s | ca 4–7 s |
| Stängd dörr | ca 18–30 s | ca 14–22 s |

**Tydligt preliminärt:** Dessa intervall var rekommendationer, inte användarens godkända, exakta sluttider. Välj dem som initiala speltestvärden, redovisa dem som sådana och justera på speltestdata. Tillagd extratid vid stängning under pågående timer måste beräknas/testas så att stängd dörr ger längre väntan än öppen, utan att motsäga vald modell B. Metod och intervall för extratiden är *öppna*.

## 8. Vinrankor: antal, tillväxt, hinder, kapning — BESLUTAT

### Ursprung och form
- **Två vinrankor totalt**, en från **fönstret i övre väggen** och en från **fönstret i nedre väggen**. Inte från dörrar eller slumpade ställen; inte flera rankor per fönster; **inga förgreningar**.
- Startar vid spelets början, växer **mycket långsamt**. Deras tillväxttakter är **oberoende** med små slumpvariationer sinsemellan. De blir aldrig snabbare eller starkare med tiden.
- Slingrar sig i **ganska långa raka, pixliga segment** med **enstaka slumpmässiga 90-graderssvängar**. Större sannolikhet att fortsätta rakt än att svänga. Om spetsen möter hinder prövar den ett nytt håll. Om ingen väg finns får den stanna tills plats uppstår (föreslagen logisk följd, inte separat numeriskt designbeslut).
- **Ingen fast maxlängd som spelregel.** En ranka kan fortsätta slingra sig så länge plats finns, men **ändligt RAM innebär att implementeringen behöver en verklig lagringsgräns/komprimering**. Inför inte tyst en kort, godtycklig ranklängd som ändrar spelet; redovisa begränsningen och föreslå minsta möjliga kompromiss.

### Fri passage och kollisionskrav
- Vinrankans **kropp är en vägg** för flicka och monster. Den kan inte passeras eller knuffas igenom.
- **Endast den ljusgröna spetsen** får fånga flickan. Resten är fysiskt hinder. **Monster fångas inte** av spetsen; spetsen kan inte växa genom dem.
- Det ska finnas **gott om plats** mellan de båda rankorna, mellan ranka och vägg, mellan ranka och dörröppning samt mellan rankan och dess egen tidigare bana. **Det öppna fönsterfästet** är självklart undantag från väggavstånd.
- Dessa avstånd ska även tillåta **fyrvägsrörliga monster** att komma förbi; den fasta stugan får inte bli full av blockerade områden. **Enbart lokala avståndsregler kan inte matematiskt garantera fri sammanhängande väg i alla genererade fall.** Användaren ville börja med två avståndsprinciper (mellan rankor; mot väggar/egna delar), inte lägga till en allmän separat dynamisk pathfinding-regel utan behov. Testa genererade mönster och rapportera faktiskt utfall innan ni föreslår ny gameplayregel.
- Rankorna får INTE blockera dörröppningar eller bilda en permanent säker zon för spelaren. Därtill ska spelaren inte bli instängd i hörn. Spelets idé kräver att monster fortfarande kan nå fram och spelaren kan röra sig.

### Hugga fria rankor
- Ett enda giltigt yxhugg mot en fri rankdel **kapar direkt** rankan vid träffläget.
- **Bara delen bortom snittet försvinner.** Rotsegmentet som sitter fast i fönstret är kvar, och den nya spetsen kan börja växa vidare i **en ny slumpmässig väg**, inte återupprepa sin förra väg.
- Yxan prioriterar monster om ett sådant kan träffas samtidigt.

### Att fastna och bli fri
- När **spetsen** nuddar flickan fångas hon. Hon **kan inte förflytta sig** medan hon sitter fast.
- Den **fångande rankan stannar i tillväxten**, medan den andra fortsätter som vanligt. Monster fortsätter jaga och är fortsatt dödliga.
- **Exakt tre separata, giltiga knapptryckningar** behövs för att ta sig loss. Spelaren behöver **inte** rikta yxan mot rankan. Hållen knapp ger inte tre frigörelsehugg.
- Om ett monster kan träffas i attackriktningen prioriteras det och slaget ger **inget** framsteg mot frigörelsen. Först när inget monster träffas kan hugg räknas mot de tre trycken.
- Efter tredje giltiga trycket **kapas rankan vid flickan** och ytterdelen försvinner; hon blir fri och ska inte omedelbart fångas igen av samma spets. Kvarvarande del vid fönstret återgår sedan till långsam tillväxt, med ny slumpväg.

### Färg och läsbarhet — MÅLBILD
- **Rankkropp grön; fångande spets ljusgrön**, med en aningen avvikande form för extra tydlighet. Den visuella spetsen och dess fysiska fångstpunkt måste motsvara varandra.
- Rankkropp/spets bör i möjligaste mån inte flimra. Färgseparationen **måste verifieras tekniskt** tillsammans med brun playfield-vägg och ljusbrunt golv, inte tas för given.

## 9. Tidsvisning, poäng, svårighetsgrad och ljud — BESLUTAT

- Tid är enda poängmåttet, **bara överlevnadstid**: inga poäng för monster, dörrar, rankor eller handlingar.
- HUD överst på skärmen: **`MM:SS`**, minut och sekund, ex. `02:34`. Uppdatering en gång/sekund. **Inte** bara `MM`, inte en sekunder-summa, inte millisekunder och inte hundradelar.
- Överlevnadstiden upphör vid död, blinkar därefter tills **GAME RESET**.
- Ingen high-score-tabell, bonusliv eller sparad high score har beslutats. **Inför inte automatiskt dessa funktioner.** Vad som ska hända vid `99:59`/timeröverflöde är *öppet*; förslagsvis definieras säkert utan att påstå användarbeslut.
- **Två svårighetsgrader:** B / Normal (lättare), A / Expert (svårare), via **vänstra DIFFICULTY-reglaget**, ingen meny. De skiljer främst på dörrintervallen, inte antal monster, växthastighet eller figurhastigheter. Hur reglaget hanteras vid ändring mitt i spelet är inte fastställt; förslag att läsa det vid reset, men inte en tvingande designregel.
- **Enbart ljudeffekter**, **ingen bakgrundsmusik**: yxhugg, träff/knockback, dörröppning/inbrytning, dörrstängning, monster/död och rankhändelser efter behov. Två TIA-ljudkanaler, prioriteringslogik vid samtidiga händelser behöver testas.

## 10. Grafik från de åtta originalvideorna — OBSERVATIONER, INTE BEVIS PÅ SPELMEKANIK

Originalvideor `1000046793.mp4` till och med `1000046800.mp4`. De två extra uppladdningarna `1000046801.mp4`/`1000046802.mp4` är identiska dubbletter av `6797`/`6796` och är därför borttagna ur leveranspaketets originalmapp.

**Det man faktiskt kan se:** mycket liten ljusgul/gulvit spelare; lila, kantigt, enfärgat monster (även en grön testvariant i en film); 2+ tydliga gångposer i monsterprofil med breda bensteg; tjocka bruna timmer-/plankväggar runt en mörk/ svart rumsinteriör, öppningar ungefär centralt i fyra väggar; spelarrörelse och vissa överlappningar. Video är kamerainspelad **848 x 480**, inte TIA-native pixelformat.

**Det man inte säkert kan verifiera därifrån:** exakt pixelmatris, koordinater, färgregister, kompletta animeringsfrekvenser, alla fyrvägsattacker, en tydlig fungerande yxa, två monster samtidigt, vinrankor, dynamiska dörr-/monster-/dödsregler, `MM:SS`, implementerad AI. Videorna är en **långt ifrån färdig prototyp**, inte gällande kod- eller regelbevis. Bevara deras figurstil och stugproportioner, men följ *senare beslut* om färger, yxa och rankor.

## 11. Tekniska ramvillkor och risker — BEKRÄFTADE HÅRDVARUFAKTA / FÖRSLAG

### Dokumenterade hårdvarufakta
- Äkta Atari 2600 / 6507 / TIA. 128 byte internt RAM; två formbara playerobjekt P0/P1; två missiles M0/M1; boll och playfield; grovt horisontellt playfield; mycket snäv skärmradsbudget (76 CPU-cykler/rad i NTSC-kontekst). TIA genererar bilden radvis och har inte en vanlig framebuffer.
- Objektfärger delas på TIA; en separat, fritt placerad ljusgrön spets bredvid grönt playfield och bruna väggar är inte gratis.
- Mer ROM genom bankswitching ger **inte** per automatik fler hårdvarusprites eller mer 128-byte RAM. Använd konventionell bankväxling om behov finns, utan specialgrafikprocessor.

### Föreslagen, EJ verifierad fördelning från grafikrapporten
- P0 = flickan, helst stabilt varje bildruta.
- P1 = monster, återanvänds på separata y-lägen och växlas mellan bildrutor vid överlappande y; **kontrollerat monsterflimmer accepteras om nödvändigt** men aldrig medvetet låta flickan försvinna pga yxa.
- Playfield = brun stuga/dörrar/fönster och gröna rankkroppar med tidsstyrda COLUPF-byte inom rader; **svåraste färg-/kernelproblemet**.
- COLUBK = ljusbrunt golv. Lokalt svart fönster kräver explicit test mot faktisk playfield-/bakgrundsritning.
- Testa M0 som yxresurs (skaft/huvud bredd per rad), men **inte bevisat** att den ser ut som en yxa i alla fyra riktningar. M1/boll ev. reserv.
- Rankornas ljusgröna spetsar behöver egen ritstrategi, med möjliga tidsstyrda färgbyten; ingen bevisad färgplan finns.
- Förslag om specialskriven **tvåraderskernel**: mer planeringsutrymme men löser inte horisontella färgbyten automatiskt.
- `MM:SS` i separat övre band och återbruk av objekt längre ner på skärmen är en rimlig arkitektur, **inte ännu demonstrerad i The Cabin-ROM**.

### Tunga risker som måste angripas tidigt
1. **Tre figurer samtidigt** (flicka + två monster), ibland exakt samma skärmrader. Hårdvaran har bara P0/P1; monsterflimmer/multiplexering måste provas.
2. **Synlig yxa i fyra riktningar**, samtidigt som flickan ska vara stabil och två monster kan finnas. Projektil/ball ger inte automatiskt en fri form.
3. **Mörkbruna väggar + gröna dynamiska rankor + ljusgröna spetsar + ljusbrunt golv** i samma fysiska skärmrader. Playfield-kolumnbegränsning och 76 cykler måste redovisas. Risk för färgspill/felaktig geometri.
4. **Dynamiska, slingrande rankor** med kapning vid godtyckliga träfflägen och fri passage, under 128-byte RAM. Full 40 x 80-bitars karta skulle kräva 400 byte; förslag är ordnade raka segment med begränsad kapacitet. RAM-bundna kompromisser får inte gömmas.
5. Separata PAL/NTSC-bildtimings och paletter, särskilt att sekundräkningen använder faktisk frames/ticks korrekt.

### Praktisk kvalitetstrappa
- **Steg 1 (ROM-chattens första auktoriserade mål):** bygg en riktig minimal ROM med **stugans fasta väggar, golv, dörrar och fönster**. Visa kod, .bin och vad som faktiskt går att testa. Ingen komplett spelmotor.
- **Nästa grafiktest efter separat överenskommelse:** stuga + två statiska rankbanor med grön kropp och ljusgrön spets för att prova delade färger/horisontella skrivningar. Sedan stressprov med tre figurer och yxa, separat tidsband. Behåll detta som plan, inte som redan auktoriserat implementation scope.
- För varje steg: redovisa assembler, faktisk byggstatus, TV-/scanline-resultat, RAM, kända buggar och vad som prövats i Stella kontra fysisk konsol.
- ROM-chatt är **enda källkodsintegratören**. Grafikchatt föreslår och testar grafikteknik och lämnar instruktioner; den får inte tyst göra inkompatibla huvudbrancher av spelets kod.

## 12. Öppna frågor / EJ beslutade numeriska detaljer

Följande bör inte maskeras som låsta designbeslut. ROM-chatten får använda markerade testvärden i en prototyp men måste visa dem öppet:

- Exakta dörrtider i sekunder och fördelning/slumpalgoritm; bonussekunder vid stängning. Tabell ovan är **förslag**.
- Exakt monsterhastighetsfördelning, ökningskurva, hållbarhetsfördelning (1–5), riktningseftersläpning, hur A/B påverkar dessa (nuvarande tanke: främst dörrtider).
- Exakt attackintervall för hållen eldknapp; yxanimation och träffområde i TIA-koordinater; prioritet mellan två *samtidigt* träffbara monster.
- Exakta knockback-/stundurationer; hitflash föreslogs men användaren låste inte det som nödvändigt.
- Exakt snabbheten för vinrankornas mycket långsamma tillväxt, svängsannolikheter, hur de väljer bland flera fria vägar och hur stor säkerhetsmarginal som lämnas i rutor/pixlar.
- Hur rankans *segmentdata* kodas under verklig RAM-budget, vad som händer när kapaciteten tar slut, och hur man säkerställer fri passage utan ny motstridig spelregel.
- Hur dörrar visuellt är öppna/stängda och flickan/någon annan hanteras exakt vid dörrens intrångsögonblick; intrånget är omedelbart och monsterkontakt dödlig.
- Detaljerad figurpixelmatris, nyansval, PAL/NTSC-värden och om önskad ljusgrön spets kan ritas under full belastning.
- Val av enbart NTSC, enbart PAL eller båda, vad som händer vid överlevnadstid utanför visningsformatet (ex 99:59), första boot kontra GAME RESET, eventuella ytterligare tekniska metadata.

## 13. Skydd mot historiska missförstånd

- **Inte** två spelare. Inte en andra konkurrerande flicka. Andra DIFFICULTY-reglaget betyder inte 1/2 spelare; det förslaget avvisades tills vidare.
- **Inte** mer än två monster. Inga waves/swarming. Inga snabbare dörrtimers över tid.
- **Inte** en fördröjd monsterankomst efter dörröppning. Användaren bytte från kort förvarning tillbaka till **omedelbar** inbrytning.
- **Inte** fast maxlängd för rankorna som gameplayregel. Den tidigare övervägdes och ersattes av avståndsregler; teknisk lagringsbegränsning måste dock redovisas.
- **Inte** lika farlig hel ranka: **bara spetsen fångar**, resten är hinder.
- **Inte** framåtriktad jakt hos rankorna: de slingrar sig slumpmässigt, är inte aktivt riktade mot spelaren.
- **Inte** egen öppnad dörr-timer under monsterliv: endast en timer per dörr, inaktiv under dess monsterliv.
- **Inte** reset av timer till fullt långt värde varje gång stängning sker under nedräkning: **adderad extratid** är valt.
- **Inte** en automatisk attackfrihet vid monsterkontakt. Monsterkontakt dödar även under attack.
- **Inte** tre automatiska hugg för frigörelse: exakt tre **separata** eldknappstryck när fångad.
- **Inte** svart golv i slutversion bara för att det är svart i videorna: **ljusbrunt golv** är senare önskad design.
- **Inte** `MM` eller endast sekunder som slutligt tidsformat: **`MM:SS`** är uttryckligt beslut.
- **Inte** svart title/game-over eller eldknapps-omstart: slutresultatet ligger kvar och blinkar tills GAME RESET.

## 14. Kommunikations- och leveranskrav till ROM-chatten

- Läs samtliga filer i överlämningspaketet och bekräfta att du förstår skillnaden mellan fastställda regler, grafiska mål, preliminära värden och obevisade tekniska lösningar.
- Kontrollera vilka verktyg som faktiskt finns (assembler, emulator, debugger, filåtkomst). Installera/använd tillgängliga verktyg om tillåtet. **Fråga inte användaren att välja verktyg som redan kan användas.**
- Bygg *bara* uttryckligen godkända implementationsteg. Inga tysta ändringar av spellogiken för att förenkla tekniken; eskalera tydliga, motiverade kompromissförslag vid behov.
- **Återkoppla till grafikchatten** om ett grafiskt mål stöter på verklig TIA-konflikt. ROM-chatten äger integrationen och källkodens enda sammanhängande version.
- Leverera verifierbara filer: källkod, ROM, reproducerbart byggkommando, testresultat och kort status. **Påstå inte att en .bin byggts, emulator körts eller fysisk konsol testats utan faktiskt belägg.**
- Ingen specialprocessor, modern renderare eller extra dynamisk RAM antas. Traditionell ROM-bankswitching tillåten om den behövs.

## 15. Textkällor som ingår i leveransen

1. `The_Cabin_Grafikunderlag_2026-11-04.md` (detaljerad grafisk överlämning och videoobservationer).
2. `The_Cabin_Grafikanalys_2026-11-04.txt` (grafikchattens analys daterad 2026-11-04, uttryckligen **ingen ROM byggd eller testad**).
3. `1000046793.mp4` … `1000046800.mp4` (åtta unika originalklipp).
4. `Videoreferenser_oversikt.jpg` och `Videoreferenser_figurer.jpg` (hjälpbilder för visuell kontroll).
5. `BESLUTSREGISTER_2026-11-04.md` (kort kontrollista över samtalets beslut och ändringar).
6. `STARTPROMPT_ROM_CHATT.txt` och `LAS_MIG_FORST.txt` (praktisk instruktion till ny chatt).

Denna fil är en sammanställning av samtalets beslut och respektive bilagors innehåll. **Den beskriver inte ett färdigbyggt spel.**


## 16. Fullständig konversationsaudit / beslutens spårbarhet

Den här revisionen levereras med:
- `02_AUDIT/FRAGA_FOR_FRAGA_01_50.md`: var och en av alla numrerade frågor 1–50, inklusive 15a/15b och ersatta alternativ, samt alla större onumrerade förtydliganden.
- `02_AUDIT/OPPNA_FRAGOR_OCH_TESTGRANSER.md`: explicita gränsfall och ännu ej beslutade värden; programmeraren ska inte fylla dessa med fiktiva användarbeslut.
- `02_AUDIT/GRANSKNINGSRAPPORT_v1.1.md`: vad kontrollen hittade och vad som skiljer v1.1 från gamla ROM-överlämningen.

Om ett äldre tekniskt dokument rekommenderar något annat än denna huvudspecificering, är det **inte** en giltig spelregeländring. Prioritera användarens senaste beslut och skilj tekniska avvikelser/kompromissbehov för explicit återkoppling.
