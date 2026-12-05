# A16 BC texture fallback

## Exact source and scope

The installed Mission 05 host stopped in its explicit capability gate before guest code ran. In the pinned game-free shell (`xinerqu/ns2ios-shell` commit `de7abe77c390d177e8052594d9f2bef29b902637`), `dm/ios/Sources/main.m` rejects a Metal device without `supportsBCTextureCompression`; `dm/gfx/nvn/nvn_mtl.m` also rejected it during NVN initialization. Both checks are now connected to a real runtime fallback.

The fallback is adapted from `mianmuhammadse/nxnative` branch `no-bc`, commit `8791cb97ff2770ad2aca08d4df707248b44feb4b`, whose license is MIT. Its documented upstream base is `seedds/nxnative` commit `b8604e3ce1289f0343482a5a404e58edecbedf92`, the engine base recorded by the shell integration. The patch is applied to that exact shell revision; it preserves shell-specific guest loading, source shader compilation, RomFS identity checks, and app configuration. It does not copy the iBuilder patch series. The upstream BC decoder notice and its dual MIT/Unlicense text remain in `dm/third_party/bcdec/bcdec.h`.

The review also covered [nxnative issue 570](https://github.com/seedds/nxnative/issues/570), the [iBuilder engine notes](https://github.com/Absenti/iBuilder/blob/5b8d815c0b4accc63c4591e141caa2b667b31421/docs/ENGINE.md), and Odyssey's existing [mobile texture capper](../dm/tools/texcap.py). The issue describes the size-preserving ASTC route for BC2/3/5/6H/7 and its BC1/4 limitation. iBuilder documents an earlier 0510/0511 GPU decode/transcode patch stack with a different engine base; the selected `no-bc` branch includes broader BC upload, copy, and sparse handling compatible with the shell's recorded base. The Odyssey capper only drops eligible top mip levels and cannot cover dynamic or uploaded BC textures, so it remains unchanged.

## Odyssey 1.0.0 format audit

A read-only scan of the locally supplied, clean base-only 1.0.0 RomFS found BC1, BC3, BC4, BC5, and BC7 BNTX textures. It found no BC2 or BC6H. The scan traversed Yaz0-compressed SARC files and BNTX records; it did not alter the source image. Texture arrays and cube faces are present, so uploads must preserve layer and face layout. The runtime applies conversion per upload and per mip/layer; it does not materialize every game texture as RGBA at once.

## Runtime path

- GPUs with native BC support retain the existing native BC Metal formats.
- On a GPU without BC, BC1/2/3 textures are transcoded to ASTC 4x4 during upload. The Metal compute kernel and CPU implementation share the same block algorithm; if GPU pipeline creation fails, the runtime logs the failure and uses the CPU transcode.
- BC4/5 use the existing GPU decode path. Other BC formats and unsupported dimensions use the CPU decoder, with channel type and signedness mapped to R8, RG8, RGBA8, or RGBA16F as appropriate.
- Buffer-to-texture copies, zero-fill, mip uploads, texture arrays, and sparse BC2/3 tiles have explicit fallback handling. Unsupported readback or render-target operations log a red diagnostic instead of pretending the returned bytes are native BC data.
- The iOS launch gate accepts a non-BC GPU only when the fallback unit is linked. NVN reports the actual device capability and chosen path at initialization. The fallback does not introduce CPU JIT or load executable code from Documents.

BC3 blocks that require the ASTC L3 representation use four alpha levels and are lossy by construction. This is a texture compatibility tradeoff, not a claim of byte-identical pixels. The upstream ASTC tests set quantitative error bounds; the hardware test compares the GPU's ASTC decode with the BC reference.

## Validation

`tools/tests/run_a16_texture_regressions.sh` runs synthetic CPU tests for all BC1–7 format mappings, signedness, dimensions, pitches, block edges, and CPU ASTC transcoding. On macOS with Metal, it also runs the GPU transcode byte comparison and hardware ASTC decode tests. The Xcode 27 workflow applies the pinned patch and runs these tests before building the game-free shell.

No offline asset conversion is used. The new build uses the same exact-build 1.0.0 guest modules, shader cache, and RomFS image as Mission 05. The existing 5.5 GB `RomFS.img` and matching `romfs.id` remain valid; there is no new multi-gigabyte asset to transfer. The phone must still compile the existing MSL shader source on first launch as before.

The fallback is experimental on this Odyssey build until the replacement is installed and tested on the iPhone 14 Pro Max. CI and synthetic tests do not prove Odyssey boot, texture rendering, memory headroom, or gameplay on the device.
