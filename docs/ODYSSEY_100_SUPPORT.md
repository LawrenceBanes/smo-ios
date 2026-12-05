# Odyssey 1.0.0 support status

## Verified input identity

The exact base-only extraction is Odyssey 1.0.0. Its `main`, `subsdk0`, and `sdk` NSO build IDs are respectively `3ca12dfaaf9c82da064d1698df79cda1`, `798c30e126697f2222cf843f78f5c140`, and `ae34e75d02925f4417b24499ad80c394`. A separate extraction from the same base XCI plus update NSP v393216 matches the existing 1.4.1 profile's three full module SHA-256 values. See `docs/NS2IOS_SHELL_INTEGRATION.md` for the extraction bug and its fix. User inputs and module files remain outside the repository.

## Existing 1.0.0 research

- Super Odyssey PC Recomp at `763aef805b0b62068ee7a2b29243882fcb28618a` explicitly supports both 1.0.0 and 1.4.1. Its code-generation project records the Switch load bases and version-specific patch sites. This is useful reverse-engineering evidence, but it is a native desktop static-recompilation runtime, not an iOS NSO-to-native rewrite or a compatible shader profile. No source was copied.
- OdysseyDecomp at `696db2ff5ed558b053c753de420504b8682f24b0` identifies itself as a 1.0.0 decompilation project and contains named 1.0.0 addresses. No license file was present in the checked-out tree; it is used for research only and no code was copied.
- SMO-Exlaunch-Base at `ae14c71c0b2be6687518e5492c4195328f43c553` provides Switch 1.0.0 mod-loader and NSO relocation context under GPL-2.0. It does not establish compatibility with this fork's Apple host calls, native rewrite, or Metal path. No source was copied.
- The pinned ns2ios-shell profile has Odyssey v393216 only. Its source-form shader route and Guest framework are a separate runtime architecture; it does not provide a ready-made 1.0.0 shader dataset for this app.

The IDs establish module identity only. They do not prove imports, relocations, HLE mappings, shader translation, hooks, memory layout, boot, or gameplay on iOS. The PC recomp's version-specific addresses cannot be used as native offsets without validating the corresponding code and calling conventions in this fork.

## Mission 05 implementation

The Odyssey profile now has exact `v0` and `v393216` rows. The local builder accepts an explicit `--version` or chooses base-only 1.0.0 versus an update-bearing 1.4.1 input, then rejects module sets outside the exact full SHA/build-ID registry. Version selection also controls the app display version, package row, shader-version row, and Odyssey-specific asset preparation. The 1.0.0 path retains the original RomFS and deliberately skips all 1.4.1 camera, haptic, HUD, glyph, and menu transformations.

The host now invokes the optional Odyssey hooks only for the exact 1.4.1 main build ID. The embedded Guest.framework loader adaptation resolves a signed framework image inside the app bundle; it does not load executable files from Documents. A game-free Xcode 27 workflow is prepared to build the pinned shell and upload only its shell ZIP as a short-lived Actions artifact.

The Linux packer at pinned ns2ios-shell commit `de7abe77c390d177e8052594d9f2bef29b902637` must receive the same exact v0 profile before it can package 1.0.0. Its upstream fallback derives profiles for unregistered builds, which is intentionally not accepted for this path. Shell integration, shader generation, external asset assembly, and a private IPA remain incomplete until the packer consumes the exact row and passes its shader/guest/package checks. The source-only profile tests pass; they do not demonstrate imports, relocation, boot, or gameplay compatibility.

## Mod compatibility path

No runtime executable loading from Documents is supported or planned. For local packaging-time mod support, an overlay must be applied to the owner's extracted RomFS before asset optimization, with a versioned manifest recording the base module IDs, source file hashes, overlay paths, and resulting asset hashes. Compiled ExeFS `subsdk` modules must be validated locally against the exact base build, module order, load addresses, relocations, imports, and allowed code/data ranges, then embedded into the app's signed native framework before signing. An unsigned module imported after installation must never be `dlopen`ed or mapped as executable code. Binary-only mod preservation also depends on whether the target module layout and supported patch format match the selected game build; source code is not required, but an exact compatible binary is.

## Validation status

Exact input IDs and module hashes are registered; Mission 04's base-only extraction and offline rewrite of all three modules remain the input baseline. Mission 05 adds exact version selection, an exact 1.0.0 profile, guarded optional hooks, the Guest.framework loader adaptation, and pinned local packer patches. The game-free Python suite passes 71 tests (11 skipped because they require macOS/Foundation); the repository audit passes. The local shell packer recognizes the v0 profile, rewrites all three modules, and splits 1.0.0 shaders into version-specific tables. The Metal-source translation stage has not completed: concurrent cache cleanup raised `FileNotFoundError` while deleting an already-staged shader output. No private IPA or external RomFS package has been assembled, and physical-device gameplay remains untested.

## Mod compatibility path

No runtime executable loading from Documents is supported or planned. For local packaging-time mod support, an overlay must be applied to the owner's extracted RomFS before asset optimization, with a versioned manifest recording the base module IDs, source file hashes, overlay paths, and resulting asset hashes. Compiled ExeFS `subsdk` modules must be validated locally against the exact base build, module order, load addresses, relocations, imports, and allowed code/data ranges, then embedded into the app's signed native framework before signing. An unsigned module imported after installation must never be `dlopen`ed or mapped as executable code. Binary-only mod preservation also depends on whether the target module layout and supported patch format match the selected game build; source code is not required, but an exact compatible binary is.

## Validation status

The 1.0.0 module IDs, clean base-only extraction, generic offline NSO rewrite, and corrected 1.4.1 extraction were confirmed from local private inputs. No 1.0.0 app profile, game-free shell compatibility change, private 1.0.0 IPA, external asset package, SideStore signing test, or physical-device gameplay test has been completed. The current Odyssey iOS build script requires Apple Silicon macOS and Xcode 27; this Linux host can run extraction and offline rewriting, but cannot finish the existing app's Xcode packaging route. Continue with the exact profile audit and shell-loader integration before attempting a 1.0.0 IPA.
