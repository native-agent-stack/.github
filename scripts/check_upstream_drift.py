#!/usr/bin/env python3
"""Offline parity & online upstream drift auditor for native-agent-stack/.github.

Pure Python 3.12+ stdlib (zero third-party imports, zero shell=True).
Verifies 1:1 parity across:
  - UPSTREAM.md <-> upstream-map.toml ([shelf_pins] 40-char SHAs & [areas])
  - .github/workflows/*.yml 40-char Action SHAs <-> UPSTREAM.md
  - Tool pins (gitleaks, zizmor, ruff, orca, agy, zensical) across UPSTREAM.md,
    .pre-commit-config.yaml, .github/workflows/ci.yml, and ECOSYSTEM_ORG_MANIFEST.json

Optionally queries live GitHub Releases/Tags and PyPI JSON API (--online).
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

UPSTREAM_ROW_RE = re.compile(
    r"^\|\s*`([^`]+)`\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(https://github\.com/[^\s|]+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|$"
)
USES_RE = re.compile(
    r"^\s*(?:-\s*)?uses:\s*['\"]?([^'\"\s#]+)['\"]?(?:\s*#\s*(.+?))?\s*$"
)
SHA40_RE = re.compile(r"^[0-9a-fA-F]{40}$")
PRERELEASE_RE = re.compile(r"(?:-rc|-alpha|-beta|\d+(?:a|b)\d+)", re.IGNORECASE)
PRECOMMIT_REV_RE = re.compile(
    r"^\s*-\s*repo:\s*https://github\.com/([^\s]+)\s*$\n\s*rev:\s*[0-9a-f]{40}\s*#\s*frozen:\s*v?([^\s]+)",
    re.MULTILINE,
)

PYPI_PACKAGES: dict[str, str] = {
    "ruff": "ruff",
    "zizmor": "zizmor",
    "zensical": "zensical",
    "dspy": "dspy",
    "skfolio": "skfolio",
    "arch": "arch",
    "alpaca-py": "alpaca-py",
    "alpaca-mcp-server": "alpaca-mcp-server",
    "polars": "polars",
    "duckdb": "duckdb",
    "edgartools": "edgartools",
    "ml4t-diagnostic": "ml4t-diagnostic",
    "pandera": "pandera",
    "exchange_calendars": "exchange-calendars",
    "statsmodels": "statsmodels",
}


def _https_get_json(
    url: str, headers: dict[str, str] | None = None, timeout: float = 15.0
) -> Any:
    if not url.startswith("https://"):
        raise ValueError(f"Refusing non-HTTPS upstream URL: {url!r}")
    req_headers = {
        "Accept": "application/json",
        "User-Agent": "dot-github-upstream-watch/1.0",
    }
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
    return json.loads(raw)


def _parse_upstream_md(
    upstream_md_path: Path, errors: list[str]
) -> dict[str, dict[str, str]]:
    rows: dict[str, dict[str, str]] = {}
    for lineno, raw_line in enumerate(
        upstream_md_path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        stripped = raw_line.strip()
        if not stripped.startswith("| `"):
            continue
        m = UPSTREAM_ROW_RE.match(stripped)
        if not m:
            errors.append(f"UPSTREAM.md:{lineno}: malformed table row")
            continue
        comp, pin, lic, url, date_verified, role, origin = [
            g.strip() for g in m.groups()
        ]
        pin = pin.strip("`").strip()
        if comp in rows:
            errors.append(f"UPSTREAM.md:{lineno}: duplicate component {comp!r}")
            continue
        repo_part = url.removeprefix("https://github.com/").rstrip("/")
        # Handle release/tag deep links like .../releases/tag/1.5.20
        if "/releases/" in repo_part:
            repo_part = repo_part.split("/releases/", 1)[0]
        rows[comp] = {
            "pin": pin,
            "license": lic,
            "url": url,
            "repo": repo_part,
            "date_verified": date_verified,
            "role": role,
            "origin": origin,
        }
    return rows


def check_parity(repo_root: Path) -> tuple[list[str], dict[str, dict[str, Any]]]:
    """Run fail-closed offline parity checks and return (errors, upstream_targets)."""
    errors: list[str] = []
    manifest_path = repo_root / "ECOSYSTEM_ORG_MANIFEST.json"
    upstream_md_path = repo_root / "UPSTREAM.md"
    upstream_map_path = repo_root / "upstream-map.toml"
    precommit_path = repo_root / ".pre-commit-config.yaml"
    wf_dir = repo_root / ".github" / "workflows"
    ci_path = wf_dir / "ci.yml"
    weekly_path = wf_dir / "weekly-upstream-drift.yml"

    for req in (
        manifest_path,
        upstream_md_path,
        upstream_map_path,
        precommit_path,
        ci_path,
        weekly_path,
    ):
        if not req.is_file():
            errors.append(f"Missing required parity file: {req.relative_to(repo_root)}")
    if errors:
        return errors, {}

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    upstream_map = tomllib.loads(upstream_map_path.read_text(encoding="utf-8"))
    precommit_text = precommit_path.read_text(encoding="utf-8")
    ci_text = ci_path.read_text(encoding="utf-8")
    md_rows = _parse_upstream_md(upstream_md_path, errors)

    # 1. upstream-map.toml [shelf_pins] & [areas] <-> UPSTREAM.md
    areas = upstream_map.get("areas", {})
    if not isinstance(areas, dict) or not areas:
        errors.append("upstream-map.toml missing non-empty [areas]")
    else:
        for rel_area in sorted(areas):
            if not (repo_root / str(rel_area)).is_file():
                errors.append(f"upstream-map.toml [areas] missing on disk: {rel_area}")

    shelf_pins = upstream_map.get("shelf_pins", {})
    if not isinstance(shelf_pins, dict) or len(shelf_pins) < 13:
        errors.append("upstream-map.toml [shelf_pins] must contain >= 13 pins")
    else:
        for name, sha in sorted(shelf_pins.items()):
            sha_str = str(sha).strip()
            if not SHA40_RE.fullmatch(sha_str):
                errors.append(
                    f"upstream-map.toml [shelf_pins.{name}] non-40-char SHA: {sha_str!r}"
                )
                continue
            if name not in md_rows:
                errors.append(f"UPSTREAM.md missing [shelf_pins] entry {name!r}")
            elif md_rows[name]["pin"] != sha_str:
                errors.append(
                    f"UPSTREAM.md {name}={md_rows[name]['pin']!r} != upstream-map.toml {sha_str!r}"
                )

    # 2. All .github/workflows/*.yml external Action SHAs <-> UPSTREAM.md
    for wf in sorted(wf_dir.glob("*.yml")):
        rel_wf = wf.relative_to(repo_root)
        for lineno, line in enumerate(
            wf.read_text(encoding="utf-8").splitlines(), start=1
        ):
            um = USES_RE.match(line)
            if not um:
                continue
            target = um.group(1).strip()
            if target.startswith(("./", "docker://")):
                continue
            if "@" not in target:
                errors.append(f"{rel_wf}:{lineno}: missing @SHA pin on {target!r}")
                continue
            action_repo, sha = target.split("@", 1)
            if not SHA40_RE.fullmatch(sha):
                errors.append(f"{rel_wf}:{lineno}: non-40-char SHA on {target!r}")
                continue
            if action_repo not in md_rows:
                errors.append(
                    f"{rel_wf}:{lineno}: action {action_repo!r} missing from UPSTREAM.md"
                )
            elif md_rows[action_repo]["pin"] != sha:
                errors.append(
                    f"{rel_wf}:{lineno}: {action_repo} SHA {sha} != UPSTREAM.md {md_rows[action_repo]['pin']}"
                )

    # 3. Tool pins across UPSTREAM.md, .pre-commit-config.yaml, ci.yml & ECOSYSTEM_ORG_MANIFEST.json
    std = manifest.get("workspacePracticeEcosystem", {}).get(
        "githubSotaWorkflowStandard", {}
    )
    pc_revs = {
        repo.lower(): ver for repo, ver in PRECOMMIT_REV_RE.findall(precommit_text)
    }

    for tool_key, manifest_field, pc_repo in (
        ("gitleaks", "gitleaksPin", "gitleaks/gitleaks"),
        ("zizmor", "zizmorPin", "zizmorcore/zizmor-pre-commit"),
    ):
        md_pin = md_rows.get(tool_key, {}).get("pin", "")
        mf_pin = str(std.get(manifest_field, "")).strip()
        if not md_pin:
            errors.append(f"UPSTREAM.md missing {tool_key!r}")
        elif md_pin != mf_pin:
            errors.append(
                f"UPSTREAM.md {tool_key}={md_pin!r} != manifest {manifest_field}={mf_pin!r}"
            )
        if md_pin and md_pin not in ci_text:
            errors.append(f".github/workflows/ci.yml missing {tool_key} pin {md_pin!r}")
        pc_ver = pc_revs.get(pc_repo)
        if pc_ver is None:
            errors.append(f".pre-commit-config.yaml missing frozen rev for {pc_repo}")
        elif f"v{pc_ver.lstrip('v')}" != f"v{md_pin.lstrip('v')}":
            errors.append(
                f".pre-commit-config.yaml {pc_repo} frozen={pc_ver!r} != {md_pin!r}"
            )

    ruff_pin = md_rows.get("ruff", {}).get("pin", "")
    if not ruff_pin:
        errors.append("UPSTREAM.md missing 'ruff'")
    else:
        if f"ruff/releases/download/{ruff_pin}/" not in ci_text:
            errors.append(f".github/workflows/ci.yml missing ruff pin {ruff_pin!r}")
        if (
            "id: ruff-check" not in precommit_text
            or "id: ruff-format" not in precommit_text
        ):
            errors.append(
                ".pre-commit-config.yaml missing ruff-check / ruff-format hooks"
            )

    for md_key, std_key, prefix in (
        ("orca", "orcaPin", ""),
        ("agy", "agyCliPin", ""),
        ("zensical", "zensicalPin", "v"),
    ):
        md_pin = md_rows.get(md_key, {}).get("pin", "")
        mf_val = str(std.get(std_key, "")).strip()
        expected = (
            f"{prefix}{mf_val}" if mf_val and not mf_val.startswith(prefix) else mf_val
        )
        if not md_pin:
            errors.append(f"UPSTREAM.md missing {md_key!r}")
        elif md_pin != expected:
            errors.append(
                f"UPSTREAM.md {md_key}={md_pin!r} != manifest {std_key}={expected!r}"
            )

    # Build online query targets
    targets: dict[str, dict[str, Any]] = {}
    for comp, row in sorted(md_rows.items()):
        if comp == "cpython-stdlib":
            continue
        pin = row["pin"]
        category = "shelf-pin" if comp in shelf_pins else "upstream-pin"
        pinned_label = pin
        if SHA40_RE.fullmatch(pin):
            m_tag = re.search(r"`(v?\d+[^`]*)`", row["role"])
            pinned_label = m_tag.group(1) if m_tag else pin
            if comp not in shelf_pins:
                category = "github-action"
        targets[comp] = {
            "category": category,
            "repo": row["repo"],
            "pinned": pinned_label,
            "pypi_package": PYPI_PACKAGES.get(comp, ""),
        }

    return errors, targets


def _query_github(repo: str, pinned: str, gh_bin: str | None) -> tuple[str, str]:
    is_prerelease = bool(PRERELEASE_RE.search(pinned))
    if gh_bin:
        try:
            endpoint = (
                f"repos/{repo}/releases?per_page=1"
                if is_prerelease
                else f"repos/{repo}/releases/latest"
            )
            jq_expr = (
                ".[0] | [.tag_name, .published_at] | @tsv"
                if is_prerelease
                else "[.tag_name, .published_at] | @tsv"
            )
            proc = subprocess.run(
                [gh_bin, "api", endpoint, "--jq", jq_expr],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            if (
                proc.returncode == 0
                and proc.stdout.strip()
                and not proc.stdout.strip().startswith("null")
            ):
                parts = proc.stdout.strip().split("\t")
                return parts[0], parts[1] if len(parts) > 1 else ""
            if not is_prerelease:
                pre_proc = subprocess.run(
                    [
                        gh_bin,
                        "api",
                        f"repos/{repo}/releases?per_page=1",
                        "--jq",
                        ".[0] | [.tag_name, .published_at] | @tsv",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=15,
                    check=False,
                )
                if (
                    pre_proc.returncode == 0
                    and pre_proc.stdout.strip()
                    and not pre_proc.stdout.strip().startswith("null")
                ):
                    parts = pre_proc.stdout.strip().split("\t")
                    return parts[0], parts[1] if len(parts) > 1 else ""
            tag_proc = subprocess.run(
                [gh_bin, "api", f"repos/{repo}/tags?per_page=1", "--jq", ".[0].name"],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            if tag_proc.returncode == 0 and tag_proc.stdout.strip():
                return tag_proc.stdout.strip(), ""
        except (subprocess.TimeoutExpired, OSError):
            pass

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    urls = (
        [
            f"https://api.github.com/repos/{repo}/releases?per_page=1",
            f"https://api.github.com/repos/{repo}/tags?per_page=1",
        ]
        if is_prerelease
        else [
            f"https://api.github.com/repos/{repo}/releases/latest",
            f"https://api.github.com/repos/{repo}/releases?per_page=1",
            f"https://api.github.com/repos/{repo}/tags?per_page=1",
        ]
    )
    for url in urls:
        try:
            data = _https_get_json(url, headers=headers)
        except (
            urllib.error.URLError,
            http.client.HTTPException,
            OSError,
            TimeoutError,
            ValueError,
        ):
            continue
        if isinstance(data, list) and data and isinstance(data[0], dict):
            tag = str(data[0].get("tag_name") or data[0].get("name") or "")
            pub = str(data[0].get("published_at") or "")
            if tag:
                return tag, pub
        elif isinstance(data, dict):
            tag = str(data.get("tag_name") or data.get("name") or "")
            pub = str(data.get("published_at") or "")
            if tag:
                return tag, pub
    return "unknown", ""


def _query_pypi(pkg: str) -> str:
    try:
        data = _https_get_json(f"https://pypi.org/pypi/{pkg}/json")
        if isinstance(data, dict):
            info = data.get("info", {})
            if isinstance(info, dict):
                ver = str(info.get("version", "")).strip()
                if ver:
                    return ver
    except (
        urllib.error.URLError,
        http.client.HTTPException,
        OSError,
        TimeoutError,
        ValueError,
    ):
        pass
    return "unknown"


def _normalize_tag(tag: str) -> str:
    t = tag.strip()
    if "@" in t and not t.startswith("v"):
        t = t.rsplit("@", 1)[-1]
    for prefix in ("rust-v", "py-v", "py-", "v"):
        if t.startswith(prefix):
            t = t[len(prefix) :]
            break
    return t


def run_online_checks(targets: dict[str, dict[str, Any]]) -> dict[str, Any]:
    gh_bin = shutil.which("gh")
    items: list[dict[str, Any]] = []
    for key in sorted(targets.keys()):
        entry = targets[key]
        repo = str(entry.get("repo", "")).strip()
        pinned = str(entry.get("pinned", "")).strip()
        pypi_pkg = str(entry.get("pypi_package", "")).strip()

        latest_github, published_at = (
            _query_github(repo, pinned, gh_bin) if repo else ("unknown", "")
        )
        latest_pypi = _query_pypi(pypi_pkg) if pypi_pkg else ""

        norm_pinned = pinned.lstrip("v")
        latest_val: str | None = None
        if pypi_pkg and latest_pypi and latest_pypi != "unknown":
            latest_val = latest_pypi
        elif latest_github and latest_github != "unknown":
            latest_val = _normalize_tag(latest_github)

        if latest_val is None:
            status = "lookup-failed"
        elif SHA40_RE.fullmatch(norm_pinned):
            status = "sha-pinned-track"
        elif latest_val != norm_pinned:
            status = "drift-available"
        else:
            status = "current"

        items.append(
            {
                "name": key,
                "category": entry.get("category", ""),
                "repo": repo,
                "pypi_package": pypi_pkg or None,
                "pinned": pinned,
                "latest_github": latest_github,
                "latest_pypi": latest_pypi or None,
                "published_at": published_at,
                "status": status,
            }
        )

    return {
        "schema": "dot-github.upstream-drift.v1",
        "checked_count": len(items),
        "current_count": sum(1 for r in items if r["status"] == "current"),
        "drift_count": sum(1 for r in items if r["status"] == "drift-available"),
        "sha_tracked_count": sum(1 for r in items if r["status"] == "sha-pinned-track"),
        "lookup_failed_count": sum(1 for r in items if r["status"] == "lookup-failed"),
        "items": items,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "### Org Weekly Upstream Release Drift Report",
        "",
        (
            f"- Checked: `{report['checked_count']}` | Current: `{report['current_count']}` | "
            f"Drift Available: `{report['drift_count']}` | "
            f"SHA Tracked: `{report['sha_tracked_count']}` | "
            f"Lookup Failed: `{report['lookup_failed_count']}`"
        ),
        "",
        "| Component | Category | Pinned | GitHub Latest | PyPI Latest | Status |",
        "|---|---|---|---|---|---|",
    ]
    for item in report["items"]:
        lines.append(
            f"| `{item['name']}` | `{item['category']}` | `{item['pinned']}` | "
            f"`{item['latest_github']}` | `{item['latest_pypi'] or '-'}` | `{item['status']}` |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify offline upstream parity and online drift."
    )
    parser.add_argument(
        "--repo-root", type=Path, default=Path(__file__).resolve().parent.parent
    )
    parser.add_argument(
        "--check-parity",
        action="store_true",
        help="Run fail-closed offline parity checks",
    )
    parser.add_argument(
        "--online", action="store_true", help="Query live GitHub and PyPI endpoints"
    )
    parser.add_argument("--json-out", type=Path, default=None)
    parser.add_argument("--markdown-out", type=Path, default=None)
    parser.add_argument("--fail-on-drift", action="store_true")
    args = parser.parse_args(argv)

    if not args.check_parity and not args.online:
        args.check_parity = True

    repo_root = args.repo_root.resolve()
    errors, targets = check_parity(repo_root)
    if args.check_parity:
        if errors:
            for err in errors:
                print(f"[FAIL] {err}", file=sys.stderr)
            return 1
        print(f"CHECK_UPSTREAM_PARITY_OK=1 targets={len(targets)}")

    if args.online:
        if errors and not targets:
            for err in errors:
                print(f"[FAIL] {err}", file=sys.stderr)
            return 1
        report = run_online_checks(targets)
        if args.json_out is not None:
            args.json_out.parent.mkdir(parents=True, exist_ok=True)
            args.json_out.write_text(
                json.dumps(report, indent=2) + "\n", encoding="utf-8"
            )
        md = render_markdown(report)
        if args.markdown_out is not None:
            args.markdown_out.parent.mkdir(parents=True, exist_ok=True)
            args.markdown_out.write_text(md, encoding="utf-8")
        print(md)
        if args.fail_on_drift and report["drift_count"] > 0:
            return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
