<!-- BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 9b650bc3ce03ebc77ae5437629258f86a42f803ce47c84aa12edca08e7de82df -->
# CITADEL frozen development baseline

- Release: 0.4.3-alpha.5
- Freeze: December 13, 2026 (Pacific)
- Developer: Chance Joaquin Boone
- Developer seal: CJB-DEV-2026-12
- Status: FROZEN DEVELOPMENT BASELINE; PRODUCTION HOLD
- Scope: Linux x86-64 / Ubuntu / Gecko / Obsidian desktop.

## Immutable artifact identities (SHA-256)

| File | SHA-256 |
|---|---|
| BCI-CITADEL-0.4.3-alpha.5-Complete-Setup.sh | 8f228589cc326f999d08ef8b10eec27c9a1d153a1789994b2cded0ca6af77eb3 |
| BCI-CITADEL-0.4.3-alpha.5-Installer.sh | 0ff6299de2a51114116d0b073fc588a76fe80696ca6ae5c69bf267d2eb1c4a6a |
| BCI-CITADEL-0.4.3-alpha.5-Chronos.zip | 058b13d34af552617cfa590d44ecb7d068681ac75ba5f1f942c9bf7596667eb2 |
| BCI-CITADEL-0.4.3-alpha.5-Update-Alias.sh | b54ecf608f58e775cf258e40c078a37c9837506b01f35cf3ebbc869b10fd367d |
| Release tree SHA256SUMS | d91677b4eec6b429eaba0e3ae18c4a3016a0bb91fc48ea767793a9f5081d635e |

The four artifact checksums and all 74 tree entries were reverified at freeze. Prior qualification record: 89 tests run, 88 passed, one Qt test skipped. The single-file setup includes the exact installer and alias updater. No new code changes, installation, model training, or production activation were made at freeze.

## Preserved functionality

Alpha.2: left taskbar, wallpaper text removed, application tracking.
Alpha.3: Gecko shell and APERTURE, launcher icons, window controls, host network status/settings.
Alpha.4: corrected Snap versus conventional Firefox profile tests and symlink checks.
Alpha.5: Chronos integrated at top right after initialization, local text draft bar, close/minimize/reopen, sending disabled until qualified engine connection.

## Outstanding

Root-owned runtime, independent full BCI-SDK, Forge IDE, actual Chronos inference and voice, dedicated Messenger enrollment, Whisper/BCILock/Governance integration, native terminal isolation, protected Firefox storage and live desktop acceptance remain HOLD.

## Repository publication

This record freezes identities, not a full Git source snapshot. Exact alpha.5 source, release artifacts, and original historical screenshots are pending direct import. The connector has no repository visibility mutation or local binary transfer action. Public publication must include a review of complete Git history, branches, tags, attachments, and bundled software redistribution rights. No open-source license is inferred. A public visibility change is requested by the developer, but is not completed by this record.

No further development until the developer authorizes a new version.
