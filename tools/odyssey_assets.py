"""Prepare private, exact-build display assets without modifying the inputs."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from odyssey_displays import resolve
import prepare_odyssey_aspect as pad
import prepare_odyssey_balloon as balloon
import prepare_odyssey_glyphs as glyphs
import prepare_odyssey_phone as phone

TITLE = '0100000000010000'
BUILDS = {
    '1.0.0': {
        'version': 'v0',
        'display_version': '1.0.0',
        'build_ids': {
            'main': '3ca12dfaaf9c82da064d1698df79cda1',
            'subsdk0': '798c30e126697f2222cf843f78f5c140',
            'sdk': 'ae34e75d02925f4417b24499ad80c394',
        },
        'modules': {
            'main': 'e21692d90f8fd2def2d2d22d983d62ac81df3b8b3c762d1f2dca9d9ab7b3053a',
            'subsdk0': 'f9f05fa500561893e2133b9de8131776126f78e1d5c2c542e7d594046b844e3e',
            'sdk': '3997a78d8c907cab470bd7fd793d1d806c7fec44239b73a456e545597808b81e',
        },
    },
    '1.4.1': {
        'version': 'v393216',
        'display_version': '1.4.1',
        'build_ids': {
            'main': 'b424be150a8e7d78701cbe7a439d9ebf',
            'subsdk0': '93ff8252d975adf07230cb86c83301c5',
            'sdk': 'fcf93a41b08c5193a1410d262602dc62',
        },
        'modules': {
            'main': pad.MAIN_SHA256,
            'subsdk0': 'd22d98656a19be240b554e7db8d69126d6427232521238d665aec3509087f2cf',
            'sdk': '754cf4b581d749fbe3d457cf66497b141ef994cf592d247919d64a37dcc30d27',
        },
    },
}
MODULES = BUILDS['1.4.1']['modules']
REWRITTEN = {
    'main': '603de27b25992502efa3d5d32fdb8789a68c00b621072fd711d601fe9a841072',
    'subsdk0': 'bc8cdf523557dce3789f2ba890998bf825e7ff102ea91fb1fd76d0f0f7c5db43',
    'sdk': 'f1f137f007d11574416e0262f42029ea31fc8656c44b56883a6abb08eae68875',
}


def outside_repo(path: Path, repo: Path) -> Path:
    """Reject game inputs/outputs inside this source checkout, including symlinks."""
    path = path.expanduser().resolve()
    if path == repo.resolve() or repo.resolve() in path.parents:
        raise ValueError('Keep game files, keys and build outputs outside the source repository.')
    return path


def identify_build(extracted: Path) -> str:
    """Identify only a full exact module set; a main-only match is never sufficient."""
    for version, profile in BUILDS.items():
        matched = True
        for name, expected in profile['modules'].items():
            path = extracted / 'ExeFS' / name
            if not path.is_file():
                matched = False
                break
            data = path.read_bytes()
            if pad.sha(data) != expected or data[0x40:0x50].hex() != profile['build_ids'][name]:
                matched = False
                break
        if matched:
            return version
    raise ValueError('ExeFS modules do not match the exact Odyssey 1.0.0 or 1.4.1 profile; unknown builds are rejected.')


def verify_extraction(extracted: Path, version: str | None = None) -> str:
    """Verify every executable module and the expected RomFS tree for a supported version."""
    detected = identify_build(extracted)
    if version and version != detected:
        raise ValueError(f'input is Odyssey {detected}, not the requested {version}; refusing a mixed-version build.')
    for group in ('LayoutData', 'LocalizedData'):
        if not (extracted / 'RomFS' / group).is_dir():
            raise ValueError(f'Missing RomFS/{group}')
    return detected


def prepare_assets(repo: Path, extracted: Path, rewritten: Path, output: Path, preset: str) -> dict:
    """Build and verify a separate camera/HUD/RomFS tree for one display preset."""
    display = resolve(preset)
    extracted = outside_repo(extracted, repo)
    rewritten = outside_repo(rewritten, repo)
    output = outside_repo(output, repo)
    for source in (extracted, rewritten):
        if source == output or output in source.parents:
            raise ValueError('Display output cannot contain an input directory')
    if extracted / 'RomFS' == output or extracted / 'RomFS' in output.parents or rewritten in output.parents:
        raise ValueError('Display output must be separate from RomFS and rewritten inputs')
    version = verify_extraction(extracted)
    if version == '1.0.0':
        # First-boot profile: keep the original 16:9 RomFS and avoid every
        # 1.4.1-specific camera, HUD, menu, balloon, and glyph transformation.
        output.parent.mkdir(parents=True, exist_ok=True)
        if output.exists():
            if not (output / '.odyssey-display-output').is_file():
                raise ValueError(f'Refusing to replace an unmanaged folder: {output}')
            shutil.rmtree(output)
        stage = Path(tempfile.mkdtemp(prefix=output.name + '.partial-', dir=output.parent))
        try:
            (stage / '.odyssey-display-output').touch()
            shutil.copytree(extracted / 'RomFS', stage / 'RomFS')
            record = {'game': 'Super Mario Odyssey', 'version': version,
                      'main_build_id': BUILDS[version]['build_ids']['main'],
                      'modules_sha256': BUILDS[version]['modules'],
                      'display_aspect': '16:9', 'optional_odyssey_hooks': 'disabled unless exact 1.4.1 guards match',
                      'romfs': str(output / 'RomFS')}
            (stage / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
            stage.rename(output)
            return {'patched': rewritten, 'romfs': output / 'RomFS', 'receipt': output / 'receipt.json'}
        except BaseException:
            shutil.rmtree(stage, ignore_errors=True)
            raise
    for name, expected in REWRITTEN.items():
        if pad.sha((rewritten / (name + '.patched.bin')).read_bytes()) != expected:
            raise ValueError(f'{name}: rewritten module is stale or differs from the verified port. Omit --rewritten to regenerate it.')
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        if not (output / '.odyssey-display-output').is_file():
            raise ValueError(f'Refusing to replace an unmanaged folder: {output}')
        shutil.rmtree(output)
    stage = Path(tempfile.mkdtemp(prefix=output.name + '.partial-', dir=output.parent))
    try:
        (stage / '.odyssey-display-output').touch()
        overlay = stage / 'overlay'
        # The camera helper also verifies every accepted takeoff observer guard;
        # live 4:3 builds keep the rewritten module and use its copy only for that.
        camera = phone.prepare_camera(rewritten, stage / 'phone-camera', repo / 'dm/host/hle_odyssey_feedback.c',
                                      phone.ASPECT if display.live else display.aspect)
        if display.live:
            receipt = pad.create_overlay(extracted / 'RomFS', overlay, extracted / 'ExeFS/main', stage / 'layout.json')
            patched = rewritten
        else:
            overlay.mkdir()
            archives, records = [], []
            for group in ('LayoutData', 'LocalizedData'):
                for path in sorted((extracted / 'RomFS' / group).rglob('*.szs')):
                    before = path.read_bytes()
                    unpacked = pad.yaz0_decode(before) if before[:4] == b'Yaz0' else before
                    if unpacked[:4] != b'SARC':
                        continue
                    relative = str(path.relative_to(extracted / 'RomFS'))
                    changed = phone.patch_archive(unpacked, relative, records, aspect=display.aspect)
                    if changed == unpacked:
                        continue
                    after = pad.yaz0_literal(changed, before[:16]) if before[:4] == b'Yaz0' else changed
                    if before[:4] == b'Yaz0' and pad.yaz0_decode(after) != changed:
                        raise ValueError('Yaz0 round-trip failed')
                    target = overlay / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(after)
                    archives.append({'relative_path': relative, 'source_sha256': pad.sha(before), 'output_sha256': pad.sha(after)})
            receipt = {'archives': archives, 'layouts': records, 'aspect': display.ratio}
            patched = stage / 'phone-camera'
        # Both correct the map footer; phones also widen the shared footer part.
        expected = 210 if display.live else 211
        if len(receipt['archives']) != expected:
            raise ValueError(f'Expected exactly {expected} corrected layout archives')
        # Every preset: Luigi says Balloon World (online only) is unsupported; the
        # same message pass names the Pro Controller "Controller / Device" (English)
        # and points touch pictures (the moped's pedal and arrow) at their glyphs.
        unsupported = balloon.prepare(extracted / 'RomFS', overlay)
        pictures = glyphs.prepare(extracted / 'RomFS', overlay)
        paths = [{a['relative_path'] for a in group} for group in (receipt['archives'], unsupported, pictures)]
        if paths[0] & paths[1] or paths[0] & paths[2] or paths[1] & paths[2]:
            raise ValueError('Message, font and corrected layout archives overlap')
        # APFS clones are copy-on-write; fall back to ordinary independent copies.
        romfs = stage / 'RomFS'
        cp = subprocess.run(['cp', '-cR', str(extracted / 'RomFS'), str(romfs)], capture_output=True)
        if cp.returncode:
            if romfs.exists():
                shutil.rmtree(romfs)
            shutil.copytree(extracted / 'RomFS', romfs)
        for archive in receipt['archives'] + unsupported + pictures:
            relative = archive['relative_path']
            original = extracted / 'RomFS' / relative
            target = romfs / relative
            shutil.copy2(overlay / relative, target)
            if pad.sha(original.read_bytes()) != archive['source_sha256'] or pad.sha(target.read_bytes()) != archive['output_sha256']:
                raise ValueError(f'Source/output integrity mismatch: {relative}')
        record = {'preset': display.preset, 'model': display.model, 'aspect': display.ratio, 'live_display': display.live,
                  'main_build_id': pad.BUILD_ID, 'modules_sha256': MODULES,
                  'camera': camera, 'layouts': receipt, 'balloon_world_unsupported': unsupported, 'touch_pictures': pictures,
                  'patched': str(patched), 'romfs': str(romfs)}
        # Replace staging prefixes only in our local receipt; original paths stay intact.
        record = json.loads(json.dumps(record).replace(str(stage), str(output)))
        (stage / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
        stage.rename(output)
        return {'patched': Path(record['patched']), 'romfs': Path(record['romfs']), 'receipt': output / 'receipt.json'}
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise
