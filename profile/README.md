# Native Agent Stack (`github.com/native-agent-stack` — `v4.0.0` Next-Era)

**Next-Era Two-Repository Organization: Control Plane (`.github`) + Clean-Room Baseline (`tier0-quant`), Federated With the Live `workspacePracticeEcosystem`.**

Following `ADR-0040`, `ADR-0044`, `ADR-0045`, and `ADR-0046`, all `17` superseded multi-repo repositories are sealed and archived read-only on GitHub alongside the `4` historical archives (`21` archived repos total), preserving `.github` (`public`) and `tier0-quant` (`archived_private` local Next-Era baseline) in `nextEraActiveTier` while registering the active `workspacePracticeEcosystem` (`agy-sota-convergence` `v3.3.5`, `noesis`, `sota-research-convergence` `ADR-0006`–`ADR-0008`, `td-studio`, and hardened sibling labs) across portable `Mac M5 Max` and stationary `Noesis` RTX 4090.

---

## 1. Next-Era Active Tier (`2` Repositories)

| Role | Repository | Visibility | Scope & Verification |
| :--- | :--- | :--- | :--- |
| **Control Plane** | [`.github`](https://github.com/native-agent-stack/.github) | Public | Org manifest (`schemaVersion: "4.0.0"`), `46` MADR 4.0 ADRs (`docs/adr/CATALOG.md`), standalone `scripts/merge_gate.py`, and 40-char SHA-pinned reusable CI (`harden-runner v2.23.0`, `gitleaks v8.30.1`, `zizmor v1.33.1`) |
| **Clean-Room Baseline** | `tier0-quant` | Archived Private | Local Next-Era baseline (`1e91633e`, `<= 3,500` prod LOC, `64` disjoint `L0`–`L10` winners, `NautilusTrader v2` + `hftbacktest 2.4.4`, `46` SHA-locked skills, `ADR-0001`..`ADR-0012`, `18` immutable `PINS.md` shelf SHAs; superseded on GitHub by public `seathatflowsinourveins/noesis`) |

## 2. Live Workspace Practice Ecosystem (`workspacePracticeEcosystem`, `ADR-0045` & `ADR-0046`)

| Role | Repository | Visibility | Sealed State (`2026-11-29`) |
| :--- | :--- | :--- | :--- |
| **AGY SOTA Foundation** | [`seathatflowsinourveins/agy-sota-convergence`](https://github.com/seathatflowsinourveins/agy-sota-convergence) | Public | `v3.3.5` (`db2dbef`, `93` tracked files, `12/12` bounded MADR 4.0.0 ADRs incl. `ADR-0009` Multi-Runtime Cognitive Stack, `18/18` manifest gates, `15/15` RO-sandbox-safe `scripts/check.sh`, `53/53` `unittest` `0` skipped, live Cycle 4 `505f6168` `PASS` & Cycle 2 `46786da8` Run `#4` `PASS_WITH_FINDINGS` `0` blockers, zero-wrapper `plugins/agy-sota-practice/`, Schema v2 SkillSpector baseline) |
| **Active Quant Successor** | [`seathatflowsinourveins/noesis`](https://github.com/seathatflowsinourveins/noesis) | Public | Active public Tier-0 quantitative trading & research successor on GitHub |
| **Research Convergence** | [`seathatflowsinourveins/sota-research-convergence`](https://github.com/seathatflowsinourveins/sota-research-convergence) | Archived Private | Local research framework (`2fdbaa0`, `7` planes / `52` active winners / `223` disjoint Atlas slugs, `1,197/1,200` `src/` LOC, `8/12` ADRs w/ `8/8` `## Considered Options` + executable `ADR-0006` Trading Incentives & `ADR-0007` Arbitrage-Free Options Design Marimo notebooks, `3/3` `marimo check --strict`, `14` invariant tests, `13/13` RO-sandbox checks, `384` `pytest`, live `0e4e7c57` Run `#2`) |
| **TouchDesigner Studio** | `td-studio` | Local Private | Local TD `2025.33230` workspace (`f3e948d`, `22` project-local TD/studio skills, `main` `352 + 179` & clean worktrees `319` offline `pytest`, native Orca structured chat TD Ecosystem Lead `2bd81276`, CBM `10,335n/28,631e`, live `7fedd4da` Run `#2` `0` P0, `td-sota-loop` & `td-ecosystem-lead` `dirty=0`) |
| **Sibling Hardened Labs** | `ai-systems-lab`, `systems-design-lab`, `Personal/studio` | Local Private | `3/3` isolated labs RO-sandbox hardened (`ai-systems-lab@454c59b`, `systems-design-lab@12b59f7`, `Personal/studio@20586e5` — `12/12` primary & `chmod -R a-w` `RO_CHECK_RC=0`, isolated CBM/XERJ synced, `3/3` Codex sentinel prechecks `rc=0`) |

## 3. Archived Legacy Tier (`21` Read-Only Repositories, `actions_enabled=false`)

- **Next-Era Archived (`17`):** `agy-sota-harness`, `astrolabe`, `canon`, `cc-sota-harness`, `dsh-plugin-landscape`, `dsh-sota-harness`, `meridian`, `native-agent-stack`, `sota-compounding-lab`, `sota-dynamic-trail-c`, `sota-harness-foundation`, `sota-mover-ranker`, `sota-multi-model-workflows`, `sota-private-vault`, `sota-upstream-shelf-lock`, `trading-sota`, `tsl`.
- **Historical Archived (`4`):** `ecosystem-records`, `legacy-agent-stack-202610`, `legacy-edge-202611`, `legacy-movers-202611`.

## 4. Hard Firewalls (`ADR-0040` & `ADR-0046`)

- **Causal Pre-Wall:** Research discovery reads strictly historical data `<= 2026-10-15` (`pit_wall_cutoff`).
- **Paper-Only & Risk Invariants:** Live real-money broker endpoints (`:4001`, `:7496`, live Alpaca) remain `100%` refused until statistical falsification passes (`CPCV`, `DSR`/`PBO`, `Hansen SPA`, `HAC`, proper scoring rules, `2x` costs); atomic stop cap `<= 2.00%` (`ADR-0022`) and `MAC_BROKER_PORTS=0`.
