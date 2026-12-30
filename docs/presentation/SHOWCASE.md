<p align="center"><img src="images/banner-en.png" alt="vDB MariaDB plugin for coding agents"></p>

# vDB MariaDB plugin for coding agents: showcase

**English** · [Tiếng Việt](SHOWCASE.vi.md) · [Back to README](../../README.md)

One plugin that gives five coding agents the read-only vDB MariaDB server and four skills.

Download: [PowerPoint](vdb-mariadb-agent-plugins-en.pptx) · [PDF](vdb-mariadb-agent-plugins-en.pdf)

## The same setup in every agent

| Before | With this project |
| --- | --- |
| Each developer writes an MCP config by hand | Two install commands in Claude Code or Codex, one file for Cursor or VS Code |
| Database passwords end up in JSON config files | The password is stored in the OS keyring with set-password |
| Skill copies drift apart between agents | CI fails when a copy differs from the pinned vdb-mariadb-agent-kit commit |

## What you get after installing

<img src="images/features-en.png" alt="Two marketplaces; Read-only MCP server; Four vDB skills; Config for three more tools; Pinned sources; Checked on three systems">

## How the plugin reaches your database

<img src="images/flow-en.png" alt="Set variables → Store the password → Install the plugin → Agent starts the server → Tools answer">

## Where each agent finds its files

| Part | What it does |
| --- | --- |
| claude/vdb-mariadb | Claude Code plugin: manifest, .mcp.json, skills |
| codex/vdb-mariadb | Codex plugin with forwarded VDB_MARIADB_* variables |
| cursor/, vscode/ | MCP configuration file for each editor |
| opencode/ | MCP configuration and a copy of the skills |
| schemas/ | JSON Schemas that CI uses for every manifest |
| scripts/ | Skill sync, manifest validation and MCP smoke test |

## Install for your agent

1. Install uv and create a least-privilege database account
2. Export VDB_MARIADB_HOST, VDB_MARIADB_USER and VDB_MARIADB_DATABASE
3. Store the password in the keyring, then run the two install commands

```bash
# Claude Code
/plugin marketplace add hitechcloudvn/vdb-mariadb-agent-plugins
/plugin install vdb-mariadb@hitechcloud-vdb

# Codex
codex plugin marketplace add \
  hitechcloudvn/vdb-mariadb-agent-plugins
codex plugin add vdb-mariadb@hitechcloud-vdb
```

## Before you install

- **uv is required.** uvx must be on PATH. The MCP server needs Python 3.11 or later
- **Not a SQL client.** General SQL and schema browsing stay with the official mariadb-shell server
- **Edit skills elsewhere.** Skills are changed in vdb-mariadb-agent-kit and copied here by a script

## Deck preview

[<img src="images/deck-en.png" alt="Deck preview">](vdb-mariadb-agent-plugins-en.pdf)
