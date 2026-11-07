# THE CABIN — MAIN II | Beslut 17: ökad tolerans för spriteflimmer

**Datum:** 2026-11-05  
**Beslutsstatus:** DESIGNFÖRTYDLIGANDE FRÅN ANVÄNDAREN / GÄLLER FRAMTIDA GRAFIKBEDÖMNING  
**Ändrar inte:** Spelregler, Steg 3-scope, cartridge-val eller redan verifierade ROM-resultat.

## 1. Ursprungligt önskemål

Användaren: "Jag tycker inte att Defender är ett dåligt spel. Det är inte katastrof om vårat spel flimrar så mycket".

Detta är en uttrycklig signal om **högre tolerans för synligt Atari-typiskt flimmer** än vad projektets tidigare strävan att minimera flimmer kunde antyda. Atari 2600-versionen av Defender används som kvalitativ spelkänslereferens, **inte** som mätbar övre gräns eller exakt frekvens.

## 2. MAIN II:s tolkning

1. **Tydligt och ibland kraftigt monsterflimmer är acceptabelt att undersöka** om detta gör det möjligt att bevara spelets två monster, rankor, yxa, färger och spelregler utan annan visuell kompromiss.
2. "Minimera flimmer till varje pris" är **inte** ett krav. Prioritera i stället stabil spellogik, konsekvent kollisionsmodell och begriplig spelbild.
3. Den befintliga prioriteten att flickan är tydligt följbar gäller tills annat uttryckligen avgörs. Det tidigare hårda förbudet att medvetet låta flickan försvinna *på grund av yxan* står kvar. Användarens jämförelse med Defender är inte i sig ett uttryckligt upphävande av detta.
4. Båda ljusgröna farliga rankspetsarna måste fortsatt kunna upptäckas och läsas som hot. Eventuell synlighetskompromiss ska visas i faktisk animation och beslutas separat, inte döljas genom en statisk bildkontroll.
5. Begränsat monsterflimmer får användas som en **teknisk designkandidat** för fall där flickan och två monster upptar samma rasterrader. Kontrollera stillbild kontra tidssekvens och riktig hårdvara; flimmeracceptans är subjektiv och inte en garanti för playability.
6. Flimmer får inte göra logiska träffar, död, hugg, dörrstatus eller fångst beroende av på vilken bildruta grafiken råkar visas. Skilj visuell tidsdelning från spelvärldens uppdatering.

## 3. Tekniska testkonsekvenser

Vid nästa uttryckligen auktoriserade figur-/objekttest jämförs åtminstone:
- Ingen/svag respektive tydlig tidsdelning av **två monster** på samma y-band.
- Flickans visuella kontinuitet när yxan används och två monster finns.
- Fortsatt avläsbarhet av två farliga spetsar och deras färg, även där monsterflimmer tillåts.
- Tidssekvenser (flera hundra frames), inte bara enstaka stillbilder.
- Eget senare prov på fysisk Atari 2600/TV; Stella ensam godkänner inte slutlig flimmerläsbarhet.

Pass/fail för spelbar synlighet kan inte bestämmas med ett visst antal flimrande frames utan särskilt framtaget testunderlag och senare MAIN-bedömning. Enbart synligt flimmer ska inte kategoriseras som automatiskt FAIL.

## 4. Statusgräns

Senaste av MAIN II arkiverade status vid beslutstillfället: `16_MAIN_II_STATUS_POC2B_MOTTAGEN_VERIFICATION_PENDING_2026-11-05.md`. PoC 2A oberoende PASS i statiskt scope; PoC 2B utvecklar-PASS men oberoende verifiering väntar. O01 kvarstår; generell kernel och fysisk hårdvara ej verifierade.

Det här beslutet varken auktoriserar ett nytt PoC eller Steg 3. Ingen officiell ROM har ändrats. Det styr utvärdering av **framtida grafikförslag**, inte slutsatser om redan körda tester.
