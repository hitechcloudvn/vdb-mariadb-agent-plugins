from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parent.parent


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


validate = load("validate")
smoke = load("smoke_mcp")


@pytest.fixture
def copy(tmp_path: Path) -> Path:
    dest = tmp_path / "repo"
    shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
    return dest


def test_repository_is_valid() -> None:
    assert validate.main(["--root", str(ROOT)]) == 0


def test_bad_skill_name_is_reported(copy: Path, capsys: pytest.CaptureFixture[str]) -> None:
    skill = copy / "claude/vdb-mariadb/skills/vdb-mariadb-sizing/SKILL.md"
    skill.write_text(
        skill.read_text(encoding="utf-8").replace("name: vdb-mariadb-sizing", "name: Sizing"), encoding="utf-8"
    )
    assert validate.main(["--root", str(copy)]) == 1
    assert "lowercase-hyphen" in capsys.readouterr().err


def test_missing_frontmatter_is_reported(copy: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (copy / "opencode/skills/vdb-mariadb-connect/SKILL.md").write_text("# no frontmatter\n", encoding="utf-8")
    assert validate.main(["--root", str(copy)]) == 1
    assert "no YAML frontmatter" in capsys.readouterr().err


def test_manifest_schema_violation_is_reported(copy: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = copy / ".claude-plugin/marketplace.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["plugins"][0]["source"] = "claude/vdb-mariadb"
    path.write_text(json.dumps(data), encoding="utf-8")
    assert validate.main(["--root", str(copy)]) == 1
    assert "does not match" in capsys.readouterr().err


def test_mcp_configs_must_pin_the_same_release(copy: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = copy / "cursor/mcp.json"
    path.write_text(path.read_text(encoding="utf-8").replace("0.1.0", "0.0.9"), encoding="utf-8")
    assert validate.main(["--root", str(copy)]) == 1
    assert "different vdb-mariadb-mcp versions" in capsys.readouterr().err


def test_expand() -> None:
    env = {"VDB_MARIADB_HOST": "db.example.test"}
    assert smoke.expand("${VDB_MARIADB_HOST}", env) == "db.example.test"
    assert smoke.expand("${VDB_MARIADB_PORT:-3306}", env) == "3306"
    assert smoke.expand("${env:VDB_MARIADB_HOST}", env) == "db.example.test"
    assert smoke.expand("{env:VDB_MARIADB_USER}", env) == ""


def test_server_params_forward_only_declared_variables() -> None:
    env = {"PATH": "/usr/bin", "VDB_MARIADB_HOST": "db.example.test", "VDB_MARIADB_PASSWORD": "pw", "OTHER": "x"}
    claude = smoke.server_params("claude/vdb-mariadb/.mcp.json", None, env)
    assert claude.command == "uvx" and claude.args[-1] == "vdb-mariadb-mcp"
    assert claude.env["VDB_MARIADB_HOST"] == "db.example.test" and claude.env["VDB_MARIADB_PORT"] == "3306"
    assert "VDB_MARIADB_PASSWORD" not in claude.env  # Claude Code: password comes from the keyring
    codex = smoke.server_params("codex/vdb-mariadb/.mcp.json", "local.whl", env)
    assert codex.args[1] == "local.whl" and codex.env["VDB_MARIADB_PASSWORD"] == "pw"


def test_skills_are_identical_in_every_plugin() -> None:
    copies = [ROOT / t for t in json.loads((ROOT / "skills-source.json").read_text(encoding="utf-8"))["targets"]]
    manifests = {(c / ".skills-manifest.json").read_text(encoding="utf-8") for c in copies}
    assert len(manifests) == 1
    names = {p.name for p in copies[0].iterdir() if p.is_dir()}
    for c in copies[1:]:
        assert {p.name for p in c.iterdir() if p.is_dir()} == names
        for name in names:
            assert (c / name / "SKILL.md").read_bytes() == (copies[0] / name / "SKILL.md").read_bytes()
