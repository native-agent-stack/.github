# Native Agent Stack (`github.com/native-agent-stack` — `v4.0.0` Next-Era)

The Next-Era active tier consists of the organization control plane and three public peers. Their main-branch pins are recorded in the [organization manifest](../ECOSYSTEM_ORG_MANIFEST.json). [ADR-0047](../docs/adr/ADR-0047-promote-active-peer-repositories.md)

The `workspacePracticeEcosystem` section also preserves verification results for earlier peer revisions and for local workspaces.

---

## 1. Next-Era Active Tier (`4` Repositories)

| Role | Repository | Visibility | Scope & Verification |
| :--- | :--- | :--- | :--- |
| **Control Plane** | [`.github`](https://github.com/native-agent-stack/.github) | Public | Org manifest (`schemaVersion: "4.0.0"`), `47` MADR 4.0 ADRs (`docs/adr/CATALOG.md`), standalone `scripts/merge_gate.py`, and 40-char SHA-pinned reusable CI (`harden-runner v2.23.0`, `gitleaks v8.30.1`, `zizmor v1.33.1`) |
| **Quantitative research** | [Noesis](https://github.com/seathatflowsinourveins/noesis) | Public | Tier-0 research and NautilusTrader engine |
| **Mac workstation** | [Mac SOTA ecosystem](https://github.com/seathatflowsinourveins/mac-sota-ecosystem) | Public | Apple Silicon AGY workspace and local Metal research |
| **AGY practice** | [AGY SOTA convergence](https://github.com/seathatflowsinourveins/agy-sota-convergence) | Public | Antigravity practice, plugin pack, and convergence manifest |

## 2. Workspace Practice Evidence (`workspacePracticeEcosystem`, `ADR-0045` & `ADR-0046`)

| Role | Repository | Visibility | Verification at the recorded revision |
| :--- | :--- | :--- | :--- |
| **AGY SOTA Foundation** | [`seathatflowsinourveins/agy-sota-convergence`](https://github.com/seathatflowsinourveins/agy-sota-convergence) | Public | `v3.3.13` (`76df7601`, PR `#2`–`#8` merged incl. PR `#8` loopback omniroute hygiene, `SOTA Convergence Gates` `46333286428` & `SOTA Docs Portal Build` `46329541533` green, `92` tracked files, `12/12` bounded MADR 4.0.0 ADRs, `18/18` manifest gates, **`84/84` (`100%`, `0` skipped) `unittest`** on Mac & Win32, Run #12 & Wave 22 Nov-30 P2s closed (`os.walk` fail-closed rules discovery, bare/underscore retiring-model alias & plugin-agent parity), `audit_ecosystem_hygiene.py --strict` PASS (`0` findings on Mac & Win32), `actionlint` & `zizmor --strict-collection --offline rc=0`, `gitleaks` `0` leaks, zero-wrapper `plugins/agy-sota-practice/`) |
| **Active Quant Successor** | [`seathatflowsinourveins/noesis`](https://github.com/seathatflowsinourveins/noesis) | Public | Active public Tier-0 quantitative trading & research successor on GitHub (`926b0a03`, PR `#104`/`#105`/`#109`–`#115`/`#117`/`#118` merged, main CI `46332665543`/`46332665569`/`46332665595` green, Mac & Noesis exact parity, `dirty=0`, `7/7` `just` checks `rc=0` [`resume`/`z3`/`mcp-smoke`/`manifest-check`/`account-status`/`stage4-drills`/`fnox-check`] + `14 passed, 2 skipped` E2E readiness pytest, `ibkr-paper` `running/healthy` on `127.0.0.1:4002`, `risk.py` SHA-256 immutable, `32/32` MADR 4.0 ADRs, `7/7` workflows, `MAC_BROKER_PORTS=0`, `0` `:9200` indices; `3` archived `tier0-quant` Mac automations `1b065e5a`/`4fadc91a`/`22e5acfd` cleanly disabled) |
| **Research Convergence** | [`seathatflowsinourveins/sota-research-convergence`](https://github.com/seathatflowsinourveins/sota-research-convergence) | Archived Private | Superseded by public [`noesis-atelier/compounding-research`](https://github.com/noesis-atelier/compounding-research) (`45f2b54f`, PR `#1`–`#3`, `ADR-0009`/`ADR-0010`, `--no-token` loopback marimo dashboards, CI `46332400184`/`46332399875` `success`) + [`noesis-atelier/.github`](https://github.com/noesis-atelier/.github) (`05156336`); archived `3f4f7fb` baseline (`[ALL 13 GATES PASSED]` `395 passed, 2 skipped, 0 deselected` inside primary, `chmod -RP a-w` RO-clone & real macOS `/usr/bin/sandbox-exec`, `7` planes / `52` active winners / `223` disjoint Atlas slugs, `1,197/1,200` `src/` LOC `+0`, `8/12` ADRs w/ `8/8` exact `adr/madr@4.0.0` headings + executable `ADR-0006` Trading Incentives & `ADR-0007` Arbitrage-Free Options Design Marimo notebooks, `uv.lock=328 == sbom=328` `0` blocking CVEs, `3/3` `marimo check --strict`, `14` invariant tests, `zizmor rc=0`, `gitleaks` `0` leaks, XERJ `708` docs, CBM `1,473n/3,984e`) |
| **Mac SOTA Ecosystem** | [`seathatflowsinourveins/mac-sota-ecosystem`](https://github.com/seathatflowsinourveins/mac-sota-ecosystem) | Public | Sovereign Apple Silicon Mac SOTA Ecosystem (`809855d6`, PR `#12`–`#17` merged: PR `#15` `4c3c74c5` `52/52` pytest & `doctor-mac-foundation.sh` `PASS=32 WARN=0 FAIL=0` `DOCTOR_RC=0`, PR `#16` `669a0604` retiring `qmd`/`omp`/`omniroute` LaunchAgents, PR `#17` `809855d6` passwordless loopback omniroute & marimo dashboards, CI `46333345145` green; hardened w/ `step-security/harden-runner v2.23.0` on Linux+macOS & `jdx/mise-action v5.3.0`, `protect-main` ruleset `#28352960`, `sha_pinning_required=true`, secret scanning + push protection + Dependabot enabled, `zizmor --persona=pedantic rc=0`, `MAC_HYGIENE_RC=0`) |
| **TouchDesigner Studio** | `td-studio` | Local Private | Local TD `2025.33230` workspace (`94b12d1`, `a10a63e` Tier-Advanced native-LLM harness + `94b12d1` `mise.toml` toolchain pin & MADR 4.0 `docs/adr/CATALOG.md`, `23` locked skills [`19` `td-*` + `4` `studio-*`], `rules/td_studio_invariants.yml` `ast-grep` rules, 3 specialist agents, `222` WIP files SHA-256 checkpointed onto `wip/phases-studio-checkpoint-20261129` `81221cd8`; `fad4796` Run #10/#11 P1s closed & `ty` `0.0.108`, **`389 passed, 1 skipped`** offline pytest PASS both normal and inside `/usr/bin/sandbox-exec` Seatbelt, `ruff`/`ty`/`gitleaks rc=0`, CBM `8,883n/25,489e`) |
| **Sibling Hardened Labs** | `ai-systems-lab`, `systems-design-lab`, `Personal/studio` | Local Private | `3/3` isolated labs SHA-pinned CI + Seatbelt-hardened (`ai-systems-lab@a668a0f` Run #2 `83472691`, `systems-design-lab@2b558b5` Run #2 `01230c45`, `Personal/studio@ecd0fc3` Run #2 `4a7189fd` — `.github/workflows/ci.yml` + `dependabot.yml`, `0` P0, `dirty=0`, `0` bash heredocs, `DARWIN_USER_TEMP_DIR` + `/usr/bin/sandbox-exec` `12/12` `RO_CHECK_RC=0`, `zizmor rc=0`, isolated CBM `651/651/1113` & XERJ `340/340/447`, `3/3` Run #2 audited `0` P0) |

## 3. Archived Legacy Tier (`22` Read-Only Repositories, `actions_enabled=false`)

- `tier0-quant` is the archived private baseline at `8737f2ac`. Noesis succeeded it on GitHub.
- **Next-Era Archived (`17`):** `agy-sota-harness`, `astrolabe`, `canon`, `cc-sota-harness`, `dsh-plugin-landscape`, `dsh-sota-harness`, `meridian`, `native-agent-stack`, `sota-compounding-lab`, `sota-dynamic-trail-c`, `sota-harness-foundation`, `sota-mover-ranker`, `sota-multi-model-workflows`, `sota-private-vault`, `sota-upstream-shelf-lock`, `trading-sota`, `tsl`.
- **Historical Archived (`4`):** `ecosystem-records`, `legacy-agent-stack-202610`, `legacy-edge-202611`, `legacy-movers-202611`.

## 4. Hard Firewalls (`ADR-0040` & `ADR-0046`)

- **Causal Pre-Wall:** Research discovery reads strictly historical data `<= 2026-10-15` (`pit_wall_cutoff`).
- **Paper-Only & Risk Invariants:** Live real-money broker endpoints (`:4001`, `:7496`, live Alpaca) remain `100%` refused until statistical falsification passes (`CPCV`, `DSR`/`PBO`, `Hansen SPA`, `HAC`, proper scoring rules, `2x` costs); atomic stop cap `<= 2.00%` (`ADR-0022`) and `MAC_BROKER_PORTS=0`.
