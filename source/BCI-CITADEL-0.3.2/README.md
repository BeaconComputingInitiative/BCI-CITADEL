<!-- BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 88c2612af7cbbdcd43f4638ba7a98b512168697134deef6e77847c90ced2dd75 -->
# BEACON COMPUTING INITIATIVE | BCI CITADEL
**Developer Seal:** CJB-DEV-2026-12 · **Release:** 0.3.2-alpha.1 · **Integrity:** SHA256SUMS

Obsidian local workspace, native launch adapters, and cross-module evidence wiring. This is not a completed integration of existing applications. BCILock deferred; all managed execution denied. No remote deployment, enterprise authentication, third-party intelligence fallback, or native model execution.

## Obsidian interface revision

High-resolution artwork recovered from the BCI project library: Obsidian Lighthouse and Benjamin Franklin Bridge (1671×941) and Cinematic BCI Lighthouse Emblem (1254×1254). JPEG assets preserve original dimensions, contain developer attribution and normalized SHA-256 metadata, and are served locally. The original live website background could not be verified. Native font families are used when installed; fallback fonts remain available. The new three-column workspace, cinematic startup, application cards and status sidebar do not enable new authority or intelligence capabilities.

## Ubuntu / upgrade
Extract alongside Alpha 0.1.0 (do not overwrite it). Close the earlier server, back up its data directory while stopped, then run from this release directory:

```bash
sha256sum -c SHA256SUMS && python3 -B -m unittest discover -s tests -v && python3 -B -m citadel.adapters doctor
bash run.sh --app-window
```

The default local data directory is `${XDG_DATA_HOME:-$HOME/.local/share}/bci-citadel`. The new links table is additive to the prior SQLite schema. Use `--data-dir /path/to/test-directory` to test without existing data. Python 3.8+ and a browser required; no sudo. The session URL is private. Ctrl+C stops the server. Local storage is not encrypted; do not enter sensitive information.

## Existing native apps
The doctor lists candidate executables and known/hypothetical source locations that actually exist on the workstation. These observations are not qualification. No command is auto-executed. After inspecting the source and intended launch behavior of an actual installed app, bind its exact executable path through the local CLI, e.g.:

```bash
python3 -B -m citadel.adapters bind terminal /absolute/path/to/verified-terminal-launcher
```

The supported module IDs are `terminal`, `messages`, `governance`, `secops`. These are local user-approved launches without arguments, not privileged execution or verified inter-process data exchange. Bind a dedicated native launcher only if it has the expected UI behavior when invoked with no arguments. Do not bind a generic shell, interpreter, privileged program or an administrative mutation command. Executable SHA-256 is pinned; changes require explicit rebinding. This pin does not authenticate dependencies, interpreters, configuration or code loaded by a launcher. A local user can alter their own configuration. The HTTP interface accepts only module IDs, never arbitrary executable paths or arguments. No Chronos/ORBIT11/Lock binding is permitted in this version. No external model fallback is included. The native launch operation does not attest that the application's GUI has opened or that it is healthy.

## Dashboard bindings

Metric cards link directly to their corresponding Vault, Governance and audit views. Application cards expose native launch only if an eligible executable is explicitly bound and passes integrity checks. Refresh local status queries the existing authenticated core. APERTURE, Crypto and Storage have explicit HOLD panels; no fictional capabilities or encryption status.

## Actual cross-module workflows
- Vault: import files (up to 4 MiB), export with byte-level hash check, rename, folders, recycle and restore.
- Governance: draft proposals with workability evidence and request review (no binding approval).
- Messages: local notes, not a secure messenger service.
- In Vault choose **Link evidence**, then choose an existing local note or proposal. File bytes must match the stored SHA-256 and target must exist. The shared SQLite database stores a reference plus hash and records the action in the local journal. Links are metadata references, not transmission, attachment copies or proof of external registration. If the file is moved to trash, the recorded evidence reference remains historical.
- Native apps: each eligible application panel displays actual workstation discovery and explicit launch binding state. No managed operations are authorized by launch.

See docs/WIRING.md and docs/QUALIFICATION.md. Developer seal is attribution, not a digital signature. SHA256SUMS excludes itself to prevent a circular hash; archive digest is separate.

## Full-time desktop preview
The default screen is wallpaper-first with a bottom toolbar and expandable application menu. Use `--fullscreen` for a full-screen workspace on an existing Linux desktop; F11 exits full-screen. APERTURE opens a locally installed Chromium-family browser with its own private (not encrypted) profile and normal browser controls. The proprietary fork is not included. No OS installer, actual browser connectivity qualification or boot-to-shell replacement is included. The shell is not a hardened kiosk.

## C02 original application interfaces (0.2.4)

Governance panel verifies the original Phase II historic registry against its approved pin and exact sidecar at `~/BCI/BCI-Project-Registry.json`. Changed registries require new qualification; no data is copied, no authority is asserted. SEC-OPS panel uses an explicitly bound original BCI Nexus CLI, fixed `action host.summary`, with bounded output and no AI. Bind only after review and upstream qualification. Both record only evidence digests in the CITADEL journal. `--integration-audit` inventories local candidates without launching them. See `docs/WORKSTATION-INTEGRATION.md` for local source integration. Current release is partial; original application behavior, sandboxing, encryption and Internet navigation remain HOLD.

## 0.3.0 candidate
See [Release notes](docs/RELEASE-030.md) for the adaptive storage policy, protected workspace, and independent qualification probes.

## 0.3.2 candidate
See [restricted integration and qualification](docs/RELEASE-031.md). The prior 0.3.0 release note is historical.

## Service-only Terminal
Open Terminal in the toolbar and enter `help`. The original terminal UI is not bundled. Native Terminal bindings are disabled in all modes. See docs/RELEASE-032.md.
