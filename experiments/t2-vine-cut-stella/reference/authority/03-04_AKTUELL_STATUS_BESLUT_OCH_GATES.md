# THE CABIN — PROJEKTSTATUS, BESLUT OCH IMPLEMENTATIONSGRÄNSER

**Daterad avstämning:** 2026-11-04.
**Typ:** MAIN:s översikt, härledd från officiella leveranser, verifieringsrapport och beslut. **Inte en ny implementation eller ett nytt godkännande.**
**Kontrollera alltid om någon senare MAIN-beslutad version finns innan du agerar.**

## Vad som är verifierat

| Område | Faktiskt läge | Evidens / begränsning |
|---|---|---|
| Steg 1 | **GODKÄNT för statisk NTSC-stuga** | En 4 KB ROM; oberoende DASM-bygge och Stella-körning, konstaterade färger och stabil NTSC-bild i utförda prov. Ursprunglig SHA-256 nedan. |
| Steg 2 | **GODKÄNT för fem statiska grafikscener** | Fem 4 KB ROM:ar; oberoende nybyggen identiska med utvecklarens, egna Stella 6.7.1-bilder, kontroller av gröna kroppar, ljusgröna spetsar och grundstugan. **Inte fri dynamisk placering.** |
| O01 startjitter | **Kvarstående låggradig observation** | Tillfällig rendererförskjutning i vissa teststarter. Inget bevis om fel på fysisk konsol. |
| O04 radbudget | **Kritiskt för framtida integration** | Center-scenens kritiska WSYNC-övergång till c76; ingen extra CPU-marginal på denna väg. Statiskt PASS är inte marginal för ett spel. |
| O05 fria färgkanter | **Inte generellt löst** | Tekniken för ljusgröna spetsar intill grön rankkropp misslyckas för vissa positioner. Separat förstudieexperiment uppnådde **4 exakta av 30** prövade fall. |
| Färg-/objektkonflikt | **Inte löst generellt** | M1-fästen delar färgregister med P1; P1 är tänkt för lila monster. |
| Grafikkernel-förstudie | **Levererad som rådgivande analys** | Jämför minst två arkitekturspår, ett uppskattat 71-cykelfall och 91-cykel-stressfall, RAM-budget med ungefär 8 byte marginal i prövat upplägg. Inget generellt speltest. |
| Fullt spel / Steg 3 | **Inte auktoriserat eller verifierat enligt detta källpaket** | Ingen dynamisk vinranka, flicka, yxa, monsternavigering, gameplay eller MM:SS i godkänd Steg 2-ROM. |
| Fysisk Atari/PAL | **Ej verifierat i dessa rapporter** | Godkännande gäller utförda NTSC-emulatorprov, inte alla konsoler eller TV-standarder. |

### Identitet och officiella ROM-hashar

- Steg 1: `TheCabin_step1_NTSC.bin`, 4096 byte, SHA-256 `58ba4ea0c2e69b35e1bf034bc77e78ba5abbea54070d95348680c6597de84b27`.
- Steg 2 main: `9e49ba0d81a63b15cd518e821b9d4796d2eaa2c8f60dda5e75fe73d80f36f541`.
- Steg 2 center: `0aedc19694b7eff2bd9e7e72ed0df4dbbf4d54ef8252292fd20f378c8536f3fd`.
- Steg 2 wall: `ad90a2d615110f8bf352b6a8bc716bf8e6d61389149eda05fe263baebfefcbce`.
- Steg 2 window: `96190324e967422dd5fef9305f80d0ed4bbf24ccec5b47a09ddfbf1b79ca6808`.
- Steg 2 same_half: `c5c4bd61c4816543b9b8f4601a1fd6d3f4ca05d77437171e3aca9be49f33e3f3`.

Dessa hashvärden identifierar historiska, redan levererade ROM-filer. Matchande hash bevisar **filidentitet**, inte korrekt spelbeteende.

## Olösta tekniska frågor, rangordnade efter risk

1. **Allmän dynamisk grafikkernel:** 76 CPU-cykler per skärmrad med exakta PF-/färg- och sprite-deadlines; grön kropp, ljusgrön spets och brun vägg i svåra horisontella lägen.
2. **Samtidiga figurer och färger:** P0-flicka, upp till två P1-monster (även samma scanlines), fyrvägsyxa och M1/P1-kollision i färgregister.
3. **Två växande, kapbara vinrankor:** lagring, återväxt och stängsel-/framkomlighetssäkerhet; inga oannonserade gameplay-maxlängder.
4. **128-byte RAM vs möjlig Superchip-arkitektur:** varken extra RAM eller traditionell ROM-bankning har beslutats som ny standard i detta källpaket.
5. **Responsiv gameplay:** dödlig monsterkontakt och tre skilda frigörelsetryck; får inte fördröjas godtyckligt genom timeslicing.
6. **Separat MM:SS-HUD och NTSC/PAL**, samt startjitter, hårdvarukompatibilitet och regressionskontroll.

## Gating och ansvar

- **Steg 1 och 2 är historiska godkända steg inom begränsat scope.**
- **Grafikkernel-förstudien är slutförd research, inte ett automatiskt Steg 3-tillstånd.**
- **Ett framtida PoC** (t.ex. tvåskärmrads-/ström-kernel) kräver separat uttrycklig beställning för att bli ett tillåtet experiment; får då hållas isolerat och märkt **EJ OFFICIELL ROM**.
- **Steg 3** eller en integrerad spelmotor får inte startas utan separat uttrycklig MAIN-auktorisation.
- Tekniska kompromisser som ändrar spelregler, färgkrav eller cartridge-mål ska föras till MAIN, inte bestämmas tyst av utvecklings- eller grafikchatten.

## Framsteg får rapporteras utan att uppgradera evidensnivån

`IDÉ / RESEARCH → KODGRANSKAD → BYGGD → EMULATORTESTAD → OBEROENDE VERIFIERAD → FYSISKT HÅRDVARUTESTAD`

Alla nivåer gäller det exakta testade artefaktet och scenerna, inte framtida funktionsmängd.

### Statusens källor

- `TheCabin_Steg1_Oberoende_Verifiering_2026-11-04.zip`
- `TheCabin_Steg2_Oberoende_Verifiering_2026-11-04.zip`, särskilt `TheCabin_Steg2_Oberoende_Verifieringsrapport.md`
- `TheCabin_Grafikkernel_Forstudie_Resultat_2026-11-04.zip`, särskilt `RAPPORT_TILL_MAIN.md`
- Ursprunglig kanon: `The_Cabin_ROM_Audited_2026-11-04_v1.1.zip`.

Se `07_KALLREGISTER_DRIVE_OCH_HANTERING.md` för befintliga Google Drive-mappplatser.
