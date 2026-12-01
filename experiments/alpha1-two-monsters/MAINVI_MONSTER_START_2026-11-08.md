# The Cabin – MAIN VI | Tidigare monsterstart, isolerad NTSC F6

**Beslutat 2026-11-08:** Första monster efter cirka **1 sekund** och det andra efter **5–10 sekunder från spelstart**. Vilken dörr som öppnas först väljs utifrån befintligt slumptillstånd. Vid F2-reset tillämpas samma initialisering igen. Tidigare normal-/expertväntetider för **återkomster efter att monster besegrats** är oförändrade.

**Exakt ändring:** `experiments/alpha1-two-monsters/src/combat.inc` efter `InitDoors` i `InitCombat`. Första dörrens timer sätts till 4 × 16 NTSC-frames = **64 frames / 1,067 s**. Den andra får 19..37 × 16 frames = **304..592 frames / 5,067..9,867 s**. Detta gäller både Normal B och Expert A. Värdet är en intern ROM-tidsgräns; emulatorns 60 Hz är grunden. Inga nya RNG-dragningar görs, så de efterföljande rand-tillstånden påverkas inte av själva ändringen.

**Bevisgräns:** Det separata CPU-testet inspekterar timerinitieringen över många seeds. En **nytt ROM-hash-ankrad körning i riktig Stella 6.7.1** med läst HP0/HP1 efter varje frame och NTSC-scanline-kontroll visar vad som händer i bildrutorna utan RAM-injektion. Kallstart och reset kan skilja sig i slumptal, men har samma tidsintervall.

**Inte ändrat:** Två monster, andra dörrregler, monsterfart/tålighet, flicka, yxa, vinrankor, ljud, grafik, F6-mapper, kanoniska bakgrundsfiler, `main`, `experimental-the-cabin` och tidigare fryst F6-ROM. Ingen merge/promotion. Inget oberoende VERIFICATION II-PASS eller fysisk hårdvarukontroll.

**Bas:** branch `experiment/mainv-captured-vblank-budget-20261108`, commit `cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede`, ombyggd ROM SHA `cd96d4f3bc8f229ac7fadfaaee96f08431d6f7ca00fbc122c30f80f36d43cc4d`.

**Branch:** `experiment/mainvi-monster-start-1s-5to10s-20261108`. Ingen sammanblandning med `VINE-GEOMETRY-PoC1`: den nya gemensamma 16×12-kartan är ett separat, ännu inte integrerat experiment.

**Grind:** `ci/mainvi_monster_start_cpu.py` och `ci/mainvi_monster_start_analyze.py` samt video/logg från GitHub Actions. CI-PASS är utvecklarverifiering, inte oberoende slutligt godkännande.


## Resultat från faktisk Stella-körning – PASS inom avgränsat utvecklartest

- **Lyckad CI-körning:** https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42509790816
- **Exakt ombyggd F6-ROM:** 16 384 byte, SHA-256 `23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5`.
- **Stella:** 6.7.1 med tillfällig TIA/RIOT-telemetri; ingen RAM-injektion; riktig X11-joystickinmatning. Källkod/ROM från denna experimentgren.
- Första monstret, **höger dörr**, första observerade HP-övergång på **TIA-bild 65**, cirka **1,083 s**.
- Andra monstret, **vänster dörr**, första observerade HP-övergång på **TIA-bild 449**, cirka **7,483 s**.
- Flickan var levande tills det andra monstret kom; den dog därefter i den automatiska testsekvensen. Detta är ett avgränsat tidsprov, inte balansgodkännande.
- **TIA:** 1 025 totalbilder; 1 uppstartsbild 30 skanningsrader och resterande **1 024/1 024 exakt 262 skanningsrader**.
- **CPU-utfall:** 510/510 initialiseringsfall godkända, 255 frön × Normal/Expert. Alla 19 sekundärväntelägen i 19..37 timersteg observerades.
- **Ingen ändring av andra spelregler**, ingen merge, ingen ROM-promotion.
- **Google Drive, exakt arkiv med ROM, ursprunglig RAM-logg, testresultat och 15s-skärminspelning:** https://drive.google.com/file/d/1aFMGg4MmhbVuYA4ymkD-GK7a4jmZGfny/view
- **Bevisnivå:** Utvecklar-PASS för monsterstartens tidsfönster i en faktisk Stella-spelomgång. Inte oberoende VERIFICATION II, PAL, fysisk Atari eller helhets-PASS.

Flera tidigare CI-försök är bevarade som historiska FAIL/NEEDS_REVIEW på grund av bildbiblioteks-/testfixturfel samt att spelaren dog innan andra monstret hann dyka upp. Den slutligt godkända körningen använde samma identifierade ROM-bytes och visar båda monsterankomsterna.
