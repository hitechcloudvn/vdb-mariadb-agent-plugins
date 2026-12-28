"""Starts vdb-mariadb-mcp exactly as each plugin/client config launches it and lists its tools
with the official MCP client (stdio).

  python scripts/smoke_mcp.py                      # every config, release wheel from the config
  python scripts/smoke_mcp.py --wheel dist/x.whl   # replace the wheel URL (testing a local build)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import anyio
from mcp import Client, StdioServerParameters

ROOT = Path(__file__).resolve().parent.parent
CONFIGS = [
    "claude/vdb-mariadb/.mcp.json",
    "codex/vdb-mariadb/.mcp.json",
    "cursor/mcp.json",
    "vscode/mcp.json",
    "opencode/opencode.json",
]
EXPECTED = {
    "vdb_plans",
    "check_connection",
    "check_account_privileges",
    "top_queries",
    "explain_query",
    "index_suggestions",
    "vector_status",
    "replication_status",
}
_VAR = re.compile(r"\$\{(?:env:)?([A-Z_][A-Z0-9_]*)(?::-([^}]*))?\}|\{env:([A-Z_][A-Z0-9_]*)\}")


def expand(value: str, env: dict[str, str]) -> str:
    """Expands ${VAR}, ${VAR:-default}, ${env:VAR} and {env:VAR} like the clients do."""

    def repl(m: re.Match[str]) -> str:
        name = m.group(1) or m.group(3)
        return env.get(name) or (m.group(2) or "")

    return _VAR.sub(repl, value)


def server_params(rel: str, wheel: str | None, base_env: dict[str, str]) -> StdioServerParameters:
    data: dict[str, Any] = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    if "mcp" in data:
        server = data["mcp"]["vdb-mariadb"]
        command, args = server["command"][0], list(server["command"][1:])
        env_map = server.get("environment", {})
        forward: list[str] = []
    else:
        server = (data.get("mcpServers") or data["servers"])["vdb-mariadb"]
        command, args = server["command"], list(server["args"])
        env_map = server.get("env", {})
        forward = server.get("env_vars", [])
    if wheel:
        args = [wheel if a.endswith(".whl") else a for a in args]
    env = {k: v for k, v in base_env.items() if not k.startswith("VDB_MARIADB_")}
    env.update({k: expand(v, base_env) for k, v in env_map.items()})
    env.update({k: base_env[k] for k in forward if k in base_env})
    return StdioServerParameters(command=command, args=args, env=env)


async def list_tools(params: StdioServerParameters) -> set[str]:
    with anyio.fail_after(300):
        async with Client(params) as client:
            return {t.name for t in (await client.list_tools()).tools}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--wheel", help="local wheel path or URL replacing the configured one")
    parser.add_argument("configs", nargs="*", default=CONFIGS)
    args = parser.parse_args()
    failed = 0
    for rel in args.configs:
        params = server_params(rel, args.wheel, dict(os.environ))
        names = anyio.run(list_tools, params)
        missing = EXPECTED - names
        status = "ok" if not missing else f"MISSING {sorted(missing)}"
        print(f"{rel}: {len(names)} tools {status}")
        failed += bool(missing)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
