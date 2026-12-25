# Changelog

All notable changes to the MariaDB Codex plugin are documented here.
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
  The plugin's 85 skills are otherwise unchanged from upstream.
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
  below it fetches anything. MariaDB Shell 26.12.0 is the release the Schema
  Management and Migrator changes below need.
- `MARIADB_RESTD_VERSION`, the lowest MariaDB REST Daemon the MCP server
  accepts when an agent sets one up without naming a version, now defaults to
  `26.12.0`, the newest published rest-daemon release.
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
  strings with XPath; the plugin's 85 skills are otherwise unchanged.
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
  nothing under `agent-skills/` did, so the plugin's 85 vendored
  skills are unchanged.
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
  nothing under `agent-skills/` did, so this plugin's 85 skills are unchanged.
- Version bumped to 26.10.4 to stay in lockstep with the other plugins.

## [26.10.3] - 2026-10-15

### Changed

- When the launcher cannot install `mariadb-shell`, its error message now
  suggests downloading the installer and then running it, rather than piping
  `curl` into `bash`, so the script can be read before it runs.
- The five REST Service skills follow the REST SQL that MariaDB Shell now runs
  in its built-in `mrs` module, with metadata schema 5.0.0: the metadata schema
  is `mariadb_rest_service` and its roles are `mariadb_rest_service_*` (with an
  optional prefix or postfix, `CONFIGURE REST METADATA SCHEMA …`), the
  server-account auth vendor is `MARIADB` (there is no `MYSQL` vendor), and the
  new `SHOW REST STATUS`, `SHOW REST COLUMNS`, `SHOW REST USERS`,
  `SHOW REST AUTH VENDORS`, `SHOW REST DAEMONS`, `DROP REST DAEMON` and
  `FORMAT=JSON` statements are covered.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `cc8dd40` (synced 2026-10-15). The Connector/C, C++, ODBC and Python
  install skills and `mariadb-features` no longer run privileged commands: root
  steps such as package installs and writes under `/usr` are handed to the user,
  as one command to run or a script to review, and the examples show them without
  `sudo`. The C, C++ and ODBC skills add a build into `$HOME/.local` that needs no
  root, the ODBC skill registers the driver and the DSN per user, the Python skill
  installs into a virtual environment, and `mariadb-connector-cpp-install` names
  the library directory of the RPM tarballs (`lib64/mariadb`). No skill was added
  or removed, so the plugin stays at 85 skills.
- Version bumped to 26.10.3 to stay in lockstep with the other plugins.

### Fixed

- REST Service skill examples that were syntax errors: `ALTER REST VIEW` now uses
  `CLASS <name>`, request paths such as `/index.html` and wildcards are quoted in
  backticks, and `SHOW CREATE REST AUTH APP` has no `FROM SERVICE` clause. A REST
  function's result maps the column `result`.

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
  last-updated date. No skill was added or removed, so the plugin stays at 85 skills.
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
  the plugin stays at 85 skills.
- Version bumped to 26.10.1 to stay in lockstep with the other plugins.

### Fixed

- The schema-management skills now describe what MSM deployment scripts
  actually run. New and changed views and routines, and new roles and grants,
  stay in the development script's sections 150 and 170, which run in full on
  every deployment; the update script carries only table changes and drops
  (section 240) and `REVOKE` / `DROP ROLE` (section 270). The skills no longer
  tell the agent to fill section 250, which is never deployed, or to `GRANT` in
  section 270, which runs before a new role exists. They also explain that a
  `SOURCE` statement needs a slice such as `[0:]`.

## [26.10.0] - 2026-10-02

### Changed

- The plugin version no longer follows the `mariadb-shell` release numbers.
  `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  stays at `26.9.5`.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `8781534` (synced 2026-10-02). The upstream default branch moved on,
  but nothing under `agent-skills/` did, so all 85 skills here are unchanged.
- Version bumped to 26.10.0 to stay in lockstep with the other plugins.

## [26.9.5] - 2026-09-30

### Added

- Three Laravel skills, contributed by @Rhaima96: `mariadb-laravel-connector`
  (connecting a Laravel application to MariaDB — PDO requirements, the dedicated
  `mariadb` driver, version support and Docker/Sail setup),
  `mariadb-laravel-vector` (vector columns, `VECTOR INDEX`, the `AsVector`
  Eloquent cast and similarity search with the query builder) and
  `mariadb-laravel-ai-sdk` (MariaDB Vector as the store behind Laravel's AI SDK).
  Brings the plugin to 85 skills.

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.9.5`, matching the published release series. An install
  already at or above that version is still used as-is; only a machine below it
  fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `3a0974f` (synced 2026-09-30): `mariadb-explain`'s sample `EXPLAIN` and
  `ANALYZE` output is corrected (`rows` column alignment, `r_rows` shown as
  `181.00`). No upstream skill was added or removed, so the skill count moved
  only by the three added above.
- Version bumped to 26.9.5 to stay in lockstep with the other plugins.

## [26.9.4] - 2026-09-24

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.9.4`, matching the published release series. An install
  already at or above that version is still used as-is; only a machine below it
  fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `bb6522c` (synced 2026-09-24). The upstream default branch moved on,
  but nothing under `agent-skills/` did, so all 82 skills here are unchanged.
- Version bumped to 26.9.4 to stay in lockstep with the other plugins.

## [26.9.3] - 2026-09-22

### Changed

- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.9.3`, matching the published release series. An install
  already at or above that version is still used as-is; only a machine below it
  fetches anything.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `1a89bd3` (synced 2026-09-22). The upstream default branch moved on,
  but nothing under `agent-skills/` did, so all 82 skills here are unchanged.
- Version bumped to 26.9.3 to stay in lockstep with the other plugins.

## [26.9.2] - 2026-09-12

### Changed

- The `mariadb-migrator` skill is now an overview plus six topic skills
  (`-configure`, `-discovery`, `-modes`, `-run`, `-verify` and
  `-troubleshooting`), so a migration loads only the topic it needs rather than
  one large skill. Takes the plugin from 76 to 82 skills.
- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `0e7e033` (synced 2026-09-12).
- `MARIADB_SHELL_VERSION` now defaults to `26.9.2`.
- Version bumped to 26.9.2 to stay in lockstep with the other plugins.

## [26.9.1] - 2026-09-08

### Added

- `mariadb-migrator` skill: migrating a MySQL database to MariaDB with the
  `migrator.*` tools of the `mariadb-shell` MCP server — picking the execution
  mode, writing the tooling's `config/migration.yaml` correctly (only servers
  that are already configured MCP connections may be named, and passwords are
  never written to it), then planning, running and verifying the migration. It
  also records the release's known defects and the configuration that works
  around each, so a run does not have to rediscover them. Brings the plugin to
  76 skills.

### Changed

- Skills re-vendored from `mariadb-corporation/mariadb-docs` `agent-skills/` at
  commit `71f3ac5` (synced 2026-09-04): `mariadb-connector-r2dbc-install` and
  `mariadb-connector-r2dbc-usage` now document R2DBC driver 1.4.2 in place of
  1.4.1. No upstream skill was added or removed, so the skill count moved only
  by the one added above.
- `MARIADB_SHELL_VERSION`, the *minimum* `mariadb-shell` the launcher accepts,
  now defaults to `26.9.1`, matching the published release series. An install
  already at or above that version is still used as-is; only a machine below it
  fetches anything.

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

## [26.7.0] - 2026-07-05

### Changed

- Skills are now vendored in a flat layout (`skills/<skill>/SKILL.md`) instead of
  preserving the upstream layer directories, so every plugin in the repo is
  identical on disk. The vendored `.skills-manifest.json` records the flat paths.

### Added

- Vendored the repo-local `additional-skills/` tree alongside the upstream skills:
  `mariadb-schema-create-script` (25 skills total). These are recorded in the
  manifest under an `additional` layer.

## [0.0.1] - 2026-06-30

### Added

- Initial release of the MariaDB plugin for Codex.
- 24 MariaDB agent skills vendored from
  [`mariadb-corporation/mariadb-docs/agent-skills`](https://github.com/mariadb-corporation/mariadb-docs/tree/main/agent-skills)
  (baseline MariaDB 11.8 LTS):
  - 12 granular statement skills, 5 function skills, 2 tool skills, 5 topical skills.
- Native `mariadb-shell` MCP server, launched via `scripts/mariadb-mcp-launcher.sh`
  (and `.cmd` for Windows), which detects OS/arch and downloads the matching
  release binary from `mariadb-corporation/mariadb-shell` into a user cache dir.
- `scripts/sync-skills.sh` to (re)vendor skills from a pinned upstream ref.
- Marketplace entry for `/plugin install`.
