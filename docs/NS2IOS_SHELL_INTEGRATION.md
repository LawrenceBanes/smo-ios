# ns2ios-shell integration baseline

## Pinned public sources

- Odyssey fork baseline: `LawrenceBanes/smo-ios` feature branch `ns2ios-integration`.
- Reference shell: [`xinerqu/ns2ios-shell`](https://github.com/xinerqu/ns2ios-shell), commit `de7abe77c390d177e8052594d9f2bef29b902637`, MIT.
- Runtime used by that shell: [`seedds/nxnative`](https://github.com/seedds/nxnative), shell base commit `b8604e3ce1289f0343482a5a404e58edecbedf92`, MIT.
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

The reference packer failed to pair an XCI base with an update NSP: it only probed an XCI when no NSP family had been found, even when the update family had no base. `tools/patches/ns2ios-xci-update-pair.patch` fixes only that scanner behavior. It still runs the ordinary extraction, package, and integrity checks. Apply it only to the pinned clean checkout with:

```sh
python3 tools/apply_ns2ios_packer_patch.py /path/to/ns2ios-shell
```

## Privacy boundary

The Apple Silicon CI job builds only the generic shell and redistributable tooling. Game files, keys, rewritten modules, shaders derived from a game, and completed game-bearing IPAs stay outside the source checkout and do not enter public Actions artifacts, logs, caches, or releases. The public artifact must be audited before reuse. The private AWS workflow remains an existing fallback and is not part of this local packaging route.

## Current validation state

The public shell artifact was downloaded and inspected locally: it contains one app, placeholder resources and fonts, with no `Frameworks/Guest.framework`, RomFS, MSL, AOC, Odyssey title-ID paths, or game-bearing files. Its SHA-256 and the local input validation result stay in the private build record, not this public document.

The reference packer extracted the supplied XCI + update as title `0100000000010000` at `v393216`. The Odyssey fork’s exact-build gate then rejected the merged modules because their build IDs do not match the three IDs registered for its 1.4.1 profile. The packer offers a derived-profile route for unregistered builds; it was stopped before rewriting completed or shader work began. That route is not accepted for this Odyssey build because it would drop the fork’s exact-build assumptions. No IPA was assembled and no game-derived output was uploaded.

The next required input is a base dump and 1.4.1 update whose merged `main`, `subsdk0`, and `sdk` match the Odyssey fork’s registered build IDs. Once supplied, the exact-build gate must pass before further integration or packaging. Physical-device gameplay and SideStore entitlement preservation remain untested.

## Increased Memory Limit and SideStore

Apple describes `com.apple.developer.kernel.increased-memory-limit` as an entitlement that can raise the memory limit on supported devices. SideStore issue [#1616](https://github.com/SideStore/SideStore/issues/1616) reports that SideStore 0.7.0 with a free Apple ID omitted it from the installed profile, while the same app retained it through AltStore or Xcode. The issue also records a device-side workaround involving an App ID capability and reimport, but does not establish behavior for every SideStore version or signing account. The unsigned Odyssey IPA has not been built or installed, and no SideStore/free-team compatibility is claimed.
