# SML2 DX: level-entry static dispatch candidate (issue #2)

**Status: the save-slot and level-transition crashes are fixed in the rebuilt Windows candidate. All five observed bank/address targets are present in generated native dispatch code, and the packaged executable hash matches the verified rebuild. The user confirms gameplay continues beyond the first level, Tree and Pumpkin levels run, and save states save and load. An existing-save import was not tested because the provided save folder was unavailable.** The 2.4.2 portable binary's exact generator input is not independently established.

Two Windows reports reach `[STATIC] dispatch fallback at 029:6642` when entering a level. The number `029` is hexadecimal, so the bank is **41 decimal**, not 29 decimal. The launcher intentionally sets `GBRECOMP_STRICT_STATIC=1`; the runtime exits rather than silently interpreting untranslated code. Leave strict-static enforcement enabled.

The published ROM-free 2.4.1 source archive (SHA-256 `61ce09ba343d22b61bb6453f2090e9dc1e77f613e173e6267ab58e2a39831e60`) establishes that the generated bank switch for address `0x6642` in `SML2_DX_dispatch_chunk_3.c` lacks case 41. The adjacent generated entry addresses in bank 41 are `0x6641` and `0x6644`: the reported entry lies within a three-byte instruction on another path. A function for that address in another bank is not a valid substitute. Merely adding a switch case or jumping to the neighboring address would be unsafe.

## Regenerate in the existing full local project

`main` contains a runtime/source overlay, not the complete matching local recompiler checkout or all generated SML2 DX C files. Use the existing full local project and its normal ROM-free Windows build pipeline, not the partial GitHub overlay as a standalone checkout.

1. Start from the exact private SML2 DX build whose SHA-256 is `1dd604a91b9ee99ef381cc795da3ae28c72d04ba9de78b355df829e56ce49c46` (1,048,576 bytes). Keep the ROM private; do not upload, attach, or commit it.
2. Save existing working data and build to a fresh directory. Preserve all existing generator settings, source patches, entry points, bank/overlay configuration and ROM-free external-ROM loading. Add `--add-entry-point 0x29:6642` to the existing **SML2_DX** regeneration invocation; alternatively merge (not replace) the one target in `tools/sml2-dx-dispatch-misses.toml` into the game's existing dispatch-miss manifest. The archived generator reads a config's `[options] dispatch_misses` path or a sibling `dispatch_misses.toml`; a manual TOML entry `[entry_points] bank_41 = [0x6642]` can also be merged into existing entries. Do not copy the SML2 DX seed to the other Mario game.
3. Run this coverage check on the newly generated ROM-free source directory, before recompiling and packaging:

   ```powershell
   python tools/check_static_dispatch.py 'C:\path\to\fresh\gbrecompiled\output\SML2_DX'
   ```

   Exit `0` confirms the exact bank/address has one emitted native dispatch case. Exit `1` means coverage is missing/ambiguous, exit `2` means input/checker failure. Stop on any nonzero exit; do not patch generated function bodies by guessing instructions. The checker deliberately does not claim that coverage alone fixes gameplay. It also accepts the existing ROM-free source ZIP directly, which should fail for the archived missing entry.
4. Rebuild the native game executable from the corrected generated code, reapply/preserve the project's ROM-free external loader and current 2.4.2 runtime/launcher/settings changes, and use only that fresh executable in a new isolated portable payload. Confirm the new payload's binary hash matches the verified rebuild, and that no ROM bytes or user data are packaged. The packaged build (not only a headless local runtime) must be tested through `Launch.exe`, with strict static still enabled.
5. In a separate data directory, use default controls with cheats, rewind, fast-forward off. Start a new game and enter Tree and Pumpkin levels, plus another distinct level; play, exit, reenter, save/reload. Repeat from an isolated copy of an existing save if available, without changing its original. Review each fresh `Game.log` for dispatch fallbacks/interpreter entries and require no such failures. If another target is reported, validate the address and bank rather than blindly adding all possible targets. Verify Windows gameplay, save handling, launch settings and package ROM-free checks before publishing or responding as fixed; Android is a separate build/test step.

## ROM-free regression tests

```powershell
python tests/test_static_dispatch.py -v
$env:GBRECOMP_TEST_BINARY = 'C:\path\to\matching\gbrecomp.exe'
python tests/test_static_dispatch.py -v
```

The optional integration regression compiles an original synthetic test image with a three-byte instruction and an overlapping alternate entry, first unseeded, then with the manual entry argument and with a dispatch-miss manifest. It verifies that the target is actually present in the generated bank switch, the original entry is retained, and other-bank matches do not pass the checker. It does not contain game code, assets, or a copied game ROM. The tests passed with the recompiler built from Eddie's official 2.4.1 source archive on Linux. No Windows gameplay test or real-ROM generation was performed here; do not mark issue #2 resolved until step 5 succeeds.

## Verified Windows candidate

The prior `dispatch_misses` path resolved against the branch folder and omitted the full SML2 DX manifest. The corrected local regeneration points to the existing complete manifest. Exact native dispatch cases were verified for `001:4672`, `002:4000`, `00F:682D`, `00F:6B8B`, and `029:6642`. The fresh `SML2_DX.exe` SHA-256 is `FC5E18A17975FAF295127EC0F887AFA94B8E19AB9F6FB112C4AAE5445EB2E16C`.

The packaged candidate launched with the user's matching local ROM and reached gameplay. User testing confirms continued play after the first level, Tree and Pumpkin gameplay, and successful save-state save/load. A clean ROM-free package was prepared with no `.gb`, `.gbc`, `.sav`, `.srm`, `.state`, or `Game.log` files and with the local `rom.cfg` omitted. No ROM or save data was uploaded. Existing-save import remains unverified because the referenced save folder was unavailable.


## v2.4.3 Witch-boss follow-up

- The newly attached Windows `Game.log` ended at strict-static fallback `002:5398` after the Witch boss. The local matching ROM has opcode `C9` (`RET`) at bank 2/address `0x5398`, so it is an instruction-boundary entry seed.
- Added `0x02:0x5398` to the SML2 manifest. Also made the prior one-off seeds `0x29:0x6642` and `0x0F:0x682D` permanent in the build manifest so clean regeneration covers all six observed targets.
- Regenerated from the local ROM in ignored local output and rebuilt the Windows executable. `check_static_dispatch.py` passed all six exact bank/address cases. The Python static-dispatch suite passed all five tests; its optional generator integration test passed when `GBRECOMP_TEST_BINARY` was set to the matching local generator.
- The isolated portable package hash matches the rebuilt `SML2_DX.exe`; `Launch.exe --check` passed with a locally supplied matching ROM. The package scan found no ROM or save files.
- A fresh packaged launch created a boot log through CGB initialization but did not remain open for interactive gameplay. The Witch-boss path and the Android build/device were therefore not verified in this follow-up. Do not mark the new post-boss report fixed or publish a release until that gameplay path is confirmed.
