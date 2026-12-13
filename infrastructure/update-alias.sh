#!/usr/bin/env bash
# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12
# Embedded-SHA256: e0fe56e366f2173652561791a583c7b7d59930a99094e87182ae7f787428e4be
set -euo pipefail
umask 077
[[ $# == 1 && $EUID != 0 ]] || { echo '[HOLD] Supply the 0.4.2 installer as a normal user.' >&2; exit 1; }
installer=$1
expected=d84959b87ec1c9af43262adbaa746e6dc23fed6d3671638c411428be2a3c8238
bin="$HOME/.local/bin"
target="$bin/bci-citadel-alpha042"
alias_path="$bin/citadel"
# Install iff the exact original installer matches its pinned SHA-256.
[[ -f "$installer" && $(sha256sum -- "$installer" | cut -d' ' -f1) == "$expected" ]] || { echo '[HOLD] Installer missing or checksum mismatch.' >&2; exit 1; }
# Refuse unrelated aliases, including dangling links to unrelated targets.
if [[ -L "$alias_path" ]]; then
    old=$(readlink -m -- "$alias_path")
    [[ "${old%/*}" == "$bin" && "${old##*/}" =~ ^bci-citadel-alpha[0-9]+$ ]] || { echo '[HOLD] Unrelated alias; left unchanged.' >&2; exit 1; }
elif [[ -e "$alias_path" ]]; then
    echo '[HOLD] Existing command is not a BCI symlink.' >&2; exit 1
fi
bash "$installer"
[[ -f "$target" && -x "$target" && ! -L "$target" ]] || { echo '[HOLD] Verified launcher not installed.' >&2; exit 1; }
# Update iff installation succeeded and the destination is still approved.
python3 - "$bin" <<'PY'
import os, re, sys, tempfile
from pathlib import Path
p = Path(sys.argv[1]); link = p / 'citadel'; target = p / 'bci-citadel-alpha042'
if link.is_symlink():
    if not re.fullmatch(r'bci-citadel-alpha[0-9]+', link.resolve(strict=False).name) or link.resolve(strict=False).parent != p.resolve():
        sys.exit('[HOLD] Unrelated alias; left unchanged.')
elif link.exists():
    sys.exit('[HOLD] Existing command is not a BCI symlink.')
with tempfile.TemporaryDirectory(dir=p) as d:
    candidate = Path(d) / 'citadel'
    candidate.symlink_to(target)
    os.replace(candidate, link)
print('[PASS] Global user command now points to CITADEL 0.4.2.')
PY
printf '%s\n' 'Launch: citadel --preview --fullscreen' 'If your shell cannot find citadel, add ~/.local/bin to PATH.'
