# ADR-0047: Promote Noesis, the Mac ecosystem, and AGY convergence

- **Status:** Accepted
- **Date:** 2026-12-19
- **Layer:** Organization governance
- **Evidence Grade:** GitHub default-branch commits, upstream releases, and OSI falsification probes
- **GitHub Evidence:** [Noesis upstream map](https://github.com/seathatflowsinourveins/noesis/blob/fffa10b2a87b4d18cac06f4c434167f50096646a/upstream-map.toml), [Mac ecosystem](https://github.com/seathatflowsinourveins/mac-sota-ecosystem/commit/6371939f81baac33d942df13b4a84c608ccbf1d9), [AGY convergence](https://github.com/seathatflowsinourveins/agy-sota-convergence/commit/957be1c4b59e28cf1737bb2d7ff86fa34e0e3ad9), [Orca v1.4.314](https://github.com/stablyai/orca/releases/tag/v1.4.314), [AGY CLI 1.6.0](https://github.com/google-antigravity/antigravity-cli/releases/tag/1.6.0), [OrchestratorInc/agent-orchestrator](https://github.com/OrchestratorInc/agent-orchestrator), [OpenHands/OpenHands](https://github.com/OpenHands/OpenHands), [aaif-goose/goose](https://github.com/aaif-goose/goose), [github/gh-aw](https://github.com/github/gh-aw), [The-PR-Agent/pr-agent](https://github.com/The-PR-Agent/pr-agent)
- **Revisit Trigger:** A peer is archived, its role moves, or Noesis changes its admitted upstreams.

## Context and Problem Statement

ADR-0040 established a two-repository boundary. ADR-0045 and ADR-0046 recorded evidence from additional workspaces. The quant baseline is now archived on GitHub. Its public successor, the Mac workstation ecosystem, and the AGY practice repository each maintain an active main branch with GitHub Actions enabled.

## Decision Outcome

The active tier comprises `.github`, `noesis`, `mac-sota-ecosystem`, and `agy-sota-convergence`. The manifest records the three peer main-branch SHAs. For workspaces with earlier verification results, `evidenceCommitSha` identifies the revision those results cover. The archive retains the original `tier0-quant` baseline SHA and its successor link.

The organization shelf retains 13 pins admitted by Noesis. Noesis rejects the legacy Alpaca adapter, uses the Nautilus IBKR integration, and lists Perspective as a watch. Its dashboard map points to FINOS Workspace and its plugins. The two Noesis-banned analytics packages are excluded from the register.

The original 2026-11-29 baseline pinned Orca v1.4.282 and AGY CLI 1.5.20 using the published setup, archive, and agent startup settings. [Orca configuration at v1.4.282](https://github.com/stablyai/orca/blob/v1.4.282/docs/site/content/docs/model/orca-yaml.mdx) · [AGY CLI 1.5.20 release](https://github.com/google-antigravity/antigravity-cli/releases/tag/1.5.20)

### Living Amendment (2026-12-19)

1. **Mac-Qualified Orca `v1.4.314` & AGY `1.6.0` with Strict 3-Key `orca.yaml` Compatibility:** `UPSTREAM.md` and `ECOSYSTEM_ORG_MANIFEST.json` advance the Mac-qualified worktree supervisor pin to `stablyai/orca` `v1.4.314` (`MIT`, [v1.4.314 release](https://github.com/stablyai/orca/releases/tag/v1.4.314), [orca-yaml.mdx at v1.4.314](https://github.com/stablyai/orca/blob/v1.4.314/docs/site/content/docs/model/orca-yaml.mdx)) and Google Antigravity CLI to `1.6.0` ([1.6.0 release](https://github.com/google-antigravity/antigravity-cli/releases/tag/1.6.0)), while strictly preserving the 3-key `orca.yaml` lifecycle contract (`setupAgentStartupPolicy`, `scripts.setup`, `scripts.archive`; zero `defaultTabs`, zero `|| true`) enforced fail-closed by `scripts/merge_gate.py`.
2. **Active `noesis@64cc0380` Sync & Legacy Reference Purge:** `ECOSYSTEM_ORG_MANIFEST.json` and `profile/README.md` synchronize `noesis` to `64cc0380d2064622d594e5c30cc5ee0cd681f8c6` (after PR `#531`, `56/56` MADR 4.0 ADRs, `14/14` workflows hardened with `step-security/harden-runner v2.24.0`, live green CI `50532797368`/`50532797438`) and purge obsolete `79f3deed` / `PR #104-#134` / `32/32 ADRs` / `v2.23.0` / retiring-model references.
3. **Deterministic Project-Scoped `.claude/settings.json` Sandbox (`W111 P0-02`):** `.github` adds a hookless project-scoped `.claude/settings.json` enforcing fail-closed OS `sandbox` (`enabled`, `failIfUnavailable`, `allowUnsandboxedCommands: false`, `autoAllowBashIfSandboxed: true`), Linux/WSL2-safe `filesystem.denyWrite` & `denyRead` (zero leading `//**/` wildcards, zero filename `*` globs, zero `~/`), `permissions.ask: []`, and `Read`/`Edit`/`Bash` denies (zero project-ignored `defaultMode`, zero ignored `Write(...)` rules) without weakening `scripts/merge_gate.py`'s broker-port firewall.

## Alternatives Considered

### Governance Boundary Alternatives

- **Keeping the three repositories solely in `workspacePracticeEcosystem`:** Rejected — leaves consumers of `nextEraActiveTier` pointing at an archived baseline (`tier0-quant`).
- **Overwriting historical verification metadata without tracking branch heads:** Rejected — attributes earlier checks to unverified revisions instead of pairing live main-branch SHAs with recorded CI run IDs.

### Verified OSI Upstream Falsifications (`>=3` Required — Dec 2026 Primary-Source Probes)

1. **`OrchestratorInc/agent-orchestrator` (`Apache-2.0`, `v0.16.2`, published `2026-12-19`, [repo](https://github.com/OrchestratorInc/agent-orchestrator)):** **Falsified / Rejected.** Introduces a separate multi-agent wrapper orchestration layer retired from `UPSTREAM.md`, duplicating isolated Git worktree supervision already provided directly by Mac-qualified `stablyai/orca` (`MIT`, `v1.4.314`) and native `AGY CLI` (`1.6.0`) under the strict 3-key `orca.yaml` contract.
2. **`OpenHands/OpenHands` (`MIT`, `v1.57.0`, published `2026-12-18`, [repo](https://github.com/OpenHands/OpenHands)):** **Falsified / Deferred.** Heavy containerized autonomous runtime server overlapping host-sandboxed `AGY` + `Orca v1.4.314` worktrees and project `.claude/settings.json` OS sandboxing; additionally, `v1.57.0` is inside the 7-day supply-chain cooldown window.
3. **`aaif-goose/goose` (`Apache-2.0`, `v1.64.0`, published `2026-12-17`, [repo](https://github.com/aaif-goose/goose)):** **Falsified / Deferred.** General-purpose developer agent harness overlapping our existing multi-family native stack (`AGY` / `Codex` / `Claude Code`) without native `v1/plugin.json` validation or paired-host Orca supervision; `v1.64.0` is also inside the 7-day cooldown window.
4. **`github/gh-aw` (`MIT`, `v1.4.8` @ `8320375318b28229673a6b518c5208d774f7f30c`, published `2026-12-05`, [repo](https://github.com/github/gh-aw)):** **Falsified / Not Adopted for `.github` Control Plane.** Markdown-compiled `.lock.yml` workflows conflict with `.github`'s deterministic hand-audited 40-char SHA-pinned `reusable-*.yml` contracts and `scripts/merge_gate.py`'s unconditional first-step `step-security/harden-runner` gate (and `v1.4.8` release notes flag breaking prerelease changes).
5. **`The-PR-Agent/pr-agent` (`MIT`, `v0.51.0`, published `2026-11-30`, [repo](https://github.com/The-PR-Agent/pr-agent)):** **Falsified / Rejected.** Hard-pins banned wrapper/telemetry dependencies (`litellm==1.110.1`, `langfuse==4.18.0`), disqualifying it for `.github/workflows/reusable-multi-model-review.yml` in favor of 40-char SHA-pinned `openai/codex-action` (`Apache-2.0`) and `google-github-actions/run-gemini-cli` (`Apache-2.0`).

## Verification Witness

The manifest tests check tier membership, archive continuity, agreement between the active and workspace pins, removal of retired register entries, zero legacy model slugs in `profile/README.md` and `ECOSYSTEM_ORG_MANIFEST.json`, `ADR-0047` OSI falsification coverage, and `.claude/settings.json` sandbox/deny hardening. The merge gate checks retained shelf SHAs against `UPSTREAM.md`, enforces the 3-key `orca.yaml` schema, and enforces zero secrets, home paths, and forbidden broker ports (`architecture_catalog.py --check`, `check_upstream_drift.py --check-parity`, `merge_gate.py`, `merge_gate.py --agy-policy`, `unittest`, `ruff`, `gitleaks`, `zizmor --strict-collection --offline --persona=pedantic`, `actionlint`).
