# The Cabin – MAIN VI | Naturlig rankkapning: NEEDS_REVIEW (2026-11-08)

## Käll- och ROM-identitet
- Fullständigt experimentellt NTSC F6-spel, 16 384 byte, **oförändrad spelkod**.
- SHA-256: `23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5`.
- Spelkodens bas: `experiment/mainvi-monster-start-1s-5to10s-20261108`, commit `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`.
- Separat testgren: `ci/mainvi-natural-vine-cut-focused-20261108`.
- Ingen merge, promotion, canonändring, ny monsterregel, RAM-injektion eller förändring av spelets ROM.

## Utfall

**NEEDS_REVIEW. Ingen kapning under naturligt spelande verifierad.**

Senaste native Stella 6.7.1-körning:
https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42530996482

- 295 verkliga TIA-bildperioder med per-bild RAM-tillstånd.
- 294/294 normala NTSC-bildperioder hade 262 skanningsrader; en särskild uppstartsbild.
- Den nedre vinrankans verkliga rotcell (rad 9, kolumn 8, `VineMap[28]&16`) observerades första gången på bild **104** och fanns fortfarande på bild 295.
- Flickans X rörde sig från 76 till 85; Y förblev 90 under hela försöket.
- Flickan dog första gången på bild **160**.
- **0 registrerade yxsvingar. 0 borttagna rankceller.**
- Ingen lyckad F2-omstart kunde bekräftas innan stoppet.
- Inspelning: 4,4 s från verklig Stella, men inget lyckat gameplaymoment att visa.
- Originalartefakt och råloggar arkiverade: https://drive.google.com/file/d/1TuAVZ9o9G92NAfg0RNllv5wxx_-A39Ne/view

## Separata testinfrastrukturfel

1. Första försöket: riktningsbyte efter en försenad keyup gjorde att flickan fortsatte från X=66 till vänster väggen X=28.
2. Nästa försök: tresekunders förvärmning gjorde att flickan redan var död innan styrningen började; reset kunde inte bekräftas.
3. Sista försöket: styrningen började vid riktig kallstart, men två tidsbegränsade högertangentpulser gav ingen observerad rörelse fram till bild 148. En senare puls gav rörelse till X=85, därefter dog flickan vid bild 160.
4. I den sista körningen kraschade den automatiska analysen på ett **separat Python-indexfel**: listor som redan innehöll 15 bottom-vine-byte indexerades med 15..29. Felet är korrigerat på testgrenen efter körningen med `[skip ci]`. Korrigeringen ändrar inte spelkoden eller resultatet: en **separat skrivskyddad omanalys av de ursprungliga råloggarna** fann också 0 yxsvingar och 0 borttagna rankceller.

## Slutsats och grind

Detta bevisar **inte** att yxkapning i spelet är trasig. Tidigare kontrollerade RAM-fixturer har visat fungerande kapning i den exakta F6-ROM:en, men det är inte ett substitut för naturligt gameplay.

**Det som fortfarande saknas är stabil inmatning och positionsstyrning i Xvfb/Stella.** Orsaken till att en del X11-pulser inte gav rörelse (fokus, händelsekö, timing eller annan miljöfaktor) är inte slutligt bevisad.

**Rekommenderat enda nästa tekniska steg:** Ett minimalt X11/SDL-fokus- och fördröjningsprov med en enda riktning och explicit mätning av tangentnedtryckning/släppning mot faktiskt `PlayerX` per bildperiod. Detta ska få separat PASS innan fler långa spelomgångar eller dörrprov.

Ingen oberoende VERIFICATION II PASS utfärdad. **STOPP efter avgränsad utvecklargranskning.**
