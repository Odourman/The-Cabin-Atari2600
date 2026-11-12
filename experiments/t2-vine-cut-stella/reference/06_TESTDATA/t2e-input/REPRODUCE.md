# Reproducera T2E (endast isolerad opkodmodell)

1. Packa upp ZIP:en i en tom katalog.
2. Kör `python3 t2e_opcode_model.py` (Python 3.13.5 användes).
3. Kontrollera att `T2E_OPCODE_RESULTS.json` och `EXAMPLE_6502_OPCODES.lst` har samma SHA-256 som i SHA256SUMS (filen kan regenereras efter körningen).
4. Den inbakade `input_T2D_bitmap_only_probe.py` är en oförändrad kopia från T2D och kräver inga externa paket. Inga spel-ROM-filer byggs eller skrivs.

Beräkningsmodell: handkodad opkodgenerering + enkel subset-interpreter. Detta är inte en riktig DASM-, py65- eller Stella-körning och gör inga fullständiga Atari CPU/TIA/RIOT-påståenden. Alla G1/H12/V16-parametrar är preliminära och endast för analys.

Utdata ska innehålla: 165 maskinkodsbyte, 97 modellkörningar, hybridvittne 49+18 celler, min/max 2620/8361 cykler och alla bitmapjämförelser godkända.
