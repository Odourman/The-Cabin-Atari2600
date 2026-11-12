# Stella observer provenance

Stella 6.7.1, https://github.com/stella-emu/stella, pinned commit bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94. Stella is GPL-2.0-or-later; the included observer patch is a derivative of its source and follows that license. No Stella source is inserted into the Atari game ROM.

The patch supplies complete controller/console input sequences and reads raw RAM, CPU counters, completed TIA buffers and the SDL surface already submitted to render(). It adds no game RAM, timer or RNG writes and patches no game-ROM bytes. The canonical M6532 and EventHandler files were restored before this observer build.

Clean-application and exact patched-source hashes are recorded in evidence/observer-patch-verification.json. Actual executable identity is recorded in provenance.json and every native command record. System SDL/Pillow/py65 packages are build/test dependencies, not shipped game code.
