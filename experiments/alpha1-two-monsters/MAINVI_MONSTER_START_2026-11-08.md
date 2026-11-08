# The Cabin – MAIN VI | Tidigare monsterstart, isolerad NTSC F6

**Beslutat 2026-11-08:** Första monster efter cirka **1 sekund** och det andra efter **5–10 sekunder från spelstart**. Vilken dörr som öppnas först väljs utifrån befintligt slumptillstånd. Vid F2-reset tillämpas samma initialisering igen. Tidigare normal-/expertväntetider för **återkomster efter att monster besegrats** är oförändrade.

**Exakt ändring:** `experiments/alpha1-two-monsters/src/combat.inc` efter `InitDoors` i `InitCombat`. Första dörrens timer sätts till 4 × 16 NTSC-frames = **64 frames / 1,067 s**. Den andra får 19..37 × 16 frames = **304..592 frames / 5,067..9,867 s**. Detta gäller både Normal B och Expert A. Värdet är en intern ROM-tidsgräns; emulatorns 60 Hz är grunden. Inga nya RNG-dragningar görs, så de efterföljande rand-tillstånden påverkas inte av själva ändringen.

**Bevisgräns:** Det separata CPU-testet inspekterar timerinitieringen över många seeds. En **nytt ROM-hash-ankrad körning i riktig Stella 6.7.1** med läst HP0/HP1 efter varje frame och NTSC-scanline-kontroll visar vad som händer i bildrutorna utan RAM-injektion. Kallstart och reset kan skilja sig i slumptal, men har samma tidsintervall.

**Inte ändrat:** Två monster, andra dörrregler, monsterfart/tålighet, flicka, yxa, vinrankor, ljud, grafik, F6-mapper, kanoniska bakgrundsfiler, `main`, `experimental-the-cabin` och tidigare fryst F6-ROM. Ingen merge/promotion. Inget oberoende VERIFICATION II-PASS eller fysisk hårdvarukontroll.

**Bas:** branch `experiment/mainv-captured-vblank-budget-20261108`, commit `cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede`, ombyggd ROM SHA `cd96d4f3bc8f229ac7fadfaaee96f08431d6f7ca00fbc122c30f80f36d43cc4d`.

**Branch:** `experiment/mainvi-monster-start-1s-5to10s-20261108`. Ingen sammanblandning med `VINE-GEOMETRY-PoC1`: den nya gemensamma 16×12-kartan är ett separat, ännu inte integrerat experiment.

**Grind:** `ci/mainvi_monster_start_cpu.py` och `ci/mainvi_monster_start_analyze.py` samt video/logg från GitHub Actions. CI-PASS är utvecklarverifiering, inte oberoende slutligt godkännande.
