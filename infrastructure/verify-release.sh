#!/usr/bin/env bash
# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 8c17e71e330264c8d4a9c0cab39a1f2496ad386e6dff278e9a4ddcdb02c7499b
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if [[ $# != 1 || $EUID == 0 ]]; then
    echo '[HOLD] Run as a normal user: bash infrastructure/verify-release.sh /path/to/archive.zip' >&2
    exit 1
fi
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
# Test iff the exact archive and all extracted files verify.
python3 -B "$here/stage_release.py" "$1" --stage "$work/release"
mkdir -m 700 "$work/home" "$work/data" "$work/config" "$work/cache"
export HOME="$work/home" XDG_DATA_HOME="$work/data" XDG_CONFIG_HOME="$work/config" XDG_CACHE_HOME="$work/cache"
cd -- "$work/release"
sha256sum -c SHA256SUMS
python3 -B -m unittest discover -s tests -v
if command -v node >/dev/null; then
    node --check web/app.js
else
    echo '[HOLD] JavaScript syntax test unavailable: node not installed.' >&2
    exit 1
fi
bash -n run.sh
echo '[PASS] Automated checks completed. Inspect skips; native, DRM and hardware gates remain HOLD.'
