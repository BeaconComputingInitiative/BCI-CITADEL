<!-- BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: ebcd243fad5719b7566daac216489d757cb4b34372493f1456a7d1041c12f6df -->
# BEACON COMPUTING INITIATIVE — CITADEL C02 wiring
Developer Seal: CJB-DEV-2026-12 | Integrity: SHA256SUMS

Obsidian shell -> authenticated loopback API -> local Store -> SQLite files / notes / proposals / links / audit.
Vault verified bytes -> file.link -> note or proposal -> audit event.
Shell -> native.launch(module ID) -> explicit local binding -> SHA-256 check -> user-local subprocess (no shell, no caller-supplied args).

Native integration evidence: BCILock README blob 4e613d62b2c55d27e218b49f71d0a5550fe525af documents separate verified components but incomplete enforcement. BCILock is deferred by developer. Chronos README blob 8c9d2178f0519cba5e612353b35014f03a9c2091 documents native decoder behavioral failure and unverified Qwen removal. Do not start Chronos or ORBIT11 through this build. ORBIT11 target is Unified Modular Intelligence, not historical fixed topology. BCI-Nexus README blob 93df94d9f7d652618a131c1c2c88bae76eeffda6 documents a read-only CLI and legacy Ollama integration; no LLM bridge is enabled here. Existing repos are untouched.

The next workstation integration requires inspecting exact source and installed interfaces of BCITerminal, BCIMessages, Governance, Chronos, ORBIT11 and SEC-OPS. Bindings are launch adapters only; they are not native application IPC. Do not substitute the local notes for BCIMessages or the local proposal register for the authoritative Governance Engine. Preserve the underlying project histories. Add explicit versioned IPC/API contracts and run end-to-end acceptance for each. No BCILock work, BCIFlux, model fallback, network scanning, or production deployment.
