# THE CABIN – bygg och kör en avgränsad experiment-ROM för rankkapning

Du är ROM DEVELOPMENT/Codex. Jag ger dig här ett avgränsat uppdrag att bygga och prova en **separat experiment-ROM** för Atari 2600 NTSC, med befintlig standard-F6, 16 KB ROM och 128 byte RIOT-RAM. Jag vill kunna köra den i Stella och själv se hur rankkapningen beter sig. Utför uppdraget till en konkret leverans i den här körningen. Ett analysdokument ensamt uppfyller inte uppdraget.

Arbeta i en separat worktree eller separat experimentgren, exempelvis `experiment/t2-vine-cut-stella`. Använd befintliga källor och byggverktyg. Officiell ROM, `main`, spelcanon och mapper ändras endast efter en separat uttrycklig instruktion. Uppdraget omfattar det isolerade experimentet nedan. Promotion, officiell T3–T5 och fullspelsgodkännande hanteras separat. Detta experimentmandat gäller när jag skickar dig den här prompten som min instruktion. Äldre stoppgränser i migrationsmaterialet gäller övriga arbeten.

## 1. Verifiera verktyg, källor och baslinje

1. Läs `README_START_HAR.md`, `02_AUKTORITET/` och därefter rapporterna T2V, T2W, T2U och T2S. Vid konflikt går senare uttryckliga användarbeslut före äldre spelcanon inom respektive beslut. Historiska prov anger vad den kodversionen gjorde. Provisorisk hybrid4x8/H12/V16 är provgeometri.
2. Verifiera ZIP-paketets `SHA256SUMS.txt`. Verifiera faktisk åtkomst till GitHub och vid behov Drive. Använd de anslutna GitHub- och Drive-verktygen automatiskt där de finns. Följ `AGENTS.md` i ett verkligt repo. Privat repo är `Odourman/The-Cabin-Atari2600`. Kontrollera aktuell analysgren, men använd det frysta källankaret för basbygget.
3. Kontrollera DASM, Python och py65 för CPU-prov, samt Stella för faktisk F6/RIOT/TIA-körning. Använd tillgänglig lokal byggmiljö och Stella automatiskt. Logga versioner och exakta kommandon. Om Stella saknas, försök installera eller återanvända en tillgänglig Stella-version och leverera i varje fall verifierbar ROM och reproduktionssteg där byggkedjan fungerar. Rapportera vilka emulatorprov som verkligen kördes.
4. Baslinjen är `03_F6_ORIGINAL/alpha1-two-monsters/`, den bevarade byggleveransen för `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`. Kör originalets `build.sh` i en kopia. Förväntad ROM är 16 384 byte, SHA-256 `23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5`. Äldre incheckade ROM och genererade includes kan avvika. Utred eventuell hashskillnad före jämförelser. PoC #12 `54a5f090a50b8eab7adfb1261380c18e5ea0cc0d` är historisk evidens.

## 2. Bygg ett spelbart, diagnostiskt experiment

Utgå från det bevarade F6-bygget och återanvänd fungerande delar. Målet är att visa **en kapning från faktisk indata till synlig och kollisionsmässig förändring**, med båda rankorna närvarande i representativa fall.

- Ge användaren ett enkelt sätt att välja eller återställa en fixtur och prova rot-, mitt- och spetssnitt. Använd i första hand joystick och FIRE med ordinarie träfflogik. Om full yxgeometri blockerar den avgränsade demonstrationen, använd ett tydligt märkt diagnostiskt träffläge där användaren väljer en cell och FIRE utlöser kapningen. Dokumentera exakt knappmappning, standardläge och vad som är injicerat.
- Behåll en körbar jämförelse med det historiska beteendet. Prioritera det minsta självständigt körbara experimentet som visar korrekt suffixborttagning, uppdaterad spetsposition och färska blockeringsvärden. Lägg endast till en jämförelsevariant om den går att bygga och mäta inom samma uppdrag.
- Välj och motivera en enda huvudrepresentation från evidensen. Gemensam 23-byte occupancybitmap är en RAM-baslinje. T2Q/T2R:s fyrabytes ägarfilter är ett valfritt stöd med exakt reservväg för tvetydiga fall. T2K:s två kartor är en CPU- och korrekthetsbaslinje. De kräver 138 byte vid direkt ersättning i det historiska systemet, eller 134 om T2W:s fyra hypotetiska överlagringar håller. Välj en faktisk byte- och livstidsplan innan du använder dem i F6. Analysfragmentens adresser i plan py65-layout är inget godkänt RAM-schema för spelet.
- Foga bara samman idéer som du kan visa fungerar tillsammans. T2V:s längst uppmätta snitt tog 9 517 cykler med två kartor och 16 210 med gemensam karta. T2U:s kompakta segment, T2T:s förberedda masker och T2S:s prefix/suffixprov är jämförelser med olika förutsättningar. Ingen av dem har klarat hela spelkedjan. T2W:s överlagring är en hypotes tills läsning före skrivning, indexalias och stack är kontrollerade.
- Håll ägarval, träffprioritet och uppdatering av karta, spets, längd och kollisionscache som en spårbar transaktion. Kontrollera när InputLine, monster och raster läser data. Originalet läser GirlBlock före aktuell VineLogic och förbereder spetsens ObjectX/ObjectOfs i föregående overscan. Gör nya renderdata synliga före relevanta rasterläsningar. Mät eventuella omläggningar av bildrutans faser och dokumentera konsekvensen.
- Behandla 1 984 cykler som historiskt timerkvantum, före annan arbetslast. Redovisa verklig budget från den variant du bygger. Redovisa fysiska RIOT-adresser, stackreserv/högsta observerade stackdjup, banklokal ROM-plats, stubbar och F6-hotspots. Kontrollera att tempdata och rasterdata inte aliasar samtidigt. Spelspecifika ändringar, t.ex. längdtak, gradvis kapning, ny mapper eller ändrat antal monster, kräver en separat instruktion.
- Om hela kandidatlösningen missar RAM- eller tidsbudgeten, färdigställ ett **diagnostiskt bygge** inom samma experiment. Låt det ha en verifierad uppsättning avgränsade korta/mellanlånga fall och tydligt visade stressfall. Redovisa per fall vad som händer vid överdrag, vilka funktioner experimentet faktiskt visar och vad som behöver lösas innan spelintegration. Bygget får aldrig skriva över stack eller tolka otillräckligt RAM som en godkänd körning.

## 3. Mät och verifiera

- Återanvänd fasta fixtures från T2V:s `search-results.json` och föregående prov: rot/mitt/spets, 49+18, 62+0, 66+0, 66+1 och 33+32. G1-fixturer hör till den provisoriska kartan. Om det historiska rummets cellgeometri skiljer sig, visa vilka fixturer som kan återspelas fysiskt och vilka som bara körs som isolerad CPU-/modellstress. Uppfinn ingen spelmässig maxlängd.
- Provordning: miss, rot/mitt/spets på båda rankorna, opåverkad andra ranka, två snitt i följd, återväxt efter snitt, tom ranka och ny rot, tvetydigt ägarval om filtret används. Kontrollera fångst, individuell grace, båda spetsarnas synlighet och monsterinteraktion i den utsträckning de faktiskt ingår i experimentet. Rapportera täckningen per funktion.
- Kör Pythonreferens och py65 där de kan mäta faktisk assemblerkod. Kör sedan den producerade ROM:en i Stella med reproducerbara indata. Spara exakta cykler, berörd bildrutas scanlines, synlig spets/rankkropp och blockeringsvärden före och efter snitt. Testa worst-case i de överförda fixturerna. Ett körbart diagnostiskt prov kan godtas med dokumenterade överdrag. Ett påstående om full timing kräver korrekt NTSC-bildruta och att mätningarna omfattar relevant kod. Uppmätt maximum och bevisad övre gräns redovisas var för sig.
- Använd före/efter-bilder eller kort inspelning från den egna Stella-körningen när miljön stöder det, så att jag kan se effekten utan att läsa loggar. Ge alltid verifierbara data och konkreta startinstruktioner.
- Gör egna utvecklartester. Lämna eventuell oberoende Verification till separat verifierare.

## 4. Leverans

Leverera följande i experimentgrenen eller den isolerade leveranskatalogen:

1. En nedladdningsbar ROM med tydligt experimentnamn, SHA-256 och byggkommando, samt kompletta källändringar och exakt bas-commit.
2. `PLAYTEST.md` med korta Stella-instruktioner, knappmappning och vilka testfall jag kan prova själv. Bifoga fångade före/efter-bilder eller klipp om de faktiskt skapats.
3. `REPORT.md` med tabell över godkända/misslyckade fall, mätta cykler och scanlines, känd RAM/ROM/stack-budget, verkliga begränsningar, och ett konkret nästa steg. Separera hostmodell, py65 och faktisk Stella-körning.
4. Bygglogg, tester, maskinläsbara resultat och SHA-256-manifest. Ge länkar till levererade filer och exakt experiment-commit där den finns.

Fatta reversibla tekniska beslut själv och prova en fungerande väg vid verktygsproblem. Hör av dig först vid en verklig beslutspunkt som kräver min behörighet eller ett nytt spelbeslut. Publicera inga ändringar till `main` och öppna ingen merge. Slutrapporten ska kunna användas direkt för att prova experimentet och förstå vad det visar.
