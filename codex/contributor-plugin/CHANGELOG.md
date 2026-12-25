# Changelog

All notable changes to the MariaDB contributor Codex plugin are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/), and this
project adheres to [Semantic Versioning](https://semver.org/).

## [26.12.2] - 2026-12-25

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell`
  `.claude/skills/` at commit `43be7be` (synced 2026-12-25).
  `create-shell-plugin` teaches offering a function as an MSM extension with
  `@plugin_function(..., msm={...})`; the other 2 skills are unchanged.
- Version bumped to 26.12.2 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.12.1] - 2026-12-11

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell`
  `.claude/skills/` at commit `1224622` (synced 2026-12-12); the plugin's 3
  skills are unchanged.
- Version bumped to 26.12.1 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.12.0] - 2026-12-03

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell`
  `.claude/skills/` at commit `596d530` (synced 2026-12-03); the plugin's 3
  skills are unchanged.
- Version bumped to 26.12.0 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.11.1] - 2026-11-28

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell`
  `.claude/skills/` at commit `8107ddb` (synced 2026-11-28); the plugin's 3
  skills are unchanged.
- Version bumped to 26.11.1 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.11.0] - 2026-11-14

### Changed

- The `LICENSE` file follows legal's review: MariaDB plc, for its
  modifications and additions, also grants the additional permission to
  link with separately licensed software, and the third-party list adds
  the packages the VS Code extension's notebooks bundle (sucrase and its
  dependencies, acorn).
- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `fa2ec8a` (synced 2026-11-14). `create-shell-plugin` explains how to
  offer a plugin function as an MCP tool of the MariaDB MCP Server (`mcp=` on
  `@plugin_function`), the plugin search paths in order with
  `MARIADB_SHELL_PLUGINS_PATH` and `MARIADB_SHELL_DISABLE_BUILTIN_PLUGINS`, and
  `plugin.json` for a plugin that extends an object another plugin creates;
  `review-shell-change` reworks its review steps. The plugin's 3 skills are
  otherwise unchanged.
- Version bumped to 26.11.0 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.10.6] - 2026-10-24

### Changed

- The `LICENSE` file names the bundled-packages section's extension by its
  current name, MariaDB Shell for VS Code.
- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `b074605` (synced 2026-10-24). Nothing under `.claude/skills/` changed,
  so the plugin's 3 skills are unchanged.
- Version bumped to 26.10.6 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.10.5] - 2026-10-21

### Changed

- The `LICENSE` file is updated to include the licenses of the latest
  third-party components.
- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `1413abd` (synced 2026-10-21). Nothing under `.claude/skills/` changed,
  so the plugin's 3 skills are unchanged.
- Version bumped to 26.10.5 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.10.4] - 2026-10-19

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `a4352a5` (synced 2026-10-19). `review-shell-change` adds two rules that
  change verdicts: a scenario the product cannot produce (state only a person
  can create by hand, such as rows written straight into the REST metadata
  schema) is not a finding, and a defect outside the change goes to a separate
  follow-up list rather than into the findings. The plugin keeps its 3 skills.
- Version bumped to 26.10.4 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.10.3] - 2026-10-15

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `37cb1d3` (synced 2026-10-15). `create-shell-plugin` points at the
  current line of `Mysql_shell::get_plugins` and no longer mentions the
  `plugins_path` shell option. The plugin keeps its 3 skills.
- Version bumped to 26.10.3 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.10.2] - 2026-10-09

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `43338f8` (synced 2026-10-09). Nothing under `.claude/skills/`
  changed, so the plugin's 3 skills are unchanged.
- Version bumped to 26.10.2 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.10.1] - 2026-10-08

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `70a9ff5` (synced 2026-10-08). Nothing under `.claude/skills/`
  changed, so the plugin's 3 skills are unchanged.
- Version bumped to 26.10.1 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.10.0] - 2026-10-02

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `938d473` (synced 2026-10-02). Nothing under `.claude/skills/`
  changed, so the plugin's 3 skills are unchanged.
- Version bumped to 26.10.0 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor does not apply here.

## [26.9.5] - 2026-09-30

### Added

- `split-scripted-test` skill: splitting a long scripted test
  (`unittest/scripts/auto/*/scripts/*_norecord.py`) into parallel chunk groups
  for `run_unit_tests.py`, or rebalancing the groups of a test that is already
  split so every group takes about the same time. Vendored from
  `mariadb-corporation/mariadb-shell` `.claude/skills/` at commit `938d473`
  (synced 2026-09-30); brings the plugin to 3 skills.

### Changed

- Version bumped to 26.9.5 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor the others moved to 26.9.5 does not apply here.

## [26.9.4] - 2026-09-24

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `8adaada` (synced 2026-09-24). The upstream default branch moved on,
  but nothing under `.claude/skills/` did, so both skills here are unchanged.
- Version bumped to 26.9.4 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor the others moved to 26.9.4 does not apply here.

## [26.9.3] - 2026-09-22

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `291bf84` (synced 2026-09-22). The upstream default branch moved on,
  but nothing under `.claude/skills/` did, so both skills here are unchanged.
- Version bumped to 26.9.3 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor the others moved to 26.9.3 does not apply here.

## [26.9.2] - 2026-09-12

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `1d859c7` (synced 2026-09-12). Nothing under `.claude/skills/`
  changed, so both skills here are unchanged.
- Version bumped to 26.9.2 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor the others moved to 26.9.2 does not apply here.

## [26.9.1] - 2026-09-08

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `33b4e3e` (synced 2026-09-04). The upstream default branch moved
  on, but nothing under `.claude/skills/` did, so both skills here are
  unchanged.
- Version bumped to 26.9.1 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor the others moved to 26.9.1 does not apply here.

## [26.9.0] - 2026-09-02

### Added

- `review-shell-change` skill, bringing the plugin to two skills.

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-shell` `.claude/skills/`
  at commit `2b2d0aa` (synced 2026-09-01); the same sync refreshed
  `create-shell-plugin`.
- Install path moved to the `mariadb` org: the manifest `homepage` and
  `repository`, and the README's marketplace command, now read
  `mariadb/ai-plugins`.
- The README's install commands are Codex's own CLI form
  (`codex plugin marketplace add` / `codex plugin add`); they were Claude
  Code's `/plugin` slash commands, which Codex does not have.
- The bundled `LICENSE` is now the MariaDB Shell Licensing Information User
  Manual, re-copied from the repo root, in place of the bare GPL-2.0 text.
- Version bumped to 26.9.0 to stay in lockstep with the other plugins. This
  plugin ships skills only and no MCP server, so the `MARIADB_SHELL_VERSION`
  floor the others moved to 26.9.0 does not apply here.

## [26.7.0] - 2026-07-22

### Added

- Initial release of the MariaDB contributor plugin for Codex.
- Skills for contributing to MariaDB tooling, vendored from the
  `mariadb-corporation/mariadb-shell` repository's `.claude/skills/` tree by the
  repo-wide `scripts/sync-skills.sh`. Skills only — no MCP server yet.
