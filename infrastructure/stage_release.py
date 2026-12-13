#!/usr/bin/env python3
# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 985e71b21fe3432030b6423cc6c799b286c7d2ba2d62bf2b29b225254b00442f
"""Verify and stage the pinned CITADEL release; never run its code or overwrite data."""
import argparse
import hashlib
import io
import os
from pathlib import Path, PurePosixPath
import stat
import zipfile

VERSION = '0.4.2'
ROOT = 'BCI-CITADEL-' + VERSION
ARCHIVE = 'c9355d2220b479f2683454615b1d8371c888545a61c4526dc64b680615f2e82c'
MANIFEST = '102dd163dea3b1fd59d7a1d54dec178d28216cadfa9a457676770dbed25909d8'
MAX_ARCHIVE = 8 * 1024 * 1024
MAX_EXPANDED = 16 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe_name(name):
    p = PurePosixPath(name)
    require(not p.is_absolute() and str(p) == name and '..' not in p.parts
            and '\\' not in name and not any(ord(c) < 32 for c in name), 'unsafe path')
    return p


def verify(archive):
    with Path(archive).open('rb') as f:
        raw = f.read(MAX_ARCHIVE + 1)
    # Use the same immutable bytes for verification and extraction, iff the pin matches.
    require(len(raw) <= MAX_ARCHIVE and digest(raw) == ARCHIVE, 'archive pin mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        files = {}
        total = 0
        for item in z.infolist():
            p = safe_name(item.filename)
            require(len(p.parts) > 1 and p.parts[0] == ROOT, 'unexpected archive root')
            mode = item.external_attr >> 16
            require(not item.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFREG), 'non-regular archive member')
            rel = '/'.join(p.parts[1:])
            require(rel not in files, 'duplicate archive member')
            total += item.file_size
            require(total <= MAX_EXPANDED, 'expanded size limit exceeded')
            files[rel] = (z.read(item), mode)
    manifest = files['SHA256SUMS'][0]
    require(digest(manifest) == MANIFEST, 'manifest pin mismatch')
    expected = {}
    for line in manifest.decode('utf-8').splitlines():
        h, sep, name = line.partition('  ')
        require(sep and len(h) == 64 and all(c in '0123456789abcdef' for c in h), 'bad manifest digest')
        safe_name(name)
        require(name not in expected and name != 'SHA256SUMS', 'duplicate or circular manifest entry')
        expected[name] = h
    require(set(expected) == set(files) - {'SHA256SUMS'}, 'manifest coverage mismatch')
    require(all(digest(files[n][0]) == h for n, h in expected.items()), 'file digest mismatch')
    return files


def stage(files, dest):
    dest = Path(dest).absolute()
    require(dest.parent.is_dir() and not dest.parent.is_symlink(), 'existing non-symlink parent required')
    # Reserve the destination exclusively. Never remove or replace an existing tree.
    dest.mkdir(mode=0o700, exist_ok=False)
    try:
        for name, (data, mode) in files.items():
            p = dest / name
            p.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with p.open('xb') as f:
                f.write(data)
            p.chmod(0o700 if mode & 0o111 else 0o600)
        require(all(digest((dest / n).read_bytes()) == digest(data) for n, (data, _) in files.items()), 'stage verification failed')
    except BaseException:
        # Keep partial staging for inspection; never delete user data automatically.
        print('[HOLD] Incomplete staging tree retained; do not run it.')
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--stage', type=Path, help='new empty destination path (must not exist)')
    args = parser.parse_args()
    os.umask(0o077)
    try:
        require(os.geteuid() != 0 or args.stage is None, 'stage as a normal user, not root')
        files = verify(args.archive)
        if args.stage is not None:
            stage(files, args.stage)
        print('[PASS] Verified %d manifest files; no runtime activated.' % (len(files) - 1))
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as e:
        parser.exit(1, '[HOLD] %s\n' % e)


if __name__ == '__main__':
    main()
