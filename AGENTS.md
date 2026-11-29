# Native Agent Stack — Organization Control-Plane Charter

1. **Zero Secrets & Home-Path Firewall:** Never read, print, or commit secrets (`.env*`, keys, broker account IDs), personal home paths (`/Users/*`, `/home/*`, `C:\Users\*`), or live broker ports (`:4001`, `:7496`, `:8798`, `:8796`).
2. **40-Char SHA-Pinned Supply Chain:** Every remote GitHub Action `uses:` in `.github/workflows/*.yml` must pin an immutable 40-char commit SHA with per-job `step-security/harden-runner`, `permissions: {}` top-level, and `zizmor --strict-collection --offline` `0` findings.
3. **MADR 4.0 & Manifest Bijection:** Keep `ECOSYSTEM_ORG_MANIFEST.json` (`schemaVersion: "4.0.0"`, `nextEraActiveTier: {".github", "noesis", "mac-sota-ecosystem", "agy-sota-convergence"}`) and `docs/adr/CATALOG.md` (LF endings) synced via `python3 scripts/architecture_catalog.py --sync-manifest`.
4. **Upstream-Only Register:** Keep `UPSTREAM.md` free of retired wrappers and `orca.yaml` restricted strictly to Orca `1.4.282` lifecycle keys (`setupAgentStartupPolicy`, `scripts.setup`, `scripts.archive`).
5. **Merge Gates:**
   - `python3 scripts/architecture_catalog.py --check`
   - `python3 scripts/merge_gate.py`
   - `python3 -m unittest discover -s tests -v`
   - `gitleaks dir --redact . && gitleaks git --redact . && zizmor --strict-collection --offline .github/workflows/`
