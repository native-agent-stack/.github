# Native Agent Stack (`github.com/native-agent-stack` — `v4.0.0` Next-Era)

**Next-Era Two-Repository Organization: Control Plane (`.github`) + Clean-Room Baseline (`tier0-quant`), Federated With the Live `workspacePracticeEcosystem`.**

Following `ADR-0040`, `ADR-0044`, `ADR-0045`, and `ADR-0046`, all `17` superseded multi-repo repositories are sealed and archived read-only on GitHub alongside the `4` historical archives (`21` archived repos total), preserving `.github` (`public`) and `tier0-quant` (`archived_private` local Next-Era baseline; `3` archived Mac automations `1b065e5a`/`4fadc91a`/`22e5acfd` cleanly disabled) in `nextEraActiveTier` while registering the active `workspacePracticeEcosystem` (`agy-sota-convergence` `v3.3.8`, `noesis`, `sota-research-convergence` `ADR-0006`–`ADR-0008`, `td-studio`, and SHA-pinned CI sibling labs) across portable `Mac M5 Max` and stationary `Noesis` RTX 4090.

---

## 1. Next-Era Active Tier (`2` Repositories)

| Role | Repository | Visibility | Scope & Verification |
| :--- | :--- | :--- | :--- |
| **Control Plane** | [`.github`](https://github.com/native-agent-stack/.github) | Public | Org manifest (`schemaVersion: "4.0.0"`), `46` MADR 4.0 ADRs (`docs/adr/CATALOG.md`), standalone `scripts/merge_gate.py`, and 40-char SHA-pinned reusable CI (`harden-runner v2.23.0`, `gitleaks v8.30.1`, `zizmor v1.33.1`) |
| **Clean-Room Baseline** | `tier0-quant` | Archived Private | Local Next-Era baseline (`1e91633e`, `<= 3,500` prod LOC, `64` disjoint `L0`–`L10` winners, `NautilusTrader v2` + `hftbacktest 2.4.4`, `46` SHA-locked skills, `ADR-0001`..`ADR-0012`, `18` immutable `PINS.md` shelf SHAs; superseded on GitHub by public `seathatflowsinourveins/noesis`) |

## 2. Live Workspace Practice Ecosystem (`workspacePracticeEcosystem`, `ADR-0045` & `ADR-0046`)

| Role | Repository | Visibility | Sealed State (`2026-11-29`) |
| :--- | :--- | :--- | :--- |
| **AGY SOTA Foundation** | [`seathatflowsinourveins/agy-sota-convergence`](https://github.com/seathatflowsinourveins/agy-sota-convergence) | Public | `v3.3.8` (`e6ce7ea`, `93` tracked files, `12/12` bounded MADR 4.0.0 ADRs, `18/18` manifest gates, `15/15` primary & `chmod -R a-w` RO-sandbox PASS, `63/63` `unittest` `0` skipped on Mac, CI & Noesis Win32, fail-closed dual Ollama embedders `4/4` selected/indexed & 4-key `severity_counts` `0` warnings shared w/ `make skill-eval`, `19/19` Python pins + `13` GitHub SBOM `0` CVEs, `zizmor --persona=pedantic` & `actionlint rc=0`, live Cycle 2 `46786da8` Run `#8` `15/15` PASS `0` P0/P1, Noesis dual-host synced, zero-wrapper `plugins/agy-sota-practice/`) |
| **Active Quant Successor** | [`seathatflowsinourveins/noesis`](https://github.com/seathatflowsinourveins/noesis) | Public | Active public Tier-0 quantitative trading & research successor on GitHub (`a7fb530f`, Mac & Noesis exact parity, `dirty=0`, `32/32` MADR 4.0 ADRs, strict 3-key `orca.yaml`, `7/7` workflows `zizmor`/`actionlint rc=0`, `0` sub-frontier/legacy pins, global CBM `7,233n/29,163e`, `MAC_BROKER_PORTS=0`, `0` `:9200` indices; `3` archived `tier0-quant` Mac automations `1b065e5a`/`4fadc91a`/`22e5acfd` cleanly disabled) |
| **Research Convergence** | [`seathatflowsinourveins/sota-research-convergence`](https://github.com/seathatflowsinourveins/sota-research-convergence) | Archived Private | Local research framework (`d88e4a0`, `7` planes / `52` active winners / `223` disjoint Atlas slugs, `1,197/1,200` `src/` LOC, recursive `rglob("*.py")` sealing, `8/12` ADRs w/ `8/8` exact `adr/madr@4.0.0` headings + executable `ADR-0006` Trading Incentives & `ADR-0007` Arbitrage-Free Options Design Marimo notebooks, zero-CVE SOTA extras `scoringrules`/`QuantLib`/`pyvolr` machine-epsilon cross-validated `<= 1.14e-13`, `3/3` `marimo check --strict`, `14` invariant tests, `13/13` primary & `chmod -R a-w` `env -u TMPDIR` RO-sandbox PASS, live calibrated `0e4e7c57` Run `#3` `[ALL 13 GATES PASSED]` `rc=0` `dirty=0`, `392` `pytest`, `zizmor rc=0`, XERJ `701` docs, CBM `1,463n/3,934e`) |
| **TouchDesigner Studio** | `td-studio` | Local Private | Local TD `2025.33230` workspace (`0bd8133`, `22` project-local TD/studio skills, live `7fedd4da` Run `#4` `657f8735` `6.37M` tokens `0` P0 `530/530` offline tests PASS in `.toe`-deny Seatbelt, `main` `384 + 179` & clean worktrees `351 + 179 = 530/530` offline `pytest`, native Orca structured chat TD Ecosystem Lead `2bd81276`, CBM `10,394n/28,942e`, `7fedd4da` precheck `rc=0`, `td-sota-loop` & `td-ecosystem-lead` `dirty=0`) |
| **Sibling Hardened Labs** | `ai-systems-lab`, `systems-design-lab`, `Personal/studio` | Local Private | `3/3` isolated labs SHA-pinned CI + RO-sandbox hardened (`ai-systems-lab@b80a9d1`, `systems-design-lab@ed8d1e0`, `Personal/studio@ff7513f` — `.github/workflows/ci.yml` + `dependabot.yml`, `zizmor rc=0`, `actionlint rc=0`, `12/12` primary & `chmod -R a-w` `RO_CHECK_RC=0`, isolated CBM/XERJ synced, `3/3` Codex sentinel prechecks `rc=0`) |

## 3. Archived Legacy Tier (`21` Read-Only Repositories, `actions_enabled=false`)

- **Next-Era Archived (`17`):** `agy-sota-harness`, `astrolabe`, `canon`, `cc-sota-harness`, `dsh-plugin-landscape`, `dsh-sota-harness`, `meridian`, `native-agent-stack`, `sota-compounding-lab`, `sota-dynamic-trail-c`, `sota-harness-foundation`, `sota-mover-ranker`, `sota-multi-model-workflows`, `sota-private-vault`, `sota-upstream-shelf-lock`, `trading-sota`, `tsl`.
- **Historical Archived (`4`):** `ecosystem-records`, `legacy-agent-stack-202610`, `legacy-edge-202611`, `legacy-movers-202611`.

## 4. Hard Firewalls (`ADR-0040` & `ADR-0046`)

- **Causal Pre-Wall:** Research discovery reads strictly historical data `<= 2026-10-15` (`pit_wall_cutoff`).
- **Paper-Only & Risk Invariants:** Live real-money broker endpoints (`:4001`, `:7496`, live Alpaca) remain `100%` refused until statistical falsification passes (`CPCV`, `DSR`/`PBO`, `Hansen SPA`, `HAC`, proper scoring rules, `2x` costs); atomic stop cap `<= 2.00%` (`ADR-0022`) and `MAC_BROKER_PORTS=0`.
