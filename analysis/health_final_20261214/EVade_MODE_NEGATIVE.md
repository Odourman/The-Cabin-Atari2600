# Komplettering: felmärkt evade-körning

CI 49404213790 med POLICY=evade slutfördes, men switch-/RAM-kontroll av den etiketterade Normal-banan visar SWCHB 127 och RunMode bit 6 = 1 för alla 191 levande bildrutor. Båda banor använde därför Expert enligt projektets modekonvention. Körningen är inte en giltig Normal/Expert-jämförelse, trots att CI-jobbet är grönt. Den korrigerade jämförelsen är run 49404634435 och har separat verifierade switchvärden och modebitar.

Den felmärkta körningens råarkiv är bevarat på Drive, 41 012 057 byte, SHA-256 ccd1c401b303a8e07d9620106b844df707931f9f2723445c3d265114ccb31ceb; bytes har återlästs och hashats. Negativ testkonfiguration, inte påvisat ROM-fel. Ingen ändring av slutsatserna i den partiella fortsättningsrapporten.
