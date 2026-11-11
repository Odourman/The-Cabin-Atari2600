# THE CABIN – MAIN X → nästa MAIN-chatt (migration 2026-11-11)

**Typ:** daterad handoff och käll-/versionsindex. **Inte** ny canon, ny spel-ROM, commit-promotion eller independent Verification-PASS. Denna gren utgår från T2E-analyscommit `c9cb90a3499dc2aed586c6627cdc53b8bb4ae976`; `main` och officiella källor är inte ändrade av migreringen.

## Användartillgänglig migration

- **ZIP med alla lokalt tillgängliga relevanta filer:** [THE_CABIN_MAIN_X_TILL_NY_CHAT_2026-11-11.zip](https://drive.google.com/file/d/1Zxydgtx0DzcJDF0_zJ4gWqcOIx0Rrqbb/view). 16 172 127 bytes; 55 innehållsposter; lokal SHA-256 `58592408b1fce3d74033195e2088d75afb859aa9eda2cd8357a1f480bd68b2cc`. Google Drive metadata har återlästs och bekräftar samma storlek och mapp. ZIP:s medlemmar, lokala filhashar och de sju inbäddade tidigare arkiven kontrollerades lokalt. ZIP-bytarna har **inte** separat laddats ned från Drive för efterkontroll av SHA.
- **Ny chatt-startprompt:** [NY_CHAT_STARTPROMPT.md](https://drive.google.com/file/d/1EqTeyfbusb3lWmq3PahXYKoN70UpXy1K/view).
- **Full status med öppna gates:** [MAIN_X_HANDOFF_STATUS.md](https://drive.google.com/file/d/1aXM-Tlwq1hiV3V9wsoho8LLQxfIpY2Zl/view).
- **Senare användarbeslut:** [MAIN_X_BESLUT_2026-11-11.md](https://drive.google.com/file/d/18uPv6CmPPMM2hk1dP7BEi2qkDKEtGdoU/view).
- **Drive-migrationsmapp:** https://drive.google.com/drive/folders/1c8FV5IYFBlcd-oIYFfVIuuWrBNpWAGuT .
- [Extern kontrollfil för ZIP-hash](https://drive.google.com/file/d/1Lr4NgLYazuo-JSwDw87BI92ONc41KIkQ/view).

## Bindande beslut från MAIN X 11 november, endast ändrade punkter

1. Först normal F6 16 KB, 128 byte RIOT. Extra cartridge RAM/F6SC är **endast tillåten att utreda** vid bevisat behov, inte godkänt nytt mapperval.
2. Båda rankorna kan växa på hela tillåtna **gemensamma** stuggolvet med generösa marginaler mot ranka, egen kropp, vägg, dörr och säker passage. Inga dolda övre/undre ägarband eller godtycklig maxlängd.
3. Dörrblad som gångjärnsankrat enkelt streck: stängt parallellt med sidvägg, öppet exakt 90 grader **inåt** som horisontellt streck; ingen separat bladkollision.
4. Endast **spetsen fångar**; kropp hindrar. Båda rankorna **enhetligt gröna inklusive spetsar** och **båda spetsarna alltid synliga utan flimmer**. Monster och rankkroppar får flimra. Senare enfärgsbeslut supersederar 9 november tvåfärgade spets.
5. Spetsens form/färg är identisk oavsett säker/farlig. Varje rankas nya spets ofarlig cirka 2–3 s efter snitt/frigörelse, därefter farlig/återväxt; **ingen** hörbar eller synlig aktiveringssignal.
6. Vid fångst ger **bara distinkta FIRE-kanter** slag; ingen autohållattack. Monsterträff prioriteras och räknas inte av tre frigörelsekanter. Utanför fångst hållen FIRE autoattack.
7. **Omedelbar** suffixkapning i samma speluppdatering och bild/logisk collision, aldrig långsam avtrappning.
8. NTSC först; separat PAL-version fortsatt slutmål. Högst **två monster** behålls.

## Käll- och evidensstatus

- **Canon/authority:** svensk Master Spec v1.1, audit 01–50 och senare uttryckliga beslut. Paketets 00–07 bevaras oförändrade och innehåller daterad **4 november**-status. [GitHub canon index](https://github.com/Odourman/The-Cabin-Atari2600/blob/main/docs/canon/README.md) är historisk mirror. Senaste användarbesluten gäller där de motsäger den.
- **Historisk originalkod:** F6 commit `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`, PoC #12 commit `54a5f090a50b8eab7adfb1261380c18e5ea0cc0d`, PoC #12 **BLOCKED** inom full testscope.
- **T1:** commit `9523f98e2daec6708194f5776cb866d84db1ead1`. Gemensam karta konstruktivt visad; all-state inte klar.
- **T1B:** commit `06efcce65f5f665b5c4df3ce37ee93f6fa6a195b`. Villkorligt geometriskt G1-allhistorieargument och lokala certifikat, **inte ROM-konformitet**. Två viktiga motexempel är okontrollerad rotåterväxt och stale-snapshot dubbeltillväxt. Befintlig monsterstyrning kan misslyckas trots fri omväg.
- **T2 host:** `bce45de3f58972484cf50e00e860bde53ce24c23`; **T2C:** `8f76ee3133be6e4b8fffe9fa48c607c2306d815f`; **T2D:** `27cf21ace424b694ffb83e5bf5fc115c6aff2a06`.
- **T2D:** bitmap-only 23 bytes för preliminär 184-cells hybridmodell kan på host rekonstruera två rankors kedjor utan separat riktnings-/ägarskapslagring under G1-villkor. **Inte** bevisad faktisk RAM-/CPU-implementation.
- **T2E:** `c9cb90a3499dc2aed586c6627cdc53b8bb4ae976`. Naiv root→tip-bitmapscan 97/97 korrekt i egen 6502-opkodmodell men 2 620–8 361 **modellerade** cykler över gamla VBLANK-referensen 1 984. **FAIL för just algoritmen, INCONCLUSIVE för T2 som helhet**. Ingen DASM/py65/Stella verifiering av ny kandidat.

## Migreringsluckor och nästa grind

- **Kompletta T1/T1B-binärZIP ingår inte i den lokala migrations-ZIP:en**; källorna är privata GitHub-URL:er på exakta commits med checksummor. Full lista inne i paketets `06_KALLANKARE_OCH_FJARRFILER/REMOTE_EVIDENCE.md`. Den nya chatten ska hämta med GitHub-plugin när råbytes behövs; inget påstående om full byteverifiering här.
- **Endast T2-analys får fortsätta:** prova indexerad/inkrementell rankrepresentation och same-frame collision/PF/rastercache, två samtidiga rankhändelser, G1-geometri, F6 128-byte/stack-/bankbudget och verkligt 6502-tidsprov om möjligt. De preliminära måtten hybrid4x8 H12/V16 är **inte canon**.
- **Stoppa:** T3–T5, ny officiell ROM, spelregel-/mapperändringar, merge/promotion, oberoende Verification-PASS utan separat uttryckligt scope.
- Aktiv automatisk T2-uppföljning identifierad: `Automation_677ffe2674708191900d85d3f7710b37` (mån/tors ca 19 Stockholm). **Skapa inte en dubblett.**

## Starta en ny chatt

Öppna ny MAIN-chatt **i samma ChatGPT-projekt**. Bifoga migrations-ZIP:en och klistra in den separata startprompten. Nuvarande chatthistorik flyttas inte automatiskt. Efterträdaren ska verifiera live-källor och fortsätta T2, ett steg i taget.