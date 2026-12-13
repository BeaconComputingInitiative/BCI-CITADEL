<!-- BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: c4050822afcf1aab699c73994844359bb6a780fc8ecb0cf4865abff322b9b60b -->
# CITADEL infrastructure | 0.4.2-alpha.1

Development infrastructure, not a bootable distribution or SaaS deployment. The existing Ubuntu account and installation are unchanged. Use the original release archive; never build from unpinned mutable sources. The exact archive is `BCI-CITADEL-0.4.2-alpha.1.zip`, SHA-256 `c9355d2220b479f2683454615b1d8371c888545a61c4526dc64b680615f2e82c`. The installer SHA-256 is `d84959b87ec1c9af43262adbaa746e6dc23fed6d3671638c411428be2a3c8238`.

## Local verification and staging

From the repository root:

```sh
(cd infrastructure && sha256sum -c SHA256SUMS)
python3 infrastructure/stage_release.py /path/to/BCI-CITADEL-0.4.2-alpha.1.zip
bash infrastructure/verify-release.sh /path/to/BCI-CITADEL-0.4.2-alpha.1.zip
```

The staging script verifies the archive and all 61 listed release files, rejects duplicate paths, traversal and non-regular entries, and refuses existing destinations. It does not execute source code. The verifier stages to a disposable workspace and runs existing tests under a normal user with temporary HOME/XDG paths. Skipped tests remain HOLD. No credentials or existing profiles are copied. This is not a malicious-code sandbox; use a disposable VM for untrusted inputs.

## Service lifecycle candidate

`systemd/bci-citadel-protected.service` is a manual user-session template, not enabled by default. The installed 0.4.2 launcher verifies its release and requires the encrypted workspace to be unlocked interactively. Never place passwords or session URLs in units or logs. Test graphical-session environment, mount handling, process group cleanup and recovery in a disposable VM before adopting. No automatic login, root service, network listener exposure, or host firewall change.

## Application boundaries

Vault and the service console have local tested functionality. Terminal uses the original native 1.6.0 package; no HTTP shell. APERTURE is Firefox/Gecko. Messenger 0.4.0 source is present in the candidate but dedicated Tailscale enrollment is HOLD. Whisper Script 58.4 is identified but its runtime is not bundled. Governance and BCILock native integration are HOLD. Chronos is the sole intelligence interface; its native QML widget is implemented, but its proprietary runtime and original graphics are not qualified. No Qwen fallback or standalone ORBIT11 launcher. SEC-OPS is inactive. Preserve independent application permissions and do not claim isolation from the current Linux user until qualified.

## Release progression

0.4 consolidation and 0.5 system integration precede the 0.6 Genesis experimental ISO. Production, profile migration, DRM, hardware, full disk encryption, native sandboxing, and signed updates remain HOLD. Do not repartition, install an OS, or activate services from this source. Developer seal is attribution, not a digital signature.

## Source snapshot publication

The development branch carries infrastructure code and the pinned release identity. The exact original source archive and installer must be transferred from the local release files, not reconstructed from snippets. Run `bash infrastructure/import-snapshot.sh /path/to/archive.zip /path/to/installer.sh` in a clean checkout of `development/0.4.2-infrastructure`. It validates the existing repository manifest and both release pins, stages the full original source and release files, and regenerates the repository manifest. It does not commit or push. Inspect the staged changes before publishing.
