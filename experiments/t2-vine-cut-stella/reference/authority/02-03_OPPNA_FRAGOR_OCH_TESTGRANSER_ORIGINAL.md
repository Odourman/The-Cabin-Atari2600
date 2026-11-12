# THE CABIN — ÖPPNA DETALJER OCH TESTBARA GRÄNSFALL

**VIKTIGT:** Det som listas här är *inte* nya spelregler. Dokumentet skyddar tidigare beslut från att fyllas ut med gissningar. ROM-chatten får använda explicit märkta **prototypvärden**, men ska inte beskriva dem som användarbeslut. Vid betydande regelkonflikt: rapportera till huvudchatten och invänta separat beslut.

## A. Tid, dörrar, slump och svårighetsgrad

1. **Preliminära dörrintervall (ej låsta):** B/Normal stängd ca 18–30 s, öppen ca 6–10 s; A/Expert stängd ca 14–22 s, öppen ca 4–7 s. Framkom i diskussionen men valdes aldrig uttryckligen som slutliga siffror.
2. **Hur mycket tid stängning adderar under pågående open-timer** saknar exakta värden. Principen "addera extratid, nollställ inte timern" ÄR beslutad.
3. **Om en stängd dörr får nytt långt intervall efter död**: ja. Om en öppen dörr får kort intervall efter död: ja. Om dörren stängs medan monstret lever börjar dess första timer efter död som *stängd*. Det är olika fall och får inte blandas ihop.
4. **Direkt vid start:** båda dörrarna är stängda, inga monster inne. Båda timers slumpas oberoende. Ingen särskild första fiende ska gynnas.
5. **Slumpmodell och PRNG-seed:** inte beslutat. Oberoende dörrtimers betyder att de inte ska vänta på varandra; det betyder inte att en Atari 2600 har en perfekt fysisk slumpgenerator.
6. **Svårighetsreglaget under pågående omgång:** assistenten föreslog avläsning vid RESET, men ingen separat explicit regel om förändring mitt under omgång beslutades.
7. **Tiden bortom formatets räckvidd (`99:59` etc.)** och eventuellt PAL/NTSC-val är inte avgjort. Formatet är däremot definitivt `MM:SS`.

## B. Rörelse, monster och strid

8. **Första neutrala attackriktning direkt efter RESET** är inte beslutad. Att neutral joystick använder *senaste* riktningen är beslutat; programmeraren måste definiera ett startvärde som testvärde och redovisa det.
9. **Inmatning när spelaren rör sig och hugger**: joysticken styr BÅDE gång och riktning. Det finns ingen separat siktningsknapp; ren upp/ned rörelse behövs för vertikala slag, diagonalt tryck ger sidledes slag. Tidigare formulering om att stå still och samtidigt rikta en tryckt joystick upp var illustrativ, inte ett beslutat separat siktesläge.
10. **Autoattackens frekvens och svingduration** är inte numeriskt fastställda. H.E.R.O.-liknande hållen-knapp-attack samt omedelbart första hugg är fastställda. En kort hugg-animation är önskad men dess tidsförhållande till nästa hugg ska bestämmas genom speltester.
11. **Prioritet mellan TVÅ monster som båda kan träffas i samma sving** är öppen. Beslutad prioritetsordning är monster före ranka och exakt ett mål per hugg.
12. **Kollision på samma bildruta som ett dödande yxhugg**: spelaren dör vid monsterberöring och blir inte osårbar under attack. Exakt tidsordning mellan simulerade hitboxes och träfflogik på en och samma bildruta behöver definieras och testas för rättvisa; ändra inte grundregeln utan beslut.
13. **När flickan sitter fast**: tre separata giltiga knapptryckningar för frigörelse, monster först, fel riktning hindrar inte frigörelse. Om hållen eldknapp ska kunna autoattackera monster medan flickan är fångad (innan separata frigörelsetryck räknas) uttryckligen inte avgjort. Ingen automatisk frigörelse är tillåten.
14. **Hugg mot närmaste monster:** den tidigare allmänna "närmast"-principen underordnas monster-före-ranka. Inga egna klara tie-breaks beslutade om flera monster inom slagytan.
15. **Exakt monsterstyrka-/hastighetsdistribution**, hur den förändras över tid och riktningsfördröjning, är inte numeriskt bestämda. Tålighet 1–5, variation oberoende, långsam genomsnittlig ökning, extremt sällsynt 4–5 tidigt och monsterfart under spelarens är beslutade.
16. **Träffstun och knockback:** varje hugg ger båda; 2–4 TIA-färgpixlar och ca 0,1 s är preliminära testvärden. Monster får inte knuffas genom rankor/väggar. Om en vägg stoppar knockback helt ska det inte skapa genomklippning.
17. **Monster när spelaren står vid dörr på spawn-ögonblick:** ingen artificiell förvarning eller invulnerabilitet. Spelets kontaktregel gäller, men spawn-hitbox och uppdateringsordning måste testas för läsbarhet.
18. **Monster använder bara fyra riktningar** även när spelaren går diagonalt och rankorna skapar hinder. En konkret jakt-/vägsökningsalgoritm är ännu inte beslutad.
19. **Flickans kroppsvändning när hon enbart går upp/ned** är inte exakt definierad; bara vänster/höger-sprites krävs.
20. **Monsterborttagning:** efter sista giltiga träffen ska monstret försvinna och dess dörr kunna starta en ny nedräkning. En separat monster-dödsanimation har aldrig beslutats.

## C. Vinrankor: geometri, tillväxt och minne

21. **Säkerhetsavståndens exakta storlek** är inte beslutad. Kravet är *generösa* passager i vilka spelare och fyrvägsmonster kan navigera.
22. **De två lokala avståndsreglerna är inte ett matematiskt bevis på global fri passage.** Användaren ville testa dessa först. Skapa inte utan mandat en ny hård pathfinding-regel som dramatiskt ändrar rankornas beteende; testa/hitta motexempel och återrapportera.
23. **Ingen bestämd maxlängd** är beslutad som spelmekanik. Under 128 byte RAM finns dock en ändlig lagringskapacitet; en programmerad godtycklig kort maxlängd får inte tyst presenteras som om den vore godkänd. Visa möjlig komprimering, budget och om kompromiss behöver godkännas.
24. **Växthastighet:** mycket långsam och oberoende små variationer, men exakt växtsteg per sekund, slumpchans att svänga och växtkriterier är öppna. Raka segment med ibland 90-graderssväng är fastställt.
25. **Växtsväng när hinder står i vägen:** försök annan riktning; om ingen väg finns, stanna tills väg öppnas. Monster är temporärt hinder; rankspetsen får inte gå igenom levande monster.
26. **Kapning:** spelaren ska kunna kapa en fri ranka vid slagträffen med ett slag. Bara distala delen försvinner. Exakt dataposition för snittet måste definieras i rutnätskod; det visuella snittet bör motsvara geometrin.
27. **Fångst:** den spets som tar tag slutar växa och fångar flickan; den andra rankan fortsätter. Vid tredje giltiga, separata trycket kapas rankan vid spelarens position så att hon inte omedelbart fastnar igen.
28. **Fler samtidiga fångstspetsar** eller växtspets vid flera objekt samtidigt har inte fått egna regler; använd befintlig spets-fångar/prioritet och eskalera om verkligt gränsfall behöver designbeslut.

## D. Grafik och hårdvarutest

29. **Bevara video som referens, inte som färdig ROM.** Videon visar svart golv; senare design har ljusbrunt golv. Videon visar 1 monster, inte två eller dynamiska rankor.
30. **Tydlig ljusgrön spets** på grön kropp är önskad och användaraccepterad; inga TIA-tester har bevisat att separat spetsfärg fungerar på samma rad som brun vägg och grön kropp.
31. **Tre monsterutseenden efter tålighet** är önskad visuell riktning (1–2, 3, 4–5 träffar), inget TIA-/minnesprov ännu.
32. **P0 flickan, P1 två monster, M0 yxan, playfield vägg/rankor, tvåraderskernel** är en oprövad **resursfördelningshypotes**, inte färdig design. Välj annan teknisk metod om den är mätbart bättre utan att ändra spelregler eller slutlig visuell målbild tyst.
33. **Grafikens ljusbruna golv kontra mörka fönster** kräver separat kontroll. Svart fönster är inte automatiskt möjligt i en ljusbrun bakgrund utan ändringar i hur öppningen ritas.
34. **Fyra riktningar för en igenkännbar yxa** med mindre attackräckvidd runt flickan är en viktig svårighet som bör testas under tre samtidiga figurer.
35. **Flickan ska vara läsbar, monsterflimmer får accepteras när nödvändigt**. Det är prioritering, inte att komplett sprite-multiplexering redan är verifierad.
36. **PAL/NTSC**: skärmrader, sekunder och färgpaletter måste kontrolleras separat. Ingen målregion låst som slutligt distributionskrav.
37. **Endast första implementeringssteget är omedelbart aktuellt:** minimal riktig Atari 2600-ROM med statisk stuga, dörrar, fönster, mål-färger. Nästa funktioner behöver separat godkännande. Grafikchatten äger *förslag och grafiska leverabler*, ROM-chatten äger källkod och integration.

## Verifieringsnivåer som inte får blandas ihop

- `SPECIFICERAT`: beskrivet men inte implementerat.
- `STATISKT GRANSKAT`: kod textgranskad men ingen lyckad byggning.
- `BYGGT`: reproducerbar assemblerkörning gav ROM, men den kan ännu vara felaktig.
- `EMULATORTESTAT`: samma ROM kördes i Stella; ange version och observerat beteende.
- `HÅRDVARUTESTAT`: körd på fysisk konsol; ange modell/PAL/NTSC och observation.

**Grafikrapporten 2026-11-04 stannade på SPECIFICERAT. Inga påståenden om körbar grafik-ROM får grundas på den.**
