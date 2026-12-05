#!/usr/bin/env python3
"""Apply the reviewed XCI + update extraction fix to the pinned ns2ios-shell checkout."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess

EXPECTED_COMMIT = 'de7abe77c390d177e8052594d9f2bef29b902637'
PATCHES = [
    Path(__file__).with_name('patches') / 'ns2ios-xci-update-pair.patch',
    Path(__file__).with_name('patches') / 'ns2ios-linux-python.patch',
]


def git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(['git', '-C', str(root), *args], text=True,
                          capture_output=True, check=False)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path, help='clean ns2ios-shell checkout at the pinned commit')
    root = parser.parse_args().checkout.expanduser().resolve()
    if not (root / 'scripts/nxn_pack.py').is_file():
        parser.error(f'{root} is not an ns2ios-shell checkout')
    commit = git(root, 'rev-parse', 'HEAD')
    if commit.returncode or commit.stdout.strip() != EXPECTED_COMMIT:
        parser.error(f'expected ns2ios-shell {EXPECTED_COMMIT}; got {commit.stdout.strip() or "unknown"}')
    dirty = git(root, 'status', '--porcelain', '--', 'scripts/nxn_pack.py', 'dm/gfx/tools/dmsh_build.py')
    if dirty.returncode or dirty.stdout.strip():
        parser.error('scripts/nxn_pack.py has local changes; preserve them and apply the patch in a clean checkout')
    for patch in PATCHES:
        # The Linux packer patch uses zero-context hunks so this file stays
        # clean under git diff --check; the pinned commit check above bounds it.
        check = git(root, 'apply', '--unidiff-zero', '--check', str(patch))
        if check.returncode:
            parser.error(f'{patch.name}: the pinned packer no longer matches this patch: {check.stderr.strip()}')
    for patch in PATCHES:
        applied = git(root, 'apply', '--unidiff-zero', str(patch))
        if applied.returncode:
            parser.error(f'{patch.name}: could not apply patch: {applied.stderr.strip()}')
    print(f'Applied the reviewed extraction and Linux Python fixes to ns2ios-shell {EXPECTED_COMMIT}.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
