# Native Agent Stack (`github.com/native-agent-stack` — `v4.0.0` Next-Era)

The Next-Era active tier consists of the organization control plane and three public peers. Their main-branch pins are recorded in the [organization manifest](../ECOSYSTEM_ORG_MANIFEST.json). [ADR-0047](../docs/adr/ADR-0047-promote-active-peer-repositories.md)

The `workspacePracticeEcosystem` section also preserves verification results for earlier peer revisions and for local workspaces.

---

## 1. Next-Era Active Tier (`4` Repositories)

| Role | Repository | Visibility | Scope & Verification |
| :--- | :--- | :--- | :--- |
| **Control Plane** | [`.github`](https://github.com/native-agent-stack/.github) | Public | Org manifest (`schemaVersion: "4.0.0"`), `47` MADR 4.0 ADRs (`docs/adr/CATALOG.md`), standalone `scripts/merge_gate.py`, and 40-char SHA-pinned reusable CI (`harden-runner v2.24.0`, `gitleaks v8.30.1`, `zizmor v1.33.1`) |
| **Quantitative research** | [Noesis](https://github.com/seathatflowsinourveins/noesis) | Public | Tier-0 research and NautilusTrader engine |
| **Mac workstation** | [Mac SOTA ecosystem](https://github.com/seathatflowsinourveins/mac-sota-ecosystem) | Public | Apple Silicon AGY workspace and local Metal research |
| **AGY practice** | [AGY SOTA convergence](https://github.com/seathatflowsinourveins/agy-sota-convergence) | Public | Antigravity practice, plugin pack, and convergence manifest |

## 2. Workspace Practice Evidence (`workspacePracticeEcosystem`, `ADR-0045` & `ADR-0046`)

> **Cross-Org `ADR-0002` Boundary:** `native-agent-stack/.github` [`ADR-0002`](../docs/adr/ADR-0002-multi-model-peer-bus-and-isolated-worktree-protocol.md) governs the Multi-Model Peer Bus & Isolated Worktree Protocol for Ecosystem 1 / Shared Layer-A; `noesis-atelier/.github` `ADR-0002` governs Two-Ecosystem Isolation & Proportional Harness Profiles for Ecosystem 2.

| Role | Repository | Visibility | Verification at the recorded revision |
| :--- | :--- | :--- | :--- |
| **AGY SOTA Foundation** | [`seathatflowsinourveins/agy-sota-convergence`](https://github.com/seathatflowsinourveins/agy-sota-convergence) | Public | `v3.3.13` (`fc1349f5`, PR `#2`–`#11` merged incl. PR `#9` `OpenCode 2.4.3` parity, `prek.toml`, `uv.lock` ignored, `SOTA Convergence Gates` `46343499539` & `SOTA Docs Portal Build` `46343499053` green, `93` tracked files, `12/12` bounded MADR 4.0.0 ADRs, `18/18` manifest gates, **`85/85` (`100%`, `0` skipped) `unittest`** on Mac & Win32, `audit_ecosystem_hygiene.py --strict` PASS (`0` findings), `15/15` `scripts/check.sh`, `14/14` `prek`, `actionlint` & `zizmor --strict-collection --offline rc=0`, `gitleaks` `0` leaks, zero-wrapper `plugins/agy-sota-practice/`; Wave K Mac sentinel `agy-compounding-sentinel` fast-forwarded to `fc1349f5`, `dirty=0`, `xerj :9200` `fresh`) |
| **Active Quant Successor** | [`seathatflowsinourveins/noesis`](https://github.com/seathatflowsinourveins/noesis) | Public | Active public Tier-0 quantitative trading & research successor on GitHub (`64cc0380`, PR `#531` CLI-native Claude/AST hidden-file guards & `PURGE-N10` pins merged after `#525` `ADR-0059` & `#550`, `AGENTS.md` `10L/1562c/0<!--`, zero retiring/legacy model slugs, CI `50532797368`/`50532797438` green, `dirty=0`, `ibkr-paper` `running/healthy` on `127.0.0.1:4002`, `risk.py` SHA-256 `ad8071dc...` immutable, `live_execution_enabled=False`, `56/56` MADR 4.0 ADRs, `14/14` workflows hardened with `step-security/harden-runner v2.24.0`, `MAC_BROKER_PORTS=0`) |
| **Research Convergence** | [`seathatflowsinourveins/sota-research-convergence`](https://github.com/seathatflowsinourveins/sota-research-convergence) | Archived Private | Superseded by public [`noesis-atelier/compounding-research`](https://github.com/noesis-atelier/compounding-research) (`83404715`, PR `#1`–`#8` incl. PR `#5` `noesis` pin, PR `#6` `GEMINI.md` symlink + PIT `tier0.conviction-universe-rank.v1` export, PR `#7` isolated workspace cleanup TOCTOU fix, & PR `#8` `zensical-portal` staging + 3-pass readiness oscillation guard, `ADR-0009`/`ADR-0010`, `--no-token` loopback marimo dashboards, `mise.toml`, `justfile`, `6/6` stdio MCP parity, `3/3` workers, `[ALL 13 GATES PASSED]` `416 passed, 6 skipped, 0 deselected`, `[AUDIT PASS] planes=7 adrs=10 src_loc=1197 tracks=3`, CI `46624720778`/`46624721567` `success`) + [`noesis-atelier/.github`](https://github.com/noesis-atelier/.github) (`9e5390cc`); archived `3f4f7fb` baseline (`[ALL 13 GATES PASSED]` `395 passed, 2 skipped, 0 deselected`) |
| **Mac SOTA Ecosystem** | [`seathatflowsinourveins/mac-sota-ecosystem`](https://github.com/seathatflowsinourveins/mac-sota-ecosystem) | Public | Sovereign Apple Silicon Mac SOTA Ecosystem (`8ee2df59`, PR `#12`–`#20` merged: PR `#18` `ADR-0006` Layer-A/Layer-B isolation clarified vs `noesis-atelier/.github` `ADR-0002`, PR `#20` upstream drift monitor + Orca automations, CI `46343114809` green, `55 passed`, `VERIFY_CLEAN_INSTALL_LAYERS_OK=1`, `PASS=37 WARN=0 FAIL=0`, `11/11` `prek`, `xerj :9200` `fresh`; hardened w/ `step-security/harden-runner v2.23.0` on Linux+macOS & `jdx/mise-action v5.3.0`, `protect-main` ruleset `#28352960`, `sha_pinning_required=true`, secret scanning + push protection + Dependabot enabled, `zizmor --persona=pedantic rc=0`, `MAC_HYGIENE_RC=0`) |
| **TouchDesigner Studio** | `td-studio` | Local Private | Local TD `2025.33230` workspace (`b7b5ed44`, `AGENTS.md` `14L/1363c/0<!--` + `docs/AGENT_ARCHITECTURE.md`, `23` locked skills [`19` `td-*` + `4` `studio-*`], `rules/td_studio_invariants.yml` `ast-grep` rules, 3 specialist agents, `222` WIP files SHA-256 checkpointed onto `archive/phases-studio-checkpoint-20261129` `81221cd8`; `ty 0.0.113` synced across main + `td-ecosystem-lead` + `td-sota-loop`, **`444 passed, 23 deselected`** offline pytest PASS, `6/6` `prek`, `ruff`/`ty`/`gitleaks rc=0`, orphan `td-phases-fable` retired) |
| **Sibling Hardened Labs** | `ai-systems-lab`, `systems-design-lab`, `Personal/studio` | Local Private | `3/3` air-gapped local-only vaults (`perm=700`, `remotes=0`, `dirty=0`, `12/12` `make check` PASS): `ai-systems-lab@38b4097a`, `systems-design-lab@91731793`, `Personal/studio@fbb862c5` (`17 passed`, `:9900` XERJ `fresh`) |

## 3. Archived Legacy Tier (`22` Read-Only Repositories, `actions_enabled=false`)

- `tier0-quant` is the archived private baseline at `8737f2ac`. Noesis succeeded it on GitHub.
- **Next-Era Archived (`17`):** `agy-sota-harness`, `astrolabe`, `canon`, `cc-sota-harness`, `dsh-plugin-landscape`, `dsh-sota-harness`, `meridian`, `native-agent-stack`, `sota-compounding-lab`, `sota-dynamic-trail-c`, `sota-harness-foundation`, `sota-mover-ranker`, `sota-multi-model-workflows`, `sota-private-vault`, `sota-upstream-shelf-lock`, `trading-sota`, `tsl`.
- **Historical Archived (`4`):** `ecosystem-records`, `legacy-agent-stack-202610`, `legacy-edge-202611`, `legacy-movers-202611`.

## 4. Hard Firewalls (`ADR-0040` & `ADR-0046`)

- **Causal Pre-Wall:** Research discovery reads strictly historical data `<= 2026-10-15` (`pit_wall_cutoff`).
- **Paper-Only & Risk Invariants:** Live real-money broker endpoints (`:4001`, `:7496`, live Alpaca) remain `100%` refused until statistical falsification passes (`CPCV`, `DSR`/`PBO`, `Hansen SPA`, `HAC`, proper scoring rules, `2x` costs); atomic stop cap `<= 2.00%` (`ADR-0022`) and `MAC_BROKER_PORTS=0`.
