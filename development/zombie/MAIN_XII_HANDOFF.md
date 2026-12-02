# THE CABIN · Final Zombie Walk
## ROM DEVELOPMENT → MAIN XII · 3 december 2026

**Z5 rekommenderas för provspelning. DEVELOPER_OBSERVED.** Blicken kan skilja huvudet från den utsträckta armen, också i skärmen i normal storlek. Samma huvud, nacke, axlar och bål ligger kvar i båda poserna. Höften och benen skiftar mellan ett längre steg och ett kort passerande steg. Silhuetten är svart. Z4 ger en bredare, tätare silhuett, och Z3 ger en ännu smalare nacke. Alla visas i faktisk rörelse åt vänster och höger i jämförelsevideon. Valet är MAIN XII:s och användarens.

Basen är fryst A2 vid `303522f806a0e74a38e1304859ff15e3b4d06696`, SHA-256 `b25a51763ea327c283b86261545b18e341b179a0b59087a3da99924a2249a99d`. A2 finns i paketet som separat reserv-ROM. [Fryst A2](https://github.com/Odourman/The-Cabin-Atari2600/tree/303522f806a0e74a38e1304859ff15e3b4d06696) · [Draft PR42](https://github.com/Odourman/The-Cabin-Atari2600/pull/42)

## Bitmap och yta

Formreferenserna var `Pixel Zombie Walking Animation.gif` för profil och utsträckta armar, `Pixelated Walking Figure Animation.gif` för den passerande foten och `A2.gif` för jämförelsen. Bilderna i leveransen kommer från de nya ROM:arna i emulatorn.

Värdena nedan anges från huvud till fot, med mest signifikanta biten till vänster. Varje rad lagras två gånger. P1 ritar varje satt bit två färgklockor bred. Samtliga bildpar har hårdvarufältet 16 färgklockor, 16 nominella rasterlinjer, och en synlig idealbredd på 8 färgklockor i kolumn 2–5 av källans 8 kolumner. Alla poser använder huvud- och fotraden. Svart yta anges i fysiska rasterpunkter för den ideala representationen före det befintliga P1-fönstrets fasberoende radrendering.

| ROM | Utsträckt steg (hex) | Passerande steg (hex) | Svart yta, steg/pass | Ändrade ROM-byte |
| --- | --- | --- | ---: | ---: |
| A2 | `0C 0C 10 38 34 18 24 24` | `0C 0C 10 38 30 18 28 24` | 68 / 64 | 0 |
| Z1 | `08 18 1C 34 30 28 24 24` | `08 18 1C 34 30 18 28 0C` | 68 / 68 | 22 |
| Z2 | `18 08 1C 34 30 28 24 24` | `18 08 1C 34 30 18 10 2C` | 68 / 68 | 24 |
| Z3 | `0C 08 1C 34 30 28 24 24` | `0C 08 1C 34 30 18 28 34` | 68 / 72 | 18 |
| Z4 | `0C 0C 1C 34 34 28 24 24` | `0C 0C 1C 34 34 18 28 34` | 76 / 80 | 14 |
| **Z5** | `0C 0C 10 3C 34 28 24 24` | `0C 0C 10 3C 34 18 28 24` | **72 / 72** | **8** |

A2:s befintliga kalibrering mot dörrens 16-raders öppning behålls. På grund av den befintliga vertikala fördröjningen växlar den faktiskt ritade höjden med Y-fasen och gångjärnet. Den naturliga spelvideon visar den riktiga P1-utmatningen vid dessa faser. De genomgående begränsningarna är två poser och fyra belagda källkolumner. Underarmarna delar därför delvis silhuett i profil.

## Träffrättvisa

Händelserna styrs av samma kontakt- och yxrektanglar som i A2. Programmet ändrar enbart bitmapdata i bank 0 vid ROM-offset `0x06C3` och `0x0727`, 16 byte per tabell. Alla andra byte är identiska, inklusive rörelse, dörr, rankor, flicka, yxa, RAM-layout, P1-schema och de befintliga ljudeffekterna. Samtliga ROM:ar byggdes två gånger med native DASM 2.20.18 till exakt 16 384 byte, standard F6. Samma ROM-hashar reproducerades i Actions. Inga nya RAM-byte.

| ROM | Tom kontakt / 9 720 logiska lägen | Nya tomma kontaktlägen mot A2 | Tom yxrektangel / 1 380 lägen | Nya tomma yxlägen mot A2 |
| --- | ---: | ---: | ---: | ---: |
| A2 | 2 136 | 0 | 92 | 0 |
| Z1 | 2 340 | 432 | 112 | 48 |
| Z2 | 2 068 | 252 | 80 | 32 |
| Z3 | 2 042 | 38 | 80 | 0 |
| Z4 | 1 982 | 0 | 80 | 0 |
| **Z5** | **2 034** | **0** | **80** | **0** |

En tom kontakt är ett testläge där kollisionsrektanglarna möts utan överlapp mellan de två bitmapsilhuetterna. Yxkolumnerna använder träffrektangeln och monstersilhuetten som mått. Yxans synliga blad jämfördes separat i Stella. De två modellerna testar relativa positioner, båda spegelvändningarna, båda poser och flickans tre ordinarie bitmappar. Geometriproven räknar möjliga lägen. Upplevd träffrättvisa bedöms i provspelning.

En separat beräkning tog hänsyn till VDELP1, ytgolv och det ärvda gångjärnets återanvändning av rad 39. Bland 772 920 modellerade logiska kroppskontakter i 84 möjliga monster-Y hade A2 174 820 tomma kontaktlägen. Z5 hade 166 156, samtliga kvarvarande från A2. Z5 gav noll nya visuella överlapp utanför den logiska träffytan. De 8 016 överlapp som fanns i A2 förblev samma fall. Z4 återfick fler logiskt giltiga kontakter, men modellen gav 924 fler visuella överlapp utanför träffytan. Det gör Z5 till mitt förstaval för provspelning. Z1–Z3 finns som visuella jämförelser.

Exekverade CPU-prov per ROM omfattade 22 428 kroppskontakter, 16 728 yxpositioner, 5 408 kantsteg, 510 spawnfall och 1 600 rankdragfall. A2 och Z5 gav exakt samma fasstatistik på 4 096 återspelade logiska 6502-frames och 868 riktade helfasfall. Mätta toppar i CPU-modellen var 2 396/2 600 cykler i vblank, 1 690/2 150 i overscan, 76 cykler på synlig rad och sex stackbyte. Alla 98 500 läsningar i spriteguard-provet och de parade raderna passerade. CPU-modellen emulerar själva ROM-instruktionerna. Den separata rörelse- och ljudkontrollen gav samma resultat på A2/Z5 för 9 026 inputbildrutor, inklusive 8 762 låsta bildrutor under FIRE. Ljudregisterförloppen var identiska vid död, dörr, träff, miss och spawn.

## Naturlig video och Gopher2600

Vid en identisk joystickreplay på 2 400 bildrutor i Stella 8.0_pre c6517ab (Build 8005), utan RAM-injektion, matchade samtliga 128 RIOT-byte och emulerad PCM för varje kandidat mot A2 efter de tolv startramarna. Alla 359 bildrutor som ändrades per ROM hade ett lokalt bilddelta. Båda gångriktningarna och båda poser syns i de sparade serierna. Bild-ID 123–169 visar vänster, 294–341 visar höger, räknat från noll i spelreplayn. MP4 visar konsekutiva råbilder i 60 bildrutor/s följt av 4× slowmotion. Den är en tyst visuell jämförelse. Spelets ljudeffekter ingår oförändrade i ROM.

Gopher2600 v0.55.0 körde alla sex binärer med tvingad NTSC och F6 i separata 600-bildrutors videoregistreringar, följda av en ny körning av varje registrering. 6/6 passerade. Det styrker att samtliga versioner fungerar och är reproducerbara i den emulatorn.

## Native Stella och matchad grafikregression

Stella 6.7.1 instrumenterade den faktiska P1-masken från TIA-emuleringen. A2 och Z5 körde 4 964 exakt matchade riktade bildrutor per ROM. Proverna omfattade alla dörrlägen, båda poser och spegelvändningar, 84 Y-positioner, horisontella kanter, samtidig andra fiende, rankor och dragkamp om P1 med yxan. Alla bildrutor hade 262 rasterrader. Relativa CPU-cykelräknare och bildrutelinjerat PCM matchade bit för bit. Inga nya pixlar utanför P1-maskerna, maskavvikelser, yxmaskskillnader, pixlar utanför golvet eller borttappade monsterbildrutor. Z5:s observerade höjdfördelning var identisk med A2. Samtliga 4 820 fiendemasker var åtta färgklockor breda i båda ROM:arna. Den faktiskt upptagna P1-ytan ökade i genomsnitt från 65,2 till 71,2 rasterpunkter per fiendebild. Bland fiendeproven var 596 bildrutor 14 rader höga, 4 128 var 16 och 96 var 18 vid det äldre gångjärnsfallet. [Actions för A2 och Z5](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46996174959) · [Råmaterial och loggar](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46996174959/artifacts/15668525746)

Den tidiga Actions-körningen av A2/Z1 passerade samma grafikkontroll. Ett efterföljande jämförelsesteg stoppades när det oklippta PCM-innehållet hade olika lång svans efter de mätta bildrutorna. Vid efterkontroll av den nedladdade artefakten matchade de 4 964 bildrutornas PCM och CPU-cykler exakt. Senare Actions-körningar använder ljud på samma bildrutor. [Tidig Actions-körning och råmaterial](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46995629466/artifacts/15667705846)

Z2, Z3 och Z4 klarade därefter varsin matchad serie om 4 964 bildrutor mot A2 med identiska CPU-cykelräknare och bildrutelinjerat PCM. Varje ROM från Actions jämfördes byte för byte med leveransfilen. Alla fem nya ROM:ar hade exakt åtta färgklockor i var och en av de 4 820 fiendemaskerna per ROM. Samtliga behöll A2:s höjdfördelning. [Actions för Z2–Z4](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46996873912) · [Råmaterial Z2–Z4](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46996873912/artifacts/15668191498)

A2 och Z5 matchade även i en andra, 6 000 bildrutor lång naturlig Stella-replay med kontrollerade omstarter och yxhugg via joystick. Den innehöll 5 006 levande bildrutor, 1 302 bildrutor i yxslag, 579 med två monster och 13 övergångar från död till omstart. Alla fyra dörrlägen förekom. RAM och PCM matchade efter de tolv startramarna. Alla 4 039 bildrutor med nya pixlar hade ett lokalt bilddelta.

Gopher2600:s TV-spår för A2, Z4 och Z5 täckte 262 rasterrader vardera i 119 fullständiga bildrutor efter uppstart. De tre CPU-stegssamplade TV-spåren var bitidentiska. Testerna är utförda i emulator. Inget prov från fysisk Atari-hårdvara ingår.

## Identifiering

| ROM | SHA-256 |
| --- | --- |
| A2 | `b25a51763ea327c283b86261545b18e341b179a0b59087a3da99924a2249a99d` |
| Z1 | `849dea202dad0fe2b59dfec2276d01f604aa4a25b1a7b949d39c59fa3c24add8` |
| Z2 | `136065f392f99a057a755c256eb9393778062c5ee7e9c0988f8d02ede6047315` |
| Z3 | `f71c337b32a978d41c6d0aea9da6cdefcedd7e9f26d9f88f1df2c04aee827fd2` |
| Z4 | `f05bbd508ac05ec4bbda2b22473a72f202266a670bc3eb6cf51292a879121272` |
| Z5 | `4b28535aae5b05d6158b5964c83e2f3bdddb791217b24dd5851774876b978ef1` |

## Reproduktion

På experimentgrenen `experiment/final-zombie-walk-20261203`, bygg med Python 3 och native DASM i PATH. Använd Pillow, NumPy och FFmpeg för media. Källträdet och testkod finns i `source/cabin-zombie-source.zip`. Båda ljud- och TIA-jämförelserna körs i Actions. `SHA256SUMS.txt` täcker de levererade filerna och `evidence/builds.json` innehåller fullständiga ROM-hashar, adresser och bitmönster. För varje alternativ finns en fristående patch mot A2:s fullgame-källa.

```sh
python3 development/zombie/build_variants.py out
python3 development/zombie/geometry.py out
python3 development/zombie/raster_geometry.py out
for variant in A2 Z1 Z2 Z3 Z4 Z5; do
  python3 development/zombie/playback.py /path/to/stella_libretro.so out right-path 2400 "$variant"
done
python3 development/zombie/compose.py right-path review
```

[Google Drive – ROM, MP4, bilder och ZIP](https://drive.google.com/drive/folders/1dXXqAbZ9rqE6nBFWeYr0H_3tVV-ce67I)
