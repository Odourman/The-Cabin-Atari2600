# Fullgame reconstruction checkpoint R3 – 2026-11-30
Disposition: PARTIAL_GAME_COMPLETION (isolated subsystem only). No new cartridge/gameplay ROM, no Stella/TIA run, no independent Verification, no MAIN merge or promotion.

Historical base d6bfb7c40a8bd0d11a538ad31a6934a3c770da38. R1 850727a8a6624d81c2eaaae32202d5c9e2864e04; R2 77bce2b078aba5bf22a61447fb3f39f960790fc7; R3 e0f2766bf48934950049731a736d716d5c0409fa. All four native DASM/py65 builds passed the same 20,071 isolated cases (19,590 cuts and 481 misses). No cross-project writes.

| Variant | Worst observed cycles | <=1,984 | <=3,520 | Assembled bytes |
|---|---:|---:|---:|---:|
| R1 | 6303 | 10791 | 18455 | 2232 |
| R2 | 5430 | 13545 | 19477 | 3433 |
| R3A | 3449 | 19610 | 20071 | 2016 |
| R3B | 2892 | 19809 | 20071 | 3680 |

R3A/B each additionally passed 11,518 append transactions and 719 cuts on persistent CPU RAM. Stack maximum 6 bytes. G1 legality checked on host. R3 uses a 23-byte union plus a 23-byte orientation plane and two tip IDs. No run-count or gameplay length limit. Direct suffix traversal avoids scanning the other vine. R3B is preferred for integration; R3A is the ROM-capacity alternative. Root/tip handled explicitly. R1 worst-case witness used mutable references; R2/R3 fix that reporting defect.

R3B leaves 628 cycles against the isolated 3,520 reference, not a full frame. It does not include actor cache, combat or the raster. Direct historical RIOT substitution gives 80+48+8=136 bytes before extra scratch; at least 8 bytes must be recovered. R3B occupies 3,680 bytes; a hypothetical bank with $FF80..$FFFF reserved leaves 288 bytes. No integrated lifetime/timing proof. Next: actual RAM reallocation, G1 clearance and collision-consumer integration, full-floor renderer and native Stella gameplay tests. No mapper change selected. Complete original Nov 30 order remains missing; migration mandate controls scope.

Native CI: R1 https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46376170065 ; R2 https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46376780490 ; R3 https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/46377606276 .
All original artifacts downloaded, ZIP CRC and SHA-256 checked. Archived consolidated ZIP on Drive: https://drive.google.com/file/d/1K6X05x_nmUDJCqjoy9X0keDa-0fhUNbX/view . 68,770 bytes; raw retrieved SHA-256 400681c6e4556632965d3692e4ec885ad76a30a15b5e5a6b9df805fa17478b31. Contains four original artifact ZIPs and report plus manifest.
