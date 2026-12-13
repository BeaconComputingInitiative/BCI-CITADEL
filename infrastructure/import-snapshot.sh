#!/usr/bin/env bash
# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: c9a845a23930d2803b09ee12750dad09aebd56829ae2b1ab54baf625c8c87430
# Stage the exact original release into a clean private repository checkout. No push.
set -euo pipefail
umask 077
[[ $# == 2 && $EUID != 0 ]] || { echo '[HOLD] Supply archive and installer as a normal user.' >&2; exit 1; }
archive=$(realpath -- "$1"); installer=$(realpath -- "$2")
cd -- "$(git rev-parse --show-toplevel)"
[[ $(git branch --show-current) == development/0.4.2-infrastructure && -z $(git status --porcelain) ]] || { echo '[HOLD] Clean infrastructure branch required.' >&2; exit 1; }
case "$(git remote get-url origin)" in
    https://github.com/BeaconComputingInitiative/BCI-CITADEL.git|git@github.com:BeaconComputingInitiative/BCI-CITADEL.git) ;;
    *) echo '[HOLD] Unexpected repository origin.' >&2; exit 1 ;;
esac
[[ $(sha256sum -- "$installer" | cut -d' ' -f1) == d84959b87ec1c9af43262adbaa746e6dc23fed6d3671638c411428be2a3c8238 ]] || { echo '[HOLD] Installer pin mismatch.' >&2; exit 1; }
sha256sum -c SHA256SUMS >/dev/null
python3 -B infrastructure/stage_release.py "$archive"
source_dir=source/0.4.2-alpha.1
release_zip=releases/BCI-CITADEL-0.4.2-alpha.1.zip
release_sh=releases/BCI-CITADEL-0.4.2-Installer.sh
for p in "$source_dir" "$release_zip" "$release_sh" "$release_zip.sha256" "$release_sh.sha256"; do
    [[ ! -e $p && ! -L $p ]] || { echo "[HOLD] Existing path: $p" >&2; exit 1; }
done
python3 -B infrastructure/stage_release.py "$archive" --stage "$source_dir"
(set -o noclobber; cat -- "$archive" > "$release_zip"; cat -- "$installer" > "$release_sh")
chmod 700 "$release_sh"
python3 -B infrastructure/stage_release.py "$release_zip"
[[ $(sha256sum -- "$release_sh" | cut -d' ' -f1) == d84959b87ec1c9af43262adbaa746e6dc23fed6d3671638c411428be2a3c8238 ]]
(cd releases; sha256sum BCI-CITADEL-0.4.2-alpha.1.zip > BCI-CITADEL-0.4.2-alpha.1.zip.sha256; sha256sum BCI-CITADEL-0.4.2-Installer.sh > BCI-CITADEL-0.4.2-Installer.sh.sha256)
git add -- "$source_dir" "$release_zip" "$release_sh" "$release_zip.sha256" "$release_sh.sha256"
{
    echo '# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12'
    git ls-files -z | LC_ALL=C sort -z | grep -zvxF SHA256SUMS | xargs -0 sha256sum --
} > SHA256SUMS
sha256sum -c SHA256SUMS >/dev/null
git add -- SHA256SUMS
echo '[PASS] Exact release staged. Review git diff --cached --stat; commit and push explicitly.'
