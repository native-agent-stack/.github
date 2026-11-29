#!/usr/bin/env python3
"""Fail-closed Org Merge Gate: zero secrets/home-paths, SHA-pinned Actions, MADR 4.0 & ADR-0023 parity."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CREATE_NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0
SECRET_PATTERNS = (
    ("Broker Account ID", re.compile(r"\b(?:PA|DU)(?=[0-9A-Z]*[0-9])[0-9A-Z]{8,14}\b")),
    ("Alpaca Key Prefix", re.compile(r"\b(?:AK|PK)[0-9A-Z]{16,28}\b")),
    (
        "Private Key Header",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ),
    ("macOS Home Path", re.compile(r"(?<![A-Za-z0-9_*])/" + r"Users/[A-Za-z0-9._-]+/")),
    ("Linux Home Path", re.compile(r"(?<![A-Za-z0-9_*])/home/[A-Za-z0-9._-]+/")),
    ("Windows Home Path", re.compile(r"[A-Za-z]:[/\\]Users[/\\][A-Za-z0-9._-]+[/\\]")),
    ("Unescaped Single-Brace GH Expression", re.compile(r"\$\{\s*github\.")),
)
ACTIVE_BROKER_ENDPOINT_RE = re.compile(
    r"(?:localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1?\]|https?://[^\s/\"']+):(?:4001|7496|8796|8798)\b"
    r"|(?<![A-Za-z0-9_.])(?:4001|7496|8796|8798)\s*:\s*\d{2,5}\b"
    r"|--(?:broker-)?port(?:=|\s+)[\"']?(?:4001|7496|8796|8798)\b",
    re.IGNORECASE,
)
CODE_BROKER_PORT_RE = re.compile(
    r":(?:4001|7496|8796|8798)\b"
    r"|\b(?:port|ibkr_port|broker_port|tws_port|gateway_port|live_port|bind_port)\b\s*[:=]\s*[\"']?(?:4001|7496|8796|8798)\b"
    r"|\b(?:bind|listen|connect|serve|socket)\b[^\n]{0,40}\b(?:4001|7496|8796|8798)\b",
    re.IGNORECASE,
)
DOC_GOVERNANCE_HINT_RE = re.compile(
    r"(?i)\b(?:refus|prohibit|forbid|firewall|never|block|untouched|reject|disabl|paper-only|broker port|live lane|guardian)\w*"
)
DOC_OR_MANIFEST_FILES = {
    "AGENTS.md",
    "ECOSYSTEM_ORG_MANIFEST.json",
    "README.md",
    "SECURITY.md",
    "UPSTREAM.md",
    "profile/README.md",
}
USES_RE = re.compile(r"^\s*-?\s*uses:\s*([^#\s]+)", re.MULTILINE)
SHA_PIN_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}$")
HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
ORCA_ALLOWED_TOP_KEYS = {"setupAgentStartupPolicy", "scripts"}
ORCA_ALLOWED_SCRIPT_KEYS = {"setup", "archive"}
ORCA_ALLOWED_POLICIES = {"wait-for-setup", "start-immediately"}
ORCA_BLOCK_SCALARS = {"|", "|-", "|+", ">", ">-", ">+"}
RETIRING_MODEL_RE = re.compile(
    r"(?i)(gemini[-_ ]pro[-_ ]orchestrator[-_ ]argon|gemini[-_ ]4[-_ ]argon|gemini[-_ ]3[._-]8([-_ ]flash)?|gpt[-_ ]oss[-_ ]120b|(?:claude[-_ ](?:(?:sonnet|opus)[-_ ])?|(?:sonnet|opus)[-_ ]?)4[._-]6)"
)
HARDEN_STEP_USES_RE = re.compile(r"^uses:\s*step-security/harden-runner@([0-9a-f]{40})\b")


def _is_doc_or_manifest(rel: str) -> bool:
    """Return True for ADRs, manifests, and governance docs where prohibition statements live."""
    norm = rel.replace("\\", "/")
    return norm in DOC_OR_MANIFEST_FILES or (norm.startswith("docs/") and norm.endswith(".md"))


def _check_forbidden_broker_ports(rel: str, txt: str) -> list[str]:
    """Fail closed on active forbidden broker-port bindings/configs while allowing documented prohibitions."""
    errors: list[str] = []
    is_doc = _is_doc_or_manifest(rel)
    norm = rel.replace("\\", "/")
    for lineno, line in enumerate(txt.splitlines(), start=1):
        if ACTIVE_BROKER_ENDPOINT_RE.search(line):
            errors.append(
                f"{rel}:{lineno}: active forbidden broker-port endpoint/mapping (:4001/:7496/:8796/:8798)"
            )
            continue
        if is_doc:
            if (
                not norm.startswith("docs/adr/")
                and norm != "ECOSYSTEM_ORG_MANIFEST.json"
                and CODE_BROKER_PORT_RE.search(line)
                and not DOC_GOVERNANCE_HINT_RE.search(line)
            ):
                errors.append(
                    f"{rel}:{lineno}: undocumented broker-port reference (:4001/:7496/:8796/:8798)"
                )
            continue
        if CODE_BROKER_PORT_RE.search(line):
            errors.append(
                f"{rel}:{lineno}: forbidden broker-port binding/config in code/workflow/config"
            )
    return errors


def _extract_yaml_uses(text: str) -> list[str]:
    """Extract workflow/action uses: targets outside multiline run: script blocks."""
    targets: list[str] = []
    block_indent: int | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if block_indent is not None:
            if indent > block_indent:
                continue
            block_indent = None
        if re.match(r"^(?:-\s*)?run:\s*[|>][+-]?\s*(?:#.*)?$", stripped):
            block_indent = indent
            continue
        m = re.match(r"^(?:-\s*)?uses:\s*([^#\s]+)", stripped)
        if m:
            targets.append(m.group(1))
    return targets


def _validate_workflow_uses(rel: str, txt: str) -> list[str]:
    """Require 40-char lowercase hex commit SHA pinning on every remote workflow/action uses:."""
    errors: list[str] = []
    for target in _extract_yaml_uses(txt):
        if target.startswith("./"):
            continue
        if not SHA_PIN_RE.match(target):
            errors.append(f"{rel}: unpinned GitHub Action '{target}' (must use 40-char SHA)")
    return errors


def _validate_orca_yaml_text(orca_text: str) -> list[str]:
    """Strictly validate Orca 1.4.280 3-key orca.yaml rejecting duplicate keys and non-string scripts."""
    errors: list[str] = []
    top_keys: dict[str, str] = {}
    script_keys: dict[str, str] = {}
    script_is_block: dict[str, bool] = {}
    in_scripts = False
    for raw_line in orca_text.splitlines():
        if "\t" in raw_line[: len(raw_line) - len(raw_line.lstrip(" \t"))]:
            errors.append("orca.yaml: tabs are not allowed in YAML indentation")
            continue
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        if indent == 0:
            in_scripts = False
            key, sep, val = stripped.partition(":")
            if not sep:
                errors.append(f"orca.yaml: malformed top-level line {stripped!r}")
                continue
            key = key.strip()
            if key in top_keys:
                errors.append(f"orca.yaml: duplicate top-level key {key!r}")
                continue
            val = val.strip()
            top_keys[key] = val
            if key == "scripts":
                if val and not val.startswith("#"):
                    errors.append(f"orca.yaml: scripts must be a mapping, got {val!r}")
                in_scripts = True
        elif in_scripts and indent == 2:
            if stripped.startswith("-"):
                errors.append(f"orca.yaml: scripts must be a mapping, not a list ({stripped!r})")
                continue
            key, sep, val = stripped.partition(":")
            if not sep:
                errors.append(f"orca.yaml: malformed scripts entry {stripped!r}")
                continue
            key = key.strip()
            if key in script_keys:
                errors.append(f"orca.yaml: duplicate scripts key {key!r}")
                continue
            val = val.strip()
            if val.startswith(("[", "{")) or val.lower() in {"null", "~"}:
                errors.append(f"orca.yaml: scripts.{key} must be a YAML string, got {val!r}")
            script_is_block[key] = val in ORCA_BLOCK_SCALARS
            script_keys[key] = "" if script_is_block[key] else val
        elif in_scripts and indent > 2:
            if not script_keys:
                errors.append(f"orca.yaml: unexpected indented scripts entry {stripped!r}")
                continue
            last = next(reversed(script_keys))
            if not script_is_block.get(last, False):
                errors.append(
                    f"orca.yaml: scripts.{last} must be a YAML string, not a nested mapping/list ({stripped!r})"
                )
                continue
            script_keys[last] = f"{script_keys[last]} {stripped}".strip()
        else:
            errors.append(f"orca.yaml: unexpected indented entry {stripped!r}")

    if set(top_keys) != ORCA_ALLOWED_TOP_KEYS:
        errors.append(
            f"orca.yaml: top-level keys must be exactly {sorted(ORCA_ALLOWED_TOP_KEYS)} "
            f"(got {sorted(top_keys)})"
        )
    policy = top_keys.get("setupAgentStartupPolicy", "").strip("'\"")
    if policy not in ORCA_ALLOWED_POLICIES:
        errors.append(
            f"orca.yaml: setupAgentStartupPolicy must be one of {sorted(ORCA_ALLOWED_POLICIES)}"
        )
    if set(script_keys) != ORCA_ALLOWED_SCRIPT_KEYS:
        errors.append(
            f"orca.yaml: scripts must define exactly {sorted(ORCA_ALLOWED_SCRIPT_KEYS)} "
            f"(got {sorted(script_keys)})"
        )
    for skey in sorted(ORCA_ALLOWED_SCRIPT_KEYS & set(script_keys)):
        sval = script_keys[skey].strip()
        if not sval:
            errors.append(f"orca.yaml: scripts.{skey} must be non-empty")
        elif "|| true" in sval:
            errors.append(f"orca.yaml: scripts.{skey} must not mask failures with '|| true'")
    return errors


def _verify_orca_and_gemini(root: Path = ROOT) -> list[str]:
    """Verify GEMINI.md symlink and strict Orca 1.4.280 3-key orca.yaml using Python stdlib."""
    errors: list[str] = []
    gemini = root / "GEMINI.md"
    agents = root / "AGENTS.md"
    if not gemini.is_symlink() or gemini.resolve() != agents.resolve():
        errors.append("GEMINI.md must be a symlink resolving to AGENTS.md")

    orca_path = root / "orca.yaml"
    if not orca_path.is_file():
        return [*errors, "Missing orca.yaml"]
    errors.extend(_validate_orca_yaml_text(orca_path.read_text(encoding="utf-8")))
    return errors


def _has_paired_pin_entry(text: str, name: str, sha: str) -> bool:
    """Return True iff text pairs exact pin name and exact 40-hex SHA on the same line."""
    pattern = re.compile(
        rf"(?m)^(?=.*(?<![A-Za-z0-9_.-]){re.escape(name)}(?![A-Za-z0-9_.-]))(?=.*\b{re.escape(sha)}\b).*$"
    )
    return pattern.search(text) is not None


def _verify_adr0023_hard_upstream_rule(
    root: Path = ROOT, pins_file: Path | None = None
) -> list[str]:
    """Enforce ADR-0023 upstream-map, >=18 strict 40-hex shelf pins & UPSTREAM.md/PINS.md parity."""
    errors: list[str] = []
    upstream_md = root / "UPSTREAM.md"
    upstream_text = ""
    if not upstream_md.is_file():
        errors.append("ADR-0023: missing UPSTREAM.md")
    else:
        upstream_text = upstream_md.read_text(encoding="utf-8")

    umap = root / "upstream-map.toml"
    pins: dict[str, str] = {}
    if not umap.is_file():
        errors.append("ADR-0023: missing upstream-map.toml")
    else:
        try:
            parsed = tomllib.loads(umap.read_text(encoding="utf-8"))
            areas = parsed.get("areas")
            if not isinstance(areas, dict) or not areas:
                errors.append("ADR-0023: upstream-map.toml [areas] must be non-empty")
            else:
                for rel_area in areas:
                    if not (root / str(rel_area)).is_file():
                        errors.append(
                            f"ADR-0023: upstream-map.toml [areas] entry missing on disk: {rel_area}"
                        )
            raw_pins = parsed.get("shelf_pins")
            if not isinstance(raw_pins, dict) or len(raw_pins) < 18:
                errors.append(
                    "ADR-0023: upstream-map.toml [shelf_pins] must contain at least 18 core pins"
                )
            else:
                seen_shas: set[str] = set()
                for raw_key, raw_val in raw_pins.items():
                    key = str(raw_key).strip()
                    sha = str(raw_val).strip()
                    if not key:
                        errors.append("ADR-0023: empty key in [shelf_pins]")
                        continue
                    if not HEX40_RE.fullmatch(sha):
                        errors.append(
                            f"ADR-0023: shelf pin {key!r} has non-40-hex SHA {sha!r}"
                        )
                        continue
                    if sha in seen_shas:
                        errors.append(f"ADR-0023: duplicate shelf pin SHA {sha} on {key!r}")
                    seen_shas.add(sha)
                    pins[key] = sha
        except (OSError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"ADR-0023: upstream-map.toml parse error: {exc}")

    if pins and upstream_text:
        for name, sha in pins.items():
            row_re = re.compile(rf"^\|\s*`{re.escape(name)}`\s*\|\s*`([^`]+)`", re.MULTILINE)
            m = row_re.search(upstream_text)
            if m:
                up_ref = m.group(1).strip()
                if not HEX40_RE.fullmatch(up_ref) or up_ref != sha:
                    errors.append(
                        f"ADR-0023: UPSTREAM.md pin for {name} ({up_ref}) != upstream-map.toml ({sha})"
                    )
            elif pins_file is None:
                errors.append(
                    f"ADR-0023: shelf pin {name}@{sha[:12]} missing from UPSTREAM.md"
                )

    if pins:
        env_pins = os.environ.get("UPSTREAM_PINS_FILE", "").strip()
        if pins_file is not None:
            pins_md = pins_file
            explicit = True
        elif env_pins:
            pins_md = Path(env_pins)
            explicit = True
        else:
            pins_md = Path.home() / "Documents" / "upstream" / "PINS.md"
            explicit = os.environ.get("REQUIRE_UPSTREAM_PINS", "").strip() == "1"

        if pins_md.is_file():
            pins_text = pins_md.read_text(encoding="utf-8")
            for name, sha in pins.items():
                if not _has_paired_pin_entry(pins_text, name, sha):
                    errors.append(
                        f"ADR-0023: shelf pin {name}@{sha[:12]} missing paired entry in PINS.md"
                    )
        elif explicit:
            errors.append(f"ADR-0023: required PINS.md file not found: {pins_md}")
    return errors


def _extract_workflow_jobs(text: str) -> dict[str, str]:
    """Extract top-level job blocks from a GitHub Actions workflow YAML."""
    jobs: dict[str, list[str]] = {}
    in_jobs = False
    job_indent: int | None = None
    current_job: str | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            if current_job is not None:
                jobs[current_job].append(line)
            continue
        indent = len(line) - len(line.lstrip(" "))
        if not in_jobs:
            if indent == 0 and stripped == "jobs:":
                in_jobs = True
            continue
        if indent == 0:
            break
        if job_indent is None:
            job_indent = indent
        if indent == job_indent and ":" in stripped:
            key = stripped.split(":", 1)[0].strip()
            current_job = key
            jobs[current_job] = []
        elif current_job is not None:
            jobs[current_job].append(line)
    return {k: "\n".join(v) for k, v in jobs.items()}


def _first_step_has_unconditional_harden_runner(body: str) -> bool:
    """Return True iff the job's first step is an unconditional 40-hex step-security/harden-runner."""
    steps_indent: int | None = None
    first_dash_indent: int | None = None
    first_step_lines: list[str] = []
    for line in body.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if steps_indent is None:
            if stripped == "steps:":
                steps_indent = indent
            continue
        if indent <= steps_indent and not stripped.startswith("-"):
            break
        if first_dash_indent is None:
            if not stripped.startswith("-"):
                return False
            first_dash_indent = indent
            first_step_lines.append(stripped[1:].strip())
            continue
        if indent == first_dash_indent and stripped.startswith("-"):
            break
        if indent > first_dash_indent:
            first_step_lines.append(stripped)
    if not first_step_lines:
        return False
    has_harden = any(HARDEN_STEP_USES_RE.match(ln) for ln in first_step_lines)
    has_if = any(re.match(r"^if\s*:", ln) for ln in first_step_lines)
    return has_harden and not has_if


def _verify_agy_policy(root: Path = ROOT) -> list[str]:
    """Enforce AGY AGENTS.md/.agents/plugins budgets, retiring model scan, and per-job harden-runner."""
    errors: list[str] = []
    agents_md = root / "AGENTS.md"
    if agents_md.is_file():
        txt = agents_md.read_text(encoding="utf-8")
        lines = len(txt.splitlines())
        chars = len(txt)
        if lines > 45 or chars > 1600:
            errors.append(f"AGENTS.md exceeds budget: {lines}L/{chars}c > 45L/1600c")
        if re.search(r"<!--.*?-->", txt, re.DOTALL):
            errors.append("AGENTS.md contains HTML comments (must be 0)")

    fm_re = re.compile(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", re.DOTALL)
    valid_triggers = {"always_on", "glob", "model_decision", "manual"}
    rules_dir = root / ".agents" / "rules"
    if rules_dir.is_dir():
        for md in sorted(rules_dir.glob("*.md")):
            raw_bytes = md.read_bytes()
            if len(raw_bytes) > 24_000:
                errors.append(f"{md.relative_to(root)}: {len(raw_bytes)} B exceeds 24,000 B cap")
            m = fm_re.match(raw_bytes.decode("utf-8"))
            trig = re.search(r"^trigger:\s*(.+)$", m.group(1), re.MULTILINE) if m else None
            if not trig or trig.group(1).strip().strip("'\"") not in valid_triggers:
                errors.append(f"{md.relative_to(root)}: invalid or missing trigger frontmatter")

    tilde_deny_re = re.compile(r"(?:read_file|write_file|edit_file|command)\s*\(\s*~/")
    agents_root = root / ".agents"
    if agents_root.is_dir():
        for jf in sorted(agents_root.rglob("*.json")):
            if tilde_deny_re.search(jf.read_text(encoding="utf-8", errors="replace")):
                errors.append(f"{jf.relative_to(root)}: unexpanded ~/ deny rule found")

    scan_targets = [p for p in (root / "AGENTS.md", root / "orca.yaml") if p.is_file()]
    for base in (root / ".agents", root / "plugins", root / ".github" / "workflows"):
        if base.is_dir():
            scan_targets.extend(sorted(p for p in base.rglob("*") if p.is_file()))
    for target in scan_targets:
        hit = RETIRING_MODEL_RE.search(target.read_text(encoding="utf-8", errors="replace"))
        if hit:
            errors.append(f"{target.relative_to(root)}: retiring Nov-30 model slug '{hit.group(0)}'")

    wf_dir = root / ".github" / "workflows"
    if wf_dir.is_dir():
        for wf in sorted(p for p in wf_dir.iterdir() if p.is_file() and p.suffix in (".yml", ".yaml")):
            rel = wf.relative_to(root).as_posix()
            txt = wf.read_text(encoding="utf-8")
            errors.extend(_validate_workflow_uses(rel, txt))
            jobs = _extract_workflow_jobs(txt)
            if not jobs:
                errors.append(f"{rel}: declares 0 jobs")
            for job_id, body in jobs.items():
                has_runner = bool(re.search(r"^\s+(?:runs-on|steps):", body, re.MULTILINE))
                if has_runner and not _first_step_has_unconditional_harden_runner(body):
                    errors.append(
                        f"{rel}[job:{job_id}]: first step must be unconditional SHA-pinned step-security/harden-runner"
                    )
    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--agy-policy",
        action="store_true",
        help="Run only direct AGY practice, retiring-model & per-job harden-runner verification.",
    )
    args = ap.parse_args(argv)
    if args.agy_policy:
        agy_errors = _verify_agy_policy(ROOT)
        if agy_errors:
            for e in agy_errors:
                print(f"FAIL: {e}", file=sys.stderr)
            return 1
        print("PASS: AGY policy, retiring-model scan & unconditional per-job harden-runner verified.")
        return 0

    errors: list[str] = []
    sub_kw: dict[str, object] = {"capture_output": True, "text": True}
    if sys.platform == "win32":
        sub_kw["creationflags"] = CREATE_NO_WINDOW
    tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files"], check=True, **sub_kw)
    for rel in (ln.strip() for ln in tracked.stdout.splitlines() if ln.strip()):
        if rel == "scripts/merge_gate.py":
            continue
        fp = ROOT / rel
        if not fp.is_file() or fp.is_symlink():
            continue
        try:
            txt = fp.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for label, rx in SECRET_PATTERNS:
            if rx.search(txt):
                errors.append(f"{rel}: triggered {label}")
        errors.extend(_check_forbidden_broker_ports(rel, txt))
        if rel.startswith(".github/workflows/") and rel.endswith((".yml", ".yaml")):
            errors.extend(_validate_workflow_uses(rel, txt))

    cat = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "architecture_catalog.py"), "--check"],
        check=False,
        **sub_kw,
    )
    if cat.returncode != 0:
        errors.append(f"ADR catalog gate failed: {cat.stderr or cat.stdout}")

    errors.extend(_verify_orca_and_gemini(ROOT))
    errors.extend(_verify_adr0023_hard_upstream_rule(ROOT))
    errors.extend(_verify_agy_policy(ROOT))

    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print(
        "PASS: merge_gate.py verified 0 leaks, broker-port firewall, 40-char SHA-pinned Actions, AGY policy, Orca 1.4.280, MADR 4.0 & ADR-0023 parity."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
