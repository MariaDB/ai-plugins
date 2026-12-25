# Changelog

All notable changes to the MariaDB SQL Codex plugin are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/), and this
project adheres to [Semantic Versioning](https://semver.org/).

## [26.12.2] - 2026-12-25

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.12.2`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything. The sandbox server packages (11.8.10, 12.3.4,
  13.2.1) now come from that release.
- `MARIADB_RESTD_VERSION`, the lowest MariaDB REST Daemon the MCP server
  accepts when an agent sets one up without naming a version, now defaults to
  `26.12.2`, the newest published rest-daemon release. Client errors such as
  invalid values, duplicate keys and constraint violations are answered 4xx
  rather than 500, row group security compares groups at the right level,
  timed-out queries are killed in time (504), and its Windows x64 package is
  Authenticode-signed.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/`
  at commit `b5fa141` (synced 2026-12-25). `mariadb-system-versioned-tables`
  teaches importing an existing history or audit table
  (`system_versioning_insert_history`), restoring a row to an earlier state,
  and a faster "as of" lookup of one row by primary key (`ORDER BY row_end
  LIMIT 1`), and corrects which statements write history rows.
  This plugin's 47 skills are otherwise unchanged from upstream.
- The CLI guard also denies the `mariadb-shell -- msm` calls that the MCP
  tools `msm.import_schema_reference`, `msm.compare_schema`,
  `msm.list_extensions` and `msm.run_extension` wrap, and names the tool.
- Version bumped to 26.12.2 to stay in lockstep with the other plugins.

## [26.12.1] - 2026-12-11

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.12.1`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything. MariaDB Shell 26.12.1 is the first release whose
  Apple silicon package runs on macOS 15; 26.12.0's needed macOS 26.
- `MARIADB_RESTD_VERSION`, the lowest MariaDB REST Daemon the MCP server
  accepts when an agent sets one up without naming a version, now defaults to
  `26.12.1`, the newest published rest-daemon release. It no longer crashes on
  a SCRAM login response with an unknown nonce, and its macOS packages run
  from macOS 15.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/`
  at commit `a3fd5a9` (synced 2026-12-12). `JSON_ARRAYAGG` and
  `JSON_OBJECTAGG` move from `mariadb-json-functions` to
  `mariadb-aggregate-functions`, with the other aggregate functions.
  This plugin's 47 skills are otherwise unchanged from upstream.
- The CLI guard covers the `dba` functions of MariaDB Shell: a
  `mariadb-shell -- dba <group> vendor <method>` call (or `-- dba list vendors`)
  that an MCP tool wraps is denied and names that tool (`dba.list_vendors`,
  `dba.list_vendor_object_support`, `dba.get_vendor_object_info`,
  `dba.get_vendor_object_settings_info`, `dba.validate_vendor_object_settings`,
  `dba.get_vendor_object_status`, `dba.list_vendor_objects`,
  `dba.create_vendor_object`, `dba.delete_vendor_object`), and
  `-- dba update vendor object`, whose tool only the MariaDB VS Code extension
  gets, sends the model to the user. The shell's own calls use the vendor's API
  key with no check on billed cloud services, so an agent refused a billed
  MariaDB Cloud service over MCP could otherwise create it from the shell.
  `mariadb-shell -- mcp setup --allowDbaBilledObjects=true` and
  `--setDbaApiKey` still run. The guard now follows a group inside a group
  (`dba get vendor object-info`), not only one group deep.
- The CLI guard lets a request for one function's help run:
  `mariadb-shell -- dba create vendor object --help` and the like print the
  call's syntax and run nothing, so they are no longer denied.
- Version bumped to 26.12.1 to stay in lockstep with the other plugins.

## [26.12.0] - 2026-12-03

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.12.0`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything.
- `MARIADB_RESTD_VERSION`, the lowest MariaDB REST Daemon the MCP server
  accepts when an agent sets one up without naming a version, now defaults to
  `26.12.0`, the newest published rest-daemon release.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/`
  at commit `8c59525` (synced 2026-12-03). `mariadb-features` tells minor
  upgrades, which `dnf`/`apt upgrade` does in place, from major ones, which
  need the new release's repository, a reinstall and `mariadb-upgrade`, with a
  backup before either. `mariadb-set-transaction` and `mysql-to-mariadb` link
  to their pages' new mariadb.com/docs addresses. This plugin's 47 skills are
  otherwise unchanged from upstream.
- The CLI guard's denials for the msm shell functions name this release's
  tools: `msm.set_schema_statements` for the removed drop and REST-statement
  tools, `msm.get_project_information` for the version queries,
  `msm.get_schema_diagrams` or `msm.edit_schema_diagram` for diagrams, and
  `msm.edit_schema` and `msm.import_workbench_model`, which an agent now gets,
  instead of the MariaDB VS Code extension.
- Version bumped to 26.12.0 to stay in lockstep with the other plugins.

## [26.11.1] - 2026-11-28

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.11.3`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/`
  at commit `279e733` (synced 2026-11-28). `mariadb-features` and
  `mysql-to-mariadb` link to the MariaDB vs MySQL pages at their new
  mariadb.com/docs addresses; this plugin's 47 skills are otherwise unchanged.
- The CLI guard reads the shell's grouped functions, such as `mariadb-shell --
  msm get sql-content-from-section` or `-- rest dump service`, which it let
  through before, and maps every msm and rest shell function an agent has a
  tool for to that tool, naming the tool in the denial. Calls to the 15 msm
  functions whose tools only the MariaDB VS Code extension gets are denied
  too, with a message to ask the user to do it in the extension rather than a
  tool name. The stale `mrs.*` entries are gone.
- Version bumped to 26.11.1 to stay in lockstep with the other plugins.

### Fixed

- On macOS and Linux, a launcher whose install failed because another install
  into the same folder was running now waits for that install and starts the
  shell it put in place, instead of the old shell. A launcher also gives back
  only its own install lock: it reads the lock again just before installing,
  and waits for its turn again when the lock names another launcher. Taking and
  giving back the lock is now logged with the PIDs involved.

## [26.11.0] - 2026-11-14

### Added

- The MCP server is given `MARIADB_RESTD_VERSION` (26.11.0): the lowest MariaDB
  REST Daemon it accepts when an agent sets one up without naming a version. It
  moves with the newest rest-daemon release, as `MARIADB_SHELL_VERSION` does
  with the shell's (`scripts/set-mariadb-restd-version.sh`).

### Changed

- The `LICENSE` file follows legal's review: MariaDB plc, for its
  modifications and additions, also grants the additional permission to
  link with separately licensed software, and the third-party list adds
  the packages the VS Code extension's notebooks bundle (sucrase and its
  dependencies, acorn).
- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.11.2`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `114a4b7` (synced 2026-11-14). `mariadb-string-functions` adds the two
  XML functions, `EXTRACTVALUE` and `UPDATEXML`, which query and update XML
  strings with XPath; this plugin's 47 skills are otherwise unchanged.
- Version bumped to 26.11.0 to stay in lockstep with the other plugins.

### Fixed

- On macOS and Linux, launchers started at the same time no longer all fail
  to install `mariadb-shell`. Before, two sessions starting together, or a session and
  another tool installing `mariadb-shell`, each ran the installer into the same
  folder, and every one of them failed. Now they take turns through a lock folder
  in the install prefix, and the ones that waited start the shell the first one
  installed. After a failed install, the launcher starts a shell that meets
  `MARIADB_SHELL_VERSION` if one appeared meanwhile, and starts an older one,
  with a warning, only when there is none. `MARIADB_SHELL_LOCK_WAIT` (default
  180 s) limits the wait.
- On Windows, launchers started at the same time no longer fail over the
  installer script: each downloads it into a temporary folder of its own, where
  before they could share one file name and all but one failed. Taking turns
  over the install itself is left to mariadb-shell's `install.ps1`. After
  installing, the launcher starts any shell that meets
  `MARIADB_SHELL_VERSION`, whoever installed it, and an older one, with a
  warning, only when there is none.
- On Windows, a first install started from PowerShell 7 (a `pwsh` terminal, for
  instance) no longer fails with "The term 'Get-FileHash' is not recognized":
  the launcher clears `PSModulePath`, so the Windows PowerShell it runs loads its
  own modules rather than PowerShell 7's.
- The launcher reads all of `mariadb-shell --version` for the version, not
  only its first line, which a build can fill with other messages.

## [26.10.6] - 2026-10-24

### Changed

- The `LICENSE` file names the bundled-packages section's extension by its
  current name, MariaDB Shell for VS Code.
- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.10.4`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `62ef6fe` (synced 2026-10-24). The upstream default branch moved on, but
  nothing under `agent-skills/` did, so this plugin's 47 skills are unchanged.
- Version bumped to 26.10.6 to stay in lockstep with the other plugins.

## [26.10.5] - 2026-10-21

### Changed

- When the MCP launcher starts a first install of mariadb-shell, it now says
  on stderr that the install still finishes if the harness gives up on the
  server meanwhile (Claude Code waits 30 seconds unless `MCP_TIMEOUT` is
  raised), and how to reconnect afterwards.
- The `LICENSE` file is updated to include the licenses of the latest
  third-party components.
- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.10.3`, the newest published `mariadb-shell` release and
  the first with `mariadb-lsp`. An install already at or above that version is
  still used as-is; only a machine below it fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `12d4cd3` (synced 2026-10-21). The upstream default branch moved on, but
  nothing under `agent-skills/` did, so this plugin's 47 skills are unchanged.
- Version bumped to 26.10.5 to stay in lockstep with the other plugins.

## [26.10.4] - 2026-10-19

### Added

- A guard that stops the agent from using the MariaDB and MySQL command-line
  clients for what the `mariadb` MCP server's tools do, so no password reaches a
  command line, the process list, logs or the model: `mariadb`/`mysql` running
  SQL, `mariadb-shell`/`mysqlsh` in SQL mode or calling an API a tool wraps (`--
  util dump-schemas`), and `mariadb-dump` piped into another client. Everything
  the tools do not cover still runs. It is a `PreToolUse` hook on the shell tool
  (`hooks/hooks.json`, `hooks/mariadb-cli-guard.sh`), which Codex runs once the
  plugin's hooks are trusted in an interactive session. A blocked command is
  answered with the tool to use instead. `MARIADB_PLUGIN_ALLOW_CLI=1` turns it
  off.

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.10.2`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `a439473` (synced 2026-10-19). The upstream default branch moved on, but
  nothing under `agent-skills/` did, so this plugin's 47 skills are unchanged.
- Version bumped to 26.10.4 to stay in lockstep with the other plugins.

## [26.10.3] - 2026-10-15

### Changed

- When the launcher cannot install `mariadb-shell`, its error message now
  suggests downloading the installer and then running it, rather than piping
  `curl` into `bash`, so the script can be read before it runs.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `cc8dd40` (synced 2026-10-15). `mariadb-features` no longer runs
  `sudo mariadb` for the first connection to a fresh install: the user runs
  `mariadb` from a root shell in their own terminal. No skill was added or
  removed, so this plugin stays at 47 skills.
- Version bumped to 26.10.3 to stay in lockstep with the other plugins.

## [26.10.2] - 2026-10-09

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.10.1`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `8bb700f` (synced 2026-10-09). `mariadb-numeric-functions` corrects what
  division by zero does: in a query `x / 0` and `MOD(n, 0)` return `NULL` (with
  warning 1365 under the default `ERROR_FOR_DIVISION_BY_ZERO`), and raise an
  error only when writing a row under strict mode; the old text named a
  non-existent `ERROR_ON_DIVISION_BY_ZERO` mode. `mariadb-control-flow-functions`
  fixes a typo in `IFNULL`'s description, and `mariadb-lock-tables` only its
  last-updated date. No skill was added or removed, so this plugin stays at 47 skills.
- Version bumped to 26.10.2 to stay in lockstep with the other plugins.

## [26.10.1] - 2026-10-08

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.10.0`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `b00b9f3` (synced 2026-10-08). Seven function-reference skills changed
  (`mariadb-date-time-functions`, `-encryption-functions`,
  `-information-functions`, `-json-functions`, `-string-functions`,
  `-vector-functions`, `-window-functions`): the upstream extractor now keeps
  multi-line signatures whole (every window function, `TO_DATE`, `JSON_TABLE`),
  strips GitBook tab markup from `SESSION_USER` and `TO_CHAR`, corrects the
  `AES_DECRYPT` signature, and picks up six functions it used to skip
  (`MONTHS_BETWEEN`, `SFORMAT`, `VEC_FromText`, `VEC_ToText`,
  `PERCENTILE_CONT`, `PERCENTILE_DISC`). No skill was added or removed, so
  this plugin stays at 47 skills.
- Version bumped to 26.10.1 to stay in lockstep with the other plugins.

## [26.10.0] - 2026-10-02

### Changed

- The plugin version no longer follows the `mariadb-shell` release numbers.
  `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  stays at `26.9.5`.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `8781534` (synced 2026-10-02). The upstream default branch moved on,
  but nothing under `agent-skills/` did, so this plugin's 47 skills are unchanged.
- Version bumped to 26.10.0 to stay in lockstep with the other plugins.

## [26.9.5] - 2026-09-30

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.9.5`, matching the published release series. An install
  already at or above that version is still used as-is; only a machine below it
  fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `3a0974f` (synced 2026-09-30): `mariadb-explain`'s sample `EXPLAIN` and
  `ANALYZE` output is corrected (`rows` column alignment, `r_rows` shown as
  `181.00`). No skill was added or removed, so this plugin stays at 47 skills.
- Version bumped to 26.9.5 to stay in lockstep with the other plugins.

## [26.9.4] - 2026-09-24

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.9.4`, matching the published release series. An install
  already at or above that version is still used as-is; only a machine below it
  fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `bb6522c` (synced 2026-09-24). The upstream default branch moved on,
  but nothing under `agent-skills/` did, so this plugin's 47 skills are
  unchanged.
- Version bumped to 26.9.4 to stay in lockstep with the other plugins.

## [26.9.3] - 2026-09-22

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.9.3`, matching the published release series. An install
  already at or above that version is still used as-is; only a machine below it
  fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `1a89bd3` (synced 2026-09-22). The upstream default branch moved on,
  but nothing under `agent-skills/` did, so this plugin's 47 skills are
  unchanged.
- Version bumped to 26.9.3 to stay in lockstep with the other plugins.

## [26.9.2] - 2026-09-12

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `0e7e033` (synced 2026-09-12). **No skill in this plugin changed**: the
  `mariadb-migrator` split that took the dev plugins from 76 to 82 skills is
  dev-only, so this plugin's 47 skills are unchanged.
- `MARIADB_SHELL_VERSION` now defaults to `26.9.2`.
- Version bumped to 26.9.2 to stay in lockstep with the other plugins.

## [26.9.1] - 2026-09-08

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `71f3ac5` (synced 2026-09-04). **No skill in this plugin changed**: the
  upstream edits were to the connector layer and the new `mariadb-migrator`
  skill is repo-local, and both are dev-only. This plugin's 47 skills are
  unchanged.
- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.9.1`, matching the published release series. An install
  already at or above that version is still used as-is; only a machine below it
  fetches anything.
- Version bumped to 26.9.1 to stay in lockstep with the other plugins.

## [26.9.0] - 2026-09-02

### Fixed

- **The plugin now registers a working MCP server by itself, on every OS.**
  Installing it used to be a two-step affair: Codex expands no placeholder when
  it spawns a plugin's server (it execs the stored `command` verbatim), so the
  `${CLAUDE_PLUGIN_ROOT}` a plugin has to use died as a literal path, and
  `scripts/setup-codex-mcp.sh` had to register the server by absolute path.
  `.mcp.json` now uses a *relative* command plus `"cwd": "."` — which Codex does
  resolve, to the plugin's install directory — so no placeholder is needed.

  The command is deliberately **extensionless**, `./scripts/mariadb-mcp-launcher`,
  because `.mcp.json` cannot branch per OS and Windows cannot execute a `.sh`.
  Codex resolves the program per platform: unchanged on macOS/Linux, where the
  kernel runs the new shim of that name through its shebang; through `%PATHEXT%`
  on Windows, where it lands on `mariadb-mcp-launcher.cmd` instead and skips the
  extensionless file as not being a Windows binary.

  Verified against Codex 0.151.0 on both platforms, each installing the plugin
  into a clean `CODEX_HOME` with no `[mcp_servers]` entry of its own. On macOS and
  on Windows 11 (ARM64) alike the server came up and completed the MCP handshake,
  and on Windows a tool call reached it and returned a response. Codex's own
  resolver log states the choice outright there:

  ```text
  DEBUG codex_rmcp_client::program_resolver: Resolved "./scripts/mariadb-mcp-launcher"
    to "...\26.8.0\.\scripts\mariadb-mcp-launcher.cmd"
  ```

  A marker probe confirms the other half independently: with both launcher files
  present and each writing a distinct marker, only the `.cmd` wrote one — the
  extensionless file never executed.

  `scripts/setup-codex-mcp.{sh,cmd}` are kept as a documented fallback rather
  than a required step.

- **Codex 0.147 compatibility.** Three things kept this plugin from working as
  installed, all of them silent:
  - `.mcp.json` declared its server under `mcp_servers`; Codex reads only
    `mcpServers`, so it registered nothing at all. Renamed.
  - the command used `${CODEX_PLUGIN_ROOT}`, which is not a name Codex knows (it
    recognises `${CLAUDE_PLUGIN_ROOT}` alone). Renamed.
  - Codex resolves `dev@mariadb` through `.agents/plugins/marketplace.json`,
    falling back to `.claude-plugin/marketplace.json`, and never reads
    `.codex-plugin/marketplace.json` — so installing from this repo gave Codex the
    *Claude* plugin. The repo now ships `.agents/plugins/marketplace.json`, and the
    unread `.codex-plugin/marketplace.json` has been deleted rather than left to
    drift out of sync with it. (The per-plugin `.codex-plugin/plugin.json` stays —
    Codex does read that, and without it the installed version degrades to
    `local`.)
- **New `scripts/setup-codex-mcp.sh`.** Codex expands no placeholder when it
  spawns a plugin's MCP server, so a plugin cannot register a working one; the
  script does it with `codex mcp add` and an absolute path. Registering is now a
  documented second installation step.
- **New `scripts/setup-codex-mcp.cmd`** for native Windows. The bash script needs
  a shell Windows does not have, and the entry it writes names the `.sh` launcher
  — which Codex, spawning the command directly, cannot execute there. The batch
  version registers the `.cmd` launcher instead.

### Changed

- The launcher now **prefers a stable release and falls back to a prerelease**
  when there is no stable one to install, so no `MARIADB_SHELL_PRERELEASE=1` is
  needed while `mariadb-shell` has only prereleases. Setting it to `1` still skips
  straight to a prerelease, and `0` refuses one and keeps the install
  stable-only.

- The `mariadb-shell` launcher no longer downloads and unpacks release assets
  itself. It now runs the first shell that satisfies `MARIADB_SHELL_VERSION`
  (`$MARIADB_SHELL_BIN`, one on `PATH`, or an existing install in `~/.local/bin`
  / `%LOCALAPPDATA%\Programs\mariadb-shell\bin`), and otherwise delegates to the
  shell's own `install.sh` / `install.ps1` — which selects the package for this
  OS, CPU and glibc version and verifies it against the release's `SHA256SUMS`.
  Asset naming is no longer duplicated here, so the launcher cannot go stale as
  releases change.
- `MARIADB_SHELL_VERSION` now means the *minimum* acceptable version and defaults
  to `26.9.0`, matching the published release series.
- New pass-through settings: `MARIADB_SHELL_BINDIR`, `MARIADB_SHELL_PREFIX`,
  `MARIADB_SHELL_TAG`, `MARIADB_SHELL_PRERELEASE` (needed while the only
  published release is a prerelease) and `MARIADB_SHELL_TOKEN` (`GH_TOKEN`,
  `GITHUB_TOKEN` and `gh auth token` are still honoured).

## [26.7.0] - 2026-07-20

### Added

- Initial release of the MariaDB SQL plugin for Codex.
- MariaDB agent skills vendored from
  [`mariadb-corporation/mariadb-docs/agent-skills`](https://github.com/mariadb-corporation/mariadb-docs/tree/main/agent-skills)
  (baseline MariaDB 11.8 LTS): SQL statement, function, and topical skills. The
  client-tool skills (`granular/tools`) are intentionally omitted from this
  SQL-focused plugin.
- Native `mariadb-shell` MCP server, launched via `scripts/mariadb-mcp-launcher.sh`
  (and `.cmd` for Windows), which detects OS/arch and downloads the matching
  release binary from `mariadb-corporation/mariadb-shell` into a user cache dir.
- Skills kept in sync by the repo-wide `scripts/sync-skills.sh`.
- Marketplace entry for `/plugin install`.
