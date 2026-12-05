#!/usr/bin/env bash
set -euo pipefail
root=${1:?usage: run_a16_texture_regressions.sh <patched ns2ios-shell source>}
cd "$root"
grep -Fq 'else if (nvn_bc_fallback_available())' dm/ios/Sources/main.m
grep -Fq 'if (!g_dev.supportsBCTextureCompression && !nvn_bc_fallback_available())' dm/gfx/nvn/nvn_mtl.m
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

clang -O2 -Wall -Wextra -o "$work/t_bcdec" dm/gfx/tex/tests/t_bcdec.c dm/gfx/tex/nvn_bcdec.c
"$work/t_bcdec"
clang -O2 -Wall -Wextra -o "$work/t_bc2astc" dm/gfx/tex/tests/t_bc2astc.c dm/gfx/tex/nvn_bc2astc.c -lm
"$work/t_bc2astc" --core-only

if [[ "$(uname -s)" == Darwin ]]; then
  clang -O2 -Wall -Wextra -fobjc-arc -o "$work/t_bc2astc_gpu" \
    dm/gfx/tests/t_bc2astc_gpu.m dm/gfx/tex/nvn_bc2astc.c \
    -framework Metal -framework Foundation
  "$work/t_bc2astc_gpu"
  clang -O2 -Wall -Wextra -fobjc-arc -o "$work/t_astc_hw" \
    dm/gfx/tests/t_astc_hw.m dm/gfx/tex/nvn_bc2astc.c \
    -framework Metal -framework Foundation -lm
  "$work/t_astc_hw"
fi
