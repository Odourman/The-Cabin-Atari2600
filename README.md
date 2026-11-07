# The Cabin – Atari 2600

> **COMPLETE GAME DESIGN FOR CONTRIBUTORS:** [Read the entire intended game: controls, cabin, doors, timers, monsters, vines, axe, difficulty, MM:SS, death, sounds, graphics, and open details](GAME_DESIGN.md) (**English**). Also see [all original Swedish canon documents and later binding visual decisions](docs/canon/README.md). **This is the final-game design, not a claim that ALFA-1 implements everything.**

**Projektets aktuella ingång, 2026-11-07.** Detta README är ett **navigations- och statusdokument**, inte spelcanon, ett nytt implementationstillstånd eller ett oberoende verifieringsbeslut. MAIN IV samordnar besluten; ROM DEVELOPMENT/Codex implementerar bara inom uttryckligt scope; VERIFICATION II är oberoende.

## Vad händer nu?

**Högsta prioritet: gör en spelbar ALFA-1.** [MAIN IV beslut 51](https://drive.google.com/file/d/145oBr-nuj-72FGzp15uzak-9yVAzbfmk/view) har **redan auktoriserat ett sammanhängande, isolerat utvecklingsuppdrag** från den frysta Steg 3B-koden: flickan med sina sex gångposer och befintlig rörelse, **ett jagande P1-monster**, synlig riktad **M0/P0-yxattack**, träff/miss, död vid kroppskontakt och **normal GAME RESET/F2**. Ett fungerande byggskript utan provspelbar strid är **PARTIAL**, inte PLAYABLE. Utvecklaren får iterera och göra egna tester inom B51 utan fler mikrobeslut.

**Separat lägre prioritet:** [beslut 52](https://drive.google.com/file/d/15mMKYRXyCw2X_7URxxfTtecTnZF4GNqH/view) medger bara en riktad fix av PoC1:s GAME RESET/F2-fel. PoC1 får **inte** blockera ALFA-1; använd separat branch och inga baslinjeändringar.

**Aktuell lägesbild:** [Operativ status](docs/CURRENT_STATUS.md) (byteidentisk [Drive-kopia](https://drive.google.com/file/d/11WTQAFh28xa88yeBN2rsdyo0mYR_e4Eh/view)), [tekniska lärdomar och nästa steg](docs/TECHNICAL_LESSONS_2026-11-07.md) ([Drive](https://drive.google.com/file/d/11mQViLABZcJQE4t_XGRgnnHxyuX4SRiz/view)), [käll- och överlämningsindex](docs/SOURCE_INDEX.md).

### Codex / Git-only ALFA-1-överlämning

GitHub Issue #10 kan ge `Forbidden` i utvecklarens miljö. **Använd INTE Issue #10 som enda uppdragskälla.** Hela uppdraget och hela beslut 51 finns som vanliga Git-filer på grenen `docs/mainiv-alpha1-canon-source-copies-20261107`:

- **Primär fullständig handoff:** [HANDOFF_MAIN_IV_TILL_CODEX_ALFA1_FULLSTANDIGT_UPPDRAG_2026-11-07.md](https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/HANDOFF_MAIN_IV_TILL_CODEX_ALFA1_FULLSTANDIGT_UPPDRAG_2026-11-07.md)
- **Fullständigt byteidentiskt beslut 51:** [51_MAIN_IV_BESLUT_ALFA1_SPELBAR_STRIDSPROTOTYP_2026-11-07.md](https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/51_MAIN_IV_BESLUT_ALFA1_SPELBAR_STRIDSPROTOTYP_2026-11-07.md); 7 115 byte, SHA-256 `b054b8d958be5c8626d499f34eefaacdce3f2d55f9137789a74dcd5c072479fb`.
- De fyra ursprungliga source-filerna `00–03` ligger i samma katalog. **Handoff är operativ vägledning; Drive-originalet är normativt.**

```sh
git fetch origin docs/mainiv-alpha1-canon-source-copies-20261107
git show origin/docs/mainiv-alpha1-canon-source-copies-20261107:docs/source-copies/mainiv-alpha1-20261107/HANDOFF_MAIN_IV_TILL_CODEX_ALFA1_FULLSTANDIGT_UPPDRAG_2026-11-07.md
git show origin/docs/mainiv-alpha1-canon-source-copies-20261107:docs/source-copies/mainiv-alpha1-20261107/51_MAIN_IV_BESLUT_ALFA1_SPELBAR_STRIDSPROTOTYP_2026-11-07.md
# Skapa sedan ALFA-featuregren från det EXAKTA, frysta kodankaret:
git switch -c feature/alpha1-combat-sandbox-20261107 85c6bad9bc3545c87a955f89a5cfeb85bda9d96c
```

**OBS:** Dokumentationsuppdateringar får flytta `main`-HEAD, men **det oföränderliga kodankaret för B51 är alltid `85c6bad9bc3545c87a955f89a5cfeb85bda9d96c`**, inte flytande `main`. Ingen ny spelfunktion får införas i `baselines/` eller via dokumentationscommit.

## Frysta referenser – ändras inte

| Del | Katalog och kodankare | Referens-ROM SHA-256 | Godkännandestatus |
|---|---|---|---|
| Steg 3A | [`baselines/step3a/`](baselines/step3a/) från `85c6bad9bc3545c87a955f89a5cfeb85bda9d96c` | `2608be3528988069e416722df2aa64cd645aac2aa5091d16a8110ef027515443` | Oberoende begränsat PASS, 4 KB NTSC |
| Steg 3B | [`baselines/step3b/`](baselines/step3b/) från `85c6bad9bc3545c87a955f89a5cfeb85bda9d96c` | `e8acbbac448d9bd75409d9637989bb7fd86067c8cf73b02c5ded37a7db462502` | **Inte övergripande PASS**, R3/O01 öppna |
| Dörr-PoC1 | [`experiment/d-p0-door-poc1`](https://github.com/Odourman/The-Cabin-Atari2600/tree/experiment/d-p0-door-poc1) | `3e1175ac5f6a56fd4aebea539095e7b71cd937347917b4482165c14c36ea9a54` | Oberoende **FAIL totalt** vid normal F2; flera bild-/timingdelprov PASS |

PoC1 är fortfarande en [draft PR #9](https://github.com/Odourman/The-Cabin-Atari2600/pull/9), inte mergad. [Oberoende PoC1-verifiering](https://drive.google.com/file/d/1TvM_1QHD3e7oW_4Wthy3RptXGVMa6f_T/view) visar bl.a. 1 242 matchande periodkopplade pixelbilder, men F2 lämnar dörrläget i CO och `DoorTick` löper vidare. Denna skillnad mellan **delprov PASS** och **helhet FAIL** ska bevaras.

### Byggidentitet för frysta baslinjer

Både Steg 3A och 3B är byteidentiskt ombyggda i tidigare [GitHub Actions CI](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42273861988), med [Drive-bevis](https://drive.google.com/file/d/105Ljxyy3qHB5kD5-F-NpQ9AxwI-sIySm/view). DASM 2.20.14.1, Python 3 och Pillow 12.3.0. För att själv reproducera:

```sh
(cd baselines/step3a && sh build.sh && cmp build/TheCabin_Steg3A_NTSC.bin reference/TheCabin_Steg3A_NTSC.bin)
(cd baselines/step3b && sh build.sh && cmp build/TheCabin_Steg3B_NTSC.bin reference/TheCabin_Steg3B_NTSC.bin)
```

Detta styrker **byggidentitet**, inte slutlig gameplay-verifiering. Äldre importuppgifter är bevarade i [IMPORT_PROVENANCE.md](IMPORT_PROVENANCE.md) och [source_sha256_manifest.json](source_sha256_manifest.json); originalhistoriken ska inte skrivas om.

## Research och kunskapsgränser

[Researchleveransen på Drive](https://drive.google.com/drive/folders/1Updy9So7vCYsuDl9cFybJFSR_2HwqiYa) innehåller 22 lösningskort, 49 problem-ID, 16 öppna designfrågor, testkandidater och licensregister. **Det är rådgivning, inte en ny order.** Prioriterad teknik för ALFA: behåll 3B-kerneln i möjligaste mån, rita P1-monster och M0-yxa, separera spelhitbox från TIA-grafik, bevara P0-inställningar när `NUSIZ0` används för M0, och återställ hela spel-/renderstate vid normal F2. Fullspelshybridkernel, två monster, två rankor, F8SC, PAL och fysisk konsolverifiering **är inte godkända av denna forskning**.

**För mer:** läs [AGENTS.md](AGENTS.md), [SOURCE_INDEX](docs/SOURCE_INDEX.md), [MAIN IV operativ status](https://drive.google.com/file/d/11WTQAFh28xa88yeBN2rsdyo0mYR_e4Eh/view) samt [frysta källors ursprung](IMPORT_PROVENANCE.md). Vid källkonflikt gäller dokumenterad auktoritetsordning, inte automatiskt nyaste sammanfattningen.
