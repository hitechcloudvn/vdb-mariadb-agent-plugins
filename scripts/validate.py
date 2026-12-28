"""Validates every manifest against schemas/ and lints the skills' frontmatter.

Checks:
* JSON manifests (Claude Code, Codex, Cursor, VS Code, OpenCode) match their JSON Schema;
* marketplace entries point to existing plugin directories with matching names/versions;
* every MCP config launches the same vdb-mariadb-mcp release;
* every SKILL.md has YAML frontmatter with ``name`` (= directory name, lowercase-hyphen,
  at most 64 characters) and ``description`` (1-1024 characters), and nothing else unknown.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent

FILES = {
    ".claude-plugin/marketplace.json": "claude-marketplace",
    "claude/vdb-mariadb/.claude-plugin/plugin.json": "claude-plugin",
    "claude/vdb-mariadb/.mcp.json": "mcp-servers",
    ".agents/plugins/marketplace.json": "codex-marketplace",
    "codex/vdb-mariadb/.codex-plugin/plugin.json": "codex-plugin",
    "codex/vdb-mariadb/.mcp.json": "mcp-servers",
    "cursor/mcp.json": "mcp-servers",
    "vscode/mcp.json": "vscode-mcp",
    "opencode/opencode.json": "opencode",
    "skills-source.json": "skills-source",
}
SKILL_DIRS = ["claude/vdb-mariadb/skills", "codex/vdb-mariadb/skills", "opencode/skills"]
SKILL_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
WHEEL_RE = re.compile(
    r"^https://github\.com/hitechcloudvn/vdb-mariadb-mcp/releases/download/v(\d+\.\d+\.\d+)/vdb_mariadb_mcp-\1-py3-none-any\.whl$"
)


def load(rel: str) -> Any:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def launch_command(rel: str, data: dict[str, Any]) -> list[str]:
    if "mcp" in data:  # OpenCode
        return list(next(iter(data["mcp"].values()))["command"])
    servers = data.get("mcpServers") or data["servers"]
    server = servers["vdb-mariadb"]
    return [server["command"], *server["args"]]


def check_schemas(errors: list[str]) -> dict[str, Any]:
    docs: dict[str, Any] = {}
    for rel, schema_name in FILES.items():
        schema = json.loads((ROOT / "schemas" / f"{schema_name}.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        try:
            doc = load(rel)
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{rel}: {exc}")
            continue
        docs[rel] = doc
        for err in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(doc):
            path = "/".join(str(p) for p in err.absolute_path) or "(root)"
            errors.append(f"{rel}: {path}: {err.message}")
    return docs


def check_consistency(docs: dict[str, Any], errors: list[str]) -> None:
    claude = docs.get(".claude-plugin/marketplace.json", {})
    for entry in claude.get("plugins", []):
        manifest = ROOT / entry["source"] / ".claude-plugin" / "plugin.json"
        if not manifest.is_file():
            errors.append(f"claude marketplace: {entry['source']} has no .claude-plugin/plugin.json")
            continue
        plugin = json.loads(manifest.read_text(encoding="utf-8"))
        if plugin["name"] != entry["name"] or plugin["version"] != entry.get("version", plugin["version"]):
            errors.append(f"claude marketplace: name/version of {entry['name']} differ from {manifest}")
        if not (ROOT / entry["source"] / "skills").is_dir():
            errors.append(f"claude plugin {entry['name']}: no skills/ directory")
    codex = docs.get(".agents/plugins/marketplace.json", {})
    for entry in codex.get("plugins", []):
        manifest = ROOT / entry["source"]["path"] / ".codex-plugin" / "plugin.json"
        if not manifest.is_file():
            errors.append(f"codex marketplace: {entry['source']['path']} has no .codex-plugin/plugin.json")
            continue
        plugin = json.loads(manifest.read_text(encoding="utf-8"))
        if plugin["name"] != entry["name"]:
            errors.append(f"codex marketplace: name of {entry['name']} differs from {manifest}")
        for key in ("skills", "mcpServers"):
            if not (manifest.parent.parent / plugin[key]).exists():
                errors.append(f"{manifest}: {key} path {plugin[key]} does not exist")
    versions = set()
    for rel, doc in docs.items():
        if rel.endswith(("mcp.json", "opencode.json")) and "skills-source" not in rel:
            cmd = launch_command(rel, doc)
            if cmd[:2] != ["uvx", "--from"] or cmd[-1] != "vdb-mariadb-mcp" or not (m := WHEEL_RE.match(cmd[2])):
                errors.append(f"{rel}: must launch `uvx --from <vdb-mariadb-mcp release wheel> vdb-mariadb-mcp`")
                continue
            versions.add(m.group(1))
    if len(versions) > 1:
        errors.append(f"MCP configs pin different vdb-mariadb-mcp versions: {sorted(versions)}")


def frontmatter(text: str) -> dict[str, Any] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    data = yaml.safe_load(text[4:end])
    return data if isinstance(data, dict) else None


def check_skills(errors: list[str]) -> int:
    count = 0
    for rel in SKILL_DIRS:
        base = ROOT / rel
        for skill in sorted(p for p in base.iterdir() if p.is_dir()):
            count += 1
            path = skill / "SKILL.md"
            where = path.relative_to(ROOT)
            if not path.is_file():
                errors.append(f"{where}: missing")
                continue
            meta = frontmatter(path.read_text(encoding="utf-8"))
            if meta is None:
                errors.append(f"{where}: no YAML frontmatter")
                continue
            name, description = meta.get("name"), meta.get("description")
            if not isinstance(name, str) or not NAME_RE.match(name) or len(name) > 64:
                errors.append(f"{where}: name must be lowercase-hyphen, at most 64 characters")
            elif name != skill.name:
                errors.append(f"{where}: name {name!r} differs from directory {skill.name!r}")
            if not isinstance(description, str) or not 1 <= len(description) <= 1024:
                errors.append(f"{where}: description must be 1-1024 characters")
            unknown = set(meta) - SKILL_KEYS
            if unknown:
                errors.append(f"{where}: unknown frontmatter keys {sorted(unknown)}")
    return count


def main(argv: list[str] | None = None) -> int:
    global ROOT
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["--root"]:
        ROOT = Path(args[1]).resolve()
    errors: list[str] = []
    docs = check_schemas(errors)
    check_consistency(docs, errors)
    skills = check_skills(errors)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"ok: {len(docs)} manifests, {skills} skill copies")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
