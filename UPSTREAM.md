# Upstream Source-of-Truth Register (`native-agent-stack/.github` `v4.0.0`)

| Component | Pin / Commit | License | Source URL | Date Verified | Role | Origin |
|---|---|---|---|---|---|---|
| `actions/checkout` | `3d3c42e5aac5ba805825da76410c181273ba90b1` | MIT | https://github.com/actions/checkout | 2026-11-21 | 40-char SHA-pinned reusable organization CI checkout (`v7.0.1`) | upstream |
| `actions/setup-python` | `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` | MIT | https://github.com/actions/setup-python | 2026-11-28 | 40-char SHA-pinned Python runtime selector for reusable SOTA gate (`v7.1.0`) | upstream |
| `step-security/harden-runner` | `aebdcf6156ab6691adf63218240e476564a1ed4c` | Apache-2.0 | https://github.com/step-security/harden-runner | 2026-11-26 | Egress-auditing CI runner hardening (`v2.23.0`) | upstream |
| `gitleaks` | `v8.30.1` | MIT | https://github.com/gitleaks/gitleaks | 2026-11-21 | Zero-secret & zero-PII repository scan across active & archived org repositories | upstream |
| `zizmor` | `v1.33.1` | MIT | https://github.com/zizmorcore/zizmor | 2026-11-26 | Static GitHub Actions workflow security audit across `.github/workflows` | upstream |
| `orca` | `v1.4.280` | MIT | https://github.com/stablyai/orca | 2026-11-28 | Dual-machine (`Mac M5 Max <-> Noesis Win32 + Noesis-SOTA + Noesis-Carbon`) worktree orchestrator | upstream |
| `codebase-memory-mcp` | `v0.12.1` | MIT | https://github.com/DeusData/codebase-memory-mcp | 2026-11-26 | Direct stdio AST/call-graph MCP across multi-model harnesses | upstream |
| `xerj` | `v1.0.0-rc.105` | Apache-2.0 | https://github.com/xerj-org/xerj | 2026-11-26 | Rust BM25/vector Memory & RAG server (`:9200` + `xerj mcp`) | upstream |
| `dspy` | `3.5.0` | MIT | https://github.com/stanfordnlp/dspy | 2026-11-21 | Programmatic LM signature & GEPA optimization | upstream |
| `skfolio` | `90e3fb907fab39d244d899f3caf4e9676889309c` | BSD-3-Clause | https://github.com/skfolio/skfolio | 2026-11-21 | Disjoint `CombinatorialPurgedCV` statistical gate | upstream |
| `arch` | `v9.0.0` | NCSA | https://github.com/bashtage/arch | 2026-11-21 | Native Hansen (2005) `SPA` & StationaryBootstrap verification | upstream |
| `openbb-workspace-backend` | `a6293707576e16edda8305adda95b07b6a4b968b` | MIT | https://github.com/openbq-org/backends-for-openbb | 2026-11-21 | Upstream-first OpenBB Workspace custom FastAPI backend (`:6900`) | upstream |
| `zensical` | `v0.1.4` | MIT | https://github.com/zensical/zensical | 2026-11-28 | Rust-core MADR 4.0 ADR & architecture docs portal (`:8010`) | upstream |
| `cpython-stdlib` | Python `3.12+` | PSF-2.0 | https://github.com/python/cpython | 2026-11-21 | Fail-closed `merge_gate.py`, MADR 4.0 `architecture_catalog.py` & `unittest` control-plane checks | upstream |
| `alpaca-py` | `c42add7c0a7026e2ead3ed64e76f4def2b99fda4` | Apache-2.0 | https://github.com/alpacahq/alpaca-py | 2026-11-21 | ADR-0023 shelf pin (`v0.45.0`) | upstream |
| `alpaca-mcp-server` | `63cc4278d87b31f3ed4efcfaa55624095c6d7be8` | MIT | https://github.com/alpacahq/alpaca-mcp-server | 2026-11-21 | ADR-0023 shelf pin (`v2.4.1`, gated post-proof) | upstream |
| `nautilus_trader` | `da6b57aefdd62b44f675e434ffcfefca7f4025dd` | LGPL-3.0-or-later | https://github.com/nautechsystems/nautilus_trader | 2026-11-21 | ADR-0023 shelf pin (`v2.0.0rc9`, sole `Sim == Paper == Live` engine) | upstream |
| `nautilus-alpaca` | `59685d56631b981018a189b5ced1a7000a50bfbd` | Apache-2.0 | https://github.com/gmatrunich/nautilus-alpaca | 2026-11-21 | ADR-0023 shelf pin (reference-only adapter) | upstream |
| `polars` | `7f902bd3ffd27ff82d14278a09a295ff2f7aed92` | MIT | https://github.com/pola-rs/polars | 2026-11-21 | ADR-0023 shelf pin (`py-2.1.0`) | upstream |
| `duckdb` | `d54cbbe3df17e8e5ce68312f483b4155836112aa` | MIT | https://github.com/duckdb/duckdb | 2026-11-21 | ADR-0023 shelf pin (`v2.0.0`) | upstream |
| `edgartools` | `574c2bd15f6c629bceef03b6550ea8ac8abf3473` | MIT | https://github.com/dgunning/edgartools | 2026-11-21 | ADR-0023 shelf pin (`v6.2.0`) | upstream |
| `ml4t-diagnostic` | `19e76072e64a18c9ba56130e4a7bcc0bc871f57e` | MIT | https://github.com/ml4t/diagnostic | 2026-11-21 | ADR-0023 shelf pin (`v0.2.0`) | upstream |
| `hftbacktest` | `5f3ec40b2afb764e0fea112f941ed85523ef4e88` | MIT | https://github.com/nkaz001/hftbacktest | 2026-11-21 | ADR-0023 shelf pin (Rust `RiskAdverseQueueModel`) | upstream |
| `ib_async` | `ab629f34c1823ea4c1542f32f07377208a86bdfd` | BSD-3-Clause | https://github.com/ib-api-reloaded/ib_async | 2026-11-21 | ADR-0023 shelf pin (`v2.1.0`, reference-only) | upstream |
| `perspective` | `0264ec13cd28ef4a2a136c8ef021c3c112bc8990` | Apache-2.0 | https://github.com/perspective-dev/perspective | 2026-11-21 | ADR-0023 shelf pin (`v5.9.2`, post-proof gated) | upstream |
| `lightweight-charts` | `c29c51e1e5bc61981da5832c97797cb8283d120f` | Apache-2.0 | https://github.com/tradingview/lightweight-charts | 2026-11-21 | ADR-0023 shelf pin (post-proof gated) | upstream |
| `quantstats` | `d1a214fb906e76f974f45cdccf923b601c67a756` | Apache-2.0 | https://github.com/ranaroussi/quantstats | 2026-11-21 | ADR-0023 shelf pin | upstream |
| `vectorbt` | `a52a984b631624bb9daf41cb19f532fe559cf0ef` | Apache-2.0 | https://github.com/polakowo/vectorbt | 2026-11-21 | ADR-0023 shelf pin (`v1.2.0`, reference-only) | upstream |
| `pandera` | `02b375ab43f39f8c5c5108695c1791fa04f99a26` | MIT | https://github.com/unionai-oss/pandera | 2026-11-21 | ADR-0023 shelf pin (`v0.35.0`) | upstream |
| `exchange_calendars` | `dbe38b1f6887434bbdd1a7d2df6ff8f1742a048a` | Apache-2.0 | https://github.com/gerrymanoim/exchange_calendars | 2026-11-21 | ADR-0023 shelf pin (`4.13.2`) | upstream |
| `statsmodels` | `278ff9950636cdd4939b4055e339a8e681d79cab` | BSD-3-Clause | https://github.com/statsmodels/statsmodels | 2026-11-21 | ADR-0023 shelf pin (`v0.15.0`) | upstream |
