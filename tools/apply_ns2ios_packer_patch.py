#!/usr/bin/env python3
"""Apply the reviewed XCI + update extraction fix to the pinned ns2ios-shell checkout."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess

EXPECTED_COMMIT = 'de7abe77c390d177e8052594d9f2bef29b902637'
PATCH = Path(__file__).with_name('patches') / 'ns2ios-xci-update-pair.patch'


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
    dirty = git(root, 'status', '--porcelain', '--', 'scripts/nxn_pack.py')
    if dirty.returncode or dirty.stdout.strip():
        parser.error('scripts/nxn_pack.py has local changes; preserve them and apply the patch in a clean checkout')
    check = git(root, 'apply', '--check', str(PATCH))
    if check.returncode:
        parser.error('the pinned packer no longer matches this patch: ' + check.stderr.strip())
    applied = git(root, 'apply', str(PATCH))
    if applied.returncode:
        parser.error('could not apply patch: ' + applied.stderr.strip())
    print(f'Applied XCI + update extraction fix to ns2ios-shell {EXPECTED_COMMIT}.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
