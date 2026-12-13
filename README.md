<!-- BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: fabe7cc54364ef4ec1a27ee4e5c7481e5221530a8993cd6ab9bb962528fbbb85 -->
# BCI CITADEL
### Governed Enterprise Intelligence Platform
**Obsidian | Intelligence | Integrity | Sovereignty**

Lead developer: **Chance Joaquin Boone**. Current development candidate: **0.4.2-alpha.1 (Obsidian Native)**. Production: **HOLD**.

CITADEL is a local-first workstation candidate on Ubuntu. The desktop remains browser-backed; Chronos has a native Qt Quick widget and reusable Obsidian glass components. The Golden Gate Bridge artwork and lighthouse clock are preserved. The original 0.3.2 release is retained for historical reproducibility. See [development history](docs/DEVELOPMENT-HISTORY.md).

## Application suite

| Component | Current candidate boundary |
|---|---|
| Vault | Local governed storage and integrity workflows |
| Terminal | Native 1.6.0 package and restricted service console; native launch qualification HOLD |
| Messages | Original 0.4.0 source; independent Tailscale identity and transport HOLD |
| Governance | Local workflow and read-only registry adapter; authoritative integration HOLD |
| BCILock | Approved integration; actual authentication-to-enforcement chain HOLD |
| APERTURE | Firefox/Gecko profile preview; DRM and native qualification HOLD |
| Whisper | Standalone Script 58.4 identified; executable integration HOLD |
| Chronos | Sole intelligence interface, native widget; proprietary runtime HOLD, no substitute model |
| SEC-OPS | Inactive placeholder |

No standalone ORBIT11 launcher. ORBIT11 remains Chronos research lineage. BCIFlux is excluded. No HTTP shell execution, public listener, or automatic privilege escalation.

## Infrastructure and exact source

See [infrastructure source and instructions](infrastructure/README.md). The repository adds a pinned release staging tool, automated verification runner, protected user-session unit template and source snapshot importer. The 0.4.2 archive and installer are supplied separately until the exact-byte import is committed. Do not run historical 0.3.2 as though it were the new candidate.

```sh
sha256sum -c SHA256SUMS
(cd infrastructure && sha256sum -c SHA256SUMS)
python3 infrastructure/stage_release.py /path/to/BCI-CITADEL-0.4.2-alpha.1.zip
```

## Qualification and deployment

Latest local verification: 70 tests passed, one Qt-rendering test skipped; 61 release files verified. Native graphical rendering, protected workspace recovery, actual application interoperability, independent messaging transport, hardware and DRM remain HOLD. No production deployment, profile migration or bootable ISO is authorized by this qualification. 0.5 system integration and 0.6 Genesis ISO are planned milestones, not completed releases.

Private development source. Developer seal and hashes identify bytes and attribution, not a digital signature. Preserve upstream notices. Never commit credentials, private user data, browser profiles or private training data.
