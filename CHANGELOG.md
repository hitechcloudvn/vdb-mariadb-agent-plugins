# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-29

### Added

- Claude Code marketplace (`.claude-plugin/marketplace.json`) and plugin `vdb-mariadb`.
- Codex marketplace (`.agents/plugins/marketplace.json`) and plugin `vdb-mariadb`.
- Ready-to-use MCP configs for Cursor, VS Code and OpenCode.
- All configs start [vdb-mariadb-mcp](https://github.com/hitechcloudvn/vdb-mariadb-mcp) v0.1.0
  from its GitHub release wheel with `uvx`.
- Skills from vdb-mariadb-agent-kit v0.1.1 (sizing, connect, HA/backup, version compatibility),
  copied by `scripts/sync_skills.py` with a CI identity check.
- CI: manifest JSON Schema validation, skill frontmatter lint, MCP smoke test for every config.

[0.1.0]: https://github.com/hitechcloudvn/vdb-mariadb-agent-plugins/releases/tag/v0.1.0
