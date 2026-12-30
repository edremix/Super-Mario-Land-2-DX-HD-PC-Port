# Source, license and artifact provenance

## Public source chain

| Component | Exact source | Notes |
| --- | --- | --- |
| GB recompiler | [`mstan/gbrecompiled@743f52e73ec5cc90478b3591632406ac7764b45c`](https://github.com/mstan/gbrecompiled/tree/743f52e73ec5cc90478b3591632406ac7764b45c) | Project generator and upstream runtime tree. |
| Runtime dependency | [`RetroPortingToolKit/rbengine@28a2a472986a7d692d0378a22e756b0936413507`](https://github.com/RetroPortingToolKit/rbengine/tree/28a2a472986a7d692d0378a22e756b0936413507) | Declared submodule revision. |
| Port runtime overlay | [`source-build/patches/gbrecompiled-runtime.patch`](source-build/patches/gbrecompiled-runtime.patch) and `source-build/runtime-additions/` | Project-authored common runtime changes, applied after the pinned upstream checkout. |
| Port features | [`achievements/source/features`](achievements/source/features) | Project-authored achievements, save transfer and mobile bridge integration. RecompAchievements SDK provenance and license are recorded in its `third_party/RecompAchievements` directory. |
| Launcher and settings | [`launcher/`](launcher) | Project-authored Windows launcher/settings source. |
| Android host overlay | [`android-overlay/SML2_DX/`](android-overlay/SML2_DX) | Project-authored Android host/activity and ROM-import glue. |
| Game-specific dispatch metadata | [`source-build/configs/SML2_DX_dispatch.toml`](source-build/configs/SML2_DX_dispatch.toml) | Runtime-confirmed dispatch seed metadata; no machine code or ROM bytes. |

The build scripts pin CMake 4.4.5, Ninja, LLVM-MinGW 20261104-ucrt-x86_64, SDL2 commit `5d249570393f7a37e037abf22cd6012a4cc56a71`, zlib commit `51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf`, JDK 17, Gradle 8.7, Android build tools 34 and NDK `26.3.11579264`. Toolchain acquisition and the exact binary hashes for all external SDK/toolchain downloads are not yet locked by this source repository.

## License and origin review

- The project-authored launcher, runtime patch, Android host overlay, feature integration and build scripts are included as source. Their individual files do not yet all carry SPDX identifiers or an explicit project license; that licensing gap is open.
- The pinned upstream repositories and the bundled RecompAchievements/rcheevos/cJSON components retain their upstream license files. Check each component's included license before redistribution.
- The legacy Windows DLL byte and source-package evidence is now recorded in [WINDOWS-DLL-PROVENANCE.md](WINDOWS-DLL-PROVENANCE.md). The historical package is still not established as a complete reproducible build from this source branch.
- No ROM, save file, generated game C/C++, compiled game executable, APK, SDK binary, or user-specific path is included in this source branch. The ROM hashes used by the local generator are documented separately in `ROM-CHECKSUMS.md`; the ROM itself remains user-supplied.

## Existing release artifacts

These are historical binaries; the new source branch is not their build commit. Do not treat the hashes as proof of a reproducible build until a clean build is tied to a source commit and its external toolchain manifest.

| Existing release | Asset | SHA-256 | Source relationship |
| --- | --- | --- | --- |
| [`v2.4.3`](https://github.com/edremix/Super-Mario-Land-2-DX-HD-PC-Port/releases/tag/v2.4.3) | `Super-Mario-Land-2-DX-HD-PC-Port-2.4.3-Windows-x64-Portable-static-fix-release.zip` | `4af971a6293f68f8e4b0467cac915216c4b3655376596b5bfd90caf8233c4b89` | Historical binary; not rebuilt from this source branch. |
| [`v2.4.3`](https://github.com/edremix/Super-Mario-Land-2-DX-HD-PC-Port/releases/tag/v2.4.3) | `Super-Mario-Land-2-DX-HD-PC-Port-2.4.1-Android-arm64-ROM-free.apk` | `8f21a23276e671ab547b76891041e504a5f6bdf9dad98c6c3170072083cb7fab` | Historical binary; not rebuilt from this source branch. |


## Additional permission and provenance evidence

Matthew Stanley confirmed in [issue #14](https://github.com/mstan/SuperMarioLand2Recomp/issues/14#issuecomment-8208424070) that his original contributions at the pinned `mstan/gbrecompiled` revision may be modified and redistributed under MIT, and requested inclusion of the complete license text. The response also supplies exact MSYS2 package versions and build-recipe commits for ANGLE, GCC runtimes, zlib, SDL2 and winpthreads. Toruzz stated in [issue #7](https://github.com/toruzz/SuperMarioLandDX/issues/7#issuecomment-8194560738) that his own authored contributions to both DX hacks may be treated as CC0/public-domain-equivalent for this purpose, with attribution appreciated. Neither statement grants rights in Nintendo-owned material. The [DLL inventory](WINDOWS-DLL-PROVENANCE.md) records source-package hashes and component limits.

## Separate future engine evaluation

Stanley recommends [`mstan/gbcllr`](https://github.com/mstan/gbcllr) for future builds. The checked repository snapshot is commit [`f12ed423479a2338bb50cae580bd357392c1c56f`](https://github.com/mstan/gbcllr/commit/f12ed423479a2338bb50cae580bd357392c1c56f); its original code is MIT according to the [license at that revision](https://github.com/mstan/gbcllr/blob/f12ed423479a2338bb50cae580bd357392c1c56f/LICENSE). Migration is a separate technical, license, build, and compatibility review and is not included in the current DX 2.0 upgrade.
