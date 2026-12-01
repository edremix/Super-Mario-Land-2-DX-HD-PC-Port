# Release 2.3 — save game import and export

## Save game import/export — new in 2.3

Windows: **F10 / Escape → Save games** (German: **Spielstände**). Android: **Menu → Save games** in the local Android edition. Export a **.smlsave checkpoint** to preserve this exact game moment, then import it to resume. Checkpoints require the same game, platform and compatible build; they are not a universal emulator save format.

Every import first writes an automatic recovery checkpoint to **User Data / Save Backups**. Windows users can import that backup directly. Android offers **Export latest backup** to copy it out of app storage. A failed backup prevents import. Damaged or incompatible checkpoints leave current progress unchanged.

**Super Mario Land 2 DX** also imports/exports **8,192-byte .sav battery files** for normal game progress, including Windows ↔ Android transfer. A .sav import restarts the machine. Raw .sav files do not identify their game: select a matching DX save. The first Super Mario Land has no original battery saving and uses checkpoints.

Settings and touch/controller layouts are kept separately. Imported state clears rewind history. See [the full save guide](docs/SETUP.md). Fresh physical Android document-picker testing remains outstanding; both APK builds and native transfer tests passed.

Windows downloads are ROM-free only. Supply your own exact matching DX ROM. No Android APK or ROM-included installer is uploaded. Prior experimental compatibility and licensing/provenance limits remain documented.

## SHA-256

```text
d2237a55333012849aa18f59def4744ec5e81087e2532e5bbca51361083eceb2  Super-Mario-Land-2-DX-2.3-ROM-Free.zip
5f86410de9f351974768308f5dbd95277c4ec2fc1cf5110bf302a244da405fd6  Super-Mario-Land-2-DX-2.3-Windows-Without-ROM.exe
457e5fc568f7b79601e51caa5bfcb631ea0e427955133603a14af5cb885d1282  Super-Mario-Land-DX-Ports-2.3-Source.zip
a6fc5aaa233debc14b4b99c1b208c3354abd66829f8023fe6e733178b6743981  Super-Mario-Land-2-DX-2.3-English-Documentation.zip
```
