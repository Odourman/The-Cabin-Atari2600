# THE CABIN – Aktuell huvudspecifikation

**Revision 2026-12-14.** Gäller fryst HUMAN PLAYTEST VII / VVC B. Dokumentationsuppdatering, inte ROM-ändring eller produktpromotion.

## Spel och presentation
En spelare, en fast stuga, ett liv per omgång. Flicka med yxa överlever så länge som möjligt; tiden MM:SS är poängmåttet. Två monsterplatser, en per dörr. Två rankor från övre och nedre fönstret. Ljusbrunt golv, bruna plankväggar, mörka fönster, smala dörrblad med bevarade gångjärn. Dörrarna är inte utgångar. Stäng en öppen dörr genom kontakt med beröringszonen. Ingen musik, endast frysta ljudeffekter.

## Rörelse och strid
Åtta rörelseriktningar och åtta yxriktningar i den faktiska slutversionen. Fria 8.8-steg 320/256 axialt och 226/256 per diagonalaxel. Drag2 vid rankkontakt: 2/256 axialt, 1/256 per diagonalaxel; ca 0,468 px/s axialt vid NTSC, 128 olåsta uppdateringar per axial pixel. Positiv men praktiskt mycket långsam rörelse; ingen gammal absolut spetsfångst eller separat tretrycksfrigörelse. Swept-probe och båda rörelserutinerna bevaras. En ny FIRE-kant ger manuellt hugg, Swing initieras till 6, rörelse låses under sving; hållen FIRE upprepar inte attack och blockerar inte fortsatt fri rörelse efter låset. Ingen extra cooldown. Monster prioriteras före ranka; träffar, knockback, stun och död följer fryst kod. Monster kan kräva 1–5 träffar vid födsel; svårighet ökar genom födelsestatistik/hastighet. Monsterkontakt kan döda; ingen ny osårbarhet. Svarta monsterrester och RR3 bevaras; ingen ny animation.

## Rankor
16 förgenererade vägar, åtta per ägare; 688 katalogiserade tillväxtprefix inklusive tomma tillstånd. Faktisk katalog och mask är auktoritet för geometri, inte den äldre obegränsade generatorvisionen. Kapning behåller rotprefix och tar bort träff-/suffix enligt befintlig kod. Dynamiskt tredelad tålighet: inre 3, mitten 2, yttre 1 hugg (korta rankor följer kodens specialfall). Tillväxtdelay 12 eller 17 ägarservice-ticks; starttimer 26/32, efter kapning 56 Normal eller 84 Expert, ägarservice varannan frame. Vid fullt prefix stannar tillväxten enligt fryst kod; alternativa vägar väljs vid kapning enligt katalog. Streckig grön grafik, exakt fyra av åtta golvrasterlinjer, rumsligt fixerat mönster (inte bildruteväxlande flimmer); solida M1-rotbryggor bevaras. Logisk kollisionsyta oförändrad även på visuellt tomma rasterlinjer. Drag2 och nuvarande rankrisk är accepterade efter mänsklig testning. Ingen återgång till äldre väggblockering/aktiv spets/autoattack.

## Monster Pressure och dörrar
DIFFICULTY B Normal, A Expert. Varje slot hanteras vid Tick & 31 == Actor; två levande monster maximalt och högst en ny födsel per frame. Timersteg är 32 frames (ca 0,534 s); faktiska tider beror på fas, historik, AntiSync och dörrläge. Följande värden är den accepterade versionens kod, inte en garanti om ett enskilt ankomstögonblick.

| Tillstånd | Normal | Expert |
|---|---:|---:|
| Egen dörr stängd | 9–16 | 6–13 |
| Egen öppen, annan stängd | 4–7 | 2 |
| Båda öppna | 2–3 | 2 |

Initial första slumpade slot 3–4 ticks, andra 9–12. Stängningsbonus +11 för tom slot, mättnad 255; ingen bonus för levande slot. AntiSync-golv 1/2 ticks per slot; nollbypass. RNG-algoritm och slotordning bevaras. Inga nya timerregler baserade på gamla novemberförslag.

## Tid, resultat och input
MM:SS fryser vid 99:59; logisk sekund 60 frames. Resultatskärm efter dödssekvens (Dead når 72), visar sluttid och rekord för aktuell mode. Separata Normal/Expert-rekord bevaras vid SELECT/RESET under pågående strömsession; blandad DIFFICULTY-historik berättigar inte till rekord. SELECT omstart från resultatskärm, GAME RESET omstart; hållen FIRE över omstart skapar inte ny attack. Ingen permanent lagring påstås. HUD saknar N/E-markering. Bevara fryst TIA-ljuddesign: missade hugg startar inte nytt träffljud; rankträff/kapning, monsterträff/död, dörr och spelardöd har befintlig prioritet och volym. En högre prioriterad effekt kan legitimt undertrycka en annan.

Den frysta ROM:en och källan i 07 är slutlig referens vid detaljfrågor. Inget i denna sammanfattning är en ny implementationsorder.
