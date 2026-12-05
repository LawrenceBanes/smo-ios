# ns2ios-shell integration baseline

## Pinned public sources

- Odyssey fork baseline: `LawrenceBanes/smo-ios` feature branch `ns2ios-integration`.
- Reference shell: [`xinerqu/ns2ios-shell`](https://github.com/xinerqu/ns2ios-shell), commit `de7abe77c390d177e8052594d9f2bef29b902637`, MIT.
- Runtime used by that shell: [`seedds/nxnative`](https://github.com/seedds/nxnative), shell base commit `b8604e3ce1289f0343482a5a404e58edecbedf92`, MIT.
- Odyssey 1.0.0 research: [`super-odyssey-pc-recomp`](https://github.com/Simon3Sarkis/super-odyssey-pc-recomp), commit `763aef805b0b62068ee7a2b29243882fcb28618a`, MIT; [`OdysseyDecomp`](https://github.com/MonsterDruide1/OdysseyDecomp), commit `696db2ff5ed558b053c753de420504b8682f24b0` (no license file found in the checkout; research only, no code copied); [`SMO-Exlaunch-Base`](https://github.com/CraftyBoss/SMO-Exlaunch-Base), commit `ae14c71c0b2be6687518e5492c4195328f43c553`, GPL-2.0.
- The shell’s recorded build and packer compatibility is available in [public Actions run 47418697859](https://github.com/xinerqu/ns2ios-shell/actions/runs/47418697859). The run succeeded on the `xcode-27` Shell job and published a 22.6 MB `shell` artifact plus a separate Windows tools artifact. This is public game-free tooling, not a game build.

## Architecture reviewed

The reference shell is a source overlay over `nxnative`, rather than an independent runtime. It builds a game-free iOS app, then its local packer extracts NSP/XCI files, rewrites NSOs, makes a segments-only `Frameworks/Guest.framework/Guest`, converts shaders to Metal source or libraries, and assembles the app. Its loader reads module images from the embedded framework. The shell can compile Metal source on first launch and keeps RomFS and shader data under the app’s persistent `Documents/ns2ios/games/<title ID>/` folder. Its UI and packaging conventions are the generic library shell.

At the module-section boundary, the Guest ABI appears compatible: the reference writer emits the `__dm<module>x0`, `__DM<module>W,__img`, and `__dm<module>x1` sections on 16 KiB boundaries, matching the Odyssey loader’s existing embedded-image contract. The necessary loader change is to resolve those sections from the loaded Guest framework’s Mach-O header instead of `_mh_execute_header`; this is a focused source port, not a new guest ABI. Rewritten module images and their fixup/gate metadata must still pass the exact Odyssey build checks.

RomFS already has a compatible external location shape: both paths use `Documents/ns2ios/games/<title ID>/romfs.img`. The reference app also verifies imported game identity and keeps saves in persistent Documents. The Odyssey fork has its own image identity checks and save handling, which must remain in place.

Shader translation is not byte-for-byte interchangeable. The Odyssey 1.4.1 profile expects chain `16260256abdc`; the pinned shell source computes `0f063e3b05cb` from its different translator/tool lock. Its packer writes the chain directory and the shell resolves it at run time, while the Odyssey host currently uses its profile’s compiled chain. So existing Odyssey libraries cannot simply be copied into a shell build: source-form shaders need to be regenerated with the pinned packer and the chain-resolution change ported into the Odyssey runtime before testing.

The Odyssey fork has a different iOS app and a smaller, older `loader.c`; its current game build embeds the rewritten modules into the app executable. The Odyssey app already has a `Documents/ns2ios/games/<title ID>/romfs.img` path, but that does not by itself make the reference shell’s Guest framework, shader source compilation, or generic launcher compatible. The reference overlay’s patches conflict with or target files absent from this fork, including the loader, app entry point, and shader/runtime files. No overlay was copied wholesale. The reference packer also assigns `org.nxnative.<title ID>` and sets FPS display off; it does not expose the Odyssey fork’s `com.odyssey.ios` identity and device-preset settings, so using its output as-is would not preserve this app’s update identity or requested build configuration.

Both repositories identify `nxnative` as their runtime source, but the reference shell’s pinned base is a separate root commit in the fetched history, while the Odyssey provenance names an older snapshot whose object is no longer fetchable from the current upstream remote. A common Git ancestor could not be established. Compatibility was therefore checked at the source and ABI boundaries, not inferred from repository names.

The reference profile lists Odyssey `0100000000010000`, update `v393216`, with modules `main`, `subsdk0`, and `sdk`; its profile notes that some Odyssey values have not been measured. This documents packer support, not compatibility with the Odyssey fork’s exact-build hooks or a device-tested IPA.

## Local packer correction

Two independent extraction defects were confirmed against a clean base-only extraction and an XCI + update extraction. First, an update NSP created a title family with no base, which prevented the scanner from probing and pairing the XCI. Second, after pairing, the packer reused that XCI probe extraction even when an update was selected, so it labelled the unpatched base modules as `v393216` and skipped the actual base + update merge. With no update package, it also selected the profile's update by default for an XCI.

`tools/patches/ns2ios-xci-update-pair.patch` corrects the scanner, selects `v0` when no update is present, and only reuses a probe extraction for a base-only selection. Explicitly selecting a missing update still fails. The normal `nx_extract` merge and module integrity checks remain enabled. On the supplied inputs, the base-only extraction resolved to the known Odyssey 1.0.0 module identities (`main=3ca12dfaaf9c82da064d1698df79cda1`, `subsdk0=798c30e126697f2222cf843f78f5c140`, `sdk=ae34e75d02925f4417b24499ad80c394`), and the patched XCI + update extraction matched all three exact 1.4.1 hashes already registered by this port. Private input hashes and logs are kept in the local Mission 04 report.

Apply the patch only to the pinned clean checkout with:

```sh
python3 tools/apply_ns2ios_packer_patch.py /path/to/ns2ios-shell
```

## Privacy boundary

The Apple Silicon CI job builds only the generic shell and redistributable tooling. Game files, keys, rewritten modules, shaders derived from a game, and completed game-bearing IPAs stay outside the source checkout and do not enter public Actions artifacts, logs, caches, or releases. The public artifact must be audited before reuse. The private AWS workflow remains an existing fallback and is not part of this local packaging route.

## Current validation state

The public shell artifact was downloaded and inspected locally: it contains one app, placeholder resources and fonts, with no `Frameworks/Guest.framework`, RomFS, MSL, AOC, Odyssey title-ID paths, or game-bearing files. Its SHA-256 and the local input validation result stay in the private build record, not this public document.

The earlier Mission 03 rejection was caused by the packer reusing the XCI probe extraction instead of applying the update; it was not evidence of a bad update or mismatched user input. After the extraction fix, the merged 1.4.1 modules pass this fork's registered exact-build hashes. Base-only 1.0.0 extraction is also identified correctly. This is extraction validation only: the Odyssey app still has no 1.0.0 game profile, shader tables, or verified runtime-hook mapping. No IPA has been built for either profile through the shell integration, and physical-device gameplay and SideStore entitlement preservation remain untested.

For the current 1.0.0 support boundary and the work still required before an IPA build, see [Odyssey 1.0.0 support status](ODYSSEY_100_SUPPORT.md).

## Increased Memory Limit and SideStore

Apple describes `com.apple.developer.kernel.increased-memory-limit` as an entitlement that can raise the memory limit on supported devices. SideStore issue [#1616](https://github.com/SideStore/SideStore/issues/1616) reports that SideStore 0.7.0 with a free Apple ID omitted it from the installed profile, while the same app retained it through AltStore or Xcode. The issue also records a device-side workaround involving an App ID capability and reimport, but does not establish behavior for every SideStore version or signing account. The unsigned Odyssey IPA has not been built or installed, and no SideStore/free-team compatibility is claimed.
