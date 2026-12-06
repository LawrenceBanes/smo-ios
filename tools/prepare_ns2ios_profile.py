#!/usr/bin/env python3
"""Register Odyssey's exact v0 build in a pinned local ns2ios-shell checkout."""
import argparse
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
TID = '0100000000010000'
BUILD = 'build\tv0\t1.0.0\tmain=3ca12dfaaf9c82da064d1698df79cda1\tsubsdk0=798c30e126697f2222cf843f78f5c140\tsdk=ae34e75d02925f4417b24499ad80c394'
DIAGNOSTIC_ENV = 'DM_BOOTPROF=1;DM_SLOWFRAME=1;DM_MEMSTAT=memstat.tsv;DM_MEMSTAT_WALK=30'


def prepare(checkout: Path, performance_diagnostics: bool = False) -> Path:
    checkout = checkout.expanduser().resolve()
    packer = checkout / 'scripts/nxn_pack.py'
    profile = checkout / 'dm/games' / TID / 'game.tsv'
    if not packer.is_file() or not profile.is_file():
        raise ValueError(f'{checkout} is not a complete ns2ios-shell checkout')
    text = profile.read_text()
    rows = [line for line in text.splitlines() if line.startswith('build\tv0\t')]
    if rows and rows != [BUILD]:
        raise ValueError('ns2ios-shell already registers a different v0 identity; refusing to replace it')
    if not rows:
        text = re.sub(r'^(#.*\n)*', lambda m: m.group(0) + BUILD + '\n', text, count=1)
    text = re.sub(r'^package\t.*$', 'package\tv0', text, flags=re.M)
    text = re.sub(r'^shader_versions\t.*$', 'shader_versions\tv0', text, flags=re.M)
    # Match the selected iPhone 14 Pro Max profile and keep frame generation off
    # for the first physical boot. These are pack-time profile values only.
    for key, value in (('display_aspect', '466:215'), ('frame_generation', 'off')):
        row = f'{key}\t{value}'
        if re.search(rf'^{re.escape(key)}\t', text, flags=re.M):
            text = re.sub(rf'^{re.escape(key)}\t.*$', row, text, flags=re.M)
        elif 'pad_layout\tfull\n' in text:
            text = text.replace('pad_layout\tfull\n', f'pad_layout\tfull\n{row}\n', 1)
        else:
            text = text.rstrip() + '\n' + row + '\n'
    text = re.sub(r'^diagnostic_env\t.*\n?', '', text, flags=re.M)
    if performance_diagnostics:
        text = text.rstrip() + '\ndiagnostic_env\t' + DIAGNOSTIC_ENV + '\n'
    profile.write_text(text)
    # Pipeline manifests are extracted from shader captures and are build-specific.
    # The 1.4.1 public profile's compressed manifest must not leak into a v0 build.
    for name in ('pso_manifest.tsv', 'pso_manifest.tsv.gz'):
        (profile.parent / name).unlink(missing_ok=True)
    return profile


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path, help='clean ns2ios-shell checkout at the pinned commit')
    parser.add_argument('--performance-diagnostics', action='store_true',
                        help='enable shader/pipeline and memory diagnostics in the local app profile')
    args = parser.parse_args()
    try:
        print(prepare(args.checkout, args.performance_diagnostics))
    except (OSError, ValueError) as error:
        raise SystemExit(f'profile preparation stopped: {error}')
