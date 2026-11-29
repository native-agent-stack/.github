# Native Agent Stack (`github.com/native-agent-stack` — `v4.0.0` Next-Era)

**Next-Era Two-Repository Organization: Control Plane (`.github`) + Clean-Room Baseline (`tier0-quant`), Federated With the Live `workspacePracticeEcosystem`.**

Following `ADR-0040`, `ADR-0044`, `ADR-0045`, and `ADR-0046`, all `17` superseded multi-repo repositories are sealed and archived read-only on GitHub alongside the `4` historical archives (`21` archived repos total), preserving `.github` (`public`) and `tier0-quant` (`archived_private` local Next-Era baseline; `3` archived Mac automations `1b065e5a`/`4fadc91a`/`22e5acfd` cleanly disabled) in `nextEraActiveTier` while registering the active `workspacePracticeEcosystem` (`agy-sota-convergence` `v3.3.10`, `noesis`, `sota-research-convergence` `ADR-0006`–`ADR-0008`, `td-studio`, and SHA-pinned CI sibling labs) across portable `Mac M5 Max` and stationary `Noesis` RTX 4090.

---

## 1. Next-Era Active Tier (`2` Repositories)

| Role | Repository | Visibility | Scope & Verification |
| :--- | :--- | :--- | :--- |
| **Control Plane** | [`.github`](https://github.com/native-agent-stack/.github) | Public | Org manifest (`schemaVersion: "4.0.0"`), `46` MADR 4.0 ADRs (`docs/adr/CATALOG.md`), standalone `scripts/merge_gate.py`, and 40-char SHA-pinned reusable CI (`harden-runner v2.23.0`, `gitleaks v8.30.1`, `zizmor v1.33.1`) |
| **Clean-Room Baseline** | `tier0-quant` | Archived Private | Local Next-Era baseline (`1e91633e`, `<= 3,500` prod LOC, `64` disjoint `L0`–`L10` winners, `NautilusTrader v2` + `hftbacktest 2.4.4`, `46` SHA-locked skills, `ADR-0001`..`ADR-0012`, `18` immutable `PINS.md` shelf SHAs; superseded on GitHub by public `seathatflowsinourveins/noesis`) |

## 2. Live Workspace Practice Ecosystem (`workspacePracticeEcosystem`, `ADR-0045` & `ADR-0046`)

| Role | Repository | Visibility | Sealed State (`2026-11-29`) |
| :--- | :--- | :--- | :--- |
| **AGY SOTA Foundation** | [`seathatflowsinourveins/agy-sota-convergence`](https://github.com/seathatflowsinourveins/agy-sota-convergence) | Public | `v3.3.10` (`ae830f7`, `93` tracked files, `12/12` bounded MADR 4.0.0 ADRs, `18/18` manifest gates, `15/15` primary & `chmod -R a-w` RO-sandbox PASS, `74/74` `unittest` `0` skipped on Mac, CI & Noesis Win32, all `3` Run `#9` P2s closed, `6/6` exact GitHub Actions PURLs reconciled across workflows/Syft/OSV + `19/19` normalized Python pins `0` CVEs, `zizmor --persona=pedantic` & `actionlint rc=0`, live Cycle 4 `505f6168` Run `#3` `aa2b51dc` `PASS` & Cycle 2 `46786da8` Run `#10` `c46b008a` `4.07M` tokens `15/15` PASS `0` P0/P1, XERJ `765` docs, CBM `1,908n/4,082e`, Noesis dual-host synced, zero-wrapper `plugins/agy-sota-practice/`) |
| **Active Quant Successor** | [`seathatflowsinourveins/noesis`](https://github.com/seathatflowsinourveins/noesis) | Public | Active public Tier-0 quantitative trading & research successor on GitHub (`91478c8b`, Mac synced `PR #84/#85`, `dirty=0`, `32/32` MADR 4.0 ADRs, strict 3-key `orca.yaml`, `7/7` workflows `zizmor`/`actionlint rc=0`, `0` sub-frontier/legacy pins, global CBM `7,283n/29,469e` `changed_total=0`, `MAC_BROKER_PORTS=0`, `0` `:9200` indices; `3` archived `tier0-quant` Mac automations `1b065e5a`/`4fadc91a`/`22e5acfd` cleanly disabled) |
| **Research Convergence** | [`seathatflowsinourveins/sota-research-convergence`](https://github.com/seathatflowsinourveins/sota-research-convergence) | Archived Private | Local research framework (`a2c1fde`, `7` planes / `52` active winners / `223` disjoint Atlas slugs, `1,197/1,200` `src/` LOC `+0`, `8/12` ADRs w/ `8/8` exact `adr/madr@4.0.0` headings + executable `ADR-0006` Trading Incentives & `ADR-0007` Arbitrage-Free Options Design Marimo notebooks, `isolate_workspace.py` `TMPDIR`-safe + Gate 13 exact `uv.lock` vs Syft `328/328` parity confirmed in live `0e4e7c57` Run `#5` `8c09d0c4`, `3/3` `marimo check --strict`, `14` invariant tests, `13/13` primary & `chmod -R a-w` `env -u TMPDIR` RO-sandbox PASS, `394` `pytest`, `zizmor rc=0`, XERJ `784` docs, CBM `1,465n/3,949e`) |
| **TouchDesigner Studio** | `td-studio` | Local Private | Local TD `2025.33230` workspace (`d21be4b7`, `22` project-local TD/studio skills, all `3` Run `#5` P1 + `2` P2 + `.env` Seatbelt fixture closed, `25/25` WIP SHA-256 identical, live `7fedd4da` Run `#6` `2d46455d` `3.21M` tokens `0` P0 & `546/546` Seatbelt PASS `dirty=0`, `main` `400 + 179` & clean worktrees `367 + 179 = 546/546` offline `pytest`, native Orca structured chat TD Ecosystem Lead `2bd81276`, CBM `10,430n/29,173e`, `7fedd4da` precheck `rc=0`, `td-sota-loop` & `td-ecosystem-lead` `dirty=0`) |
| **Sibling Hardened Labs** | `ai-systems-lab`, `systems-design-lab`, `Personal/studio` | Local Private | `3/3` isolated labs SHA-pinned CI + RO-sandbox hardened (`ai-systems-lab@b80a9d1`, `systems-design-lab@ed8d1e0`, `Personal/studio@ff7513f` — `.github/workflows/ci.yml` + `dependabot.yml`, `zizmor rc=0`, `actionlint rc=0`, `12/12` primary & `chmod -R a-w` `RO_CHECK_RC=0`, isolated CBM/XERJ synced, `3/3` Codex sentinel prechecks `rc=0`) |

## 3. Archived Legacy Tier (`21` Read-Only Repositories, `actions_enabled=false`)

- **Next-Era Archived (`17`):** `agy-sota-harness`, `astrolabe`, `canon`, `cc-sota-harness`, `dsh-plugin-landscape`, `dsh-sota-harness`, `meridian`, `native-agent-stack`, `sota-compounding-lab`, `sota-dynamic-trail-c`, `sota-harness-foundation`, `sota-mover-ranker`, `sota-multi-model-workflows`, `sota-private-vault`, `sota-upstream-shelf-lock`, `trading-sota`, `tsl`.
- **Historical Archived (`4`):** `ecosystem-records`, `legacy-agent-stack-202610`, `legacy-edge-202611`, `legacy-movers-202611`.

## 4. Hard Firewalls (`ADR-0040` & `ADR-0046`)

- **Causal Pre-Wall:** Research discovery reads strictly historical data `<= 2026-10-15` (`pit_wall_cutoff`).
- **Paper-Only & Risk Invariants:** Live real-money broker endpoints (`:4001`, `:7496`, live Alpaca) remain `100%` refused until statistical falsification passes (`CPCV`, `DSR`/`PBO`, `Hansen SPA`, `HAC`, proper scoring rules, `2x` costs); atomic stop cap `<= 2.00%` (`ADR-0022`) and `MAC_BROKER_PORTS=0`.
