# THE CABIN – MAIN III → CODEX / ROM DEVELOPMENT

## Auktoriserat uppdrag D-P0-DOOR-POC1: ISOLERAD test-ROM för fyra visuella dörrlägen

**Fullständigt beslut 48, läs först:** https://drive.google.com/file/d/1iSttwU05XqfsVVPC-FUoe6eg8Jpbtq_o/view
**MAIN III beslut 47 (GRAPHICS intag och P0-prover):** https://drive.google.com/file/d/1ZZveM4ReEL-fM37NmHU44QsWKiaR89ga/view
**GRAPHICS granskning, original:** https://drive.google.com/file/d/1vvoX3647Vs535vAOG9JDvhoW1lEUL3p3/view
**GRAPHICS visuella originalkandidater:** https://drive.google.com/file/d/17Fikk2Lrw9nZpXi3sWgSFHjUdjJsLEMK/view
**MAIN III statiska P0+fyra dörrtillstånd:** https://drive.google.com/file/d/15MdC0RS0bquFvXOuWIuwi0sIu762WZtF/view
**Steg 3B oberoende verifieringsarkiv:** https://drive.google.com/file/d/1AWb7TMuG5_H2wgnKxr0pC_Exgg4Q0jGC/view
**Officiella beslut 10 och 11:** https://drive.google.com/file/d/1V6zCflzbjqRY8awQ5kcuxI3UfLKwZKi6/view och https://drive.google.com/file/d/18oxaI2fyrs9V78SJw3tsYGjdCxC7zDNL/view
**Steg 3B gate 36, fortsatt EJ OVERALL PASS:** https://drive.google.com/file/d/1cYTuQQcFM6Y8JSve0Us-iWGHzjpDn5CO/view

GitHub: https://github.com/Odourman/The-Cabin-Atari2600
Main-källpunkt vid överlämning: `85c6bad9bc3545c87a955f89a5cfeb85bda9d96c`.

Codex Cloud saknar hittills faktisk Google Drive-åtkomst. Det är därför uttryckligen tillåtet att läsa **GitHubs exakta, hashkontrollerade icke-normerande källkopior** för teknisk implementation, men inte att hitta på projektkanon: 
- `AGENTS.md`, `README.md`, `IMPORT_PROVENANCE.md` och `baselines/step3b` på GitHub.
- `docs/reference/DOOR_VISUAL_AUTHORITY_MIRROR.md`.
- `docs/reference/door_v02/README.md`.
- `docs/reference/door_v02/TheCabin_MAIN_III_Door_P0_StaticOverlayCandidates_2026-11-06.zip` (Git blob `cdb4347b481951adf14a3581d24d766577d66a3c`, SHA-256 `417b123a4117a6f2e587c0da538133f8033fe7f824fec2daf06f6022c060867b`).
Om det är oklart om spelets canon eller bildkontrakt tillåter något: STOPP och ange den direkta Drive-originaladressen i återrapporten. Spegeln under `docs/reference/` är uttryckligen **inte normerande**.

### Uppdrag

1. Läs hela beslut 48 och status 47 före kodning. Använd exakt fryst Steg 3B-källbaslinje som oförändrat startmaterial. Skapa en *separat* experimentgren och en isolerad kopia under `experiments/d-p0-door-poc1/`. Inga ändringar i `baselines/`, `AGENTS.md`, officiell 4 KB-ROM eller master-regler.
2. Försök bygg en enda 4 KB NTSC-experiment-ROM med flickans befintliga rörelse och sex gångposer oförändrade, men med fyra synliga dörrkombinationer (CC, OC, CO, OO). Växla dessa endast enligt en enkel, deterministisk dokumenterad testsekvens utan dörrtimers, monster eller ny spelmekanik.
3. Dörrpixlarna ska motsvara v0.2 `hinge`-målbilderna. Väster dörr öppnas inåt med gångjärn i söder; öster öppnas inåt med gångjärn i norr. Testa P0-överlapp vid bägge dörrbanden, särskilt 4 synliga överlappspixlar i västra testbilden och 3 i östra. Kandidatpaketets sammansatta öppna scener är **förutsägelser**, inte redan körd Stella-bevisning.
4. Kontrollera faktisk TIA/CPU/PF-timing, inklusive halvor och PF1, färger och GRP0 samt 262 linjer/19 912 cykler per normal NTSC-period. Kontrollera 4096 byte, RAM/stack och regressionsbeteende för P0/rörelse och GAME RESET. Om det inte ryms eller inte kan ritas korrekt: rapportera FAIL/BLOCKED och stoppa. Gör INGEN ny mapper, kernelfamilj, A/C-promotion eller kompromiss utan MAIN.
5. Lämna utvecklarprover med återbyggbar källkod, experiment-ROM med hash, list/sym, CPU/TIA-loggar, råbilder för alla fyra dörrkombinationer vid centrum och vid vardera vägg, pixeljämförelser mot de märkta referenserna samt kända problem. Det är **utvecklarbevis**, inte oberoende VERIFICATION II-PASS.

### Fil- och rapportkrav

Ladda upp originalrapport, ROM, bilder, råloggar och manifest till Google Drive, kontrollera igen och återge **direkta Google Drive-adresser** plus storlek och SHA-256 för allt som MAIN III och VERIFICATION II behöver.

**Om Google Drive saknas:** lämna INTE enbart `/workspace`-länkar. Spara den oförändrade **fullständiga originalrapporten och alla bytefiler i den separata GitHub-experimentgrenen**; inkludera även test-ROM i `experiments/d-p0-door-poc1/evidence/` (tvångsindexera vid behov), hashmanifest, kommandon och rådata. Skapa högst en **draft PR, INGEN MERGE**, och ge MAIN III exakta GitHub-repositoryadresser, branch, commit och SHA-256. MAIN III ska sedan själv hämta bytefilerna och arkivera dem på Drive före oberoende verifieringsuppdrag.

Ange också **direkta Google Drive-adresser till alla ytterligare underlag MAIN III behöver**, särskilt material som inte finns åtkomligt för Codex.

**STOPP → MAIN III. Ingen Steg 3C, ingen spelimplementation och ingen oberoende PASS/promotion.**
