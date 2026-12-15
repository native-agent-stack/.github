# Native Agent Stack (`github.com/native-agent-stack` — `v4.0.0` Next-Era)

The organization control plane tracks three public peer repositories in its Next-Era active tier.

The peers are [Noesis](https://github.com/seathatflowsinourveins/noesis) for quantitative research, the [Mac ecosystem](https://github.com/seathatflowsinourveins/mac-sota-ecosystem) for Apple Silicon workstations, and [AGY convergence](https://github.com/seathatflowsinourveins/agy-sota-convergence) for Antigravity practice. The manifest records their main-branch pins and preserves the archived `tier0-quant` baseline. [Promotion decision](docs/adr/ADR-0047-promote-active-peer-repositories.md) · [Workspace evidence](profile/README.md)

- **Control Plane Manifest:** [`ECOSYSTEM_ORG_MANIFEST.json`](ECOSYSTEM_ORG_MANIFEST.json) (`schemaVersion: "4.0.0"`, `workspacePracticeEcosystem` registered)
- **Organization ADRs:** [`docs/adr/CATALOG.md`](docs/adr/CATALOG.md) (`47` MADR 4.0 ADRs)
- **Code Review Contract:** [`REVIEW.md`](REVIEW.md) (fail-closed cross-model review invariants for Codex, Gemini CLI, and Claude Code)
- **Reusable GitHub SOTA Workflows:** [`reusable-agy-sota-practice.yml`](.github/workflows/reusable-agy-sota-practice.yml), [`reusable-multi-model-review.yml`](.github/workflows/reusable-multi-model-review.yml), [`reusable-sota-gate.yml`](.github/workflows/reusable-sota-gate.yml), [`reusable-sota-lane-maintenance.yml`](.github/workflows/reusable-sota-lane-maintenance.yml) (40-char SHA-pinned, `step-security/harden-runner v2.24.0`, `gitleaks v8.30.1`, `zizmor v1.33.1`)
- **Standalone Merge Gate:** [`scripts/merge_gate.py`](scripts/merge_gate.py) (zero leaks, `40`-char SHA-pinned GitHub Actions, `13` shelf SHAs)
- **Pre-Wall & Execution Firewalls:** Strictly historical discovery `<= 2026-10-15`, `<= 2.00%` atomic initial stop (`ADR-0022`), and hard-refused live broker endpoints (`:4001`, `:7496`).

## Quant workspace

Clone the public successor and follow its [workspace instructions](https://github.com/seathatflowsinourveins/noesis#readme).

```bash
git clone https://github.com/seathatflowsinourveins/noesis.git
```
