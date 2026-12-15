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
TRIPWIRE_PATTERNS = (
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
    (
        "Private Tailscale IP",
        re.compile(
            r"\b100\.(?:6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])\.\d{1,3}\.\d{1,3}\b"
        ),
    ),
    (
        "Private Tailscale Hostname",
        re.compile(r"\b[A-Za-z0-9-]+\.ts\.net\b", re.IGNORECASE),
    ),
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
    "REVIEW.md",
    "SECURITY.md",
    "UPSTREAM.md",
    "profile/README.md",
}
SHA_PIN_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}$")
HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
ORCA_ALLOWED_TOP_KEYS = {"setupAgentStartupPolicy", "scripts"}
ORCA_ALLOWED_SCRIPT_KEYS = {"setup", "archive"}
ORCA_ALLOWED_POLICIES = {"wait-for-setup", "start-immediately"}
ORCA_BLOCK_SCALARS = {"|", "|-", "|+", ">", ">-", ">+"}
RETIRING_MODEL_RE = re.compile(
    r"(?i)(gemini[-_ ]pro[-_ ]orchestrator[-_ ]argon|gemini[-_ ]4[-_ ]argon|gemini[-_ ]3[._-]8([-_ ]flash)?|gpt[-_ ]oss[-_ ]120b|(?:claude[-_ ](?:(?:sonnet|opus)[-_ ])?|(?:sonnet|opus)[-_ ]?)4[._-]6)"
)
HARDEN_RUNNER_USES_RE = re.compile(r"^step-security/harden-runner@[0-9a-f]{40}$")


def _is_doc_or_manifest(rel: str) -> bool:
    """Return True for ADRs, manifests, and governance docs where prohibition statements live."""
    norm = rel.replace("\\", "/")
    return norm in DOC_OR_MANIFEST_FILES or (
        norm.startswith("docs/") and norm.endswith(".md")
    )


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


class _YamlDuplicateKeyError(ValueError):
    """Raised when a YAML mapping contains a duplicate key."""

    def __init__(self, key: str, path: str = "") -> None:
        self.key = key
        self.path = path
        prefix = f"duplicate {path} key" if path else "duplicate key"
        super().__init__(f"{prefix} {key!r}")


def _strip_yaml_comment(raw: str) -> str:
    """Strip inline # comments outside single- and double-quoted strings."""
    in_sq = False
    in_dq = False
    esc = False
    for idx, ch in enumerate(raw):
        if esc:
            esc = False
            continue
        if in_dq:
            if ch == "\\":
                esc = True
            elif ch == '"':
                in_dq = False
        elif in_sq:
            if ch == "'":
                in_sq = False
        elif ch == "'":
            in_sq = True
        elif ch == '"':
            in_dq = True
        elif ch == "#" and (idx == 0 or raw[idx - 1].isspace()):
            return raw[:idx].rstrip()
    return raw.rstrip()


def _unquote_yaml_key(raw: str) -> str:
    s = raw.strip()
    if len(s) >= 2 and (
        (s[0] == '"' and s[-1] == '"') or (s[0] == "'" and s[-1] == "'")
    ):
        return s[1:-1]
    return s


def _split_yaml_mapping_pair(text: str) -> tuple[str, str] | None:
    """Split 'key: value' at the first colon outside quotes followed by space or EOL."""
    in_sq = False
    in_dq = False
    esc = False
    for idx, ch in enumerate(text):
        if esc:
            esc = False
            continue
        if in_dq:
            if ch == "\\":
                esc = True
            elif ch == '"':
                in_dq = False
        elif in_sq:
            if ch == "'":
                in_sq = False
        elif ch == "'":
            in_sq = True
        elif ch == '"':
            in_dq = True
        elif ch == ":" and (idx + 1 == len(text) or text[idx + 1] == " "):
            return _unquote_yaml_key(text[:idx]), text[idx + 1 :].strip()
    return None


def _split_flow_top_level(inner: str) -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    in_sq = False
    in_dq = False
    esc = False
    for ch in inner:
        buf.append(ch)
        if esc:
            esc = False
            continue
        if in_dq:
            if ch == "\\":
                esc = True
            elif ch == '"':
                in_dq = False
        elif in_sq:
            if ch == "'":
                in_sq = False
        elif ch == "'":
            in_sq = True
        elif ch == '"':
            in_dq = True
        elif ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
        elif ch == "," and depth == 0:
            buf.pop()
            item = "".join(buf).strip()
            if item:
                parts.append(item)
            buf = []
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _parse_yaml_scalar_or_flow(expr: str) -> object:
    s = expr.strip()
    if not s:
        return None
    if len(s) >= 2 and s[0] == "{" and s[-1] == "}":
        out: dict[str, object] = {}
        inner = s[1:-1].strip()
        if not inner:
            return out
        for entry in _split_flow_top_level(inner):
            pair = _split_yaml_mapping_pair(entry)
            if pair is None:
                raise ValueError(f"malformed flow mapping entry {entry!r}")
            k, v = pair
            if k in out:
                raise _YamlDuplicateKeyError(k)
            out[k] = _parse_yaml_scalar_or_flow(v)
        return out
    if len(s) >= 2 and s[0] == "[" and s[-1] == "]":
        inner = s[1:-1].strip()
        return (
            [_parse_yaml_scalar_or_flow(item) for item in _split_flow_top_level(inner)]
            if inner
            else []
        )
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        return (
            bytes(s[1:-1], "utf-8").decode("unicode_escape") if "\\" in s else s[1:-1]
        )
    if len(s) >= 2 and s[0] == "'" and s[-1] == "'":
        return s[1:-1].replace("''", "'")
    low = s.lower()
    if low in {"null", "~"}:
        return None
    if low == "true":
        return True
    if low == "false":
        return False
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"-?\d+\.\d+", s):
        return float(s)
    return s


def _consume_block_scalar(
    lines: list[str], start_idx: int, owner_indent: int, header: str
) -> tuple[str, int]:
    collected: list[tuple[int, str]] = []
    idx = start_idx
    min_indent: int | None = None
    while idx < len(lines):
        raw = lines[idx]
        if not raw.strip():
            collected.append((owner_indent + 1, ""))
            idx += 1
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        if indent <= owner_indent:
            break
        if min_indent is None or indent < min_indent:
            min_indent = indent
        collected.append((indent, raw))
        idx += 1
    if not collected or min_indent is None:
        return "", idx
    body_lines = [
        line[min_indent:] if len(line) >= min_indent else "" for _, line in collected
    ]
    while body_lines and not body_lines[-1]:
        body_lines.pop()
    joined = (
        " ".join(ln.strip() for ln in body_lines)
        if header.startswith(">")
        else "\n".join(body_lines)
    )
    return joined, idx


def _parse_yaml_doc(text: str) -> object:
    """Parse strict block/flow YAML (rejecting tabs and duplicate keys) using Python stdlib."""
    raw_lines = text.splitlines()
    for ln in raw_lines:
        lead = ln[: len(ln) - len(ln.lstrip(" \t"))]
        if "\t" in lead:
            raise ValueError("tabs are not allowed in YAML indentation")

    def next_token(idx: int) -> tuple[int, int, str] | None:
        while idx < len(raw_lines):
            stripped = _strip_yaml_comment(raw_lines[idx]).strip()
            if not stripped or stripped in {"---", "..."}:
                idx += 1
                continue
            indent = len(raw_lines[idx]) - len(raw_lines[idx].lstrip(" "))
            return idx, indent, stripped
        return None

    def parse_block(
        idx: int, min_indent: int, path: str = "top-level"
    ) -> tuple[object, int]:
        tok = next_token(idx)
        if tok is None or tok[1] < min_indent:
            return None, idx
        idx, base_indent, stripped = tok
        if stripped == "-" or stripped.startswith("- "):
            return parse_seq(idx, base_indent, path)
        return parse_map(idx, base_indent, path)

    def parse_seq(idx: int, base_indent: int, path: str) -> tuple[list[object], int]:
        items: list[object] = []
        while True:
            tok = next_token(idx)
            if tok is None or tok[1] != base_indent:
                break
            cur_idx, _, stripped = tok
            if not (stripped == "-" or stripped.startswith("- ")):
                break
            rest = stripped[1:].strip() if stripped != "-" else ""
            if not rest:
                sub, idx = parse_block(cur_idx + 1, base_indent + 1, path)
                items.append(sub)
                continue
            pair = _split_yaml_mapping_pair(rest)
            if pair is not None and not rest.startswith(("{", "[")):
                first_k, first_v = pair
                after_dash = raw_lines[cur_idx][base_indent + 1 :]
                item_indent = (
                    base_indent + 1 + (len(after_dash) - len(after_dash.lstrip(" ")))
                )
                item_map: dict[str, object] = {}
                next_idx = cur_idx + 1
                if re.fullmatch(r"[|>][+-]?\d*", first_v):
                    item_map[first_k], next_idx = _consume_block_scalar(
                        raw_lines, next_idx, item_indent, first_v
                    )
                elif first_v == "":
                    ntok = next_token(next_idx)
                    if ntok and (
                        ntok[1] > item_indent
                        or (ntok[1] >= item_indent and ntok[2].startswith("- "))
                    ):
                        item_map[first_k], next_idx = parse_block(
                            next_idx, ntok[1], first_k
                        )
                    else:
                        item_map[first_k] = None
                else:
                    item_map[first_k] = _parse_yaml_scalar_or_flow(first_v)
                more, idx = parse_map(next_idx, item_indent, first_k, seed=item_map)
                items.append(more)
            else:
                items.append(_parse_yaml_scalar_or_flow(rest))
                idx = cur_idx + 1
        return items, idx

    def parse_map(
        idx: int, base_indent: int, path: str, seed: dict[str, object] | None = None
    ) -> tuple[dict[str, object], int]:
        mapping: dict[str, object] = dict(seed) if seed else {}
        while True:
            tok = next_token(idx)
            if tok is None or tok[1] != base_indent:
                break
            cur_idx, _, stripped = tok
            if stripped == "-" or stripped.startswith("- "):
                break
            pair = _split_yaml_mapping_pair(stripped)
            if pair is None:
                raise ValueError(f"malformed {path} line {stripped!r}")
            k, v = pair
            if k in mapping:
                raise _YamlDuplicateKeyError(k, path)
            next_idx = cur_idx + 1
            if re.fullmatch(r"[|>][+-]?\d*", v):
                mapping[k], idx = _consume_block_scalar(
                    raw_lines, next_idx, base_indent, v
                )
            elif v == "":
                ntok = next_token(next_idx)
                if ntok and ntok[1] > base_indent:
                    mapping[k], idx = parse_block(next_idx, ntok[1], k)
                elif (
                    ntok
                    and ntok[1] == base_indent
                    and (ntok[2] == "-" or ntok[2].startswith("- "))
                ):
                    mapping[k], idx = parse_seq(next_idx, base_indent, k)
                else:
                    mapping[k] = None
                    idx = next_idx
            else:
                mapping[k] = _parse_yaml_scalar_or_flow(v)
                idx = next_idx
        return mapping, idx

    doc, end_idx = parse_block(0, 0, "top-level")
    rem = next_token(end_idx)
    if rem is not None:
        raise ValueError(
            f"unexpected unparsed YAML content at line {rem[0] + 1}: {rem[2]!r}"
        )
    return doc


def _extract_yaml_uses_from_doc(doc: object) -> list[str]:
    """Collect job-level and step-level uses: targets from a parsed workflow mapping."""
    if not isinstance(doc, dict):
        return []
    jobs = doc.get("jobs")
    if not isinstance(jobs, dict):
        return []
    targets: list[str] = []
    for job in jobs.values():
        if not isinstance(job, dict):
            continue
        job_uses = job.get("uses")
        if isinstance(job_uses, str) and job_uses.strip():
            targets.append(job_uses.strip())
        steps = job.get("steps")
        if isinstance(steps, list):
            for step in steps:
                if isinstance(step, dict):
                    step_uses = step.get("uses")
                    if isinstance(step_uses, str) and step_uses.strip():
                        targets.append(step_uses.strip())
    return targets


def _extract_yaml_uses(text: str) -> list[str]:
    """Extract workflow/action uses: targets from parsed YAML workflow (fallback to raw uses on parse fail)."""
    doc = _parse_yaml_doc(text)
    if isinstance(doc, dict) and isinstance(doc.get("jobs"), dict):
        return _extract_yaml_uses_from_doc(doc)
    if isinstance(doc, dict) and isinstance(doc.get("uses"), str):
        return [doc["uses"].strip()]
    return []


def _validate_workflow_uses(rel: str, txt: str) -> list[str]:
    """Require valid YAML, 40-char lowercase hex commit SHA pinning, and strict workflow policy."""
    errors: list[str] = []
    try:
        targets = _extract_yaml_uses(txt)
    except ValueError as exc:
        return [f"{rel}: YAML parse error ({exc})"]
    for target in targets:
        if target.startswith("./"):
            continue
        if not SHA_PIN_RE.match(target):
            errors.append(
                f"{rel}: unpinned GitHub Action '{target}' (must use 40-char SHA)"
            )
    return errors


def _validate_orca_yaml_text(orca_text: str) -> list[str]:
    """Strictly validate Orca 1.4.282 3-key orca.yaml rejecting duplicate keys and non-string scripts."""
    try:
        doc = _parse_yaml_doc(orca_text)
    except ValueError as exc:
        return [f"orca.yaml: {exc}"]

    errors: list[str] = []
    if not isinstance(doc, dict):
        return ["orca.yaml: top-level document must be a YAML mapping"]

    if set(doc.keys()) != ORCA_ALLOWED_TOP_KEYS:
        errors.append(
            f"orca.yaml: top-level keys must be exactly {sorted(ORCA_ALLOWED_TOP_KEYS)} "
            f"(got {sorted(doc.keys())})"
        )
    policy = doc.get("setupAgentStartupPolicy")
    if not isinstance(policy, str) or policy not in ORCA_ALLOWED_POLICIES:
        errors.append(
            f"orca.yaml: setupAgentStartupPolicy must be one of {sorted(ORCA_ALLOWED_POLICIES)}"
        )

    scripts = doc.get("scripts")
    if not isinstance(scripts, dict):
        errors.append(
            f"orca.yaml: scripts must be a mapping, got {type(scripts).__name__}"
        )
        return errors

    if set(scripts.keys()) != ORCA_ALLOWED_SCRIPT_KEYS:
        errors.append(
            f"orca.yaml: scripts must define exactly {sorted(ORCA_ALLOWED_SCRIPT_KEYS)} "
            f"(got {sorted(scripts.keys())})"
        )
    for skey in sorted(ORCA_ALLOWED_SCRIPT_KEYS & set(scripts.keys())):
        sval = scripts[skey]
        if not isinstance(sval, str):
            errors.append(
                f"orca.yaml: scripts.{skey} must be a YAML string, got {type(sval).__name__}"
            )
            continue
        stripped = sval.strip()
        if not stripped:
            errors.append(f"orca.yaml: scripts.{skey} must be non-empty")
        elif "|| true" in stripped:
            errors.append(
                f"orca.yaml: scripts.{skey} must not mask failures with '|| true'"
            )
    return errors


def _verify_orca_and_gemini(root: Path = ROOT) -> list[str]:
    """Verify GEMINI.md symlink and strict Orca 1.4.282 3-key orca.yaml using Python stdlib."""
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


def _verify_adr0023_with_shelf_status(
    root: Path = ROOT, pins_file: Path | None = None
) -> tuple[list[str], bool]:
    """Enforce ADR-0023 upstream-map, >=13 strict 40-hex shelf pins & return (errors, pins_shelf_verified)."""
    errors: list[str] = []
    pins_shelf_verified = False
    upstream_md = root / "UPSTREAM.md"
    upstream_text = ""
    if not upstream_md.is_file():
        errors.append("ADR-0023: missing UPSTREAM.md")
    else:
        upstream_text = upstream_md.read_text(encoding="utf-8")
        if not upstream_text.strip():
            errors.append("ADR-0023: UPSTREAM.md is empty")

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
            if not isinstance(raw_pins, dict) or len(raw_pins) < 13:
                errors.append(
                    "ADR-0023: upstream-map.toml [shelf_pins] must contain at least 13 core pins"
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
                        errors.append(
                            f"ADR-0023: duplicate shelf pin SHA {sha} on {key!r}"
                        )
                    seen_shas.add(sha)
                    pins[key] = sha
        except (OSError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"ADR-0023: upstream-map.toml parse error: {exc}")

    if pins:
        for name, sha in pins.items():
            row_re = re.compile(
                rf"^\|\s*`{re.escape(name)}`\s*\|\s*`([^`]+)`", re.MULTILINE
            )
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
            pins_shelf_verified = True
            pins_text = pins_md.read_text(encoding="utf-8")
            for name, sha in pins.items():
                if not _has_paired_pin_entry(pins_text, name, sha):
                    errors.append(
                        f"ADR-0023: shelf pin {name}@{sha[:12]} missing paired entry in PINS.md"
                    )
        elif explicit:
            errors.append(f"ADR-0023: required PINS.md file not found: {pins_md}")
    return errors, pins_shelf_verified


def _verify_adr0023_hard_upstream_rule(
    root: Path = ROOT, pins_file: Path | None = None
) -> list[str]:
    """Enforce ADR-0023 upstream-map, >=13 strict 40-hex shelf pins & UPSTREAM.md/PINS.md parity."""
    errors, _ = _verify_adr0023_with_shelf_status(root, pins_file=pins_file)
    return errors


def _extract_workflow_jobs(text: str) -> dict[str, dict[str, object]]:
    """Parse top-level workflow jobs: mappings via strict YAML structure."""
    doc = _parse_yaml_doc(text)
    if not isinstance(doc, dict):
        return {}
    jobs = doc.get("jobs")
    if not isinstance(jobs, dict):
        return {}
    return {str(k): v for k, v in jobs.items() if isinstance(v, dict)}


def _first_step_has_unconditional_harden_runner(body: dict[str, object] | str) -> bool:
    """Return True iff the job's first step is unconditional step-security/harden-runner without continue-on-error."""
    if isinstance(body, str):
        parsed = _parse_yaml_doc(body)
        if not isinstance(parsed, dict):
            return False
        job_map = parsed
    else:
        job_map = body
    steps = job_map.get("steps")
    if not isinstance(steps, list) or not steps:
        return False
    first = steps[0]
    if not isinstance(first, dict):
        return False
    uses = first.get("uses")
    if not isinstance(uses, str) or not HARDEN_RUNNER_USES_RE.match(uses.strip()):
        return False
    if "if" in first:
        return False
    return not (
        "continue-on-error" in first and first.get("continue-on-error") is not False
    )


def _iter_regular_files(base: Path, errors: list[str] | None = None) -> list[Path]:
    """Walk base strictly without following symlinks, recording directory walk errors fail-closed."""
    files: list[Path] = []
    if not base.is_dir() or base.is_symlink():
        return files

    def _on_walk_error(exc: OSError) -> None:
        if errors is not None:
            errors.append(
                f"{exc.filename or base}: unreadable directory during scan ({exc.strerror or exc})"
            )

    for dirpath, dirnames, filenames in os.walk(
        base, followlinks=False, onerror=_on_walk_error
    ):
        dp = Path(dirpath)
        dirnames[:] = sorted(d for d in dirnames if not (dp / d).is_symlink())
        for fname in sorted(filenames):
            fp = dp / fname
            if not fp.is_symlink() and fp.is_file():
                files.append(fp)
    return files


def _verify_agy_policy(root: Path = ROOT) -> list[str]:
    """Enforce AGY AGENTS.md/.agents/plugins budgets, retiring model scan, and per-job harden-runner."""
    errors: list[str] = []
    agents_md = root / "AGENTS.md"
    if agents_md.is_symlink():
        errors.append("AGENTS.md must be a regular file, not a symlink")
    elif agents_md.is_file():
        txt = agents_md.read_text(encoding="utf-8")
        lines = len(txt.splitlines())
        chars = len(txt)
        if lines > 45 or chars > 1600:
            errors.append(f"AGENTS.md exceeds budget: {lines}L/{chars}c > 45L/1600c")
        if "<!--" in txt or "-->" in txt:
            errors.append("AGENTS.md contains HTML comments (must be 0)")

    fm_re = re.compile(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", re.DOTALL)
    valid_triggers = {"always_on", "glob", "model_decision", "manual"}
    rules_dir = root / ".agents" / "rules"
    if rules_dir.is_dir() and not rules_dir.is_symlink():
        for md in sorted(
            p for p in rules_dir.glob("*.md") if not p.is_symlink() and p.is_file()
        ):
            raw_bytes = md.read_bytes()
            if len(raw_bytes) > 24_000:
                errors.append(
                    f"{md.relative_to(root)}: {len(raw_bytes)} B exceeds 24,000 B cap"
                )
            m = fm_re.match(raw_bytes.decode("utf-8"))
            trig = (
                re.search(r"^trigger:\s*(.+)$", m.group(1), re.MULTILINE) if m else None
            )
            if not trig or trig.group(1).strip().strip("'\"") not in valid_triggers:
                errors.append(
                    f"{md.relative_to(root)}: invalid or missing trigger frontmatter"
                )

    tilde_deny_re = re.compile(r"(?:read_file|write_file|edit_file|command)\s*\(\s*~/")
    for jf in _iter_regular_files(root / ".agents", errors):
        if jf.suffix == ".json" and tilde_deny_re.search(
            jf.read_text(encoding="utf-8", errors="replace")
        ):
            errors.append(f"{jf.relative_to(root)}: unexpanded ~/ deny rule found")

    scan_targets = [
        p
        for p in (root / "AGENTS.md", root / "orca.yaml")
        if p.is_file() and not p.is_symlink()
    ]
    for base in (root / ".agents", root / "plugins", root / ".github" / "workflows"):
        scan_targets.extend(_iter_regular_files(base, errors))
    for target in scan_targets:
        hit = RETIRING_MODEL_RE.search(
            target.read_text(encoding="utf-8", errors="replace")
        )
        if hit:
            errors.append(
                f"{target.relative_to(root)}: retiring Nov-30 model slug '{hit.group(0)}'"
            )

    wf_dir = root / ".github" / "workflows"
    if wf_dir.is_dir() and not wf_dir.is_symlink():
        for wf in sorted(
            p
            for p in wf_dir.iterdir()
            if not p.is_symlink() and p.is_file() and p.suffix in (".yml", ".yaml")
        ):
            rel = wf.relative_to(root).as_posix()
            txt = wf.read_text(encoding="utf-8")
            try:
                doc = _parse_yaml_doc(txt)
            except ValueError as exc:
                errors.append(f"{rel}: YAML parse error ({exc})")
                continue
            if not isinstance(doc, dict):
                errors.append(f"{rel}: workflow top-level must be a YAML mapping")
                continue
            if doc.get("permissions") != {}:
                errors.append(
                    f"{rel}: top-level permissions must be empty mapping '{{}}' (got {doc.get('permissions')!r})"
                )
            for target in _extract_yaml_uses_from_doc(doc):
                if target.startswith("./"):
                    continue
                if not SHA_PIN_RE.match(target):
                    errors.append(
                        f"{rel}: unpinned GitHub Action '{target}' (must use 40-char SHA)"
                    )
            jobs = doc.get("jobs")
            if not isinstance(jobs, dict) or not jobs:
                errors.append(f"{rel}: declares 0 jobs")
                continue
            for job_id, body in jobs.items():
                if not isinstance(body, dict):
                    errors.append(
                        f"{rel}[job:{job_id}]: job definition must be a mapping"
                    )
                    continue
                if (
                    "runs-on" in body or "steps" in body
                ) and not _first_step_has_unconditional_harden_runner(body):
                    errors.append(
                        f"{rel}[job:{job_id}]: first step must be unconditional non-continue-on-error SHA-pinned step-security/harden-runner"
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
        print(
            "PASS: AGY policy, retiring-model scan & unconditional per-job harden-runner verified."
        )
        return 0

    errors: list[str] = []
    root_resolved = ROOT.resolve()
    tracked = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z"],
        check=True,
        capture_output=True,
        text=True,
        creationflags=CREATE_NO_WINDOW,
    )
    for rel in (p for p in tracked.stdout.split("\0") if p):
        if rel == "scripts/merge_gate.py":
            continue
        fp = ROOT / rel
        if fp.is_symlink():
            continue
        if not fp.is_file():
            errors.append(f"{rel}: tracked file missing or unreadable on disk")
            continue
        if not fp.resolve().is_relative_to(root_resolved):
            errors.append(f"{rel}: tracked file resolves outside repository root")
            continue
        try:
            txt = fp.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for idx, (label, rx) in enumerate(TRIPWIRE_PATTERNS, start=1):
            if rx.search(txt):
                errors.append(f"{rel}: triggered tripwire rule #{idx} ({label})")
        errors.extend(_check_forbidden_broker_ports(rel, txt))
        if rel.startswith(".github/workflows/") and rel.endswith((".yml", ".yaml")):
            errors.extend(_validate_workflow_uses(rel, txt))

    cat = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "architecture_catalog.py"), "--check"],
        check=False,
        capture_output=True,
        text=True,
        creationflags=CREATE_NO_WINDOW,
    )
    if cat.returncode != 0:
        errors.append(f"ADR catalog gate failed: {cat.stderr or cat.stdout}")

    errors.extend(_verify_orca_and_gemini(ROOT))
    adr0023_errors, pins_shelf_verified = _verify_adr0023_with_shelf_status(ROOT)
    errors.extend(adr0023_errors)
    errors.extend(_verify_agy_policy(ROOT))

    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    shelf_note = (
        "ADR-0023 (upstream-map + UPSTREAM.md + PINS.md) parity"
        if pins_shelf_verified
        else "ADR-0023 local parity (upstream-map + UPSTREAM.md; external PINS.md shelf not present)"
    )
    print(
        "PASS: merge_gate.py verified 0 leaks, broker-port firewall, 40-char SHA-pinned Actions, "
        f"AGY CLI 1.5.20 policy, Orca 1.4.282 lifecycle schema, MADR 4.0 & {shelf_note}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
