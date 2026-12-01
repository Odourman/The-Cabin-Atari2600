# ACTIVE MAIN XII HANDOFF — 2026-12-01
**MAIN_XII_HANDOFF_READY / P8_PRESERVED / SIMPLIFIED_VINES_DESIGN_DIRECTION / NO_PRODUCT_APPROVAL.** Read [current handoff](https://github.com/Odourman/The-Cabin-Atari2600/blob/f9690f4edfcde74fa016ce70d5a7ec12db750cc7/docs/migration/mainxi-to-mainxii-20261201/MAIN_XII_HANDOFF.md) and [Drive migration folder](https://drive.google.com/drive/folders/1_OVqVe6ghLMunqL86CdsdXQHqWxrHIud) first. P8 source cdc8d2737f0d5a3ae2a5d1c5cfa69a38e9265a15, branch HEAD cc691156b3766bad299e75aab879738bee31dd02, ROM SHA256 a9e81acbc830a05ee2fdc388612793187cb4395d578d1cdec5c1adb674c223ec. P8 retained comparison ROM, no product approval. User clarified up to two monsters, one normally, two crisis and monster flicker acceptable then; retain independent doors. Restore original graphics. New simplified vine proposal: slow girl strongly and monsters moderately, whole vine removed after multiple hits, no tips/capture, keep P2 growth. Values and changed canon not yet locked. Documented direction, not new implementation authorization. Do not automatically resume old mechanics or recreate branches; MAIN XII resolves scope. Standard-F6 exactly 16384 bytes, no mapper changes, merge or promotion. Earlier orders below historical context. [Drive complete handoff](https://drive.google.com/file/d/1MRs7odifO-wqqTLlh6nkfkPykralWRUK/view); original images inside ZIP, three original videos separately in Drive folder.

# ACTIVE MAIN XI — F4 FINAL POLISH (2026-11-30)
**F4_PLAYABLE_CANDIDATE_ACCEPTED / TARGETED_FINAL_POLISH_AUTHORIZED / NOT_PRODUCT_APPROVED.** [Current binding order](https://github.com/Odourman/The-Cabin-Atari2600/blob/9dfd41095c8d8ccc32c79a43bc6cc878d81229e0/docs/MAIN_XI_DECISION_F4_FINAL_POLISH_20261130.md). F4 source 3a89971d40510755b483ac40826c7324a6a13d0b, ROM SHA-256 e2b23f91ff48639f65924e4e404b0123930dbc31d806578c24e89b9ea5d2a78a. PR20 draft. F5 separate visual alternative. Preserve checkpoints. Continue targeted completion, no mapper change, no merge/promotion or independent verification claim. Older orders below historical.

# THE CABIN – CURRENT MAIN STATUS (2026-11-30)
**P2_FEASIBILITY_PASS_BOUNDED_ACCEPTED / P2_FULL_GAME_INTEGRATION_AUTHORIZED / NO PRODUCT ROM**

Active order: [P2 integration decision](https://github.com/Odourman/The-Cabin-Atari2600/blob/4e104c5bfbf45ddcbf6481d57999ed1e4f4f13e4/docs/MAIN_XI_DECISION_P2_FULL_GAME_INTEGRATION_20261130.md). P2 source 738e9567f85285a535f82a4e4f64e61f0e3cf7ad, ROM SHA-256 cae0a94547fea67580b9edebbeec8e45dff44dfe8ccbde20fafb14055c99521f. Audit-only HEAD 00933766098a2d9a2bdcdb88558dd1aad474a774. G4 preserved. Prototype completed; full game integration now authorized on separate branch. Standard F6, precomputed paths, unchanged remaining canon. P2 geometry accepted as technical starting point; final collision and timing require proof. No merge/promotion. Previous orders below historical.

# THE CABIN – CURRENT MAIN STATUS (2026-11-30)

**PRECOMPUTED_VINE_PATHS_AUTHORIZED / G4_PRESERVED / BOUNDED_PROTOTYPE_ONLY / NO PRODUCT ROM**

## Active decision (supersedes previous continuation orders)
User selected alternative C and accepted MAIN's recommended precomputed vine paths with prefix-compatible alternatives after cutting. [Official design decision and bounded development order](https://github.com/Odourman/The-Cabin-Atari2600/blob/9a9dd264393f9d087cd8f8f034a1ea4c34d38647/docs/MAIN_XI_DECISION_PRECOMPUTED_VINE_PATHS_20261130.md); [Issue #19](https://github.com/Odourman/The-Cabin-Atari2600/issues/19). Earlier free-geometry full-game work remains stopped; [Issue #18](https://github.com/Odourman/The-Cabin-Atari2600/issues/18). G4 is frozen at bb943d8f07b049b8313a1c7b8d487f496d028d39, ROM SHA-256 d7ba7d4c22ff44472bd0e0e9af7414477fda506688989f2c5dc6e1b0feea3c19. Standard F6 NTSC first. Only the new bounded prototype is reactivated; no old G4 optimization loop, mapper change, full-game integration authorization, merge or promotion. All other canon unchanged. CI-first build/test remains available.

## Historical status (superseded as active scope)
# THE CABIN – CURRENT MAIN STATUS (2026-11-30)

**FULL_GAME_DEVELOPMENT_AUTHORIZED / NEW_ROM_DEVELOPMENT_MIGRATION_ACCEPTED / INFRASTRUCTURE_SMOKE_PASS_BOUNDED / R3B_ISOLATED_CPU_CHECKPOINT_ACCEPTED_BOUNDED / NO NEW PRODUCT ROM.**

## MAIN XI — R1–R3 intake (2026-11-30)

**R3B_ISOLATED_CPU_CHECKPOINT_ACCEPTED_BOUNDED / FULL_GAME_INTEGRATION_CONTINUES / NO PRODUCT ROM.** Development branch [feature/full-game-development-20261130](https://github.com/Odourman/The-Cabin-Atari2600/tree/feature/full-game-development-20261130), checkpoint `2122e721db896b5cf78d89f912fe420c48104739`; actual R3 CI source `e0f2766bf48934950049731a736d716d5c0409fa`, [run 46377606276](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46377606276) both native jobs SUCCESS. MAIN read the R3 assembler and test harness, retrieved [Drive ZIP](https://drive.google.com/file/d/1K6X05x_nmUDJCqjoy9X0keDa-0fhUNbX/view), independently checked actual 68,770 bytes, SHA-256 `400681c6e4556632965d3692e4ec885ad76a30a15b5e5a6b9df805fa17478b31`, outer + four inner CRC, 5/5 manifest entries and 4/4 actual cut.bin hashes versus results.json; R3A/B inner ZIP hashes match GitHub artifact metadata. MAIN did not rerun CPU/emulator tests. Compare from d6bfb7c40a8bd0d11a538ad31a6934a3c770da38 shows 13 added/changed development paths only, no inherited gameplay file changes.

Developer-observed: four variants each 20,071 isolated cases; R3A/B 11,518 persistent append and 719 live cuts each, 6-byte observed stack, worst observed 3,449/2,892 cycles, 2,016/3,680 bytes. R3B preferred for integration, R3A retained as compact alternative. Corpus max 69 occupied cells of 184 potential locations, geometry provisional, not global worst-case proof. G1 clearance legality is host-side; assembly Grow does not implement full clearance, and no real TIA or actor-cache/axe integration has been proven. R3B 628 cycles nominal remaining against historical isolated 3,520 reference, not full frame; 48 persistent map/tip bytes, 11 scratch addresses, 6 observed stack bytes (not complete call-chain maximum); historical substitution 136 before extra scratch, at least 8 bytes plus any non-overlaid scratch/caller costs must be solved. R3B 288 bytes left in hypothetical bank with 128 reserved; R3A saves 1,664 ROM bytes. No fixed gameplay length cap or silent canon change. 

Continue existing full-game mandate immediately: actual RAM lifetime map, implement G1 and collision/cache consumers, integrate full-floor kernel, test genuine simultaneous gameplay and worst-case raster/timing. Use CI-first infrastructure; do not wait for a new MAIN gate. No new independent verification, promotion, merge or playable ROM claimed. [Operative full mandate](https://github.com/Odourman/The-Cabin-Atari2600/blob/4889dea3b1f2ecd8c0790b789f504377477220ec/docs/FULL_GAME_DEVELOPMENT_20261130.md) supersedes original-chat access requirement; original text not reproduced verbatim.

User authorized full implementation on 30 November, then stopped the blocked ROM DEVELOPMENT session, then authorized MAIN infrastructure modernization. Prior ALFA-only/T2 sequential implementation gates are historical restrictions, superseded within the new full-game scope. Canon and frozen evidence remain unchanged. See [current handoff](FULL_GAME_DEVELOPMENT_20261130.md).

- GitHub repository public, connector read/write metadata available. No new gameplay code was produced by the stopped session: local execution reported pending/offline and even pwd failed. Root cause unknown; changing visibility did not repair it.
- Historical 5-minute Stella CI run [43493624938](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/43493624938) completed successfully; not evidence that the full game passes. Original main has only frozen 3A/3B workflow. Later experimental workflows are branch-specific.
- Reference F6 diagnostic commit [c2b9ef90](https://github.com/Odourman/The-Cabin-Atari2600/commit/c2b9ef9023999687a647ca9e68a3ee3c2807c194), reported ROM SHA-256 6811ced1b4f1ff140f61e6cb801117f00b3ba2a0bedb32e273330fe1d0322cc3. Scope limited to vine diagnostics: split grid, long cuts timing failures, not full-game pass. Reference for CI only, NOT prescribed full-game base.
- T2X [99b4f8a6](https://github.com/Odourman/The-Cabin-Atari2600/commit/99b4f8a6749303f0ddfb9d5c7e96691277a4e07d) synthetic host analysis is inconclusive for actual F6 timing. ALFA-1 independent FAIL on raster, not a product baseline.
- Infrastructure smoke PASS (run [46375730488](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46375730488), workflow commit `a9c6be3b4a6fa8e3f5e5442478bbd12964cd394e`): 2/2 fresh native DASM builds, 16,384 bytes each, both exact historical ROM SHA, 4x4096-byte banks, Gopher2600 v0.55.0 actual deterministic 600-frame video regression 1 success/0 fail. MAIN downloaded artifact 15355534854; ZIP CRC PASS, 26/26 manifest hashes, actual a.bin/b.bin byte identity and ROM SHA independently rechecked. Drive backup retrieved and rehashed: [evidence ZIP](https://drive.google.com/file/d/1rQ21ZmIaHN_fb3t6sopkoIsPDOS0ckC-/view), 60,692 bytes, SHA-256 `24642023e90569f686bd231a7a4b36a68aa2759ae72424842bb58d24ec012503`. Not full gameplay, raster or independent product verification.
- New ROM DEVELOPMENT migration accepted by MAIN: developer reports local command execution restored; direct git clone DNS fails, DASM/Stella missing locally, GitHub/Drive connector reads available. Reported 184,284 suffix cuts and 113,627 growth steps are host-only; not Atari feasibility evidence. At migration intake no new remote source/ROM had been delivered; superseded by R1–R3 checkpoint above. Next: actual source commit and CI-built candidate checkpoint, then continuous full game development. [Operative restatement of complete mandate](https://github.com/Odourman/The-Cabin-Atari2600/blob/4889dea3b1f2ecd8c0790b789f504377477220ec/docs/FULL_GAME_DEVELOPMENT_20261130.md) removes original chat access blocker. No repeated migration required. MAIN product approval and independent verification remain separate. [Draft PR16](https://github.com/Odourman/The-Cabin-Atari2600/pull/16) is not merged; explicitly use modernized branch instructions.
- No merge or official ROM change in infrastructure scope. CI result must be read from actual jobs and artifacts.

---

## Historical snapshot (2026-11-07; superseded for active scope)
# THE CABIN – MAIN IV | OPERATIV PROJEKTSTATUS

**Avstämningsdatum:** 2026-11-07. **Typ:** läsbaserad MAIN IV-status och navigationsindex, **inte** nytt speldesignbeslut, implementationsmandat, independent Verification-PASS eller promotion. Baserad på verkliga GitHub-/Drive-läsningar den 7 november samt redan levererade oberoende rapporter. Kontrollera alltid senare originalbeslut och HEAD innan arbete.

## Samlad lägesbild

**Framdriftens första prioritet:** en faktiskt spelbar **ALFA-1-stridsprototyp**, inte ännu en allmän kernel-förstudie. Den är **redan auktoriserad** i [MAIN IV beslut 51](https://drive.google.com/file/d/145oBr-nuj-72FGzp15uzak-9yVAzbfmk/view). ROM DEVELOPMENT får iterera inom detta enda sammanhängande uppdrag utan nya mikrobeslut. Nästa verkliga leverans är en ROM som visar flicka, ett jagande monster, synliga fyrvägshugg, träff/miss, kontakt-död och F2-reset.

**Sekundärt, separat spår:** [beslut 52](https://drive.google.com/file/d/15mMKYRXyCw2X_7URxxfTtecTnZF4GNqH/view) auktoriserar enbart den avgränsade PoC1-resetkorrigeringen. Den får inte hållas som blockerare för ALFA-1.

**Inte auktoriserat genom denna status:** Steg 3C, merge/promotion av ALFA eller PoC1, ändrade spelregler, F8SC/extra RAM, PAL-implementation, ljud, två monster, rankor eller fullspelarkitektur.

## Identifierade GitHub-tillstånd vid läsning

- Repo: [Odourman/The-Cabin-Atari2600](https://github.com/Odourman/The-Cabin-Atari2600), privat.
- **Fryst import- och utvecklingsankare:** commit [`85c6bad9bc3545c87a955f89a5cfeb85bda9d96c`](https://github.com/Odourman/The-Cabin-Atari2600/commit/85c6bad9bc3545c87a955f89a5cfeb85bda9d96c). Nyare rena dokumentationscommits kan förekomma; **bygg ALFA-1 mot detta exakta ankare**, inte mot ett okontrollerat rörligt `main`.
- Vid statustillfället var `main` samma ankare. **Ingen publicerad ALFA-1-kodgren syntes** i den hämtade 10-grenslistan. Det säger ingenting säkert om lokalt/oöverfört utvecklingsarbete.
- `experiment/d-p0-door-poc1` vid `df60841e92371d31f957f7e7c03924187c339917`; [draft PR #9](https://github.com/Odourman/The-Cabin-Atari2600/pull/9) öppen, **inte** mergad. Ingen ny fixerad ROM publicerad vid avstämningen.
- [Issue #10](https://github.com/Odourman/The-Cabin-Atari2600/issues/10) är ALFA-1-uppdragets ärenderegister, men Codex rapporterade `Forbidden` för Issue-API. **Använd Git-filer, inte Issue-åtkomst, för uppdraget.**
- **Primärt ALFA-1-uppdrag för Git-only Codex:** `docs/source-copies/mainiv-alpha1-20261107/HANDOFF_MAIN_IV_TILL_CODEX_ALFA1_FULLSTANDIGT_UPPDRAG_2026-11-07.md` på grenen [`docs/mainiv-alpha1-canon-source-copies-20261107`](https://github.com/Odourman/The-Cabin-Atari2600/tree/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107).
- **Normativ text på samma gren:** `51_MAIN_IV_BESLUT_ALFA1_SPELBAR_STRIDSPROTOTYP_2026-11-07.md`, byteidentisk med Drive-originalet 7 115 byte, SHA-256 `b054b8d958be5c8626d499f34eefaacdce3f2d55f9137789a74dcd5c072479fb`. Kopian ersätter inte Drive som MAIN-beslutets original.

## ROM och bevis – separerade scope

| Leverans | Byteidentitet / provutfall | Ej styrkt eller fortfarande öppet |
|---|---|---|
| Steg 1 och Steg 2 | Oberoende godkända **inom statiska NTSC-grafikdelmål** | Dynamisk spelmotor eller full kernel |
| Fryst 3A, 4 KB | SHA-256 `2608be3528988069e416722df2aa64cd645aac2aa5091d16a8110ef027515443`, oberoende begränsat PASS | Slutligt spel |
| Fryst 3B, 4 KB | SHA-256 `e8acbbac448d9bd75409d9637989bb7fd86067c8cf73b02c5ded37a7db462502`, byggidentitet och flera delprov | **Inget övergripande PASS**. R3 debugger-reset/4-pixel INCONCLUSIVE/BLOCKED; O01 startup-jitter öppet |
| D-P0-DOOR-POC1, 4 KB | SHA-256 `3e1175ac5f6a56fd4aebea539095e7b71cd937347917b4482165c14c36ea9a54`. 12/12 position/dörrkombinationer, 1 242 periodkopplade pixelbilder utan diff, 64 perioder per läge, NTSC inom provomfång | **OBEROENDE FAIL totalt**: normal F2 centrerar P0 men återställer inte CC, `DoorState` och `DoorTick`. Beslut 52 medger riktad fix, ingen fix-PASS |
| ALFA-1 | **AUKTORISERAD enligt beslut 51**, ännu ingen granskad offentlig featuregren/ROM vid statustillfället | Inget `BUILD`, `PLAYABLE` eller oberoende PASS får påstås |

PoC1-verifiering: [fullständig originalrapport](https://drive.google.com/file/d/1TvM_1QHD3e7oW_4Wthy3RptXGVMa6f_T/view) och [råbevis](https://drive.google.com/file/d/1UW4KWPJ4DuuZipPjQ7YNxyqvr_pBQH8s/view). Den tidigare miljöbevisfilens felaktiga **självhash** är en separat känd arkivavvikelse och upphäver inte övriga 19 verifierade poster.

## Research slutförd, inte ny auktoritet

Forskningsleverans 2026-11-07: [14 filer på Drive](https://drive.google.com/drive/folders/1Updy9So7vCYsuDl9cFybJFSR_2HwqiYa), [huvudrapport](https://drive.google.com/file/d/1rdvIdyILYyIEXTmFAcbceE3j-BAZ7gvG/view), [MAIN-beslutsöversikt](https://drive.google.com/file/d/1Ii_DyiA5A1FTAGFS0GW0iGOBeU07-b1m/view) och [49 problem-ID](https://drive.google.com/file/d/1Rqo0Bo_ORc7pREAoKIBK0VDY9I7nbhtv/view). De 13 enskilda leveransfilerna har jämförts byte för byte mot 13 medlemmar i ZIP: integritets-PASS, men **inga nya ROM-byggen, Stella-/PAL-/hårdvarutester** har utförts av research.

Research rekommenderar **minimal utökning av Steg 3B** med P1-monster och M0-yxa, software-hitboxes skilda från visuell TIA-rendering, normal SWCHB/F2-reset och korta riktade utvecklartester. Varken tvåmonster-/rankkernel, hybridkernel, F8SC eller CANON C01–C16 har beslutats. Se separat [forskningsrekommendation](https://drive.google.com/file/d/1ytklvnxZuXXb-wrUpaPX0DEkoKp7C22S/view).

## Nästa praktiska handling, utan nytt beslut

**ROM DEVELOPMENT/Codex:** hämta Git-only B51 + den primära fullständiga ALFA-handoff-filen, kontrollera ankare/source hashes, skapa separerad `feature/alpha1-combat-sandbox-20261107` från exakta `85c6bad...`, bygg och kör en verklig spelbar ROM, gör egna DASM/Stella-utvecklartester L0–L2, leverera commit + ROM + SHA + källor/list/sym + verkligt spelprov för **träff, död, F2**. `BUILD/PLAYABLE`, `PARTIAL` eller `BLOCKED` med konkret bevis; inget självutdelat oberoende PASS. Ingen extra MAIN-order behövs inom beslut 51.

**MAIN IV:** ta emot **en samlad utvecklarleverans**; om spelbar, därefter separat scoped oberoende VERIFICATION; undvik ny kontroll-/research-loop innan konkret blockerare. PoC1 enligt B52 får gå separat när utvecklarresurs finns.

## Auktoritetsordning och historik

1. Senare **uttryckligt** MAIN-/användarbeslut inom sitt scope; beslut 51/52 är gällande separata mandat.
2. För canon: [Master Spec v1.1](https://drive.google.com/file/d/1ZIA4H784vfvYRlkN-x5nFxulKv--ANry/view), [frågeaudit 1–50](https://drive.google.com/file/d/16_plohQ03Vaouj-5VTSN1YQH_--d4scb/view), [öppna frågor](https://drive.google.com/file/d/1eHxXG40P94E433Aijd4ly1KIWKh4gq_N/view) där senare beslut inte ersatt dem.
3. Fryst hash/commit anger **kodidentitet**, självständig VERIFICATION anger endast **testat utfall**.
4. GRAPHICS, Research och kodförstudier är rådgivande. Äldre `04_AKTUELL_STATUS_BESLUT_OCH_GATES.md` (2026-11-04), historiska `README.md`/`AGENTS.md` och `IMPORT_PROVENANCE.md` utgör inte veto mot senare beslut; originalhistoriken ska inte skrivas om.
5. Denna statusfil återger situationen, den **ändrar inte canon, tidigare PASS/FAIL, eller godkända implementation gates**.
