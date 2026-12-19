# Code Review Contract (`native-agent-stack/.github`)

Canonical fail-closed review standard for automated and opposite-family PR reviews (Claude Code `/code-review` & `/eval-builder`, Codex `codex review` / `codex exec`, and Gemini CLI PR review). **Base-branch-only anchoring (`claude.dev` Dec 2026 contract):** hosted Claude Code reads `REVIEW.md` exclusively from the trusted default/base branch (`main`), never from incoming PR edits to `REVIEW.md`; local and CI Codex, AGY, and Gemini reviewers MUST likewise anchor `REVIEW.md` to the trusted base ref (never untrusted PR-head overrides or `pull_request_target` fork checkouts). Every finding must cite an exact file path, line range, and reproducible verification command or counterexample.

## Severity & Merge Policy

- **P0 / P1 (Block Before Merge):** Any MADR 4.0 ADR catalog drift, `ECOSYSTEM_ORG_MANIFEST.json` peer-SHA or archived-baseline violation, unpinned GitHub Action, missing per-job `step-security/harden-runner`, template-injection or `zizmor --pedantic` finding, `actionlint` warning, secret/home-path/Tailscale/broker-port leak, or AGY/Orca schema regression.
- **P2 (Fix or Explicitly Track):** Narrow edge-case precision gaps, missing negative-control unit tests, or stale non-blocking prose references.
- **Merge Strategy:** Merge via **`--merge --delete-branch`** (or `--squash --delete-branch` when appropriate) only after required `verify-org-manifest-and-adrs` ruleset (`#27960306`) and opposite-family review pass; never bypass `prek` (`--no-verify`), branch rulesets (`--admin`), or unresolved review threads.

## Fail-Closed Review Invariants

### 1. MADR 4.0 ADR Catalog & Manifest Bijection (`47` ADRs, `0` Drift)
- Every `docs/adr/ADR-XXXX-*.md` record MUST include all 6 required metadata bullets (`Status`, `Date`, `Layer`, `Evidence Grade`, `GitHub Evidence` citing `>=1` `https://github.com/owner/repo` URL, `Revisit Trigger`) and all 4 required sections (`## Context and Problem Statement`, `## Decision Outcome`, `## Alternatives Considered`, `## Verification Witness`).
- `docs/adr/CATALOG.md` (strict LF line endings, zero `\r`) and `ECOSYSTEM_ORG_MANIFEST.json` (`adrGovernance`) MUST have `0` drift under `python3 scripts/architecture_catalog.py --check`.

### 2. `ECOSYSTEM_ORG_MANIFEST.json` (`schemaVersion: "4.0.0"`) & Peer-SHA Integrity
- Preserve `schemaVersion: "4.0.0"`, `organization: "native-agent-stack"`, `studyWallDate: "2026-10-15"`, `executionFirewall.liveCapitalHardRefused: true`, and `repositories.nextEraActiveTier` keys strictly `{".github", "noesis", "mac-sota-ecosystem", "agy-sota-convergence"}`.
- Keep exact 1:1 `commitSha` equality between `repositories.nextEraActiveTier[peer]` and `workspacePracticeEcosystem[peer]` for all 3 active peers, keep `agy-sota-convergence` `version` + `manifestSha256` aligned with `manifest/compounding_manifest.v2.json` at its sealed `commitSha`, and keep `noesis.riskPySha256` immutable at `ad8071dcd4196c4c529c02107114ebfdda6692bc9d7c220031f1b19ea3e4d847`.
- Never mutate any of the `22` distinct 40-char `baselineSha` entries in `repositories.archivedLegacyTier` or set `actionsEnabled: true` on archived repos.

### 3. Supply-Chain, 40-Char SHA-Pinned Reusable Workflows & `zizmor --pedantic 0`
- Every remote `uses:` across `.github/workflows/*.yml` MUST be pinned to an immutable 40-char lowercase hex commit SHA matching `UPSTREAM.md` (`python3 scripts/check_upstream_drift.py --check-parity`), with zero retired wrappers in `UPSTREAM.md` and `>=13` paired 40-hex `[shelf_pins]` in `upstream-map.toml`.
- Every workflow MUST declare top-level `permissions: {}` with minimal job-level `permissions: { contents: read }`, and every job declaring `runs-on`/`steps` MUST begin unconditionally (no `if:`, no `continue-on-error: true`) with `step-security/harden-runner@a0aec960f8e7f7f2a0335a089fb53d28a4bedeab` (`v2.24.0`, `egress-policy: audit`) and `actions/checkout` `persist-credentials: false`.
- Pass all `inputs.*` strictly via `env:` (never raw `${{ inputs.* }}` inside shell `run:` blocks), avoid `SC2337`/SIGPIPE hazards, and require **`actionlint` `RC=0`** and **`zizmor --strict-collection --offline --persona=pedantic .` `0` findings**.

### 4. Reusable Multi-Model Review Workflow (`.github/workflows/reusable-multi-model-review.yml`)
- Optional `workflow_call` lanes (`codex-review` and `gemini-review`, zero Claude burn by default) are strictly for **trusted / maintainer-approved checkouts** when API secrets are supplied (never untrusted fork PRs with secrets) and MUST enforce strictly read-only execution with zero model-initiated repository mutations or privilege escalation:
  - `codex-review`: SHA-pinned `openai/codex-action` (`codex-version: "0.177.3"`, `sandbox: read-only`, `safety-strategy: drop-sudo`, default `gpt-6.3-astra`), permitting read-only sandboxed inspection while blocking filesystem writes, network access, and sudo, gated cleanly on `secrets.OPENAI_API_KEY`.
  - `gemini-review`: SHA-pinned `google-github-actions/run-gemini-cli` (`gemini_cli_version: "0.72.0"`, `upload_artifacts: "false"`, `use_vertex_ai: "false"`, `use_gemini_code_assist: "false"`, default `gemini-4-neon`), refusing repo-local `.env` / `.gemini/.env` (and symlinked `.gemini`) before execution, pre-trusting `$GITHUB_WORKSPACE` via isolated `python3 -I` in `~/.gemini/trustedFolders.json`, and additionally blocking shell execution, file writes, web fetch, and MCP calls outright via `settings` JSON (`"advanced":{"ignoreLocalEnv":true}`, read-only `tools.core`, `tools.exclude`, `mcpServers: {}`, `context.fileName` including `REVIEW.md`, and `security.auth.selectedType: "gemini-api-key"`), gated cleanly on `secrets.GEMINI_API_KEY`. (`run-gemini-cli` writes ephemeral runner-local `.gemini/` and `gemini-artifacts/` files that are never committed or uploaded.)

### 5. Zero-Secret, Home-Path, Broker-Port Firewall & AGY/Orca Hygiene
- Pass `scripts/merge_gate.py` with `0` tripwire hits (no secrets `.env*`/`age.txt`/tokens/`config.json`, no broker account IDs, no personal home paths, no Tailscale IPs/hosts, and zero active bindings on forbidden live broker ports `:4001`, `:7496`, `:8796`, `:8798`; enforce `MAC_BROKER_PORTS=0`) and `gitleaks` `0` leaks.
- Keep `AGENTS.md` `<= 45L / <= 1,600c` with `0` HTML comments, `GEMINI.md` symlinked to `AGENTS.md`, `.agents/rules/*.md <= 24,000 B` with valid snake_case `trigger:`, `orca.yaml` strict 3-key lifecycle schema (`setupAgentStartupPolicy`, `scripts.setup`, `scripts.archive`; zero `defaultTabs` or `|| true`), and zero retiring Nov-30 model slugs in governed paths.

### 6. Owner Rule #4 Dual-Workhorse Routing & `<= 50%` Claude Cap
- Primary dual workhorses across the control plane are **`Gemini 4 Neon`** (`agy`) and **`GPT-6.3-Astra`** (`codex`, Standard service `service_tier="default"`, `fast_mode=false`), keeping Claude Code strictly capped at **`<= 50%`** of Fable/Max weekly budget and preferring opposite-family verification (`Gemini <-> GPT <-> Claude`).

## Required Verification Gates Before Approval

```bash
python3 scripts/architecture_catalog.py --check
python3 scripts/check_upstream_drift.py --check-parity
python3 scripts/merge_gate.py
python3 scripts/merge_gate.py --agy-policy
python3 -m unittest discover -s tests -v
ruff check scripts tests && ruff format --check scripts tests
actionlint
zizmor --strict-collection --offline --persona=pedantic .
gitleaks git --redact --no-banner . && gitleaks dir --redact --no-banner .
```

- Expect `0` ADR/manifest drift, `CHECK_UPSTREAM_PARITY_OK=1`, `merge_gate.py` & `--agy-policy` PASS, `100%` `unittest` OK (`0` skipped), `ruff` clean, `actionlint RC=0`, `zizmor --pedantic` `0` findings, and `gitleaks` `0` leaks.
