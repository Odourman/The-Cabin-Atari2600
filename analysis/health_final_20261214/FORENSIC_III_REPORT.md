# THE CABIN – HEALTH FINAL, riktad fortsättning III

2026-12-15 | PARTIAL / NOT A COMPLETE FINAL AUDIT / FREEZE VII / NO PROMOTION.

## Resultat och disposition

Ingen ny naturlig spelfunktionell defekt har fastställts. Den frysta ROM:en har SHA-256 `9d7f3ebf9e6189a15430502c1bee07e1c202360a818edf1562fc47d281d3049d` före och efter granskningen. Den enda kända kompatibla diagnostiska VBLANK-budgetavvikelsen kvarstår som FAIL: 2629 mot 2600 cykler. Ingen universell WCET eller fysisk Atari-kompatibilitet påstås.

Råmaterialet för den nya återanalysen är två tidigare inspelade och hashkontrollerade fixturspår med fullständigt observerade busscykler för den exakta ROM:en: 42 respektive 114 bildrutor, inklusive 32 respektive 104 RAM-fixturinjektioner. Dessa är diagnostiska spår och inte två naturliga obrutna spelförlopp. Det är ingen ny nativekörning; föregående godkända Actions-SMOKE_PASS och två byteidentiska byggen återanvänds.

## Centrala nya resultat

1. Pekar- och Mix-överlagringar: efter varje fixturinjektion nollställdes granskningens interna senaste-skrivare-tabell. I båda spåren följdes faktiska RIOT-bussaccesser till GirlPtr och MonsterPtr samt fyra Mix-intervall. Varje kontrollerad pekar- och Mix-läsning hade den väntade senaste observerade CPU-skrivaren. En negativ mutation upptäcktes. Metoden bevisar inte alla andra RAM-variablers livslängd, andra tillstånd eller semantisk korrekthet utifrån enbart bussåtkomst. Se RAM_LIVENESS_ANALYSIS.md och RAM_LIVENESS_128.csv.
2. Stack: 500 respektive 1 504 JSR och lika många RTS jämfördes på faktisk observerad buss med avseende på stackadresser, returbytes, LIFO-ordning och retur-i-samma-bank. Noll avvikelser i dessa spår; lägsta observerade stack-RAM-adress var $F9 i det första spåret. En medvetet felaktig returmodell identifierades av testet. Detta ger ingen universell maximal stackgräns. Se STACK_ANALYSIS.md.
3. Bankväxling: 511 respektive 1 353 observerade F6-hotspotaccesser gav förväntad bank efter åtkomst. Inga observerade bankändringar inträffade vid andra registrerade bussaccesser. Inga ROM-byteavvikelser i 555 695 respektive 1 520 551 kontrollerade ROM-läscykler efter uteslutning av PC=0/debug. Det är inget heltäckande buss- eller fysisk hårdvarubevis.
4. Fyllnad: tre ytterligare preciserade adresser har observerade RTS-nästabyte-läsningar: bank0 $F96E och $FF4B samt bank3 $FFC4. På bank3-reserven har 40 sidgränsrelaterade grenläsningar bekräftats över de två spåren; $FE09 och $FE18 förekommer utöver tidigare kända $FE15. Dessa är observerade dummy-läsningar, inte bevis att läst byte används funktionellt. Ingen fri allokering eller byteändring rekommenderas. Se BANK_AND_PADDING.md.
5. Kontextokänslig bankmedveten CFG: 3 401 listade instruktionsnoder, 3 906 syntaktiska kanter och 70 dynamiska RTS-utgångar. Den enda listade grenkanten till en icke-instruktionsstart gäller bank2 $F32F→$F331. För den identifierade ingångsvägen kan den inte tas: BCC $F32D och BCS $F32F använder samma carry, och den senare måste tas om den första inte tas. Hoppinstruktionen är inte död kod; borttagning skulle exponera tabelldata. Godtyckliga felaktiga returer och indirekta/indexerade F6-accesser är inte uteslutna.

## Områdesstatus och rekommendation

Alla ursprungliga 18 frågor samt 20 statusområden redovisas med avgränsning i ANSWERS_18_AND_STATUS_20.md; COVERAGE_MATRIX.md redovisar tidigare och ny evidens samt risker. Inga nya ROM-fixar eller städningsändringar föreslås. KEEP AS IS är preliminärt förenligt med observerad evidens och projektets frysta beslut, men är inte ett ovillkorligt tekniskt PASS.

Den beställda fullständiga slutrevisionen är **inte slutförd**. Samtliga 128 byte finns i tabell med deklarerade basnamn, observerade PC och avgränsade överlagringsnoteringar, men fullständig livslängd, register- och flaggliveness och all-path-bevis kvarstår. Den syntaktiska CFG:n modellerar inte generella stackreturer eller alla indexerade sidoeffekter. Vidare återstår särskilt komplett oberoende mekanikrevision, riktade nya native-prov för tillståndsövergångar och samtidiga sena händelser samt fullständig temporal grafik- och ljudanalys. Ingen konkret exekveringsblockerare har påvisats för dessa kvarstående områden, och de kan inte anses uttömda enbart på grund av sin omfattning.
