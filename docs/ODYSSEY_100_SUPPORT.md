# Odyssey 1.0.0 support status

## Verified input identity

The exact base-only extraction is Odyssey 1.0.0. Its `main`, `subsdk0`, and `sdk` NSO build IDs are respectively `3ca12dfaaf9c82da064d1698df79cda1`, `798c30e126697f2222cf843f78f5c140`, and `ae34e75d02925f4417b24499ad80c394`. A separate extraction from the same base XCI plus update NSP v393216 matches the existing 1.4.1 profile's three full module SHA-256 values. See `docs/NS2IOS_SHELL_INTEGRATION.md` for the extraction bug and its fix. User inputs and module files remain outside the repository.

## Existing 1.0.0 research

- Super Odyssey PC Recomp at `763aef805b0b62068ee7a2b29243882fcb28618a` explicitly supports both 1.0.0 and 1.4.1. Its code-generation project records the Switch load bases and version-specific patch sites. This is useful reverse-engineering evidence, but it is a native desktop static-recompilation runtime, not an iOS NSO-to-native rewrite or a compatible shader profile. No source was copied.
- OdysseyDecomp at `696db2ff5ed558b053c753de420504b8682f24b0` identifies itself as a 1.0.0 decompilation project and contains named 1.0.0 addresses. No license file was present in the checked-out tree; it is used for research only and no code was copied.
- SMO-Exlaunch-Base at `ae14c71c0b2be6687518e5492c4195328f43c553` provides Switch 1.0.0 mod-loader and NSO relocation context under GPL-2.0. It does not establish compatibility with this fork's Apple host calls, native rewrite, or Metal path. No source was copied.
- The pinned ns2ios-shell profile has Odyssey v393216 only. Its source-form shader route and Guest framework are a separate runtime architecture; it does not provide a ready-made 1.0.0 shader dataset for this app.

The IDs establish module identity only. They do not prove imports, relocations, HLE mappings, shader translation, hooks, memory layout, boot, or gameplay on iOS. The PC recomp's version-specific addresses cannot be used as native offsets without validating the corresponding code and calling conventions in this fork.

## Current implementation boundary

This repository still supports only exact 1.4.1 in the app packager. `tools/odyssey_assets.py` accepts only the registered 1.4.1 module hashes; `tools/odyssey.py` always selects update v393216 and sets the app version to 1.4.1; the game profile contains only v393216 shader metadata; and Odyssey-specific cuts in `dm/tools/patch_nso.py` are keyed to the 1.4.1 main build ID. A base-only 1.0.0 dump now extracts correctly through the patched reference packer, but it is intentionally rejected by the app packager until an exact 1.0.0 runtime profile exists.

The generic offline NSO rewriter was run against all three extracted 1.0.0 modules. It produced native-rewrite images and fixup/site metadata without failing (0 cuts in main, 0 in subsdk0, 135 SDK service gates). This proves the generic parser/rewriter can process these NSOs. It does not prove the iOS loader can link them, that required imports resolve to valid HLE implementations, that runtime callbacks are compatible, or that the game boots. No title-specific 1.0.0 patch was applied.

Do not derive a profile from unknown module IDs or reuse 1.4.1 shader tables, cuts, HUD transforms, memory settings, or hook addresses for 1.0.0. The next implementation gate is to build an offline, exact-build compatibility inventory for all three 1.0.0 NSOs: segment ranges and relocations, imports/exports resolved by the current host, every title-specific HLE/hook guard, and shader input/output coverage. The generic rewrite output alone is not ready to package. Then add a separate profile with only individually verified boot-safe behavior. Optional display, menu, camera, and feedback hooks must remain off until each has 1.0.0 guards and regression evidence.

## Mod compatibility path

No runtime executable loading from Documents is supported or planned. For local packaging-time mod support, an overlay must be applied to the owner's extracted RomFS before asset optimization, with a versioned manifest recording the base module IDs, source file hashes, overlay paths, and resulting asset hashes. Compiled ExeFS `subsdk` modules must be validated locally against the exact base build, module order, load addresses, relocations, imports, and allowed code/data ranges, then embedded into the app's signed native framework before signing. An unsigned module imported after installation must never be `dlopen`ed or mapped as executable code. Binary-only mod preservation also depends on whether the target module layout and supported patch format match the selected game build; source code is not required, but an exact compatible binary is.

## Validation status

The 1.0.0 module IDs, clean base-only extraction, generic offline NSO rewrite, and corrected 1.4.1 extraction were confirmed from local private inputs. No 1.0.0 app profile, game-free shell compatibility change, private 1.0.0 IPA, external asset package, SideStore signing test, or physical-device gameplay test has been completed. The current Odyssey iOS build script requires Apple Silicon macOS and Xcode 27; this Linux host can run extraction and offline rewriting, but cannot finish the existing app's Xcode packaging route. Continue with the exact profile audit and shell-loader integration before attempting a 1.0.0 IPA.
