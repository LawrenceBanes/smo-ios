# Odyssey 1.0.0 support status

## Exact game identity

The verified base-only 1.0.0 modules are `main=3ca12dfaaf9c82da064d1698df79cda1`, `subsdk0=798c30e126697f2222cf843f78f5c140`, and `sdk=ae34e75d02925f4417b24499ad80c394`. The distinct 1.4.1 profile remains `v393216`; the exact build registry rejects unrecognized module hashes and IDs. The supplied base-only extraction and 1.4.1 merged extraction were already validated in Mission 04. Private input paths and file hashes are not stored in this repository.

## Implementation and packaging result

The Odyssey packager supports explicit `--version 1.0.0|1.4.1` and exact-build auto detection. The v0 path retains base RomFS and skips unverified 1.4.1 camera, haptic, HUD, glyph, and menu transformations. Optional Odyssey runtime hooks remain guarded to exact 1.4.1. This protects the vanilla 1.0.0 path while those enhancements remain unported.

For Mission 05, the pinned reference shell source is `xinerqu/ns2ios-shell` commit `de7abe77c390d177e8052594d9f2bef29b902637`; its recorded nxnative base is `b8604e3ce1289f0343482a5a404e58edecbedf92`. The game-free Xcode 27 workflow succeeded on [Actions run 47474217632](https://github.com/LawrenceBanes/smo-ios/actions/runs/47474217632), triggered by Odyssey source commit `ec6b9a47a75c7f0b73c7238554a43036f5405ffa`. Its artifact is only the generic shell ZIP. The public CI did not receive the game, keys, rewritten modules, game shaders, external RomFS, or final IPA.

The pinned Linux packer accepted v0, completed offline rewriting for all three modules, generated version-specific shader tables, translated 27,210 shaders into MSL source, built an arm64 `Guest.framework`, and assembled an unsigned IPA. The IPA embeds an identity for the matching external image. The external asset is private and separate from the app. Public source changes include the exact profile registration utility, packer patch, and game-free shell workflow; no private game-derived files are committed.

The private package contains a separately staged `assets-1.0.0/romfs.img`. Copy that image in Files to `On My iPhone > Super Mario Odyssey > Documents/romfs.img`. `UIFileSharingEnabled` and `LSSupportsOpeningDocumentsInPlace` are enabled. Startup checks the image structure and the embedded RomFS identity, rejecting a different version before loading the game.

The package has `com.odyssey.ios`, app version `1.0.0`, FPS display enabled, frame generation off, iCloud disabled, and a 466:215 landscape aspect for the 2796×1290 preset. Its minimum OS is iOS 26.0. Shader translation ran on Linux with the pinned existing toolchain, but Metal compilation did not: the MSL image is embedded and the phone must compile its shaders on first launch. First-launch compile duration has not been measured.

To reproduce the local pack stage after obtaining the public game-free shell and applying `tools/apply_ns2ios_packer_patch.py`, prepare the exact v0 row with `tools/prepare_ns2ios_profile.py`, then set the local `DOTNET_ROOT`, `NXN_TOOLS`, `NXN_SHADER_CACHE`, `SPIRV_CROSS`, and `PATH` for the pinned toolchain. Run the reference `scripts/nxn_pack.py` with the extracted game directory, local `prod.keys`, `-p v0`, and these pack-only settings: `NXN_EXTERNAL_ROMFS=1 NXN_BUNDLE_ID=com.odyssey.ios NXN_APP_VERSION=1.0.0 NXN_SHOW_FPS=1`. Keep the output path and all generated work outside the public checkout. The generated `romfs.id` ties the app to the image size/index identity; the accompanying private manifest additionally records the full RomFS SHA-256.

## Signing and test status

The Xcode workflow's intermediate shell is ad hoc signed with the Increased Memory Limit entitlement and checks that it is present. The local packer modifies and reassembles the app as an unsigned IPA, removes its prior signature, and the final ZIP has no `_CodeSignature` or provisioning profile. The entitlement declaration exists in source, but the final IPA cannot carry a signature-embedded entitlement. Whether SideStore's free-team signing supplies or preserves Increased Memory Limit is untested. Mission 05 was signed by the user through SideStore and launched the native host; its A16 BC-texture gate stopped startup before guest execution. The Mission 06 replacement has not been signed, installed, or tested on-device.

This is an experimental first-boot candidate, not a claim that Odyssey reaches gameplay. It uses the generic shell runtime, so compatibility of Odyssey-specific touch, audio, HUD, swipe-camera, save, and menu behavior with this shell package remains unverified. The source profile and offline rewrite demonstrate package preparation only. Phone logs should be collected for loader, RomFS identity, shader translation/cache, memory-limit, and first runtime failures.

## Existing 1.0.0 references

- Super Odyssey PC Recomp at `763aef805b0b62068ee7a2b29243882fcb28618a` records 1.0.0 and 1.4.1 identities and version-specific patch sites. It is a desktop static recompilation project, not an iOS runtime; no source was copied.
- OdysseyDecomp at `696db2ff5ed558b053c753de420504b8682f24b0` contains 1.0.0 reverse-engineering notes; no license was found and no code was copied.
- SMO-Exlaunch-Base at `ae14c71c0b2be6687518e5492c4195328f43c553` is GPL-2.0 Switch mod-loader context. It does not establish compatibility with the iOS rewrite or runtime; no source was copied.

The module IDs do not prove gameplay, full import coverage, or mod compatibility. Binary-only mods are a future packaging-time path: RomFS overlays and compiled ExeFS modules must be validated against the selected exact version and embedded in the signed app before installation. Runtime execution of unsigned files from Documents is not supported.

## Mission 06 A16 texture path

The Mission 05 A16 launch refusal was in the pinned game-free shell, before guest execution. Mission 06 adds the MIT-licensed `no-bc` runtime fallback from `mianmuhammadse/nxnative` commit `8791cb97ff2770ad2aca08d4df707248b44feb4b` to the shell patch. The public Xcode 27 workflow applies it only after verifying shell commit `de7abe77c390d177e8052594d9f2bef29b902637`.

The base-only 1.0.0 RomFS scan found BC1, BC3, BC4, BC5, and BC7. BC1/3 use ASTC4x4 transcode on upload, BC4/5 use the no-BC decode path, and BC7 can use CPU decompression. The existing app settings, Guest.framework loader, shell shader chain, exact 1.0.0 profile, and external RomFS identity are preserved. The original RomFS and shader inputs are not converted, so the Mission05 `RomFS.img`, shader image, and matching `romfs.id` remain the inputs; no bulk asset transfer is required.

Linux validation passed 50 synthetic BC decode checks and 504 CPU ASTC core checks. The Apple Silicon Xcode 27 workflow passed those checks, a 22-check GPU transcoder comparison, hardware ASTC decode checks, the unsigned shell build, and its game-free artifact audit: [Actions run 47484115254](https://github.com/LawrenceBanes/smo-ios/actions/runs/47484115254), source commit `391db67da7d8e6091ce4fcbe59dcc658f07e775e`. The source audit also passed. The private Linux pack completed from that artifact using the already validated base-only modules, MSL shader image, and RomFS image. The replacement IPA has an arm64 host and embedded arm64 Guest.framework, bundle ID `com.odyssey.ios`, and embedded 1.0.0 RomFS identity. The archive is unsigned and has no provisioning profile or signature; the Increased Memory Limit entitlement is not carried by the final IPA. Its 5,505,318,669-byte external `romfs.img` is unchanged, so no offline texture conversion or second asset transfer is needed if that image is still in the app's Documents folder. Otherwise copy the existing image from the private Mission 05 assets folder again. The shader image is still MSL source, so iPhone Metal shader compilation remains a first-launch cost. The replacement has not been installed or rendered on the iPhone; A16 texture display, memory headroom, guest boot, and gameplay remain unverified.
