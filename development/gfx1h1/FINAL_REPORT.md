# GFX1-H1 — ROM DEVELOPMENT II → MAIN
2026-12-08. GFX1_H1_TARGETED_DEVELOPMENT_PASS_WITH_CONDITIONAL_RESOURCES_AND_OPEN_GLOBAL_GATES.

Exact GFX1 frozen SHA 743165a988654031113feb2e841dbdb96df4e1efa871d94ba0e78da119af28b6. Two native DASM builds per baseline, isolated top/cool, combined. Actual SMOKE_PASS. Combined exact 18-byte union, 16384-byte NTSC F6 SHA 5104c4808eab5a38abc39c26e563df3d9c16cf42374e37290de3bfd893aea152; source SHA 9842ad6e647781bca729949489252b46d486383927917de13a05d248b2120218. Only game.inc changed. Source commit 4a7d40b88af2508f98d8598f886ab946ef7e246b, ROM commit 9c08e9fa7cc5ae1d8c6ea5d46bd62e48b8e389dd (base64 archives).

Geometry 414384/414384 across 48 shards; 302155 newly qualified. 630 original empty states, 582 top and 48 diagonal. Eight diagonal positions retained; no safe timing-neutral fix qualified. 31 recovered CI raw and seven local shards, three duplicates. CI failures retained: 48084548919, 48084786258. Corrected offline actual stdout audit, not CI green.

Combined native 955 directed exact to isolated top, 1803 each Normal/Expert exact to baseline, 4876 edge exact to isolated top. Archived paired 4866: 1956 negatives exact, 2910 positives; independent bitmap oracle 1746 live masks, 1164 no-live zero masks, 125712 intended black pixels, zero errors. Long Normal 18003 intervals per arm, 18000 mature, actual input equal, all 17 trace category digests and sealed PCM 18866210B equal. Unsealed captured audio tail excluded. VB2009 OS1537 stack7, 262 lines, 76 cycles max visible. 25253831 TIA writes. Genuine automated gameplay video 300.382166s, source TIA PCM. Gopher self-repeatability 1800 each four ROMs, not cross-emulator equivalence.

1143 conditional bytes in bank0 FB96-FBFF/FC96-FCFF and bank2 F600-F7FF/FA00-FBA2. 8329 CFG states, 688 prefixes, 8944 rows, 140400 effective pointer checks, 26527 dummy checks. Selected bus observation: short174528/long238428 reads, zero priority hits; not universal no-read or open-bus safety. Prior poison tests retained, not all repeated fresh. New consumers need separate placement proof. No new RAM, ABI/gateway/stack guards preserved.

No exhaustive global reachable WCET, no exhaustive rerun of every earlier timing witness, no 5-minute Expert, no independent VERIFICATION or hardware/human test. No H6/PAL/merge/promotion. HUMAN PLAYTEST HOLD. GRAPHICS architecture not integrated.

## Permanent delivery (Drive hash readback matched)
- [ROM](https://drive.google.com/file/d/1FhrrDR2pI2GacQiMWUE0uVY0_J5Ty1c6/view)
- [Source](https://drive.google.com/file/d/1t1utmWGJ-e2YCbXc5owTOvvuCUwjYlcR/view)
- [Video](https://drive.google.com/file/d/1HVTUtcG5Tfx8tQFRwU6bLKexh4RSHv6X/view)
- [Full report](https://drive.google.com/file/d/11Nvb22cG-z3MQ7-fX177o3b19jwiFr5t/view)
- [GRAPHICS contract](https://drive.google.com/file/d/1VdZFeJZxbDuV-fO64v0xbBXjG42p_uF6/view)
- [Final evidence 64 manifest entries](https://drive.google.com/file/d/19sZ9Xk8lrW0V6w94ObhyfDeTuCZzM4eF/view) SHA 533b93c49b102968429da25ac2a157b2288d7d7776bfb5533279bed4a7fd5759
- [CP1](https://drive.google.com/file/d/1WDtRwg9ZmlHKKPyZWRp-8GcasCR_GwF8/view), [CP1 archive index](https://drive.google.com/file/d/1wFWGnOvUCAsanE0DmWn0sj_zwYJSGYCI/view), [long raw index](https://drive.google.com/file/d/1V_LxoZ9uU-1cDKIbnlB8DEqkNL2isy_E/view), [all files](https://drive.google.com/drive/folders/19qI7nO1RL8BQcigeroKG11TeTOMQ_fub). Raw permanent Drive; not mirrored entirely in Git repository. STOPP → MAIN.
