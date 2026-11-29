#!/usr/bin/env python3
"""Fail-closed Org Merge Gate: zero secrets/home-paths, SHA-pinned Actions, MADR 4.0 & ADR-0023 parity."""

from __future__ import annotations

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
USES_RE = re.compile(r"^\s*-?\s*uses:\s*([^#\s]+)", re.MULTILINE)
SHA_PIN_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}$")
HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
ORCA_ALLOWED_TOP_KEYS = {"setupAgentStartupPolicy", "scripts"}
ORCA_ALLOWED_SCRIPT_KEYS = {"setup", "archive"}
ORCA_ALLOWED_POLICIES = {"wait-for-setup", "start-immediately"}


def _validate_workflow_uses(rel: str, txt: str) -> list[str]:
    """Require 40-char lowercase hex commit SHA pinning on every remote workflow/action uses:."""
    errors: list[str] = []
    for target in USES_RE.findall(txt):
        if target.startswith("./"):
            continue
        if not SHA_PIN_RE.match(target):
            errors.append(f"{rel}: unpinned GitHub Action '{target}' (must use 40-char SHA)")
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

    top_keys: dict[str, str] = {}
    script_keys: dict[str, str] = {}
    in_scripts = False
    for raw_line in orca_path.read_text(encoding="utf-8").splitlines():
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
            top_keys[key] = val.strip()
            if key == "scripts":
                in_scripts = True
        elif in_scripts and indent == 2:
            key, sep, val = stripped.partition(":")
            if not sep:
                errors.append(f"orca.yaml: malformed scripts entry {stripped!r}")
                continue
            script_keys[key.strip()] = val.strip()
        elif in_scripts and indent > 2:
            if script_keys:
                last = next(reversed(script_keys))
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
        sval = script_keys[skey].lstrip("|>").strip()
        if not sval:
            errors.append(f"orca.yaml: scripts.{skey} must be non-empty")
        elif "|| true" in sval:
            errors.append(f"orca.yaml: scripts.{skey} must not mask failures with '|| true'")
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


def main() -> int:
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

    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print(
        "PASS: merge_gate.py verified 0 leaks, 40-char SHA-pinned Actions, Orca 1.4.280, MADR 4.0 & ADR-0023 parity."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
