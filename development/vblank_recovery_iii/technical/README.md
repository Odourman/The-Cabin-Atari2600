# Technical archive reconstruction

Whole archive (4,225,699 bytes) is also directly available on [Drive](https://drive.google.com/file/d/1uvuRQ9Nnf97SlELx2Srbfz_SKbE_ZI6L/view). GitHub transfer required three byte-exact parts. Join in numeric order:

```sh
cat VBLANK_OPT_III_TECHNICAL.zip.part01 VBLANK_OPT_III_TECHNICAL.zip.part02 VBLANK_OPT_III_TECHNICAL.zip.part03 > VBLANK_OPT_III_TECHNICAL.zip
sha256sum VBLANK_OPT_III_TECHNICAL.zip
```

Expected SHA-256 `e632e81528b52150502bdf9025ea42499011bdc3c64359a772a7db1616f1dad5`.

Part 01: 1,500,000 bytes, `278f6c409bf01c120a0aeef6d955619468f56ee25369770502b36f88aa5931d5`.
Part 02: 1,500,000 bytes, `9ddcb1e0b3cc348da0520e3860b1961905a1ab2a9942751c185164f5bee26115`.
Part 03: 1,225,699 bytes, `83ce8a9fd5f99f3a82608d654ac873a3efbf9b66dfe3e4152d7f24cdd9b1c06e`.

All three uploaded Git blob identities match independently calculated local Git object hashes. Gameplay movies are directly mirrored under video/. Large raw archives remain in Drive with hash/size index in PACKAGE_IDENTITIES.json and links in DELIVERY.md. No promotion.
