# Contributing

Thanks for your interest! Issues and pull requests are welcome.

1. Fork the repository and create a feature branch.
2. Keep changes small and focused; add or update tests.
3. Run the linters and tests described in the README before opening a pull request — CI runs the same checks.
4. Never commit secrets, real hostnames or customer data. Use placeholders such as `<your-vdb-host>` and environment variables.
5. By contributing you agree that your contribution is licensed under the license(s) of this repository.

Vietnamese and English contributions are both welcome (Chào mừng đóng góp bằng tiếng Việt).

## Skills

The skills are maintained in [hitechcloudvn/vdb-mariadb-agent-kit](https://github.com/hitechcloudvn/vdb-mariadb-agent-kit).
Do not edit the copies here: change them in the agent kit, update `commit`/`ref` in
`skills-source.json`, run `python scripts/sync_skills.py` and commit the result. CI fails when a copy
differs from the pinned commit.
