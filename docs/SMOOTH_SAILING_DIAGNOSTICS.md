# Mission 07 performance diagnostic build

## Scope

This is a measurement build for the pinned game-free shell `xinerqu/ns2ios-shell`
at `de7abe77c390d177e8052594d9f2bef29b902637`, plus the Odyssey fork's Mission
06 A16 fallback patch. It changes no game code, shader translation, graphics
quality, frame generation, save format, or memory layout. The 1.0.0 profile
remains exact-build checked; the 1.4.1 profile remains separate.

## What the shader screen compiles

Linux-side packaging translates the selected game's shader programs into MSL
source and stores them in the app's shader image. For Odyssey 1.0.0 this image
contains 27,210 source-form libraries. The iOS first-launch screen enumerates
those sources and calls `newLibraryWithSource:options:error:` for each, using
the same source and options as the runtime loader. This builds Metal library
objects and warms Apple's driver/compiler cache. It does not create
`MTLFunction` objects, function-constant specializations, render or compute
pipeline states, or a standalone persistent `.metallib` file. Each temporary
`MTLLibrary` is released after its compile task's autorelease pool. A completion
marker is stored under `Library/Caches`; the driver's compiled results are
system-managed and may be invalidated by the OS or a driver update.

Gameplay still creates functions and pipeline states as NVN encounters shader,
function-constant, vertex-layout, attachment-format, sample-count, and blend
combinations. Those combinations can continue compiling after the source pass
finishes. The runtime keeps per-process pipeline caches, a persistent
`pso_user.tsv` list of seen keys, and optional prewarm/archive paths. A key list
is not a compiled pipeline cache. The Mission 06 Odyssey 1.0.0 package had no
offline PSO archive; the profile's 1.0.0 pipeline manifest was intentionally
removed because it belonged to 1.4.1. The pinned runtime has an optional Metal 4
pipeline archive based on `MTL4PipelineDataSetSerializer`, but the Odyssey
profile does not enable it. The package therefore cannot currently claim that
every pipeline survives app restarts as a compiled state.

The source records synchronous shader-library and pipeline creation time,
texture upload duration, GPU start/end intervals, command submission and wait
time, and per-frame NVN timing components. With `DM_SLOWFRAME=1`, the host keeps
a 16-frame in-memory timing ring and writes a line only when a frame misses its
present interval; the diagnostic build does not write a line every frame. With
`DM_BOOTPROF=1`, it reports cumulative library/pipeline creation and upload
counts/times periodically. It does not yet publish a p50/p95/p99 report.

## Memory and storage audit

The runtime reports process footprint, available process memory where iOS
provides it, Metal `currentAllocatedSize`, Metal's recommended working set,
residency and cache totals, texture formats, and pressure-triggered reclamation.
`DM_MEMSTAT` additionally records physical footprint, available memory, Metal
allocation, and VM-region classes once per second. This build walks VM regions
every 30 seconds to keep diagnostic overhead lower. The region walk distinguishes
virtual reservation from resident and charged memory; it is not equivalent to
the app's jetsam limit. `Documents/memstat.tsv` and `Documents/log.txt` are
available through Files. A jetsam termination may not run app cleanup, so
per-second flushed samples are useful around the last reported point.

The M1 has native BC texture support. Mission 06 selects the BC fallback only
when the device lacks native BC or the explicit test switch is set; an M1 run
without `DM_TEST_NO_BC` should use native BC. A16 retains the fallback. No
device measurement yet proves whether the M1 crash is a jetsam event, a failed
allocation, an address-space reservation failure, a deferred-resource fault, or
another failure. The Mission 06 code logs Metal and pool allocation failures,
memory-pressure events, resource retirement, and command-buffer errors to help
distinguish these cases.

The game accesses the external RomFS through the shell's file-service layer; it
is not copied into the IPA or read wholesale into RAM. Reads/decompression can
still be synchronous at the guest file API boundary. The diagnostic build does
not add speculative whole-file read-ahead. RomFS read-latency tracing is not
currently enabled, so a spike without shader/pipeline/upload attribution remains
an open question for the next pass.

## Diagnostic package settings

Run `tools/prepare_ns2ios_profile.py <clean-shell-checkout>
--performance-diagnostics` before local packaging. This opt-in profile adds
only:

```text
DM_BOOTPROF=1
DM_SLOWFRAME=1
DM_MEMSTAT=memstat.tsv
DM_MEMSTAT_WALK=30
```

The device may override these through `Documents/env.txt`; `0` or `off` now
disables the first two, and `DM_MEMSTAT=0` disables the memory sampler. No
shader cache is cleared, no save is touched, and the 5.5 GB 1.0.0 RomFS remains
unchanged.

## Device procedure

1. Back up the Odyssey save data and app Documents folder. Preserve the existing
   shader cache and `romfs.img`.
2. SideStore-sign and update the same `com.odyssey.ios` app; do not delete the
   installed app first. Keep frame generation off for the measurements.
3. Let startup finish its existing shader preparation if the cache marker is
   absent. Note whether it says it compiled, resumed, skipped, or found no
   source shaders. Do not clear the cache for the first run.
4. Record one fresh launch and first traversal to the known failure location.
   Then leave the area, return to it, and repeat once. Note elapsed time, scene,
   on-screen FPS, and whether the stutter occurs on first or repeated traversal.
5. In Files, copy `log.txt` and `memstat.tsv` out of the app's Documents folder.
   Keep the surrounding lines containing `[slowframe]`, `[bootprof]`, `[mem]`,
   pipeline prewarm/cache, texture upload, and command-buffer diagnostics.
6. If iPadOS produces a jetsam report, retrieve it from Analytics Data and place
   it with those two files in the shared Crash-Logs directory. Do not delete
   saves or shader caches to create a cold-cache run unless that run is
   separately requested.

Compare the last 30 seconds before entering the problem area, the traversal,
and the repeated traversal. `memstat.tsv` identifies footprint and Metal-memory
growth; `[slowframe]` correlates frame deadlines with submit, pipeline, upload,
wait, and GPU timings. The present diagnostic does not claim stable 60 FPS or
resolution of the crash. Those require the operator's device run and its logs.
