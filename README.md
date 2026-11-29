# Native Agent Stack (`github.com/native-agent-stack` — `v4.0.0` Next-Era)

**Next-Era Two-Repository Organization: Sole Clean-Room Monorepo (`tier0-quant`) + Org Control Plane (`.github`).**

Following `ADR-0040`, `ADR-0044`, `ADR-0045`, and `ADR-0046`, all `17` superseded multi-repo repositories were sealed and archived read-only (`21` archived total alongside `4` historical archives), preserving `.github` (`public`) and `tier0-quant` (`archived_private` local Next-Era baseline) in `nextEraActiveTier` while registering the live `workspacePracticeEcosystem`: public [`seathatflowsinourveins/agy-sota-convergence`](https://github.com/seathatflowsinourveins/agy-sota-convergence) (`v3.3.5` @ `db2dbef`, zero-wrapper native AGY Plugin Pack, Multi-Runtime Cognitive Stack `ADR-0009`, Schema v2 SkillSpector baseline, `53/53` `unittest` `0` skipped, `15/15` RO-sandbox-safe `scripts/check.sh`, live Cycle 4 `505f6168` `PASS` & live Cycle 2 `46786da8` Run `#4` `PASS_WITH_FINDINGS` `0` blockers), public [`seathatflowsinourveins/noesis`](https://github.com/seathatflowsinourveins/noesis) (active quant successor), local-private `td-studio` (`f3e948d`, `22` TD/studio skills, `main` `352 + 179` & clean worktrees `319` offline `pytest`, native Orca structured chat Lead `2bd81276`, CBM `10,335n/28,631e`, live `7fedd4da` Run `#2` `0` P0), RO-sandbox-hardened sibling labs (`ai-systems-lab@454c59b`, `systems-design-lab@12b59f7`, `Personal/studio@20586e5` — `3/3` `12/12` `chmod -R a-w` `RO_CHECK_RC=0`), and archived-private `tier0-quant` & `sota-research-convergence` (`2fdbaa0`, `8/12` ADRs w/ `8/8` `## Considered Options` incl. executable `ADR-0006` Trading Incentives & `ADR-0007` Options Design Marimo notebooks, `3/3` `marimo check --strict`, `13/13` RO-sandbox PASS, `384` `pytest`, live `0e4e7c57` Run `#2`).

- **Control Plane Manifest:** [`ECOSYSTEM_ORG_MANIFEST.json`](ECOSYSTEM_ORG_MANIFEST.json) (`schemaVersion: "4.0.0"`, `workspacePracticeEcosystem` registered)
- **Organization ADRs:** [`docs/adr/CATALOG.md`](docs/adr/CATALOG.md) (`46` MADR 4.0 ADRs)
- **Reusable GitHub SOTA Workflows:** [`reusable-agy-sota-practice.yml`](.github/workflows/reusable-agy-sota-practice.yml), [`reusable-sota-gate.yml`](.github/workflows/reusable-sota-gate.yml), [`reusable-sota-lane-maintenance.yml`](.github/workflows/reusable-sota-lane-maintenance.yml) (40-char SHA-pinned, `step-security/harden-runner v2.23.0`, `gitleaks v8.30.1`, `zizmor v1.33.1`)
- **Standalone Merge Gate:** [`scripts/merge_gate.py`](scripts/merge_gate.py) (zero leaks, `40`-char SHA-pinned GitHub Actions, `18` `PINS.md` shelf SHAs)
- **Pre-Wall & Execution Firewalls:** Strictly historical discovery `<= 2026-10-15`, `<= 2.00%` atomic initial stop (`ADR-0022`), and hard-refused live broker endpoints (`:4001`, `:7496`).

## Clean New Install
```bash
git clone https://github.com/seathatflowsinourveins/tier0-quant.git && cd tier0-quant && bash scripts/orca_workspace_setup.sh
```
