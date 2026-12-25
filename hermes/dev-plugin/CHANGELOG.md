# Changelog

All notable changes to the MariaDB Hermes Agent plugin are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/), and this
project adheres to [Semantic Versioning](https://semver.org/).

## [26.12.2] - 2026-12-25

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.12.2`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything. MariaDB Shell 26.12.2 is the first release with
  everything the MSM skills teach: `msm.deploy_schema`'s `verify`,
  `check_drift` and `check_references`, the deployment fingerprint, referenced
  schemas and the `msm_metadata` VIEW. The sandbox server packages (11.8.10,
  12.3.4, 13.2.1) now come from that release.
- `MARIADB_RESTD_VERSION`, the lowest MariaDB REST Daemon the MCP server
  accepts when an agent sets one up without naming a version, now defaults to
  `26.12.2`, the newest published rest-daemon release. Client errors such as
  invalid values, duplicate keys and constraint violations are answered 4xx
  rather than 500, row group security compares groups at the right level,
  timed-out queries are killed in time (504), and its Windows x64 package is
  Authenticode-signed.
- The launchers' committed checksum files move with the floors, to
  `scripts/mariadb-shell-v26.12.2.SHA256SUMS` and
  `scripts/mariadb-restd-v26.12.2.SHA256SUMS`.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/`
  at commit `b5fa141` (synced 2026-12-25). `mariadb-system-versioned-tables`
  teaches importing an existing history or audit table
  (`system_versioning_insert_history`), restoring a row to an earlier state,
  and a faster "as of" lookup of one row by primary key (`ORDER BY row_end
  LIMIT 1`), and corrects which statements write history rows.
  The plugin's 88 skills are otherwise unchanged from upstream.
- The MSM skills teach referenced schemas: another schema's tables and views
  stored in the project with `msm.import_schema_reference`, foreign keys and
  views into them, linked MSM projects and renaming a schema others link to,
  `msm.compare_schema(reference=)`, and `msm.deploy_schema`'s
  `check_references`, which refuses a deployment before any script runs when
  the server lacks what the version's foreign keys and views name. The
  overview and `create` skills cover `msm.compare_schema`.
- New skill `mariadb-schema-management-extension`: running MSM extensions with
  `msm.list_extensions` and `msm.run_extension`, also on a diagram, the
  `msmCoreExt` extensions that ship with msm, and writing, testing and
  publishing one as a MariaDB Shell plugin function declared with
  `@plugin_function(..., msm={...})`.
- `mariadb-schema-management-create` and `-develop` cover the diagram options
  of `msm.edit_schema_diagram`: the `set_diagram` op (`showIndexes`,
  `showForeignKeys`, `showSectionNames`, `description`, `pageSettings`,
  `pages`), whole-page diagram sizes and `set_figure` resizing a figure's
  height.
- `mariadb-schema-management-deploy` teaches `msm.deploy_schema`'s
  `verify` (on by default): after a deployment msm compares the server's
  schema with the release, and a verified deployment leaves a fingerprint row
  in `msm_metadata` that the next drift check reads first. When it matches,
  the check needs no comparison and no `mariadb-lsp` (`driftCheck.method`
  `fingerprint`). The skills now describe `msm_metadata` as more than a
  diagrams VIEW.
- `mariadb-schema-management-deploy` teaches `msm.deploy_schema`'s
  `check_drift`: before an upgrade it checks that the server's schema and its
  release's version file are unchanged since the deployment. On drift the
  agent shows the user what changed and asks how to go on, and never retries
  without the check by itself. Recommended for shared servers; the project
  setting `checkDrift` sets the default.
- `mariadb-rest-service-create` has a new "What LLMs Often Miss" section: a
  column that holds the owning user's id (`user_id`, `owner_id`,
  `created_by`, ...) gets `@ROWOWNERSHIP` and the view `AUTHENTICATION
  REQUIRED`, even when nobody asked. It lists the usual mistakes (a plain
  field, filtering on the client, an `INT` or `CHAR(36)` owner column, two
  ownership fields) and shows an example.
- `mariadb-schema-management-develop` is split in three, as at 841 lines it
  was close to the 50 KB a harness reads of a skill at once. Two new skills
  take its larger parts, word for word: `mariadb-schema-management-diagrams`
  (creating, laying out and editing schema diagrams, and requests from a
  diagram open in the MariaDB extension) and
  `mariadb-schema-management-referenced-schemas` (other schemas' tables, and
  foreign keys into them). `develop` keeps the schema changes, REST endpoints
  and SOURCE breakout files, and the MSM skills link to the new ones where a
  task needs them. Brings the plugin to 88 skills.
- The MSM skills (`mariadb-schema-management`, `-deploy`, `-develop`,
  `-referenced-schemas` and `-extension`) say that `check_references`,
  `check_drift`, `verify`, referenced schemas and MSM extensions (`msm=`)
  need MariaDB Shell 26.12.2 or later, where they said "newer than" or "a
  release after" 26.12.1.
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
- The launchers' committed checksum files move with the floors, to
  `scripts/mariadb-shell-v26.12.1.SHA256SUMS` and
  `scripts/mariadb-restd-v26.12.1.SHA256SUMS`.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/`
  at commit `a3fd5a9` (synced 2026-12-12). `JSON_ARRAYAGG` and
  `JSON_OBJECTAGG` move from `mariadb-json-functions` to
  `mariadb-aggregate-functions`, with the other aggregate functions.
  The plugin's 85 skills are otherwise unchanged from upstream.
- Version bumped to 26.12.1 to stay in lockstep with the other plugins.

## [26.12.0] - 2026-12-03

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.12.0`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything. MariaDB Shell 26.12.0 is the release the Schema
  Management and Migrator changes below need.
- `MARIADB_RESTD_VERSION`, the lowest MariaDB REST Daemon the MCP server
  accepts when an agent sets one up without naming a version, now defaults to
  `26.12.0`, the newest published rest-daemon release.
- The launchers' committed checksum files move with the floors, to
  `scripts/mariadb-shell-v26.12.0.SHA256SUMS` and
  `scripts/mariadb-restd-v26.12.0.SHA256SUMS`.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/`
  at commit `8c59525` (synced 2026-12-03). `mariadb-features` tells minor
  upgrades, which `dnf`/`apt upgrade` does in place, from major ones, which
  need the new release's repository, a reinstall and `mariadb-upgrade`, with a
  backup before either. `mariadb-set-transaction` and `mysql-to-mariadb` link
  to their pages' new mariadb.com/docs addresses. The plugin's 85 skills are
  otherwise unchanged from upstream.
- The Schema Management skills follow the msm tools of MariaDB Shell 26.12.0,
  where an agent's MCP server serves 16 msm tools:
  - `msm.set_schema_statements` takes plain `CREATE` and `DROP` statements for
    schema objects and REST items alike, mixed in one call, and writes all or
    nothing; it replaces `msm.drop_schema_object`, `msm.set_rest_statements`
    and `msm.drop_rest_object`. A table is changed by sending its whole new
    `CREATE TABLE`.
  - `msm.get_project_information` returns the released and deployment-script
    versions and the gaps between them, replacing four version tools;
    `mariadb-schema-management-deploy` closes those gaps before deploying.
  - Diagrams go through `msm.get_schema_diagrams` (read) and
    `msm.edit_schema_diagram` (create, layout, edit by ops against a hash,
    set, rename, remove), replacing seven diagram tools.
  - Agents now get `msm.edit_schema` and `msm.import_workbench_model`, so
    `mariadb-schema-management-create` can import a MySQL Workbench model
    (`.mwb`) into a new project.
  - New client-facing tables default to `UUID NOT NULL DEFAULT UUID_v7()`
    surrogate keys, and the skills teach the exact section banner grammar and
    msm's two refusals of a malformed script.
- The Migrator skills describe mariadb-migrator 1.6.0: a run can stop at the
  load-failure gate with findings, which the agent presents to the operator
  and accepts with `accept_load_failures` only once the operator says so; and
  reserved-word findings, each tied to the target server version.
- `mariadb-rest-service-authorization`: an `MRS` auth app's `/login` also
  takes the password in one step over HTTPS (a JSON `POST` or a `GET` with
  `Authorization: Basic`), besides SCRAM; rest-daemon releases before 26.12.0
  accept only SCRAM.
- Version bumped to 26.12.0 to stay in lockstep with the other plugins.

## [26.11.1] - 2026-11-28

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.11.3`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything.
- The launchers' committed checksum file moves with the floor, to
  `scripts/mariadb-shell-v26.11.3.SHA256SUMS`.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/`
  at commit `279e733` (synced 2026-11-28). `mariadb-features` and
  `mysql-to-mariadb` link to the MariaDB vs MySQL pages at their new
  mariadb.com/docs addresses; the plugin's 85 skills are otherwise unchanged.
- The Schema Management skills follow the msm tools of MariaDB Shell 26.11.3.
  An agent's MCP server serves 26 of the 41 msm tools, and the skills list
  those and drop the guidance for the ones only the MariaDB VS Code extension
  gets (editing the schema definition, splitting sections, online ALTER
  settings, diagram images, Workbench import and others).
  `msm.set_schema_statements` is now the way to change a table: given the
  complete `CREATE TABLE`, it changes the existing table and, once the project
  has a release, keeps the `ALTER TABLE` for the next update script; a column
  named in `renames` keeps its data. `msm.get_sql_content_from_section` is now
  `msm.get_section_sql_content`, and the diagram tools take `diagram` for the
  diagram's name, also in `mariadb-rest-service-show`.
- `mariadb-laravel-vector` adds advice measured with Laravel: `vectorIndex()`
  always writes `M=6`, so how to build an `M=16` index and set
  `mhnsw_ef_search` per query; a normal index on every column that filters a
  vector search, and `ignoreIndex()` for very selective filters; a workaround
  for MDEV-42201, the query vector sent as text and converted again for every
  row; and loading in bulk before adding the vector index.
- Version bumped to 26.11.1 to stay in lockstep with the other plugins.

### Fixed

- Launchers started together for a first install no longer collide inside the
  mariadb-shell installer, on any platform: the installer now comes from the
  mariadb-shell 26.11.3 commit (`8107ddb`), whose `install.sh` and `install.ps1`
  let only one install into a folder run at a time.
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
- mariadb-restd is pinned as the shell is: the launchers pass on
  `MARIADB_RESTD_TAG` (`v` and the restd floor) and the committed
  `scripts/mariadb-restd-v<version>.SHA256SUMS`, so the MCP server installs
  exactly that release, verified against those checksums.

### Changed

- The `LICENSE` file follows legal's review: MariaDB plc, for its
  modifications and additions, also grants the additional permission to
  link with separately licensed software, and the third-party list adds
  the packages the VS Code extension's notebooks bundle (sucrase and its
  dependencies, acorn).
- When no suitable `mariadb-shell` is installed, the MCP launcher installs the
  release this plugin was tested with, `v` followed by `MARIADB_SHELL_VERSION`
  (now `v26.10.4`), instead of the newest release. A newer `mariadb-shell` you
  installed yourself is still used. The other harnesses' plugins keep installing
  the newest release.
- The launcher fetches the installer from a fixed `mariadb-shell` commit instead
  of `main`, and verifies the package against
  `scripts/mariadb-shell-v26.10.4.SHA256SUMS`, a copy of that release's checksums
  kept in this repository, instead of the file published with the release.
  `MARIADB_SHELL_TAG` installs another release, checked against its own
  `SHA256SUMS`.
- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.11.2`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything.
- The launchers' committed checksum file moves with the floor, to
  `scripts/mariadb-shell-v26.11.2.SHA256SUMS`.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `114a4b7` (synced 2026-11-14). `mariadb-string-functions` adds the two
  XML functions, `EXTRACTVALUE` and `UPDATEXML`, which query and update XML
  strings with XPath; the plugin's 85 skills are otherwise unchanged.
- Version bumped to 26.11.0 to stay in lockstep with the other plugins.

### Removed

- The launcher's prerelease fallback and `MARIADB_SHELL_PRERELEASE`: a named
  release is installed whether or not it is a prerelease.
- The launcher no longer reads `MARIADB_SHELL_TOKEN`, `GH_TOKEN`, `GITHUB_TOKEN`
  or `gh auth token`, and sends no credentials. `mariadb-shell` is public.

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
  before they could share one file name and all but one failed. After
  installing, the launcher starts any shell that meets
  `MARIADB_SHELL_VERSION`, whoever installed it, and an older one, with a
  warning, only when there is none.
- On Windows, a first install started from PowerShell 7 (a `pwsh` terminal, for
  instance) no longer fails with "The term 'Get-FileHash' is not recognized":
  the launcher clears `PSModulePath`, so the Windows PowerShell it runs loads its
  own modules rather than PowerShell 7's.
- The launchers read all of `mariadb-shell --version` for the version, not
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
  nothing under `agent-skills/` did, so the plugin's 85 vendored
  skills are unchanged.
- Version bumped to 26.10.6 to stay in lockstep with the other plugins.

## [26.10.5] - 2026-10-21

### Added

- The MariaDB SQL language server launcher, `scripts/mariadb-lsp-launcher.sh`
  (`.cmd` on Windows), for `mariadb-lsp` from mariadb-shell 26.10.3 and later.
  Hermes plugins cannot register a language server, so the README gives the
  `lsp.servers` entry to add to `~/.hermes/config.yaml`. The launcher never
  installs anything: it waits for the MCP launcher's install, so the package
  is downloaded once.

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
  nothing under `agent-skills/` did, so the vendored skills are unchanged.
- `mariadb-schema-management-develop`: a `SOURCE` line's slice is now optional
  (without one the whole file is inlined), and its bounds may be line numbers
  (`[ln4:]`, `[ln4:ln-4]`) as well as character offsets. Both need a MariaDB
  Shell newer than 26.10.2; the skill says to keep giving character offsets on
  26.10.2 or older. The plugin keeps its 85 skills.
- Version bumped to 26.10.5 to stay in lockstep with the other plugins.

## [26.10.4] - 2026-10-19

### Added

- A guard that stops the agent from using the MariaDB and MySQL command-line
  clients for what the `mariadb` MCP server's tools do, so no password reaches a
  command line, the process list, logs or the model: `mariadb`/`mysql` running
  SQL, `mariadb-shell`/`mysqlsh` in SQL mode or calling an API a tool wraps (`--
  util dump-schemas`), and `mariadb-dump` piped into another client. Everything
  the tools do not cover still runs. It is the new, separate `mariadb-guard`
  package (`hermes/guard-plugin`, install it next to this one), because Hermes
  runs hooks only from a Python plugin. A blocked command is answered with the
  tool to use instead. `MARIADB_PLUGIN_ALLOW_CLI=1` turns it off.

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.10.2`, the newest published `mariadb-shell` release. An
  install already at or above that version is still used as-is; only a machine
  below it fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `a439473` (synced 2026-10-19). The upstream default branch moved on, but
  nothing under `agent-skills/` did, so this plugin's 85 skills are unchanged.
- Version bumped to 26.10.4 to stay in lockstep with the other plugins.

## [26.10.3] - 2026-10-15

### Added

- First release of the plugin for Hermes Agent, as `mariadb-dev`: a portable
  Agent Plugins v1 package (`plugin.json`, `skills/`, `mcp.json`) installed with
  `hermes plugins install mariadb/ai-plugins#hermes/dev-plugin`.
- 85 skills, the same set the other harnesses' dev plugins ship: vendored
  from `mariadb-corporation/mariadb-docs` `agent-skills/` at commit `cc8dd40`, plus this
  repository's own `additional-skills/`.
- The `mariadb` MCP server, declared in `mcp.json`: the launcher finds or installs
  `mariadb-shell` (minimum `26.10.1`, set by `MARIADB_SHELL_VERSION`) and runs
  it as a stdio MCP server.
