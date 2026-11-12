# The Cabin — rankkapning, diagnostisk F6/NTSC-ROM

12 november 2026. **Isolerat diagnostiskt experiment, inte det färdiga spelet.**

Öppna `build/TheCabin_VineCut_Diagnostic_NTSC_F6.bin` i Stella. Välj standard **F6**, NTSC, utan Superchip. Den oförändrade historiska jämförelsen finns som `build/TheCabin_Historical_Reference_NTSC_F6.bin`.

```sh
stella -bs F6 -format NTSC -vcenter 8 build/TheCabin_VineCut_Diagnostic_NTSC_F6.bin
```

`-vcenter 8` gör att hela diagnostiska HUD-bandet syns med experimentets kortare vblank. Det ändrar presentationens utsnitt, inte ROM eller emulerad timing. Stella-inställningar kan sparas per ROM.

## Knappar

- Joystick port 0: flytta den gula P0-figuren. Tangentbord normalt piltangenter.
- FIRE, normalt mellanslag: **ett nytt tryck kapar vid kroppens centrum**, `(PlayerX+3, PlayerY+6)`. Placera centrum i den gröna cell som ska kapas. Detta är märkt diagnostisk cellträff, **inte den ordinarie yxans träffyta**. Hållen FIRE gör inte ytterligare diagnostiska snitt.
- GAME SELECT, normalt F1: nästa fixtur; ett nytt tryck per byte. Efter 04 kommer 00 igen. Håll inte knappen för att bläddra flera steg.
- GAME RESET, normalt F2: återställ till fixtur 00, mittposition och båda ursprungliga rankorna. FIRE återställer inte.
- **Höger DIFFICULTY B**: fri cellväljare, får gå genom rankor. Standard när ROM:en öppnas med vanliga Stella-egenskaper. **Höger DIFFICULTY A**: rankornas färska blockeringsmask styr faktisk rörelse. Använd Stellas konsolreglage eller kontrollmappningen för att välja A/B. Detta reglage är ett diagnostiskt verktyg, inte en ny spelregel.

HUD:s vänstra tal är fixtur 00–04; högra är flickans aktuella blockeringsmask i decimal. Bitar: höger 8, vänster 4, ned 2, upp 1. HUD visar **inte överlevnadstid** i experimentet.

## Börja här

1. Fixtur 00 har fyra celler per ranka. Låt höger DIFFICULTY stå på B.
2. Flytta P0 till övre rankans mitt och tryck FIRE. Träffcellen och hela den bortre delen försvinner tillsammans. De två kvarvarande rotcellerna och den andra rankan består.
3. Växla till A och prova rörelsen kring det borttagna suffixet respektive kvarvarande prefixet. Den kvarvarande rankkroppen blockerar fortfarande.
4. Prova spets- och rotsnitt på båda rankorna. Nedre rotcellen kan väljas med P0 vid nedre rörelsegränsen, eftersom träffen ligger i kroppens centrum.
5. Efter cirka 150 normala bildrutor återkommer nästa cell i den förberedda vägen. Vid rotsnitt återkommer först roten. Vid 262 scanlines motsvarar pausen ungefär 2,5 sekunder. Fortsatt fixturåterspelning har 180 bildrutor mellan cellerna. Det är ett **replay av fixturen**, inte spelets slumpade tillväxt.

## Fixturer och kända fel

| Nr | Innehåll | Vad du kan förvänta dig |
|---|---|---|
| 00 | 4+4 raka celler | Rekommenderat prov. Rot/mitt/spets på båda: rätt tillstånd och 262-scanline-snittrutor i de körda fallen. |
| 01 | 11+10 celler med böjar | Logiskt rätt snitt. Rot/mitt överskrider budget och kan ge bildryck. Spetssnitten klarade 262; själva fixturbytet är inte timingrent. |
| 02 | 39+39 celler, injicerad stress | **Avsiktligt timingfel.** Långa snitt och laddning kan ge hoppande/trasig bild innan stabil bild återkommer. Inte en laglig tillväxt-/canonfixtur. |
| 03 | Båda tomma | Rötter och korta raka vägar återspelas efter timer. Vägen via SELECT passerar tidigare stressfixturer och kan rycka. |
| 04 | En rotcell per ranka | Prova tom ranka efter rotsnitt och ny rot efter pausen. Själva snittet klarade 262; föregående fixturbyten kan rycka. |

Rot/spets betyder **logiska ändceller**. De är samma gröna playfield som kroppen och ritas stabilt, men ingen separat formad spetsknopp är implementerad. De gröna fasta fönsterbryggorna är historisk bakgrund och försvinner inte när världskartan töms.

Två lila figurer är statiska kollisionsprober, renderade växelvis med historisk P1. De jagar, skadar och dödar inte. Fångst, frigörelsetryck, full yxgeometri, monsterprioritet, dörrspel och slumpad fullgolvstillväxt ingår inte. Detta ändrar inte deras gällande spelregler.

Egna fångade före/efter-bilder finns i `evidence/SDL-surface-before.png` och `evidence/SDL-surface-after.png`. De kommer från den SDL-yta som Stella lämnade till sin software-renderare under dummy-video, inte från en fotograferad konsol eller ett OS-fönster. Bildkällorna är bytekorrelerade med emulerad TIA-data.

Se `REPORT.md` för exakta prov, cykler, scanlines och begränsningar.
