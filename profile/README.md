# Native Agent Stack (`github.com/native-agent-stack` — `v4.0.0` Next-Era)

**Next-Era Two-Repository Organization: Control Plane (`.github`) + Clean-Room Baseline (`tier0-quant`), Federated With the Live `workspacePracticeEcosystem`.**

Following `ADR-0040`, `ADR-0044`, `ADR-0045`, and `ADR-0046`, all `17` superseded multi-repo repositories are sealed and archived read-only on GitHub alongside the `4` historical archives (`21` archived repos total), preserving `.github` (`public`) and `tier0-quant` (`archived_private` local Next-Era baseline; `3` archived Mac automations `1b065e5a`/`4fadc91a`/`22e5acfd` cleanly disabled) in `nextEraActiveTier` while registering the active `workspacePracticeEcosystem` (`agy-sota-convergence` `v3.3.13`, `noesis`, `sota-research-convergence` `ADR-0006`–`ADR-0008`, `td-studio`, and SHA-pinned CI sibling labs) across portable `Mac M5 Max` and stationary `Noesis` RTX 4090.

---

## 1. Next-Era Active Tier (`2` Repositories)

| Role | Repository | Visibility | Scope & Verification |
| :--- | :--- | :--- | :--- |
| **Control Plane** | [`.github`](https://github.com/native-agent-stack/.github) | Public | Org manifest (`schemaVersion: "4.0.0"`), `46` MADR 4.0 ADRs (`docs/adr/CATALOG.md`), standalone `scripts/merge_gate.py`, and 40-char SHA-pinned reusable CI (`harden-runner v2.23.0`, `gitleaks v8.30.1`, `zizmor v1.33.1`) |
| **Clean-Room Baseline** | `tier0-quant` | Archived Private | Local Next-Era baseline (`1e91633e`, `<= 3,500` prod LOC, `64` disjoint `L0`–`L10` winners, `NautilusTrader v2` + `hftbacktest 2.4.4`, `46` SHA-locked skills, `ADR-0001`..`ADR-0012`, `18` immutable `PINS.md` shelf SHAs; superseded on GitHub by public `seathatflowsinourveins/noesis`) |

## 2. Live Workspace Practice Ecosystem (`workspacePracticeEcosystem`, `ADR-0045` & `ADR-0046`)

| Role | Repository | Visibility | Sealed State (`2026-11-29`) |
| :--- | :--- | :--- | :--- |
| **AGY SOTA Foundation** | [`seathatflowsinourveins/agy-sota-convergence`](https://github.com/seathatflowsinourveins/agy-sota-convergence) | Public | `v3.3.13` (`a0ffd461`, pushed `0/0` to `origin/main`, `93` tracked files, `12/12` bounded MADR 4.0.0 ADRs, `18/18` manifest gates, **`82/82` (`100%`, `0` skipped) `unittest`**, Run #12 P2s closed (`os.walk` fail-closed rules discovery & bare retiring-model alias coverage), `audit_ecosystem_hygiene.py --strict` PASS (`0` findings), `actionlint` & `zizmor --strict-collection --offline rc=0`, `gitleaks` `0` leaks, live Cycle 2 `46786da8` Run `#13` `537fb7c3` `5.64M` tokens `15/15` PASS `82/82` `unittest` `0` P0 / `0` P1 / `1` P2, zero-wrapper `plugins/agy-sota-practice/`) |
| **Active Quant Successor** | [`seathatflowsinourveins/noesis`](https://github.com/seathatflowsinourveins/noesis) | Public | Active public Tier-0 quantitative trading & research successor on GitHub (`ab00e16c`, Mac & Noesis exact parity, `dirty=0`, `06106453` charter `8/8` + UTF-8 base64 `wsl_systemd_reconcile`/`docker_compose_up`/`wsl_systemd_timers` `14/14` + `run_live_paper_farm.ps1` `PREFLIGHT_OK`, `risk.py` SHA-256 immutable, `32/32` MADR 4.0 ADRs, `7/7` workflows, `MAC_BROKER_PORTS=0`, `0` `:9200` indices; `3` archived `tier0-quant` Mac automations `1b065e5a`/`4fadc91a`/`22e5acfd` cleanly disabled) |
| **Research Convergence** | [`seathatflowsinourveins/sota-research-convergence`](https://github.com/seathatflowsinourveins/sota-research-convergence) | Archived Private | Local research framework (`3f4f7fb`, fail-closed `de != 0` pytest guard + `0` bash heredocs + Seatbelt-isolated git/pytest/skillevaluator passing `[ALL 13 GATES PASSED]` `395 passed, 2 skipped, 0 deselected` inside primary, `chmod -RP a-w` RO-clone & real macOS `/usr/bin/sandbox-exec`, `7` planes / `52` active winners / `223` disjoint Atlas slugs, `1,197/1,200` `src/` LOC `+0`, `8/12` ADRs w/ `8/8` exact `adr/madr@4.0.0` headings + executable `ADR-0006` Trading Incentives & `ADR-0007` Arbitrage-Free Options Design Marimo notebooks, `uv.lock=328 == sbom=328` `0` blocking CVEs, `3/3` `marimo check --strict`, `14` invariant tests, `zizmor rc=0`, `gitleaks` `0` leaks, XERJ `708` docs, CBM `1,473n/3,984e`) |
| **Mac SOTA Ecosystem** | [`seathatflowsinourveins/mac-sota-ecosystem`](https://github.com/seathatflowsinourveins/mac-sota-ecosystem) | Public | Sovereign Apple Silicon Mac SOTA Ecosystem (`451aab26`, PR #12 hardened w/ `step-security/harden-runner v2.23.0` on Linux+macOS & aligned `jdx/mise-action v5.3.0`, `protect-main` ruleset `#28352960`, `sha_pinning_required=true`, secret scanning + push protection + Dependabot enabled, `zizmor --persona=pedantic rc=0`, `50/50` pytest, CI `46311368698` green) |
| **TouchDesigner Studio** | `td-studio` | Local Private | Local TD `2025.33230` workspace (`99c9243fe`, `22` project-local TD/studio skills, `222` WIP files SHA-256 checkpointed onto `wip/phases-studio-checkpoint-20261129` `81221cd8`, Run #10 P1s closed, clean worktrees `td-sota-loop`, `td-ecosystem-lead` & `main` `dirty=0` **`387 + 179 = 566/566`** PASS inside `/usr/bin/sandbox-exec` Seatbelt, Run `#10` `ff323b01` `10.23M` tokens `0` P0, native Orca structured chat TD Ecosystem Lead `2bd81276`, CBM `8,878n/25,481e`, `7fedd4da` precheck `rc=0`) |
| **Sibling Hardened Labs** | `ai-systems-lab`, `systems-design-lab`, `Personal/studio` | Local Private | `3/3` isolated labs SHA-pinned CI + Seatbelt-hardened (`ai-systems-lab@a668a0f` Run #2 `83472691`, `systems-design-lab@2b558b5` Run #2 `01230c45`, `Personal/studio@ecd0fc3` Run #2 `4a7189fd` — `.github/workflows/ci.yml` + `dependabot.yml`, `0` P0, `dirty=0`, `0` bash heredocs, `DARWIN_USER_TEMP_DIR` + `/usr/bin/sandbox-exec` `12/12` `RO_CHECK_RC=0`, `zizmor rc=0`, isolated CBM `651/651/1113` & XERJ `340/340/447`, `3/3` Run #2 audited `0` P0) |

## 3. Archived Legacy Tier (`21` Read-Only Repositories, `actions_enabled=false`)

- **Next-Era Archived (`17`):** `agy-sota-harness`, `astrolabe`, `canon`, `cc-sota-harness`, `dsh-plugin-landscape`, `dsh-sota-harness`, `meridian`, `native-agent-stack`, `sota-compounding-lab`, `sota-dynamic-trail-c`, `sota-harness-foundation`, `sota-mover-ranker`, `sota-multi-model-workflows`, `sota-private-vault`, `sota-upstream-shelf-lock`, `trading-sota`, `tsl`.
- **Historical Archived (`4`):** `ecosystem-records`, `legacy-agent-stack-202610`, `legacy-edge-202611`, `legacy-movers-202611`.

## 4. Hard Firewalls (`ADR-0040` & `ADR-0046`)

- **Causal Pre-Wall:** Research discovery reads strictly historical data `<= 2026-10-15` (`pit_wall_cutoff`).
- **Paper-Only & Risk Invariants:** Live real-money broker endpoints (`:4001`, `:7496`, live Alpaca) remain `100%` refused until statistical falsification passes (`CPCV`, `DSR`/`PBO`, `Hansen SPA`, `HAC`, proper scoring rules, `2x` costs); atomic stop cap `<= 2.00%` (`ADR-0022`) and `MAC_BROKER_PORTS=0`.
