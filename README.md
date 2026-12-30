<p align="center"><img src="docs/presentation/images/banner-en.png" alt="vDB MariaDB plugin for coding agents: One plugin that gives five coding agents the read-only vDB MariaDB server and four skills"></p>

# vDB MariaDB plugin for coding agents

**English** · [Tiếng Việt](README.vi.md)

Plugin marketplace for Claude Code and Codex, plus ready-made configuration for Cursor, VS Code and OpenCode. The `vdb-mariadb` plugin starts the read-only [vdb-mariadb-mcp](https://github.com/hitechcloudvn/vdb-mariadb-mcp) server with `uvx` and adds four skills about HiTechCloud vDB MariaDB. Install it next to the official [MariaDB AI Plugins](https://github.com/mariadb/ai-plugins) (GPL-2.0), which this repository does not fork, rename or copy.

> Independent project by HiTechCloud. Not an official product of, and not endorsed by, the MariaDB Foundation or MariaDB plc. MariaDB is a trademark of MariaDB plc / MariaDB Foundation.

**Showcase**: [features, flow, components](docs/presentation/SHOWCASE.md) · **Overview deck**: [PowerPoint](docs/presentation/vdb-mariadb-agent-plugins-en.pptx), [PDF](docs/presentation/vdb-mariadb-agent-plugins-en.pdf)

<p align="center"><img src="docs/presentation/images/features-en.png" alt="What you get after installing: Two marketplaces; Read-only MCP server; Four vDB skills; Config for three more tools; Pinned sources; Checked on three systems"></p>

## How it works

<p align="center"><img src="docs/presentation/images/flow-en.png" alt="Set variables → Store the password → Install the plugin → Agent starts the server → Tools answer"></p>

## What the plugin contains

* the read-only **[vdb-mariadb-mcp](https://github.com/hitechcloudvn/vdb-mariadb-mcp)** server
  (plans and order option ids without prices, TLS and privilege checks, top queries, EXPLAIN,
  index suggestions, MariaDB Vector status, replication health), started with `uvx` from its
  GitHub release;
* four **skills** from [vdb-mariadb-agent-kit](https://github.com/hitechcloudvn/vdb-mariadb-agent-kit):
  `vdb-mariadb-sizing`, `vdb-mariadb-connect`, `vdb-mariadb-ha-backup`,
  `vdb-mariadb-version-compat`.

It is meant to be installed **next to** the official
[MariaDB AI Plugins](https://github.com/mariadb/ai-plugins) (GPL-2.0, `mariadb-shell` MCP and
general MariaDB skills). This repository does not fork, rename or copy them. HiTechCloud's listing
on the MariaDB Ecosystem Hub is in progress.

## Requirements

* [uv](https://docs.astral.sh/uv/) (`uvx` on `PATH`) and Python 3.11+, used to start the MCP server.
* A dedicated least-privilege vDB account for the agent, for example from
  `vdb-agent-kit grants --role readonly --db <app>`.
* Environment variables before you start the agent:

```sh
export VDB_MARIADB_HOST=<your-vdb-host>       # from the customer portal https://my.hitechcloud.vn
export VDB_MARIADB_USER=<agent-user>
export VDB_MARIADB_DATABASE=<app>
# optional: VDB_MARIADB_PORT, VDB_MARIADB_SSL_MODE (default verify-full), VDB_MARIADB_SSL_CA
```

Keep the password out of config files: store it once in the OS keyring.

```sh
uvx --from https://github.com/hitechcloudvn/vdb-mariadb-mcp/releases/download/v0.1.0/vdb_mariadb_mcp-0.1.0-py3-none-any.whl \
  vdb-mariadb-mcp set-password --user <agent-user> --db-host <your-vdb-host>
```

## Install

### Claude Code

```text
/plugin marketplace add mariadb/ai-plugins                       # official MariaDB AI Plugins
/plugin install dev@mariadb
/plugin marketplace add hitechcloudvn/vdb-mariadb-agent-plugins  # this repository
/plugin install vdb-mariadb@hitechcloud-vdb
```

### Codex

```sh
codex plugin marketplace add mariadb/ai-plugins
codex plugin add dev@mariadb
codex plugin marketplace add hitechcloudvn/vdb-mariadb-agent-plugins
codex plugin add vdb-mariadb@hitechcloud-vdb
```

The Codex config forwards the `VDB_MARIADB_*` variables (including `VDB_MARIADB_PASSWORD` if you
set it) to the server with `env_vars`.

### Cursor

Copy [`cursor/mcp.json`](cursor/mcp.json) to `.cursor/mcp.json` (project) or `~/.cursor/mcp.json`
(global), and the folders in [`claude/vdb-mariadb/skills`](claude/vdb-mariadb/skills) to
`.cursor/skills/` if you use skills.

### VS Code (GitHub Copilot agent mode)

Copy [`vscode/mcp.json`](vscode/mcp.json) to `.vscode/mcp.json`.

### OpenCode

Merge [`opencode/opencode.json`](opencode/opencode.json) into your `opencode.json` and copy
[`opencode/skills/*`](opencode/skills) to `.opencode/skills/` (project) or
`~/.config/opencode/skills/` (global).

### Official mariadb-shell MCP connection

The official plugin configures its own connection: run `mariadb-shell -- mcp setup` and point it at
`<your-vdb-host>` with TLS and a least-privilege account (see the `vdb-mariadb-connect` skill).

## Which tool does what

| Task | Official MariaDB AI Plugins | This plugin |
| --- | --- | --- |
| General SQL, schema browsing, MariaDB reference skills | yes | – |
| vDB plan, version (11.8/11.4/10.11) and order option ids, no prices | – | `vdb_plans`, `vdb-mariadb-sizing` |
| TLS verification and least-privilege audit of the agent account | – | `check_connection`, `check_account_privileges` |
| Read-only performance triage | – | `top_queries`, `explain_query`, `index_suggestions` |
| MariaDB Vector (11.8) and replication health | – | `vector_status`, `replication_status`, `vdb-mariadb-version-compat` |
| HA/backup responsibilities on vDB | – | `vdb-mariadb-ha-backup` |

## Repository layout

| Path | Content |
| --- | --- |
| `.claude-plugin/marketplace.json` | Claude Code marketplace `hitechcloud-vdb` |
| `claude/vdb-mariadb/` | Claude Code plugin (`.claude-plugin/plugin.json`, `.mcp.json`, `skills/`) |
| `.agents/plugins/marketplace.json` | Codex marketplace `hitechcloud-vdb` |
| `codex/vdb-mariadb/` | Codex plugin (`.codex-plugin/plugin.json`, `.mcp.json`, `skills/`) |
| `cursor/`, `vscode/`, `opencode/` | MCP configs (and skills for OpenCode) |
| `skills-source.json` | pinned agent-kit commit the skills are copied from |
| `schemas/` | JSON Schemas used by CI for every manifest |
| `scripts/` | `sync_skills.py`, `validate.py`, `smoke_mcp.py` |

## Development

[![CI](https://github.com/hitechcloudvn/vdb-mariadb-agent-plugins/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/vdb-mariadb-agent-plugins/actions/workflows/ci.yml)

```sh
pip install -r requirements-ci.txt
python scripts/validate.py          # manifest schemas + skills frontmatter lint
python scripts/sync_skills.py       # copy skills from the pinned agent-kit commit
python scripts/sync_skills.py --check
python scripts/smoke_mcp.py         # start the MCP server from every config, list tools
pytest
```

Skills are edited in vdb-mariadb-agent-kit, never here; CI fails if a copy differs from the pinned
commit.

## License

[Apache-2.0](LICENSE) © 2026 HiTechCloud. The official MariaDB AI Plugins are a separate project
under GPL-2.0 and are not included here.

## Project documents

[License](LICENSE) · [Notices](NOTICE) · [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Support](SUPPORT.md) · [Changelog](CHANGELOG.md)
