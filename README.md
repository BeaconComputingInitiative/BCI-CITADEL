<!-- BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: dd1449421d4bcd2d2b78812e2e8c23e5131bceff73ac96955fddb1f3635fffa2 -->
# BCI CITADEL
### Governed Enterprise Intelligence Platform
**Obsidian • Intelligence • Integrity • Sovereignty**

Engineered by **Chance Joaquin Boone**, Beacon Computing Initiative. Established December 12, 2026. Current candidate: **0.3.2-alpha.1**. Production: **HOLD**.

CITADEL brings together independent BCI research and engineering projects into one local-first enterprise workstation and eventual SaaS environment. Instead of starting from scratch, we developed the constituent security, governance, intelligence, communications and execution systems separately, then introduced shared service contracts, an Obsidian desktop and a unified installer.

## Engineering lineage
The retrospective covers October 12–December 12, 2026 (61 elapsed days). This is the requested two-month review window, not 61 full working days. Dated repository evidence establishes Nexus integration work by October 31 (42 elapsed days before December 12), ORBIT11 research in November, and Chronos and governance development in December. Actual labor hours are not recorded; no hours are invented. See [development history](docs/DEVELOPMENT-HISTORY.md).

## Architecture
```text
Obsidian desktop / expandable toolbar
                  |
            CITADEL Core
                  |
Vault -- Governance -- Messages -- APERTURE
                  |
  Service-only Terminal -- SEC-OPS
                  |
            Chronos / ORBIT11 (HOLD)
                  |
       Storage / Crypto / Isolation
```
BCILock is deferred; BCIFlux is excluded. The terminal is a client of the service, not a host shell. ORBIT11 follows Unified Modular Intelligence, not the superseded fixed seven-network design.

## Current capabilities
| Component | Candidate status |
|---|---|
| Desktop | Browser-backed Obsidian shell, expandable toolbar, local artwork and animated boot |
| Core / Vault | Local API, file operations, SHA-256 journal, evidence links |
| Governance | Local proposals plus read-only original registry verification |
| Messages | Local notes and adapter; real messaging and E2EE pending |
| Terminal | Registered service commands only; original frontend not bundled |
| SEC-OPS | Read-only Nexus adapter; protected host inspection HOLD |
| APERTURE | Installed Chromium-family browser with separate profile; fork and live web qualification pending |
| Chronos / ORBIT11 | Proprietary runtime qualification HOLD; no model fallback |
| Storage / Crypto | Adaptive reserve and gocryptfs workflow; actual encryption/recovery qualification HOLD |
| Sandbox | Restricted launch and probe infrastructure; host qualification HOLD |

## Install the development candidate
The exact original release is preserved under `releases/`. On an existing Linux workstation, verify the package first. Do not use sensitive data in preview.
```bash
cd releases
sha256sum -c BCI-CITADEL-0.3.2-Installer.sh.sha256 && bash BCI-CITADEL-0.3.2-Installer.sh
```
Launch: `~/.local/bin/bci-citadel-alpha032 --preview --fullscreen`.

The installer does not install a Linux OS. A dedicated Wayland session, bootable ISO, full native app integration, cloud tenancy, browser fork, and physical qualification remain outstanding. See [release gate](docs/RELEASE-STATUS.md).

## Integrity and publication
Run `sha256sum -c SHA256SUMS` at repository root. The original source snapshot has its own manifest; its bytes are preserved. Embedded digests use a zero-filled digest field for calculation. These hashes are not authorship signatures. This repository package is intended for private development; no open-source license is granted here. Preserve applicable upstream licenses and do not publish private models, credentials, or customer data.
