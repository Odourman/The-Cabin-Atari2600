# The Cabin — isolerad rankkapningsdiagnostik

Börja med [PLAYTEST.md](PLAYTEST.md). Fullständig bedömning finns i [REPORT.md](REPORT.md), fysisk minnesplan i [RAM_PLAN.md](RAM_PLAN.md) och bygg-/provkommandon i [REPRODUCE.md](REPRODUCE.md).

- ROM: `build/TheCabin_VineCut_Diagnostic_NTSC_F6.bin` (16 KB standard-F6, NTSC).
- Oförändrad jämförelse: `build/TheCabin_Historical_Reference_NTSC_F6.bin`.
- Aktiva källor: `src/main.asm`, `src/edge.asm`, `src/mid.asm`, `src/diagnostic.inc`, `src/vines.inc`, `src/diag_ram.inc`, genererade includes och tillgångar i `assets/`.
- `src/combat.inc` och genererad `src/ram.inc` är bevarat historiskt underlag, **inte inkluderade** i detta diagnostiska bygge.
- Rå bevisning, faktiska kommandon, lst/sym och referensprov ingår. `reference/INPUT_SHA256SUMS.txt` är det inkommande paketets register; det är inte detta leveranspakets filförteckning.

Det här är en körbar diagnostisk delleverans. Inga nya officiella spelregler, ingen promotion och inget fullspels-/Verification-PASS.
