THE CABIN — T1B: villkorligt induktionsbevis för geometrisk framkomlighet

**Påstående och avgränsning.** För den nedan fullständigt definierade hostmodellen G1 bevaras en icke-tom, fyrvägssammanhängande mängd fria 8×12-kroppspositioner genom varje ändlig historia av godkänd tillväxt, suffixkapning, kontrollerad rotplacering och väntan. Båda dörrinträdena och de befintliga stängningszonerna förblir fria och tillhör samma komponent. Påståendet gäller både T1:s `hybrid4x8` och `uniform4x4` vid H=12/V=16 och respektive angivet fönsterundantag. Detta är ett matematiskt modellresultat, inte ett Verification-PASS, inte ett bevis att befintlig ROM implementerar G1, och inte en ändring av canon.

**1. Exakta definitioner.** Golvramen är [28,132)×[46,146). C är de 8 633 heltalsankarna (x,y), 28≤x≤124 och 46≤y≤134. Ankarets kropp är A(x,y)=[x,x+8)×[y,y+12). Kroppskollision betyder strikt rektangelöverlapp; kontakt vid en kant är tillåten. G(C_free) har fria ankare som hörn och kardinala enpixelsteg som kanter. Vid ett sådant steg ligger hela den kontinuerligt svepta rektangeln i unionen av ändlägenas kroppar, så en fri kant är även en geometriskt kollisionsfri rak förflyttning. Detta verifierar inte den befintliga rörelsekodens cache-/tidsbeteende eller alla 8.8-positioner.

För cell B=[l,r)×[t,b) är dess förbjudna ankarmängd:

    R(B) = C ∩ ({l−7,…,r−1} × {t−11,…,b−1}).

Q_i är unionen av R(B) för ranka i. C_free=C\(Q_0∪Q_1). N4(X) betyder X:s kardinalgrannar inom C. N8(X) betyder X och alla dess åtta grannar inom C. De olika rankornas förbjudna områden kallas 8-separerade när Q_1∩N8(Q_0)=∅.

Kartor, tillåtna normalceller och den smala egna rotkolumnen är exakt dem i T1 `Grid.allowed`, bevarad i referensarkivet. H/V används i PIXLAR, även vid hybridradens höjd fyra. Normalceller har H från sidogränserna och V från över-/undergränsen. Fönsterundantaget gäller bara den egna startkolumnen tills första normalraden nås. Det är en uttrycklig preliminär modellparameter, inte en ny spelregel.

En ranka är tom eller en enkel ordnad kardinal cellväg från sin fasta rot. Tillväxt lägger till en cell vid spetsen. Kapning tar bort träffcell och hela det distala suffixet, alltså lämnar ett prefix, eventuellt tomt. Tillväxt ändrar aldrig gamla cellers koordinater. Ingen maxlängd, svänggräns eller gräns för antalet uppdateringar används i beviset.

**2. G1:s tekniska övergångskontrakt.** Alla godkända tillägg, även en tom rankas första rot/återväxt, kontrolleras mot den aktuella logiska unionen av BÅDA rankorna. Kontrollen använder T1:s riktade rektangel F(B,d):

    höger: [l,r+12)×[t−16,b+16)
    vänster: [l−12,r)×[t−16,b+16)
    ned: [l−12,r+12)×[t,b+16)
    upp: [l−12,r+12)×[t−16,b).

F får inte överlappa en befintlig rankcell. Vid rotplacering är riktningen inåt golvet: ned vid övre rot, upp vid nedre. Undantaget mot egen vägg upphäver INTE kontrollen mot andra rankor.

Varje accepterad övergång ser tidigare accepterade övergångars resultat. Båda rankorna får växa i samma uppdatering om båda kontrollerna då godkänns. Kontraktet inför inte en gräns om en tillväxt totalt per bildruta. Det utesluter att två förändringar som bara kontrollerats var för sig mot en gammal snapshot okontrollerat kombineras.

Det finns inget globalt BFS-avslag i detta kontrakt eller i simulatorns godkännandefunktion. BFS används enbart efteråt som analyskontroll. LFSR, timers, fångst och monster kan välja, fördröja eller avvisa tillägg; ett delurval av dessa geometriskt säkra övergångar behåller invarianten. Det förutsätter att de inte tillför någon accepterad terrängändring utanför kontraktet.

**3. Den fria omvägen U och det nya området S.** Låt A vara föräldracellen till ett tillägg B. S=R(B)\R(A) är exakt det nytillkomna blockerade området. Vid rotplacering är R(A)=∅ och S=R(B), klippt mot C:s gräns. För heltalsintervall inklusive ändpunkter väljs U så här:

    höger: y=t−12 och y=b, x=l…r; samt x=r, y=t−12…b.
    vänster: y=t−12 och y=b, x=l−8…r−8; samt x=l−8, y=t−12…b.
    ned: x=l−8 och x=r, y=t…b; samt y=b, x=l−8…r.
    upp: x=l−8 och x=r, y=t−12…b−12; samt y=t−12, x=l−8…r.

U är en tre-sidig, kardinalt sammanhängande omväg runt S:s främre och båda sidokanter. Den är inte ett nytt lagrat spelobjekt eller en runtime-pathfinding-algoritm.

För varje möjlig lokal geometri har följande kontrollerats:

- S är icke-tom; U ligger inom C och utanför R(B).
- U och S∪U är fyrvägssammanhängande.
- A(p) ligger helt inom F(B,d) för varje p i S∪U.
- N4(S)\(S∪R(A)) är en delmängd av U.
- N8(S)\N8(R(A)) är en delmängd av S∪U.
- U är en delmängd av N8(R(B)).

Dessa är geometriska inklusioner oberoende av vilka andra rankor som ligger utanför F. Om F är tom på gammal rankterräng är S och U fria före tillägget. U förblir fritt efter tillägget eftersom U∩R(B)=∅.

**4. Varför inga nåbara ingångsfall har gömts undan.** Normalcellernas väggmarginaler gör att U ligger inom C. Celler i det egna fönsterundantaget kan bara nås genom en enkel kedja från roten till första normalcellen. Certifikatkontrollen verifierar kedjans gradstruktur: roten har bara nästa nod, övriga ingångsnoder bara föregående/nästa. Varje enkel rotväg måste därför behålla denna kedja som prefix tills rankan kapas tom. Ett utåtriktat steg tillbaka i kedjan skulle återbesöka en redan upptagen cell och kan inte godkännas. Kapning lämnar ett prefix och bryter inte argumentet.

Exakt tolv sådana omvända ingångskanter är markerade som onåbara i det lokala certifikatet. De är inte godtyckligt förbjudna svängar. Alla övriga lokala tillägg och de fyra rotplaceringarna kontrolleras. Inåtgående ingångssteg behöver ingen fri omväg bakom den egna väggen; U ligger framför/sidledes och inom C. Övre och nedre rotplacering använder golvgränsen som saknad baksida.

**5. Två induktiva invarianter.**

    I: C_free är icke-tom och fyrvägssammanhängande.
    J: Q_0 och Q_1 är 8-separerade.

Basfallet är det tomma rummet: C är en rektangulär sammanhängande graf och båda Q_i är tomma.

Vid godkänd tillväxt är R(A) redan blockerat av föräldern. Därför tillkommer exakt S i unionen av blockerade ankare. S och U var fria enligt F-kontrollen, så det nya fria området är precis det gamla minus S. Ta valfria två kvarvarande fria ankare och en gammal väg mellan dem. Varje delsträcka genom S kan ersättas av en väg i U: alla möjliga fria in-/utgrannar till S ligger i U; eventuella grannar i R(A) var redan blockerade och kan inte vara ingångar på en fri väg. U är fritt och sammanhängande. Därmed består I; U garanterar också att fria området inte blir tomt. Samma argument gäller kontrollerad rotplacering, där den saknade baksidan ligger utanför C.

För J gäller att den andra rankans Q saknar punkter i N8(R(A)) genom den gamla invarianten. De nya 8-grannarna till S som inte redan låg där finns i S∪U, vilka var fria från båda rankorna. Därför kan det nya S varken överlappa eller 8-beröra den andra rankans förbjudna område. Vid rotplacering täcker S∪U hela N8(S) inom C. J bevaras alltså också.

**6. Kapning: starkare än enbart monoton fri yta.** Att hinder tas bort räcker i en godtycklig karta bara för att bevara gamla vägar; det bevisar inte att varje nytillkommen fri position är ansluten. Här används även historik och J.

Betrakta borttagning av aktuell sista cell B. Dess nuvarande rotprefix är oförändrat sedan B tillkom: varje ändring av prefixet genom en suffixkapning hade samtidigt tagit bort B. S var fri från hela prefixet när B lades till. Prefixet innehåller R(A), så B:s enda unika bidrag relativt prefixet är fortfarande exakt S.

U var också fritt från prefixet vid tillägget och prefixet är oförändrat. U ligger utanför B och inom N8(R(B)). J innebär att den andra rankan inte kan blockera U eller S nu. Det finns inga kvarvarande distala celler efter en sista cell. Alltså är U fritt före och efter borttagningen, och precis S blir nytt fritt område. S∪U är sammanhängande och ansluter till det gamla fria U. Därmed blir även alla nya fria ankare anslutna: I bevaras i sin starka form. J bevaras eftersom ett förbjudet område bara krymper.

För rotborttagning används rotcertifikatet med tomt prefix. För ett längre suffix upprepas argumentet från sista cellen till träffcellen. Det är en matematisk uppdelning av en atomär mängdändring, INTE tillstånd att sprida retraktion över flera bildrutor. Slutresultatet är detsamma som att hela suffixet försvinner omedelbart.

**7. Rotåterväxt, paus och godtycklig historia.** Efter tomkapning gäller I och J fortfarande. En ny rot som passerar samma F-kontroll bevarar båda enligt steg 5; en blockerad rot väntar utan terrängändring. Tillväxt efter kapning är vanlig spetsutvidgning från kvarvarande prefix. Paus under återhämtning, blockerade försök och väntan är identitetsövergångar för rankterrängen. Därmed gäller I och J efter varje ändlig följd av dessa händelser, utan något testhorizon- eller längdantagande. Beviset gäller inte den gamla clearance-fria rotgrenen.

**8. Dörrar och aktörer.** Alla fysiska rankceller i dessa modeller ligger horisontellt inom [40,120), inklusive rotkolumnen. Därför är ankarkolumner X=28…32 respektive X=120…124 fria för alla Y=46…134. Båda inträdena (28,90)/(124,90) och samtliga 58 ankare i vardera befintlig stängningszon är alltid fria. I förbinder dem med alla andra fria ankare. Öppna dörrblad är inte golvhinder enligt MAIN X och ändrar inte denna graf; golvramen hindrar utgång ur stugan.

Detta är inte en garanti om att flickan alltid kan röra sig medan hon är fångad/död eller undvika rörliga monster. Aktiv spetsfångst, monsterkontakt och jaktalgoritmens förmåga är separata frågor. Modellen antar oförändrat fysiskt cellhinder när en spets blir farlig/ofarlig; en annan kollisionsfotavtrycksregel kräver ny analys.

**9. Vad verifieringen innebär.** 988 enskilda cellers kollisionsmängd kontrollerades mot direkt AABB-överlapp för samtliga ankare. Därefter kontrollerades alla 3 908 lokala spetsutvidgningar, fyra rotplaceringar och ingångskedjorna. Dessa ändliga kontroller verifierar de lokala premisser som induktionsargumentet använder; de är inte en global tillståndsenumerering och ingen slumpbaserad ersättning för beviset. Bounded histories och prefixkapningsprov är separat corroboration.

Beviset är ett granskningsbart matematiskt induktionsargument med exekverbara inklusionskontroller. Det har inte maskinverifierats i en formell bevisassistent och inte oberoende verifierats av VERIFICATION. Att framtida kod upprätthåller exakt detta kontrakt, med korrekta kartdata, ordning och kollisionsfotavtryck, är INTE bevisat här. H=12/V=16 och kartorna förblir preliminära analysparametrar. Ingen G1-implementation har införts i spel-ROM.
