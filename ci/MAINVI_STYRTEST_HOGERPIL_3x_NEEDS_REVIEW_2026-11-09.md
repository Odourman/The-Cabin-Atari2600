# THE CABIN – MAIN VI | HÖGERKNAPPENS INMATNINGS- OCH SVARSTID (2026-11-09)

## Beslut och scope

Separat **skrivskyddat utvecklartest**: starta den oförändrade fullständiga 16KB NTSC F6-ROM:en i riktig Stella 6.7.1, skicka EN `Right` KEYDOWN och KEYUP via xdotool/X11 vid samma startläge (76,90) och följ `PlayerX` för varje faktisk TIA-bildperiod. Upprepa i tre separata, helt nya Stella-processer. **Ingen implementation, ny spelregel, ROM-ändring, RAM-injektion, merge eller promotion.**

ROM SHA-256: `23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5`.

## Kört och observerat

1. [GitHub Actions 42553432906](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42553432906) – **testfixtur FAIL**, inga tangenter skickades. `xdotool windowactivate --sync` misslyckades eftersom Xvfb saknade en fönsterhanterare med stöd för `_NET_ACTIVE_WINDOW`. Det var inte ett gameplaytest.
2. Korrigerad strikt fokusering via `xdotool windowfocus --sync`, verifierad `getwindowfocus` = Stella-fönster.
3. [GitHub Actions 42554196101](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42554196101) – **tre genomförda verkliga X11-tangentförsök, 0/3 kontroll-PASS**:
   - Alla tre startade från `PlayerX=76, PlayerY=90, Dead=0`.
   - `Right` KEYDOWN skickades omkring native bild **2–3**; KEYUP omkring bild **26–27**.
   - X11-fönsterfokus bekräftades i alla tre.
   - Hela den fortsatta observationen (98–99 bildperioder per start) hade `PlayerX=76`. **Ingen förflyttning observerades.**
   - Inga post-released-movement latencies kan beräknas när ingen förflyttning registrerats.
   - Samtliga inspelade normala NTSC-bildperioder hade exakt 262 skanningsrader. Den särskilda startbilden var inte normal.
   - Ingen användning av påtvingade RAM-tillstånd.

**Bevisgräns:** XTEST-verktyget lyckades sända KEYDOWN/KEYUP och X11-fokus låg på Stella, men loggarna innehåller **inte** ett separat bevis för att Stellas SDL-händelsekö eller RIOT/SWCHA behandlade högerknappen. Detta ger **NEEDS_REVIEW för testmiljön**, inte bevis för ett fel i spel-ROM:ens rörelsekod.

Ett viktigt spår: ett tidigare separat, lyckat monsterträffstest såg den första registrerade yxswingen först kring TIA-bild 52. Här skickades båda X11-tangentkommandona före bild 27. Det kan indikera uppstarts-/inputköfördröjning, men **det är en hypotes**, inte en etablerad förklaring, eftersom Stella/SDL inte instrumenterades vid just händelsemottagningen.

## Råmaterial

- Bevarat GitHub Actions-artefakt från de tre fokuserade försöken: https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42554196101/artifacts/13646977014
- Samma exakta ZIP arkiverad i projektets MAIN VI-mapp på Google Drive: https://drive.google.com/file/d/1RB99XB6V0yHc6SUIB16P_-Ky7c3ETSVb/view
- Här finns per försök `host-input-events.json` med faktiska kommandotider och fokusering, samt `native-tia-riot-frames.log` med sann `PlayerX` per TIA-bild. Ingen video utgör verifieringsunderlag i detta test.

## En rekommenderad nästa grind (INTE påbörjad)

Ett **rent emulatormottagningsprov**, inte ytterligare en spelomgång: instrumentera den temporära Stella-kopians SDL-keydown/keyup och RIOT/SWCHA-joystickvärden **utan att skriva RAM eller ändra spel-ROM:en**. Håll högerknappen nedtryckt tills Stella faktiskt registrerat keydown (eller ett tydligt test-timeout), släpp sedan, och mät portens återgång samt rörelsens avstannande. Detta bör först visa var i X11 → SDL → joystickport → spelkedjan tappet sker. Gör inte om långa rank-/dörrtest förrän denna grind är godkänd.

## Status

**STOPP / NEEDS_REVIEW.** Tre fokuserade testförsök har genomförts och arkiverats; inga efterföljande körningar beställda. `main`, full F6-ROM, källkod och projektets beslut är oförändrade. Ingen oberoende VERIFICATION II-bedömning gjord.
