# THE CABIN – MAIN X:s senare uttryckliga spelbeslut

**Daterat 11 november 2026.** Detta dokument är en källnära sammanställning av användarens åtta frågeområden i denna konversation. Det är **inte ett nyundertecknat Master Spec**, och det ersätter tidigare dokument endast i direkt motsägande delar. Numrerade original 00–07 är bevarade oförändrade. Uppgifter om konkret ROM-implementation får aldrig härledas enbart ur dessa designbeslut.

## Fråga 1 – Hardware

Vanligt 16 KB F6-kassettformat och de 128 byte vanliga RIOT-RAM är första målet. Vid dokumenterat tekniskt behov får extra kassett-RAM/F6SC **undersökas**, men varken byte till mapper eller implementation är godkänd. Minnesutredning är villkorad, inte en automatisk kompromiss.

## Fråga 2 – Båda rankorna på gemensam golvyta

Två rankor får växa genom **hela den tillåtna golvytan**, inte varsin övre/undre halva. De ska inte röra vid eller växa för nära varandra, sig själva, väggar eller dörrar, och det ska finnas generösa gångvägar för flickan och monstren. Smala nödvändiga anslutningar från fönster till golv behöver uttryckliga undantag gentemot själva väggen, aldrig automatiskt gentemot den andra rankan. Ingen godtycklig maxranklängd införs.

## Fråga 3 – Dörrar

Dörrblad = ett enda smalt streck förankrat vid gångjärnet på sidoväggen. När stängt följer det väggen, vid öppning vrids det **90 grader rakt in i stugan** som en horisontell linje. Inga diagonala, flytande, rektangulära eller fyrkantiga dörrblad. Dörrbladet har ingen egen kollisionsvolym. Beröringszon och existerande timer-/stängningsregler bibehålls.

## Fråga 4 – Rankspets och kollisionsbeteende

**Endast tippen** kan fånga flickan. Rankkroppen är ett fysiskt hinder men fångar inte. **Hela rankan och spetsen ska ha samma gröna nyans**, vilket senare ersätter äldre krav på ljusgrön farlig spets/mörkgrön ofarlig spets. **Båda spetsarna ska alltid vara synliga utan flimmer**. Rankkroppar och monster får flimra när det behövs. Efter giltigt kapningshugg eller frigörelse måste hela distala suffixet försvinna i samma logiska uppdatering, både för bild och kollision. Varje ny spets har egen cirka 2–3 sekunder lång säker återhämtningsperiod innan den blir fångande och börjar växa långsamt igen.

## Fråga 5 – Tipputseende

Användaren valde **B**: samma utseende och nyans för spetsen oavsett om den är säker eller farlig. Ingen form- eller färgkodning av status.

## Fråga 6 – Ingen aktiveringssignal

Användaren valde **A**: behåll cirka 2–3 sekunder ofarlig recovery per ranka, **ingen synlig eller hörbar övergångssignal**. Detta är ett avsiktligt spelval, men ska följa med som rättvise-/spelbarhetsrisk i verifiering, inte tyst korrigeras av kod.

## Fråga 7 – FIRE under fångst

Användaren valde **A** som bekräftelse av i huvudsak redan bestämd regel: vid fångst får **endast nya, separata FIRE-tryckningar** ge ett hugg, och hållen FIRE får inte autoattackera. Om ett hugg träffar ett monster går det mot monstret och räknas inte som en av de tre frigörelseknapparna. Vid tre giltiga frigörelsetryck blir flickan fri; utanför fångst är autoattack med hållen FIRE tillåten enligt redan etablerad canon.

## Fråga 8 – TV-standard

Användaren valde **A**: bygg och verifiera NTSC först; PAL är fortsatt slutmål som en separat senare version/insats. Inga PAL-implementationer eller regressions-PASS följer automatiskt av detta.

## Övrigt uttryckligen oförändrat

Maximalt två monster (ett per dörr) bevaras; ingen reduktion har beslutats. Yxa, monsterkontakt/död, timer, 8-vägsrörelse och spelets kärnlogik bevaras enligt högre gällande primärkällor, med senare bindande tillägg där de finns. T1B:s hybrid4x8, uniform4x4 och H12/V16 är **preliminära tekniska analysparametrar**, inte användarbeslut om slutlig karta eller avstånd.

## Tekniska konsekvenser

Färg-/objektkraven kan vara enklare utan separat tipprenderingsfärg och med tillåtet monster-/kroppsflimmer. Däremot är fullgolvsgeometri, atomär kapning, färska blockeringsmasker, två stabila spetsar och CPU-/RAM-budget ännu obevisade för en riktig fullspels-ROM. Inget i dessa beslut innebär automatiskt att T3–T5 eller nytt integrationssteg är auktoriserat.
