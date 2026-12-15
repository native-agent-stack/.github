# Upstream Source-of-Truth Register (`native-agent-stack/.github` `v4.0.0`)

| Component | Pin / Commit | License | Source URL | Date Verified | Role | Origin |
|---|---|---|---|---|---|---|
| `actions/checkout` | `3d3c42e5aac5ba805825da76410c181273ba90b1` | MIT | https://github.com/actions/checkout | 2026-11-21 | 40-char SHA-pinned reusable organization CI checkout (`v7.0.1`) | upstream |
| `actions/setup-python` | `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` | MIT | https://github.com/actions/setup-python | 2026-11-28 | 40-char SHA-pinned Python runtime selector for reusable SOTA gate (`v7.1.0`) | upstream |
| `actions/upload-artifact` | `cf430e030ddbb5b0abf93d22962f4752f3646cd9` | MIT | https://github.com/actions/upload-artifact | 2026-11-30 | 40-char SHA-pinned artifact upload (`v7.0.2`) | upstream |
| `step-security/harden-runner` | `a0aec960f8e7f7f2a0335a089fb53d28a4bedeab` | Apache-2.0 | https://github.com/step-security/harden-runner | 2026-12-14 | Egress-auditing CI runner hardening (`v2.24.0`) | upstream |
| `openai/codex-action` | `306c6a196a99dcc6582530c396a19d2672d5e9ec` | Apache-2.0 | https://github.com/openai/codex-action | 2026-12-15 | 40-char SHA-pinned read-only Codex review action (`v1.14`) | upstream |
| `google-github-actions/run-gemini-cli` | `f77273f4c914e4bf38440cf36a0369cb64a37489` | Apache-2.0 | https://github.com/google-github-actions/run-gemini-cli | 2026-12-15 | 40-char SHA-pinned read-only Gemini CLI review action (`v0.1.22`) | upstream |
| `ruff` | `0.17.6` | MIT | https://github.com/astral-sh/ruff | 2026-11-30 | Python lint and formatting gate (`ruff check` + `ruff format --check`) | upstream |
| `gitleaks` | `v8.30.1` | MIT | https://github.com/gitleaks/gitleaks | 2026-11-21 | Zero-secret & zero-PII repository scan across active & archived org repositories | upstream |
| `zizmor` | `v1.33.1` | MIT | https://github.com/zizmorcore/zizmor | 2026-11-26 | Static GitHub Actions workflow security audit across `.github/workflows` | upstream |
| `orca` | `v1.4.282` | MIT | https://github.com/stablyai/orca | 2026-11-29 | Dual-machine (`Mac M5 Max <-> Noesis Win32 + Noesis-SOTA + Noesis-Carbon`) worktree orchestrator | upstream |
| `agy` | `1.5.20` | Proprietary | https://github.com/google-antigravity/antigravity-cli/releases/tag/1.5.20 | 2026-11-29 | Google Antigravity CLI | upstream |
| `codebase-memory-mcp` | `v0.12.1` | MIT | https://github.com/DeusData/codebase-memory-mcp | 2026-11-26 | Direct stdio AST/call-graph MCP across multi-model harnesses | upstream |
| `xerj` | `v1.0.0-rc.105` | Apache-2.0 | https://github.com/xerj-org/xerj | 2026-11-26 | Rust BM25/vector Memory & RAG server (`:9200` + `xerj mcp`) | upstream |
| `dspy` | `3.5.0` | MIT | https://github.com/stanfordnlp/dspy | 2026-11-21 | Programmatic LM signature & GEPA optimization | upstream |
| `skfolio` | `90e3fb907fab39d244d899f3caf4e9676889309c` | BSD-3-Clause | https://github.com/skfolio/skfolio | 2026-11-21 | Disjoint `CombinatorialPurgedCV` statistical gate | upstream |
| `arch` | `v9.0.0` | NCSA | https://github.com/bashtage/arch | 2026-11-21 | Native Hansen (2005) `SPA` & StationaryBootstrap verification | upstream |
| `zensical` | `v0.1.4` | MIT | https://github.com/zensical/zensical | 2026-11-28 | Rust-core MADR 4.0 ADR & architecture docs portal (`:8010`) | upstream |
| `cpython-stdlib` | Python `3.12+` | PSF-2.0 | https://github.com/python/cpython | 2026-11-21 | Fail-closed `merge_gate.py`, MADR 4.0 `architecture_catalog.py` & `unittest` control-plane checks | upstream |
| `alpaca-py` | `c42add7c0a7026e2ead3ed64e76f4def2b99fda4` | Apache-2.0 | https://github.com/alpacahq/alpaca-py | 2026-11-21 | ADR-0023 shelf pin (`v0.45.0`) | upstream |
| `alpaca-mcp-server` | `63cc4278d87b31f3ed4efcfaa55624095c6d7be8` | MIT | https://github.com/alpacahq/alpaca-mcp-server | 2026-11-21 | ADR-0023 shelf pin (`v2.4.1`, gated post-proof) | upstream |
| `nautilus_trader` | `da6b57aefdd62b44f675e434ffcfefca7f4025dd` | LGPL-3.0-or-later | https://github.com/nautechsystems/nautilus_trader | 2026-11-21 | ADR-0023 shelf pin (`v2.0.0rc9`, sole `Sim == Paper == Live` engine) | upstream |
| `polars` | `7f902bd3ffd27ff82d14278a09a295ff2f7aed92` | MIT | https://github.com/pola-rs/polars | 2026-11-21 | ADR-0023 shelf pin (`py-2.1.0`) | upstream |
| `duckdb` | `d54cbbe3df17e8e5ce68312f483b4155836112aa` | MIT | https://github.com/duckdb/duckdb | 2026-11-21 | ADR-0023 shelf pin (`v2.0.0`) | upstream |
| `edgartools` | `574c2bd15f6c629bceef03b6550ea8ac8abf3473` | MIT | https://github.com/dgunning/edgartools | 2026-11-21 | ADR-0023 shelf pin (`v6.2.0`) | upstream |
| `ml4t-diagnostic` | `19e76072e64a18c9ba56130e4a7bcc0bc871f57e` | MIT | https://github.com/ml4t/diagnostic | 2026-11-21 | ADR-0023 shelf pin (`v0.2.0`) | upstream |
| `hftbacktest` | `5f3ec40b2afb764e0fea112f941ed85523ef4e88` | MIT | https://github.com/nkaz001/hftbacktest | 2026-11-21 | ADR-0023 shelf pin (Rust `RiskAdverseQueueModel`) | upstream |
| `lightweight-charts` | `c29c51e1e5bc61981da5832c97797cb8283d120f` | Apache-2.0 | https://github.com/tradingview/lightweight-charts | 2026-11-21 | ADR-0023 shelf pin (post-proof gated) | upstream |
| `pandera` | `02b375ab43f39f8c5c5108695c1791fa04f99a26` | MIT | https://github.com/unionai-oss/pandera | 2026-11-21 | ADR-0023 shelf pin (`v0.35.0`) | upstream |
| `exchange_calendars` | `dbe38b1f6887434bbdd1a7d2df6ff8f1742a048a` | Apache-2.0 | https://github.com/gerrymanoim/exchange_calendars | 2026-11-21 | ADR-0023 shelf pin (`4.13.2`) | upstream |
| `statsmodels` | `278ff9950636cdd4939b4055e339a8e681d79cab` | BSD-3-Clause | https://github.com/statsmodels/statsmodels | 2026-11-21 | ADR-0023 shelf pin (`v0.15.0`) | upstream |
