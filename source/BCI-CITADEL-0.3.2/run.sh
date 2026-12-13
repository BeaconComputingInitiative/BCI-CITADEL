#!/usr/bin/env bash
# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: c607ca2f77f7b11fdb6bd2e56b3914c8eecec1f142bf7be3e2d5fc9ec798af0d
# BEACON COMPUTING INITIATIVE | Developer Seal: CJB-DEV-2026-12
# BCI-CITADEL-C01 | Integrity: SHA256SUMS
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
# Launch iff prerequisites and exact release bytes pass.
if command -v python3 >/dev/null && command -v sha256sum >/dev/null && sha256sum -c SHA256SUMS >/dev/null; then
    exec python3 -B -m citadel.server "$@"
else
    printf '[HOLD] Python 3 or release integrity check failed.\n' >&2; exit 1
fi
