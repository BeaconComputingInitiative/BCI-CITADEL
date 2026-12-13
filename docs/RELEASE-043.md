<!-- BEACON COMPUTING INITIATIVE | Chance Joaquin Boone | CJB-DEV-2026-12 | Embedded-SHA256: b867809978f487a36a04b55a8701f131423f4b1ac999fcff2e6c26b2024ee0fe -->
# 0.4.3-alpha.1 / Developer Environment

Latest candidate: December 12, 2026 (Pacific). Release archive and installer verified against the original detached manifests. Source archive: 88d08527ecedefae568fb2477bc224cc57b7af61d26bbbf66f0ba5ede78975db. Installer: dfabcf513e602b67bca2f530418aac5bc72d19da1c9e2e16c7171ff9e4cf7f4a. Alias updater: cb7bfbd990fb04aba511670ea4af7951852e43a7a6886c94518034cade77229a.

## Changes since 0.4.2

- Dedicated versioned Python runtime, candidate PySide6 pin and local downloaded-wheel SHA-256 lock.
- Explicit Ubuntu host dependency/toolchain provisioning; no automatic privileged service starts.
- Editable source workspace with init, edit, shell, test, preview and path commands.
- Development preview uses disposable HOME and XDG directories; not a complete sandbox.
- Chronos uses native QML Obsidian components; no model fallback.
- Earlier storage and application qualification boundaries remain in force.

## Qualification

Prior local candidate report: 72 tests passed, one graphical test skipped, 69 release files verified. Package and installer digests were rechecked for this documentation update. No new hardware, PySide6 rendering, runtime installation or native backend qualification is claimed.

Internet and host package approval are needed for provisioning; dependency wheels are not embedded. Actual private Chronos runtime, dedicated Messenger Tailscale enrollment, BCILock and Governance enforcement, full Whisper runtime, Firefox DRM, native isolation and encrypted recovery remain HOLD.

The exact 0.4.3 archive and installer are pending binary/source import into GitHub. Historical source and 0.4.2 infrastructure are retained; neither is the current 0.4.3 runtime. Do not use the 0.4.2 pinned import script for the new candidate.
