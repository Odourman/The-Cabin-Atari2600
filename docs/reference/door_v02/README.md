# The Cabin - Door v0.2/P0 static TEST candidates

**Status:** SOURCE-BACKED STATIC TEST DATA ONLY. NOT A ROM, NOT A GAMEPLAY APPROVAL.

- Canonical decisions: [door appearance 10](https://drive.google.com/file/d/1V6zCflzbjqRY8awQ5kcuxI3UfLKwZKi6/view), [superseding hinge geometry 11](https://drive.google.com/file/d/18oxaI2fyrs9V78SJw3tsYGjdCxC7zDNL/view).
- MAIN III source acceptance: [decision 47](https://drive.google.com/file/d/1ZZveM4ReEL-fM37NmHU44QsWKiaR89ga/view).
- MAIN III isolated test authorization: [decision 48](https://drive.google.com/file/d/1iSttwU05XqfsVVPC-FUoe6eg8Jpbtq_o/view).
- GRAPHICS four background states: [original source ZIP](https://drive.google.com/file/d/17Fikk2Lrw9nZpXi3sWgSFHjUdjJsLEMK/view).
- Original independent Steg3B Stella images: [verification archive](https://drive.google.com/file/d/1AWb7TMuG5_H2wgnKxr0pC_Exgg4Q0jGC/view).
- Package original on Google Drive: [main47 static candidate oracle ZIP](https://drive.google.com/file/d/15MdC0RS0bquFvXOuWIuwi0sIu762WZtF/view).

`TheCabin_MAIN_III_Door_P0_StaticOverlayCandidates_2026-11-06.zip`
- 23,645 bytes.
- SHA-256: `417b123a4117a6f2e587c0da538133f8033fe7f824fec2daf06f6022c060867b`.
- Git blob SHA-1: `cdb4347b481951adf14a3581d24d766577d66a3c`.
- Contains frozen 4 candidate background images, 5 exact-cropped Stella Step3B frames, 20 **synthetically composited** scene candidates, provenance JSON, and SHA256 manifest. These 20 generated composite PNGs are not screenshots from an actually running door ROM.
- West door: 208 background mask pixels, east: 208, union: 416; background D00 exactly matches frozen Steg3B cabin.
- P0 overlap examples: west wall has 4 yellow P0 pixels inside west mask; east wall has 3 inside east mask. Foreground P0 must be preserved in any future ROM proof.

Future experimental branch may analyze test-only graphics, but must not edit frozen baselines, treat P2X vines as already implemented in Steg3B, or merge a new game step. See [current project governance](../../AGENTS.md).
