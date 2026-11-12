# THE CABIN — KÄLLREGISTER, GOOGLE DRIVE OCH KUNSKAPSHANTERING

**Status:** Navigationskarta för en daterad kopia, inte självständig projektauktoritet.
**Drive-huvudmapp:** https://drive.google.com/drive/folders/1DQnlYNoR0VhLwJon9hPiSuycj85FYK0z

## Var grundmaterialet finns på Google Drive

| Undermapp | Innehåll | Länk |
|---|---|---|
| `00_START_HÄR` | Gemensam introduktion, äldre sammanställning och SHA-256-filregister. | https://drive.google.com/drive/folders/1eaynAEGUKBFiTstfbl0czlug6U1kxUp9 |
| `01_RESEARCH_OCH_LÄRDOMAR` | AtariAge-/manualanalys, Rabbit Hole, djupgranskning av fem historiska spel och 30 moderna projekt, kodindex och rapporter. | https://drive.google.com/drive/folders/1tluuZUfNK-9wnT7RgRTIRtVNbvXam2NN |
| `02_KÄLLOR_OCH_MANUALER` | Stella, Programming for Newbies, länkbibliotek och originalarkiv med spelkällkod. | https://drive.google.com/drive/folders/1kWPE5XxEx20AELct2khuMRlutz9dCS0x |
| `03_SPELPROJEKT_OCH_CANON` | Gammal huvudspec v1.1, frågegranskning och grafik-/videoreferenser i ZIP. | https://drive.google.com/drive/folders/1AGOStmI3MtCOp9IKn6ZP7NY3hdpxSc31 |
| `04_ROM_VERIFIERING_OCH_FÖRSTUDIER` | Officiella Steg 1-/2-leveranser, oberoende verifieringsarkiv och grafikkernel-förstudier. | https://drive.google.com/drive/folders/1JE38V5tg0IF5tdcc2KeKnZYhHDW1dPkG |
| `05_PROJECT_SOURCES_FÖR_ALLA_CHATTER` | De åtta kuraterade Markdown-källorna, alternativ all-in-one, instruktioner, manifest och ZIP-paket. | https://drive.google.com/drive/folders/1iawY4f8Ci3M3URC8cqC3ohvFHcKyQDs4 |

Den särskilda `05_PROJECT_SOURCES_FÖR_ALLA_CHATTER`-mappen är nu skapad och innehållet har laddats upp och verifierats mot Drive-listningen.

## Källpaket som dokumenterar spelets beslut

- `The_Cabin_ROM_Audited_2026-11-04_v1.1.zip`: `01_CANON/MASTER_SPEC_v1.1.md`, `02_AUDIT/FRAGA_FOR_FRAGA_01_50.md`, `02_AUDIT/OPPNA_FRAGOR_OCH_TESTGRANSER.md`, originalgrafik och åtta unika MP4-videor.
- **I detta Project Sources-paket** är dessa tre textfiler kopierade **byteidentiskt** (filnamn med suffix `_ORIGINAL`).
- Huvudspecens historiska status om “ingen ROM” har **inte redigerats**. Den är ersatt som *statusbeskrivning* av `04_AKTUELL_STATUS_BESLUT_OCH_GATES.md`, inte som regelkälla.

## Senaste särskilda researchunderlagen (rådgivande)

- `Atari2600_Spelkallkod_Samling_2026-11-04.zip`: 30 GitHub-projekt, 228 registrerade textfiler varav 151 kodklassade; **lokal filintegritet kontrollerad**, inte builds.
- `TheCabin_30Projekt_Kallkod_Analys_2026-11-04.zip`: källkodsanalys, 30-projektsindex och integritetsmanifest.
- `TheCabin_Atari2600_RabbitHole_Research_2026-11-04.zip`: 16 ämnen, 173 unika URL-strängar enligt analysens räknemetod; ett urval djupgranskat, inte alla.
- `TheCabin_Kallkodsresearch_Overlamning_2026-11-04.zip`: fem historiska spel, källkodsfiler, licens- och teknikgranskning.
- `TheCabin_DeepResearch_Researchpaket_2026-11-04.zip`: teknisk faktagranskning; den ursprungliga forskningen hade begränsningar, dokumentet redovisar dem.

## Bevisens styrka: en viktig ordlista

- `BESLUTAT`: användaren valde en spelregel/visuell riktning via MAIN; kan ha öppna numeriska detaljer.
- `MÅLBILD`: visuellt krav som måste testas mot TIA.
- `PRELIMINÄRT`: testvärde eller exempel, inte slutlig inställning.
- `TEKNISKT FAKTUM`: hårdvarufaktum styrkt av manual, men ännu inte nödvändigtvis implementerat i The Cabin.
- `KODREFERENS`: fungerar/beskrivs i externt projekt, men vår kod är ännu inte testad.
- `HYPOTES / RESEARCH`: logiskt/tekniskt förslag, behöver mätning.
- `BYGGT`: koden gav en ROM-fil med dokumenterat byggkommando.
- `EMULATORTESTAT`: den identifierade ROM:en kördes i Stella/namngiven emulator.
- `OBEROENDE VERIFIERAD`: en separat testinstans reproducerade relevant resultat inom visst scope.
- `HÅRDVARUTESTAD`: faktisk Atari 2600-hårdvara användes; skall ha konsol/region/mapper angiven.

## Användning av gemensamma Project Sources

De här filerna blir ett praktiskt gemensamt referensmaterial **för chattar som faktiskt ligger i samma ChatGPT Project och har filåtkomst**. En separat chatt utanför projektet får dem inte automatiskt. Uppladdning av filer i Google Drive ger inte automatiskt samma retrieval-åtkomst i alla ChatGPT-chattar. Vid kritiskt beslut ska chatten hämta det **aktuella** underlaget (Project Source, Drive, leverans, verifieringsrapport) och ange vilken källa den använde.

## Uppdateringsregel

Vid ett nytt MAIN-beslut eller oberoende verifierat utvecklingssteg:
1. Arkivera original- och testleveransen på Drive, med datum/hash och explicita roller.
2. Skriv en ny, daterad Project Source-version av **status** och vid behov ett nytt **canon-tillägg**, i stället för att tyst ändra den äldre audits grunddokument.
3. Skriv uttryckligen vilken tidigare version som blivit inaktuell.
4. Kontrollera att nya filer kan läsas i alla berörda projektchattar innan de används som faktiska arbetsunderlag.

**Licens:** kopiera inte obestyrkt tredjepartskod rakt in i officiella The Cabin-källor. Exempelvis `Pacman4K` har uttryckliga restriktioner för vidare distribution.
