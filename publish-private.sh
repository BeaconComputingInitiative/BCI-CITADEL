#!/usr/bin/env bash
# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: a018aaebc3ab1e21cc6ca188cfb57da2658d113f35f019faac25de5c609c15b5
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
repo=BeaconComputingInitiative/BCI-CITADEL
# Publish iff manifest, tools, authenticated account, and explicit operator consent pass.
if ! sha256sum -c SHA256SUMS || ! command -v gh >/dev/null || ! command -v git >/dev/null || ! gh auth status --hostname github.com; then
 echo '[HOLD] Prerequisites failed.' >&2; exit 1
fi
if [[ -e .git ]]; then echo '[HOLD] Existing Git checkout; inspect manually.' >&2; exit 1; fi
if gh repo view "$repo" --json name >/dev/null 2>&1; then echo '[HOLD] Repository already exists; no changes made.' >&2; exit 1; fi
read -r -p "Create PRIVATE $repo and publish this reviewed package? Type PUBLISH: " approval
if [[ "$approval" != PUBLISH ]]; then echo '[HOLD] Cancelled.'; exit 1; fi
# Explicit paths only, no workspace data or credentials.
git init -b main
git add -- README.md docs source releases publish-private.sh SHA256SUMS
git diff --cached --check
git commit -m 'Initialize CITADEL integration candidate and engineering history | CJB-DEV-2026-12'
gh repo create "$repo" --private --description 'BCI CITADEL — governed enterprise intelligence workstation and SaaS research' --source=. --remote=origin --push
gh repo view "$repo" --json url,visibility,defaultBranchRef
